# Vivado batch run that measures, by static timing analysis, the two quantities the
# report leaves as an envelope (paper Sec. "Bounding the Ring-Oscillator-to-Path Mapping"):
#
#   f_RO   routing share of a buffer-chain ring oscillator, for several placements
#          (ro_chain.v: chains of 4/8/16 LUT1 buffers between two flip-flops)
#   f_path routing share of the critical paths of real designs (designs/: picorv32,
#          secworks aes and sha256), each implemented at its own timing limit
#
# Usage (from the repository root):
#   vivado -mode batch -nojournal -log vivado/local_run/vivado_run.log \
#          -source vivado/local_run/run_vivado.tcl [-tclargs <part> <out_dir>]
# Defaults: part xc7a35tcpg236-1, out_dir vivado/local_run/out
#
# Outputs in out_dir:
#   ro_chain_paths.csv       mode, n_stages + export_timing_paths.tcl columns
#   reports/ro_<mode>_<n>.txt full report_timing of each chain (per-stage delays)
#   design_paths.csv         design + worst setup path per endpoint (up to 2000)
#   reports/<design>_*.txt   timing summary and worst path of each design
#   run_info.txt             Vivado version, part, chosen sites, periods, errors
#
# History: version 2 (run 2) stopped at once: get_sites needs an open design; the
# longest chain is now synthesised before the sites are chosen (version 2.1).
# Version 1 (run on Vivado 2025.2.1, 2026-10-15) used fixed site names that
# do not exist on xc7a35t, so every fixed placement silently fell back to free
# placement, and the synthetic random-logic mesh gave degenerate paths. This version
# picks sites from the device and uses real designs.

set here [file dirname [file normalize [info script]]]
source [file join $here .. export_timing_paths.tcl]

set part    [expr {[llength $argv] > 0 ? [lindex $argv 0] : "xc7a35tcpg236-1"}]
set out_dir [expr {[llength $argv] > 1 ? [lindex $argv 1] : [file join $here out]}]
file mkdir $out_dir
file mkdir [file join $out_dir reports]

set info_fh [open [file join $out_dir run_info.txt] w]
proc log {msg} {
    global info_fh
    puts $msg
    puts $info_fh $msg
    flush $info_fh
}
if {[catch {log "vivado_version: [version -short]"}]} { log "vivado_version: unknown" }
log "part: $part"
log "script_version: 2.1"

set N_LIST {4 8 16}
set N_MAX 16
# Tight clock: the free-placement chain is then placed timing-driven (compact), as a
# hand-placed oscillator would be. Fixed placements are not affected by the period.
set RO_PERIOD 1.0

source [file join $here lib.tcl]

# ---------------------------------------------------------------- ring-oscillator chains
# Device sites can only be queried with a design open (run 2 failed here with
# "No open project"), so synthesise the longest chain once before picking the sites.
if {[catch {
    fresh
    read_verilog [file join $here ro_chain.v]
    synth_design -top ro_chain -part $part -generic N_STAGES=$N_MAX
    set BASES [pick_bases $N_MAX]
} err]} {
    log "ERROR choosing slice sites: $err"
    close $info_fh
    error $err
}
log "bases (X Y): near [lindex $BASES 0], far [lindex $BASES 1]"

set ro_fh [open [file join $out_dir ro_chain_paths.csv] w]
puts $ro_fh "mode,n_stages,placed_stages,$EXPORT_TIMING_HEADER"
foreach mode {free column one_per_slice spread} {
    foreach n $N_LIST {
        log "ro_chain mode=$mode n=$n"
        if {[catch {
            fresh
            read_verilog [file join $here ro_chain.v]
            synth_design -top ro_chain -part $part -generic N_STAGES=$n
            create_clock -name clk -period $RO_PERIOD [get_ports clk]
            set placed [fix_placement $mode]
            if {$mode ne "free" && $placed != $n} { log "  ERROR only $placed of $n stages placed" }
            implement
            log "  chain sites: [chain_sites]"
            set p [get_timing_paths -setup -max_paths 1 \
                       -from [get_cells -hierarchical -filter {NAME =~ *launch_ff*}] \
                       -to   [get_cells -hierarchical -filter {NAME =~ *capture_ff*}]]
            if {[llength $p] == 0} { error "no launch_ff -> capture_ff path found" }
            puts $ro_fh "$mode,$n,$placed,[join [timing_path_row $p] ,]"
            flush $ro_fh
            write_text "ro_${mode}_${n}.txt" [report_timing -of_objects $p -return_string]
        } err]} {
            log "  ERROR: $err"
        }
    }
}
close $ro_fh

# ---------------------------------------------------------------- real designs
# name, top, files; each implemented out of context (no I/O placement, so the number of
# package pins does not matter) at its own timing limit: pass 1 at P0, pass 2 at the
# period that pass 1 just met (P0 - WNS), which makes the worst paths timing-driven.
set designs [list \
    [list picorv32 picorv32 [list designs/picorv32/picorv32.v]] \
    [list aes      aes      [glob -directory [file join $here designs aes] *.v]] \
    [list sha256   sha256   [glob -directory [file join $here designs sha256] *.v]] \
]
set P0 10.0
set d_fh [open [file join $out_dir design_paths.csv] w]
puts $d_fh "design,period_ns,$EXPORT_TIMING_HEADER"
foreach d $designs {
    lassign $d name top files
    log "design $name"
    if {[catch {
        set period $P0
        foreach pass {1 2} {
            fresh
            foreach f $files {
                if {[file pathtype $f] ne "absolute"} { set f [file join $here $f] }
                read_verilog $f
            }
            synth_design -top $top -part $part -mode out_of_context
            create_clock -name clk -period $period [get_ports clk]
            implement
            set wns [get_property SLACK [get_timing_paths -setup -max_paths 1 -nworst 1]]
            log "  pass $pass: period $period ns, WNS $wns ns"
            if {$pass == 1} { set period [format %.3f [expr {$period - $wns}]] }
        }
        write_text "${name}_timing_summary.txt" [report_timing_summary -return_string]
        set paths [get_timing_paths -setup -max_paths 2000 -nworst 1]
        foreach p $paths { puts $d_fh "$name,$period,[join [timing_path_row $p] ,]" }
        flush $d_fh
        write_text "${name}_worst_path.txt" [report_timing -of_objects [lindex $paths 0] -return_string]
        log "  exported [llength $paths] paths"
    } err]} {
        log "  ERROR: $err"
    }
}
close $d_fh

log "done"
close $info_fh
