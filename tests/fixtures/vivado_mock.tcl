# Minimal mock of the Vivado Tcl commands used by vivado/local_run/run_vivado.tcl and
# vivado/export_timing_paths.tcl, for running them under plain tclsh in the tests.
#
# Device: slice grid X0..65, Y0..149 with a masked block X10..29 / Y0..99 (the real
# xc7a35t rejected SLICE_X20Y50 in run 1, so the test must not rely on fixed names).
# Ring-oscillator chain (per stage): LUT 0.124 ns; internal net 0.15 (column),
# 0.30 (free), 0.35 (one_per_slice), 1.50 (spread); fixed part: FDRE 0.456 + one extra
# LUT1 (launch_ff_inst, as Vivado inserted in run 1) and nets 0.50 / 0.60 / 0.0.
# Designs: three paths each; route shares 0.50, 0.60 (LUT only), 0.70 (with CARRY4).

set ::MOCK_N 0
set ::MOCK_OPEN 0
set ::MOCK_STYLE 0
set ::MOCK_PART ""
set ::MOCK_GRADE commercial
set ::MOCK_CORNER Slow
set ::MOCK_PIN -
set ::MOCK_PLACE_DIR Default
set ::MOCK_PBLOCK 0
# synthetic multipliers so the analysis must recover them: speed grade scales everything,
# Fast corner scales nets more than LUTs, pin A6 removes 0.08 ns of "net" per stage,
# industrial grade +2 % on nets, dual style packs two stages per cell (short intra nets).
proc _speed_mult {} {
    switch -glob -- $::MOCK_PART { *-2 { return 0.85 } *-3 { return 0.75 } default { return 1.0 } }
}
proc _net_mult {} {
    set m [_speed_mult]
    if {$::MOCK_CORNER eq "Fast"} { set m [expr {$m * 0.6}] }
    if {$::MOCK_GRADE ne "commercial"} { set m [expr {$m * 1.02}] }
    if {$::MOCK_PLACE_DIR eq "SpreadLogic_high"} { set m [expr {$m * 1.3}] }
    if {$::MOCK_PBLOCK} { set m [expr {$m * 1.15}] }
    return $m
}
proc _lut_mult {} {
    set m [_speed_mult]
    if {$::MOCK_CORNER eq "Fast"} { set m [expr {$m * 0.8}] }
    return $m
}
proc _pin_delta {} { return [expr {$::MOCK_PIN eq "A6" ? -0.08 : ($::MOCK_PIN eq "A3" ? -0.04 : 0.0)}] }
proc _need_design {} {
    if {!$::MOCK_OPEN} { error "ERROR: \[Common 17-53\] User Exception: No open project." }
}
set ::MOCK_TOP ""
set ::MOCK_PERIOD 10.0
array set ::MOCK_PROP {}
set ::MOCK_STAGE_ROUTE [dict create column 0.15 free 0.30 one_per_slice 0.35 spread 1.50]

proc version {args} { return "mock" }
proc create_project {args} {
    set p [lindex $args [expr {[lsearch $args -part] + 1}]]
    if {[string match "*xc7a200t*" $p]} { error "ERROR: \[Coretcl 2-1095\] Part $p is not installed" }
    set ::MOCK_PART $p
}
proc close_project {args} { set ::MOCK_OPEN 0 }
proc close_design {args} { set ::MOCK_OPEN 0 }
proc read_verilog {f} { if {![file exists $f]} { error "missing $f" } }
proc synth_design {args} {
    set i [lsearch $args -top];     set ::MOCK_TOP [lindex $args [expr {$i + 1}]]
    set ::MOCK_STYLE 0
    foreach {k v} $args {
        if {$k eq "-generic"} {
            regexp {N_STAGES=(\d+)} $v -> ::MOCK_N
            regexp {STYLE=(\d+)} $v -> ::MOCK_STYLE
        }
    }
    set i [lsearch $args -part]; if {$i >= 0} { set ::MOCK_PART [lindex $args [expr {$i + 1}]] }
    array unset ::MOCK_PROP
    set ::MOCK_OPEN 1
    set ::MOCK_GRADE commercial
    set ::MOCK_CORNER Slow
    set ::MOCK_PIN -
    set ::MOCK_PLACE_DIR Default
    set ::MOCK_PBLOCK 0
}
proc set_operating_conditions {args} { _need_design; set ::MOCK_GRADE [lindex $args [expr {[lsearch $args -grade] + 1}]] }
proc config_timing_corners {args} {
    _need_design
    set c [lindex $args [expr {[lsearch $args -corner] + 1}]]
    set t [lindex $args [expr {[lsearch $args -delay_type] + 1}]]
    if {$t eq "max"} { set ::MOCK_CORNER $c }
}
proc phys_opt_design {args} { _need_design }
proc create_pblock {name} { _need_design; set ::MOCK_PBLOCK 1 }
proc get_pblocks {name} { return $name }
proc add_cells_to_pblock {args} {}
proc resize_pblock {args} {}
proc create_clock {args} { set ::MOCK_PERIOD [lindex $args [expr {[lsearch $args -period] + 1}]] }
proc get_ports {args} { return [lindex $args end] }
proc opt_design {args} { _need_design }
proc place_design {args} {
    _need_design
    set i [lsearch $args -directive]
    set ::MOCK_PLACE_DIR [expr {$i >= 0 ? [lindex $args [expr {$i + 1}]] : "Default"}]
}
proc route_design {args} {}
proc report_utilization {args} {}
proc report_timing_summary {args} { return "mock timing summary" }

proc _site_ok {x y} {
    if {$x > 65 || $y > 149} { return 0 }
    if {$x >= 10 && $x <= 29 && $y <= 99} { return 0 }
    return 1
}
proc get_sites {args} {
    _need_design
    if {[lsearch $args -filter] >= 0 && [string match "*IS_USED*" [lindex $args end]]} {
        set out {}
        for {set i 0} {$i < 120} {incr i} { lappend out "SLICE_X0Y$i" }
        return $out
    }
    if {[lsearch $args -filter] >= 0} {
        set out {}
        for {set x 0} {$x <= 65} {incr x} {
            for {set y 0} {$y <= 149} {incr y} {
                if {[_site_ok $x $y]} { lappend out "SLICE_X${x}Y${y}" }
            }
        }
        return $out
    }
    set s [lindex $args end]
    if {[regexp {^SLICE_X(\d+)Y(\d+)$} $s -> x y] && [_site_ok $x $y]} { return $s }
    return {}
}
proc get_cells {args} {
    _need_design
    if {[lsearch $args -of_objects] >= 0} {
        set p [lindex $args end]
        if {$p eq "ro_path"} {
            set c [list launch_ff_reg launch_ff_inst]
            set ncells [expr {$::MOCK_STYLE == 2 ? $::MOCK_N / 2 : $::MOCK_N}]
            for {set i 0} {$i < $ncells} {incr i} { lappend c "g_stage\[$i\].u_lut" }
            return [concat $c capture_ff_reg]
        }
        if {[string match "*carry" $p]} { return {r0 lut0 carry0 r1} }
        return {r0 lut0 lut1 r1}
    }
    set f [lindex $args end]
    if {[string match "*REF_NAME == LUT1*" $f] || [string match "*g_stage*" $f]} {
        set out {}
        if {[string match "*REF_NAME == LUT1*" $f]} { lappend out launch_ff_inst }
        set ncells [expr {$::MOCK_STYLE == 2 ? $::MOCK_N / 2 : $::MOCK_N}]
        for {set i [expr {$ncells - 1}]} {$i >= 0} {incr i -1} { lappend out "g_stage\[$i\].u_lut" }
        return $out
    }
    if {[string match "*launch_ff*" $f]} { return launch_ff_reg }
    if {[string match "*capture_ff*" $f]} { return capture_ff_reg }
    return {}
}
proc set_property {name value obj} {
    set ::MOCK_PROP($obj,$name) $value
    if {$name eq "LOCK_PINS"} { regexp {I0:(A\d)} $value -> ::MOCK_PIN }
}
proc get_property {name obj} {
    if {[info exists ::MOCK_PROP($obj,$name)]} { return $::MOCK_PROP($obj,$name) }
    if {$name eq "REF_NAME"} {
        switch -glob -- $obj {
            *_reg - r0 - r1 { return FDRE }
            carry* { return CARRY4 }
            g_stage* { return [lindex {LUT1 LUT6 LUT6_2} $::MOCK_STYLE] }
            default { return LUT1 }
        }
    }
    switch -- $name {
        STARTPOINT_PIN { return "$obj/start/C" }
        ENDPOINT_PIN   { return "$obj/end/D" }
        GROUP { return clk }
        CORNER { return Slow }
        REQUIREMENT { return $::MOCK_PERIOD }
        DATAPATH_DELAY { lassign [_mock_delays $obj] l r; return [expr {$l + $r}] }
        SLACK { return [expr {$::MOCK_TOP eq "ro_chain" ? 1.0 : 0.25}] }
        SKEW { return 0.0 }
        UNCERTAINTY { return 0.035 }
        LOGIC_LEVELS { return [expr {$obj eq "ro_path" ? $::MOCK_N + 1 : 2}] }
        LOC { return "" }
        BEL { return "" }
    }
    return ""
}
proc _mock_delays {p} {
    switch -glob -- $p {
        *_p0 { return [list [expr {1.0 * [_lut_mult]}] [expr {1.0 * [_net_mult]}]] }
        *_p1 { return [list [expr {0.8 * [_lut_mult]}] [expr {1.2 * [_net_mult]}]] }
        *_carry { return [list [expr {0.6 * [_lut_mult]}] [expr {1.4 * [_net_mult]}]] }
    }
    upvar #0 mode mode
    set n $::MOCK_N
    set lut [expr {0.124 * [_lut_mult]}]
    set net [expr {([_stage_net $mode] + [_pin_delta]) * [_net_mult]}]
    return [list [expr {0.456 + $lut * ($n + 1)}] [expr {(0.50 + 0.60) * [_net_mult] + $net * ($n - 1)}]]
}
proc _stage_net {mode} {
    if {$::MOCK_STYLE == 2} { return 0.10 }
    return [dict get $::MOCK_STAGE_ROUTE $mode]
}
proc get_timing_paths {args} {
    _need_design
    if {$::MOCK_TOP eq "ro_chain"} { return ro_path }
    set t $::MOCK_TOP
    return [list ${t}_p0 ${t}_p1 ${t}_carry]
}
proc report_timing {args} {
    set p [lindex $args [expr {[lsearch $args -of_objects] + 1}]]
    lassign [_mock_delays $p] l r
    set t [expr {$l + $r}]
    set out [format "Timing Report\n  Data Path Delay:        %.3fns  (logic %.3fns (%.2f%%)  route %.3fns (%.2f%%))\n" \
        $t $l [expr {100.0 * $l / $t}] $r [expr {100.0 * $r / $t}]]
    if {$p ne "ro_path"} { return $out }
    upvar #0 mode mode
    set sr [expr {([_stage_net $mode] + [_pin_delta]) * [_net_mult]}]
    set lut [expr {0.124 * [_lut_mult]}]
    set at 5.0
    append out [format "    SLICE_X0Y0           FDRE (Prop_fdre_C_Q)         0.456 %9.3f r  launch_ff_reg/Q\n" [set at [expr {$at + 0.456}]]]
    append out [format "                         net (fo=1, routed)           0.500 %9.3f    launch_ff\n" [set at [expr {$at + 0.5}]]]
    append out [format "    SLICE_X0Y0           LUT1 (Prop_lut1_I0_O)        %.3f %9.3f r  launch_ff_inst/O\n" $lut [set at [expr {$at + $lut}]]]
    append out [format "                         net (fo=1, routed)           0.600 %9.3f    n\[0\]\n" [set at [expr {$at + 0.6}]]]
    for {set i 0} {$i < $::MOCK_N} {incr i} {
        if {$::MOCK_STYLE == 2} {
            set cell [expr {$i / 2}]
            set o [expr {$i % 2 ? "O6" : "O5"}]
            set pin [expr {$i % 2 ? "I1" : "I0"}]
            append out [format "    SLICE_X1Y1           LUT6_2 (Prop_lut6_2_%s_%s)   %.3f %9.3f r  g_stage\[%d\].u_lut/%s\n" $pin $o $lut [set at [expr {$at + $lut}]] $cell $o]
        } elseif {$::MOCK_STYLE == 1} {
            append out [format "    SLICE_X1Y1           LUT6 (Prop_lut6_I0_O)        %.3f %9.3f r  g_stage\[%d\].u_lut/O\n" $lut [set at [expr {$at + $lut}]] $i]
        } else {
            append out [format "    SLICE_X1Y1           LUT1 (Prop_lut1_I0_O)        %.3f %9.3f r  g_stage\[%d\].u_lut/O\n" $lut [set at [expr {$at + $lut}]] $i]
        }
        set nd [expr {$i == $::MOCK_N - 1 ? 0.0 : $sr}]
        append out [format "                         net (fo=1, routed)           %.3f %9.3f    n\[%d\]\n" $nd [set at [expr {$at + $nd}]] [expr {$i + 1}]]
    }
    return $out
}
