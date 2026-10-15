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
set LUT_BELS {A6LUT B6LUT C6LUT D6LUT}
# Tight clock: the free-placement chain is then placed timing-driven (compact), as a
# hand-placed oscillator would be. Fixed placements are not affected by the period.
set RO_PERIOD 1.0

# ---------------------------------------------------------------- helpers
proc fresh {} {
    global part
    catch {close_design}
    catch {close_project}
    create_project -in_memory -part $part
}

proc implement {} {
    opt_design
    place_design
    route_design
}

proc write_text {name text} {
    global out_dir
    set fh [open [file join $out_dir reports $name] w]
    puts $fh $text
    close $fh
}

# Slice columns of the device: dict X -> sorted list of Y.
proc slice_columns {} {
    set cols [dict create]
    foreach s [get_sites -filter {SITE_TYPE == SLICEL || SITE_TYPE == SLICEM}] {
        if {[regexp {^SLICE_X(\d+)Y(\d+)$} $s -> x y]} { dict lappend cols $x $y }
    }
    dict for {x ys} $cols { dict set cols $x [lsort -integer $ys] }
    return $cols
}

# First Y of a run of `need` consecutive slices in column x, closest to y_target; -1 if none.
proc find_run {cols x need y_target} {
    if {![dict exists $cols $x]} { return -1 }
    set ys [dict get $cols $x]
    set best -1
    set best_d 1e9
    set run_start [lindex $ys 0]
    set prev [expr {$run_start - 1}]
    foreach y [concat $ys [list -10]] {
        if {$y != $prev + 1} {
            # run [run_start, prev]
            for {set s $run_start} {$s + $need - 1 <= $prev} {incr s} {
                set d [expr {abs($s - $y_target)}]
                if {$d < $best_d} { set best $s; set best_d $d }
            }
            set run_start $y
        }
        set prev $y
    }
    return $best
}

# Choose a near base (column at ~1/3 of the X range) and a far base (~2/3, other half of Y).
proc pick_bases {need} {
    set cols [slice_columns]
    set xs [lsort -integer [dict keys $cols]]
    set ymax 0
    dict for {x ys} $cols { if {[lindex $ys end] > $ymax} { set ymax [lindex $ys end] } }
    set result {}
    foreach {frac yfrac} {0.33 0.33 0.67 0.75} {
        set xt [lindex $xs [expr {int([llength $xs] * $frac)}]]
        # nearest column to the target that has a long enough run
        set found {}
        foreach x [lsort -command [list _by_dist $xt] $xs] {
            set y [find_run $cols $x $need [expr {int($ymax * $yfrac)}]]
            if {$y >= 0} { set found [list $x $y]; break }
        }
        if {$found eq {}} { error "no column with $need consecutive slices" }
        lappend result $found
    }
    return $result
}
proc _by_dist {t a b} { return [expr {abs($a - $t) - abs($b - $t)}] }

# Site and BEL for stage i under a placement mode ({} for free).
proc stage_site {mode i} {
    global BASES LUT_BELS
    lassign [lindex $BASES 0] x0 y0
    lassign [lindex $BASES 1] x1 y1
    switch -- $mode {
        free          { return {} }
        column        { return [list "SLICE_X${x0}Y[expr {$y0 + $i / 4}]" [lindex $LUT_BELS [expr {$i % 4}]]] }
        one_per_slice { return [list "SLICE_X${x0}Y[expr {$y0 + $i}]" A6LUT] }
        spread {
            if {$i % 2 == 0} { return [list "SLICE_X${x0}Y[expr {$y0 + $i / 2}]" A6LUT] }
            return [list "SLICE_X${x1}Y[expr {$y1 + $i / 2}]" A6LUT]
        }
        default { error "unknown mode $mode" }
    }
}

proc chain_luts {} {
    set tagged {}
    foreach c [get_cells -hierarchical -filter {REF_NAME == LUT1}] {
        if {[regexp {g_stage\[(\d+)\]} $c -> idx]} { lappend tagged [list $idx $c] }
    }
    set out {}
    foreach t [lsort -integer -index 0 $tagged] { lappend out [lindex $t 1] }
    return $out
}

# Returns the number of stages whose fixed placement was applied.
proc fix_placement {mode} {
    set applied 0
    set i 0
    foreach c [chain_luts] {
        set sb [stage_site $mode $i]
        if {[llength $sb] == 2} {
            lassign $sb site bel
            if {[llength [get_sites -quiet $site]] == 0} {
                log "  ERROR missing site $site (stage $i, $mode)"
            } elseif {[catch {
                set_property BEL $bel $c
                set_property LOC $site $c
            } err]} {
                log "  ERROR BEL/LOC $site/$bel on $c: $err"
            } else {
                incr applied
            }
        }
        incr i
    }
    return $applied
}

proc chain_sites {} {
    set s {}
    foreach c [chain_luts] { lappend s "[get_property LOC $c]/[get_property BEL $c]" }
    return $s
}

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
