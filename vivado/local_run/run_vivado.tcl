# Vivado batch run that measures, by static timing analysis, the two quantities the
# report leaves as an envelope (paper Sec. "Bounding the Ring-Oscillator-to-Path Mapping"):
#
#   f_RO   routing share of the delay of a buffer-chain ring oscillator, for several
#          placements (ro_chain.v, chains of 4/8/16 LUT1 buffers between two flip-flops)
#   f_path routing share of the delay of ordinary routed LUT paths (logic_mesh.v)
#
# Usage (from the repository root; Vivado ML Standard, free licence, supports xc7a35t):
#   python vivado/local_run/gen_logic_mesh.py
#   vivado -mode batch -source vivado/local_run/run_vivado.tcl -tclargs [part] [out_dir]
# Defaults: part xc7a35tcpg236-1 (Arty A7-35T / Basys 3), out_dir vivado/local_run/out
# Runtime: about 15-40 minutes on a laptop (13 small implementation runs).
#
# Outputs in out_dir:
#   ro_chain_paths.csv   mode, n_stages, + the export_timing_paths.tcl columns
#   mesh_paths.csv       worst setup path per endpoint of the logic mesh (up to 1000)
#   report_example.txt   one full report_timing text (to check the CSV parser)
#   run_info.txt         Vivado version, part, placement log, errors
#
# NOT RUN HERE: written without Vivado (no licence on the build server); the whole
# script was executed against mocked Vivado commands (tests/test_local_vivado_run.py).

set here [file dirname [file normalize [info script]]]
source [file join $here .. export_timing_paths.tcl]

set part    [expr {[llength $argv] > 0 ? [lindex $argv 0] : "xc7a35tcpg236-1"}]
set out_dir [expr {[llength $argv] > 1 ? [lindex $argv 1] : [file join $here out]}]
file mkdir $out_dir

set info_fh [open [file join $out_dir run_info.txt] w]
proc log {msg} {
    global info_fh
    puts $msg
    puts $info_fh $msg
    flush $info_fh
}
if {[catch {log "vivado_version: [version -short]"}]} { log "vivado_version: unknown" }
log "part: $part"

# Base slice for the fixed placements. X20Y50 exists on every 7-series Artix part from
# xc7a15t upwards; change here if your part differs (the log reports missing sites).
set X0 20
set Y0 50
set FAR_DX 30
set FAR_DY 60
set LUT_BELS {A6LUT B6LUT C6LUT D6LUT}

# Site and BEL for stage i of a chain under a placement mode. Returns {} for "free".
proc stage_site {mode i} {
    global X0 Y0 FAR_DX FAR_DY LUT_BELS
    switch -- $mode {
        free          { return {} }
        column        { return [list "SLICE_X${X0}Y[expr {$Y0 + $i / 4}]" [lindex $LUT_BELS [expr {$i % 4}]]] }
        one_per_slice { return [list "SLICE_X${X0}Y[expr {$Y0 + $i}]" A6LUT] }
        spread {
            # every hop crosses ~FAR_DX columns and ~FAR_DY rows (long-path oscillator style)
            if {$i % 2 == 0} {
                return [list "SLICE_X${X0}Y[expr {$Y0 + $i / 2}]" A6LUT]
            }
            return [list "SLICE_X[expr {$X0 + $FAR_DX}]Y[expr {$Y0 + $FAR_DY + $i / 2}]" A6LUT]
        }
        default { error "unknown mode $mode" }
    }
}

# Chain LUT cells sorted by stage index (g_stage[<i>].u_lut).
proc chain_luts {} {
    set tagged {}
    foreach c [get_cells -hierarchical -filter {REF_NAME == LUT1}] {
        if {[regexp {g_stage\[(\d+)\]} $c -> idx]} { lappend tagged [list $idx $c] }
    }
    set out {}
    foreach t [lsort -integer -index 0 $tagged] { lappend out [lindex $t 1] }
    return $out
}

proc fix_placement {mode} {
    set luts [chain_luts]
    set i 0
    foreach c $luts {
        set sb [stage_site $mode $i]
        if {[llength $sb] == 2} {
            lassign $sb site bel
            if {[llength [get_sites -quiet $site]] == 0} {
                log "  missing site $site for stage $i ($mode): left unplaced"
            } elseif {[catch {
                # fixed placement constraints (UG903: BEL then LOC on the leaf cell)
                set_property BEL $bel $c
                set_property LOC $site $c
            } err]} {
                log "  BEL/LOC $site/$bel on $c failed: $err"
            }
        }
        incr i
    }
    return [llength $luts]
}

# Fresh in-memory project for each run, so sources and constraints never accumulate.
proc fresh {} {
    global part
    catch {close_design}
    catch {close_project}
    create_project -in_memory -part $part
}

proc log_chain_sites {} {
    set s {}
    foreach c [chain_luts] { lappend s [get_property LOC $c] }
    log "  chain sites: $s"
}

proc implement {} {
    opt_design
    place_design
    route_design
}

# ---------------------------------------------------------------- ring-oscillator chains
set ro_fh [open [file join $out_dir ro_chain_paths.csv] w]
puts $ro_fh "mode,n_stages,$EXPORT_TIMING_HEADER"
set example_written 0
foreach mode {free column one_per_slice spread} {
    foreach n {4 8 16} {
        log "ro_chain mode=$mode n=$n"
        if {[catch {
            fresh
            read_verilog [file join $here ro_chain.v]
            synth_design -top ro_chain -part $part -generic N_STAGES=$n
            create_clock -name clk -period 20.0 [get_ports clk]
            set n_luts [fix_placement $mode]
            if {$n_luts != $n} { log "  WARNING: found $n_luts chain LUTs, expected $n" }
            implement
            log_chain_sites
            set p [get_timing_paths -setup -max_paths 1 \
                       -from [get_cells -hierarchical -filter {NAME =~ *launch_ff*}] \
                       -to   [get_cells -hierarchical -filter {NAME =~ *capture_ff*}]]
            if {[llength $p] == 0} { error "no launch_ff -> capture_ff path found" }
            puts $ro_fh "$mode,$n,[join [timing_path_row $p] ,]"
            flush $ro_fh
            if {!$example_written && $mode eq "column" && $n == 8} {
                set fh [open [file join $out_dir report_example.txt] w]
                puts $fh [report_timing -of_objects $p -return_string]
                close $fh
                set example_written 1
            }
        } err]} {
            log "  ERROR: $err"
        }
    }
}
close $ro_fh

# ---------------------------------------------------------------- synthetic logic mesh
set mesh_v [file join $here logic_mesh.v]
if {![file exists $mesh_v]} {
    log "logic_mesh.v not found: run python vivado/local_run/gen_logic_mesh.py first"
} else {
    log "logic_mesh"
    if {[catch {
        fresh
        read_verilog $mesh_v
        synth_design -top logic_mesh -part $part
        create_clock -name clk -period 5.0 [get_ports clk]
        implement
        export_timing_paths [file join $out_dir mesh_paths.csv] 1000
        report_utilization -file [file join $out_dir mesh_utilization.txt]
    } err]} {
        log "  ERROR: $err"
    }
}

log "done"
close $info_fh
