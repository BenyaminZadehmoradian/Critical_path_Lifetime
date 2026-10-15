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
proc _need_design {} {
    if {!$::MOCK_OPEN} { error "ERROR: \[Common 17-53\] User Exception: No open project." }
}
set ::MOCK_TOP ""
set ::MOCK_PERIOD 10.0
array set ::MOCK_PROP {}
set ::MOCK_STAGE_ROUTE [dict create column 0.15 free 0.30 one_per_slice 0.35 spread 1.50]

proc version {args} { return "mock" }
proc create_project {args} {}
proc close_project {args} { set ::MOCK_OPEN 0 }
proc close_design {args} { set ::MOCK_OPEN 0 }
proc read_verilog {f} { if {![file exists $f]} { error "missing $f" } }
proc synth_design {args} {
    set i [lsearch $args -top];     set ::MOCK_TOP [lindex $args [expr {$i + 1}]]
    set g [lsearch $args -generic]
    if {$g >= 0} { regexp {N_STAGES=(\d+)} [lindex $args [expr {$g + 1}]] -> ::MOCK_N }
    array unset ::MOCK_PROP
    set ::MOCK_OPEN 1
}
proc create_clock {args} { set ::MOCK_PERIOD [lindex $args [expr {[lsearch $args -period] + 1}]] }
proc get_ports {args} { return [lindex $args end] }
proc opt_design {args} { _need_design }
proc place_design {args} {}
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
            for {set i 0} {$i < $::MOCK_N} {incr i} { lappend c "g_stage\[$i\].u_lut" }
            return [concat $c capture_ff_reg]
        }
        if {[string match "*carry" $p]} { return {r0 lut0 carry0 r1} }
        return {r0 lut0 lut1 r1}
    }
    set f [lindex $args end]
    if {[string match "*REF_NAME == LUT1*" $f]} {
        set out {launch_ff_inst}
        for {set i [expr {$::MOCK_N - 1}]} {$i >= 0} {incr i -1} { lappend out "g_stage\[$i\].u_lut" }
        return $out
    }
    if {[string match "*launch_ff*" $f]} { return launch_ff_reg }
    if {[string match "*capture_ff*" $f]} { return capture_ff_reg }
    return {}
}
proc set_property {name value obj} { set ::MOCK_PROP($obj,$name) $value }
proc get_property {name obj} {
    if {[info exists ::MOCK_PROP($obj,$name)]} { return $::MOCK_PROP($obj,$name) }
    if {$name eq "REF_NAME"} {
        switch -glob -- $obj {
            *_reg - r0 - r1 { return FDRE }
            carry* { return CARRY4 }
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
        *_p0 { return {1.0 1.0} }
        *_p1 { return {0.8 1.2} }
        *_carry { return {0.6 1.4} }
    }
    upvar #0 mode mode
    set sr [dict get $::MOCK_STAGE_ROUTE $mode]
    set n $::MOCK_N
    return [list [expr {0.456 + 0.124 * ($n + 1)}] [expr {0.50 + 0.60 + $sr * ($n - 1)}]]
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
    set sr [dict get $::MOCK_STAGE_ROUTE $mode]
    set at 5.0
    append out [format "    SLICE_X0Y0           FDRE (Prop_fdre_C_Q)         0.456 %9.3f r  launch_ff_reg/Q\n" [set at [expr {$at + 0.456}]]]
    append out [format "                         net (fo=1, routed)           0.500 %9.3f    launch_ff\n" [set at [expr {$at + 0.5}]]]
    append out [format "    SLICE_X0Y0           LUT1 (Prop_lut1_I0_O)        0.124 %9.3f r  launch_ff_inst/O\n" [set at [expr {$at + 0.124}]]]
    append out [format "                         net (fo=1, routed)           0.600 %9.3f    n\[0\]\n" [set at [expr {$at + 0.6}]]]
    for {set i 0} {$i < $::MOCK_N} {incr i} {
        append out [format "    SLICE_X1Y1           LUT1 (Prop_lut1_I0_O)        0.124 %9.3f r  g_stage\[%d\].u_lut/O\n" [set at [expr {$at + 0.124}]] $i]
        set nd [expr {$i == $::MOCK_N - 1 ? 0.0 : $sr}]
        append out [format "                         net (fo=1, routed)           %.3f %9.3f    n\[%d\]\n" $nd [set at [expr {$at + $nd}]] [expr {$i + 1}]]
    }
    return $out
}
