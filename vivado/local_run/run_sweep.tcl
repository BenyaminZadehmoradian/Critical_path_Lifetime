# Sensitivity sweep (run 4): how much do the routing shares f_RO and f_path, and hence
# the composition factor rho, depend on the synthesis and implementation conditions?
#
# Usage (repository root, Vivado on the PATH):
#   vivado -mode batch -nojournal -log vivado/local_run/vivado_sweep.log \
#          -source vivado/local_run/run_sweep.tcl -tclargs <tier> [out_dir] [parts...]
#   tier: quick  -> RO chains on the first part only; design conditions on picorv32 only
#         full   -> RO chains on every part; all conditions on all three designs
# Defaults: tier quick, out_dir vivado/local_run/sweep, parts
#   xc7a35tcpg236-1 xc7a35tcpg236-2 xc7a35tcpg236-3 xc7a100tcsg324-1
# A part that is not installed is logged as ERROR and skipped.
#
# Ring-oscillator factors: part/speed grade, timing corner (Slow/Fast), operating grade
# (commercial/industrial), chain style (LUT1 / LUT6 with the input on physical pin A1..A6 /
# two stages per LUT6_2 as in Coutet Fig. 111), placement (free/column/one_per_slice),
# chain length (8, 16).
# Design factors (each a named condition, two implementation passes as in run 3):
# synthesis directive, hierarchy flattening, retiming, placer directive, phys_opt,
# router directive, clock period (x0.8 unmet / x1.0 / x1.5), utilisation (pblock at 85 %),
# speed grade, operating grade; every run is read at both timing corners.
#
# Outputs (out_dir): ro_sweep.csv, reports/ro_<tag>.txt, design_sweep.csv,
# reports/<design>_<condition>_<corner>.txt, run_info.txt.
#
# NOT RUN HERE: executed only against mocked Vivado commands (tests/test_sweep.py).

set here [file dirname [file normalize [info script]]]
source [file join $here .. export_timing_paths.tcl]

set tier    [expr {[llength $argv] > 0 ? [lindex $argv 0] : "quick"}]
set out_dir [expr {[llength $argv] > 1 ? [lindex $argv 1] : [file join $here sweep]}]
set parts   [expr {[llength $argv] > 2 ? [lrange $argv 2 end] : {xc7a35tcpg236-1 xc7a35tcpg236-2 xc7a35tcpg236-3 xc7a100tcsg324-1}}]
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
log "tier: $tier"
log "parts: $parts"
log "script_version: sweep-1"

set part [lindex $parts 0]
source [file join $here lib.tcl]

set N_MAX 16
set RO_PERIOD 1.0

proc part_ok {p} {
    if {[catch {create_project -in_memory -part $p} err]} {
        log "ERROR part $p not available: $err"
        catch {close_project}
        return 0
    }
    catch {close_project}
    return 1
}

# ---------------------------------------------------------------- ring-oscillator chains
# One row per (part, grade, style, pin, mode, n, corner); per-stage delays come from the
# report files, the CSV keeps the path totals as a cross-check.
set ro_fh [open [file join $out_dir ro_sweep.csv] w]
puts $ro_fh "part,grade,sweep_corner,style,pin,mode,n_stages,placed_stages,$EXPORT_TIMING_HEADER"

# style name -> {STYLE parameter, LOCK_PINS pin list ("" = none)}
set ro_variants {
    {lut1   0 {}}
    {lut6   1 {A1 A3 A6}}
    {dual   2 {}}
}
set ro_parts [expr {$tier eq "full" ? $parts : [list [lindex $parts 0]]}]
foreach p $ro_parts {
    if {![part_ok $p]} { continue }
    set part $p
    foreach grade {commercial industrial} {
        if {$grade ne "commercial" && $p ne [lindex $parts 0]} { continue }
        foreach v $ro_variants {
            lassign $v style style_param pins
            if {$pins eq {}} { set pins {-} }
            foreach pin $pins {
                foreach mode {free column one_per_slice} {
                    foreach n {8 16} {
                        set tag "${p}_${grade}_${style}_${pin}_${mode}_${n}"
                        log "ro $tag"
                        if {[catch {
                            fresh
                            read_verilog [file join $here ro_chain.v]
                            synth_design -top ro_chain -part $part -generic N_STAGES=$n -generic STYLE=$style_param
                            create_clock -name clk -period $RO_PERIOD [get_ports clk]
                            if {$grade ne "commercial"} { set_operating_conditions -grade $grade }
                            if {$pin ne "-"} {
                                foreach c [chain_luts] { set_property LOCK_PINS "I0:$pin" $c }
                            }
                            if {![info exists BASES_FOR($p)]} {
                                set BASES_FOR($p) [pick_bases $N_MAX]
                                log "  bases for $p: $BASES_FOR($p)"
                            }
                            set BASES $BASES_FOR($p)
                            set placed [fix_placement $mode]
                            set n_cells [llength [chain_luts]]
                            if {$mode ne "free" && $placed != $n_cells} { log "  ERROR only $placed of $n_cells cells placed" }
                            implement
                            log "  chain sites: [chain_sites]"
                            foreach corner {Slow Fast} {
                                if {[catch {select_corner $corner} err]} { log "  corner select failed: $err"; continue }
                                set paths [get_timing_paths -setup -max_paths 1 \
                                    -from [get_cells -hierarchical -filter {NAME =~ *launch_ff*}] \
                                    -to   [get_cells -hierarchical -filter {NAME =~ *capture_ff*}]]
                                if {[llength $paths] == 0} { log "  no path at corner $corner"; continue }
                                set pth [lindex $paths 0]
                                puts $ro_fh "$p,$grade,$corner,$style,$pin,$mode,$n,$placed,[join [timing_path_row $pth] ,]"
                                flush $ro_fh
                                write_text "ro_${tag}_${corner}.txt" [report_timing -of_objects $pth -return_string]
                            }
                            catch {select_corner ""}
                        } err]} {
                            log "  ERROR: $err"
                        }
                    }
                }
            }
        }
    }
}
close $ro_fh

# ---------------------------------------------------------------- designs
set designs [list \
    [list picorv32 picorv32 [list [file join $here designs picorv32 picorv32.v]]] \
    [list aes      aes      [glob -directory [file join $here designs aes] *.v]] \
    [list sha256   sha256   [glob -directory [file join $here designs sha256] *.v]] \
]
if {$tier ne "full"} { set designs [lrange $designs 0 0] }

# condition name -> dict of settings (missing keys = defaults)
set conditions {
    base            {}
    synth_area      {synth_dir AreaOptimized_high}
    synth_perf      {synth_dir PerformanceOptimized retiming 1}
    flatten_full    {flatten full}
    place_timing    {place_dir ExtraTimingOpt phys_opt 1}
    place_spread    {place_dir SpreadLogic_high}
    place_netdelay  {place_dir ExtraNetDelay_high}
    route_explore   {route_dir Explore}
    period_tight    {period_scale 0.8}
    period_relaxed  {period_scale 1.5}
    density_85      {pblock_util 0.85}
    grade_ind       {grade industrial}
    speed_2         {part_index 1}
    speed_3         {part_index 2}
}
set P0 10.0
set d_fh [open [file join $out_dir design_sweep.csv] w]
puts $d_fh "design,condition,part,sweep_corner,period_ns,wns_ns,$EXPORT_TIMING_HEADER"

proc cfg {c key default} { return [expr {[dict exists $c $key] ? [dict get $c $key] : $default}] }

foreach d $designs {
    lassign $d name top files
    foreach {cname c} $conditions {
        set pidx [cfg $c part_index 0]
        if {$pidx >= [llength $parts]} { log "skip $name $cname: no part index $pidx"; continue }
        set p [lindex $parts $pidx]
        if {![part_ok $p]} { continue }
        set part $p
        log "design $name condition $cname part $p"
        if {[catch {
            set period $P0
            set wns 0
            foreach pass {1 2} {
                fresh
                foreach f $files { read_verilog $f }
                set sargs [list -top $top -part $part -mode out_of_context]
                lappend sargs -directive [cfg $c synth_dir Default]
                lappend sargs -flatten_hierarchy [cfg $c flatten rebuilt]
                if {[cfg $c retiming 0]} { lappend sargs -retiming }
                synth_design {*}$sargs
                create_clock -name clk -period $period [get_ports clk]
                if {[cfg $c grade commercial] ne "commercial"} { set_operating_conditions -grade [cfg $c grade commercial] }
                opt_design
                if {$pass == 2 && [cfg $c pblock_util 0] > 0} {
                    # size the pblock from the pass-1 utilisation (stored below)
                    log "  pblock: [constrain_density_from $USED_SLICES [cfg $c pblock_util 0]]"
                }
                place_design -directive [cfg $c place_dir Default]
                if {[cfg $c phys_opt 0]} { phys_opt_design }
                route_design -directive [cfg $c route_dir Default]
                if {$pass == 1} { set USED_SLICES [used_slices] }
                set wns [get_property SLACK [get_timing_paths -setup -max_paths 1 -nworst 1]]
                log "  pass $pass: period $period ns, WNS $wns ns, slices [used_slices]"
                if {$pass == 1} {
                    set period [format %.3f [expr {($period - $wns) * [cfg $c period_scale 1.0]}]]
                }
            }
            foreach corner {Slow Fast} {
                if {[catch {select_corner $corner} err]} { log "  corner select failed: $err"; continue }
                set paths [get_timing_paths -setup -max_paths 2000 -nworst 1]
                foreach pth $paths { puts $d_fh "$name,$cname,$p,$corner,$period,$wns,[join [timing_path_row $pth] ,]" }
                flush $d_fh
                if {[llength $paths]} {
                    write_text "${name}_${cname}_${corner}.txt" [report_timing -of_objects [lindex $paths 0] -return_string]
                }
                log "  corner $corner: exported [llength $paths] paths"
            }
            catch {select_corner ""}
        } err]} {
            log "  ERROR: $err"
        }
    }
}
close $d_fh

log "done"
close $info_fh
