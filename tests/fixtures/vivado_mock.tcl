# Minimal mock of the Vivado Tcl commands used by vivado/local_run/run_vivado.tcl and
# vivado/export_timing_paths.tcl, for running them under plain tclsh in the tests.
# Delays are synthetic and chosen so the analysis must recover known routing shares:
#   per stage: logic 0.10 ns; net 0.15 (column), 0.30 (free), 0.35 (one_per_slice), 1.50 (spread)
#   fixed part: logic 0.456 ns (clock-to-Q), net 0.50 ns
# Mesh paths: three LUT-only paths with route shares 0.50, 0.60, 0.70 and one CARRY path.

set ::MOCK_N 0
set ::MOCK_TOP ""
array set ::MOCK_PROP {}
set ::MOCK_STAGE_ROUTE [dict create column 0.15 free 0.30 one_per_slice 0.35 spread 1.50]

proc version {args} { return "mock" }
proc create_project {args} {}
proc close_project {args} {}
proc close_design {args} {}
proc read_verilog {f} { if {![file exists $f]} { error "missing $f" } }
proc synth_design {args} {
    set i [lsearch $args -top];     set ::MOCK_TOP [lindex $args [expr {$i + 1}]]
    set g [lsearch $args -generic]
    if {$g >= 0} { regexp {N_STAGES=(\d+)} [lindex $args [expr {$g + 1}]] -> ::MOCK_N }
    array unset ::MOCK_PROP
}
proc create_clock {args} {}
proc get_ports {args} { return [lindex $args end] }
proc opt_design {args} {}
proc place_design {args} {}
proc route_design {args} {}
proc report_utilization {args} {}
proc get_sites {args} {
    set s [lindex $args end]
    if {[regexp {SLICE_X(\d+)Y(\d+)} $s -> x y] && $x <= 65 && $y <= 149} { return $s }
    return {}
}
proc get_cells {args} {
    if {[lsearch $args -of_objects] >= 0} {
        set p [lindex $args end]
        if {[string match "mesh*carry" $p]} { return {r0 lut0 carry0 r1} }
        return {r0 lut0 lut1 r1}
    }
    set f [lindex $args end]
    if {[string match "*REF_NAME == LUT1*" $f]} {
        set out {}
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
    switch -glob -- $obj {
        r* { return [expr {$name eq "PRIMITIVE_GROUP" ? "REGISTER" : "SDR"}] }
        lut* { return [expr {$name eq "PRIMITIVE_GROUP" ? "LUT" : "LUT"}] }
        carry* { return [expr {$name eq "PRIMITIVE_GROUP" ? "CARRY" : "CARRY"}] }
    }
    switch -- $name {
        STARTPOINT_PIN { return "$obj/start/C" }
        ENDPOINT_PIN   { return "$obj/end/D" }
        GROUP { return clk }
        CORNER { return Slow }
        REQUIREMENT { return 20.0 }
        DATAPATH_DELAY { lassign [_mock_delays $obj] l r; return [expr {$l + $r}] }
        SLACK { return 1.0 }
        SKEW { return 0.0 }
        UNCERTAINTY { return 0.035 }
        LOGIC_LEVELS { return [expr {[string match "mesh*" $obj] ? 3 : $::MOCK_N}] }
        LOC { return "" }
    }
    return ""
}
proc _mock_delays {p} {
    switch -glob -- $p {
        mesh0 { return {1.0 1.0} }
        mesh1 { return {0.8 1.2} }
        mesh2 { return {0.6 1.4} }
        mesh_carry { return {1.0 1.0} }
    }
    upvar #0 mode mode
    set sr [dict get $::MOCK_STAGE_ROUTE $mode]
    return [list [expr {0.456 + 0.10 * $::MOCK_N}] [expr {0.50 + $sr * $::MOCK_N}]]
}
proc get_timing_paths {args} {
    if {$::MOCK_TOP eq "logic_mesh"} { return {mesh0 mesh1 mesh2 mesh_carry} }
    return ro_path
}
proc report_timing {args} {
    lassign [_mock_delays [lindex $args [expr {[lsearch $args -of_objects] + 1}]]] l r
    set t [expr {$l + $r}]
    return [format "Slack (MET) :  1.000ns\n  Data Path Delay:        %.3fns  (logic %.3fns (%.2f%%)  route %.3fns (%.2f%%))\n" \
        $t $l [expr {100.0 * $l / $t}] $r [expr {100.0 * $r / $t}]]
}
