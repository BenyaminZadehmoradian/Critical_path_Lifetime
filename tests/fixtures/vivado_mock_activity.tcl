# Additions to vivado_mock.tcl + vivado_mock_resources.tcl for run_activity.tcl.
#
# Synthetic truth the analysis must recover:
#  * nets of a design path: a (FF output, fan-out 1, SP 0.50, toggles), b (LUT output,
#    fan-out 4, SP 0.02 -> quasi-static), c (fan-out 1, SP 0.97 -> quasi-static);
#    signal rates 100, 5, 2 Mt/s; the clock net (type GLOBAL_CLOCK) is listed too and
#    must be excluded by the analysis.
#  * whole-design histogram: 1000 nets, 300 at SP 0.02, 600 at 0.50, 100 at 0.97.
#  * LUT cells (BEL property as real Vivado prints it, "SLICEL.A6LUT"): lut0 on SLICE_X2Y2/A6LUT with the sibling A5LUT used (fractured), arc
#    0.302 ns; lut1 on B6LUT alone, arc 0.124 ns (report lines from vivado_mock_resources).
#  * The simulator is mocked: run_xsim writes an empty SAIF file; read_saif succeeds.

set ::MOCK_SAIF 0
proc write_verilog {args} { _need_design; set f [lindex $args end]; set fh [open $f w]; puts $fh "// mock netlist"; close $fh }
proc read_saif {args} { _need_design; set ::MOCK_SAIF 1 }
proc get_bels {args} { return [lindex $args end] }

rename get_nets _res_get_nets
proc get_nets {args} {
    if {[lsearch $args -hierarchical] >= 0} {
        set out {}
        for {set i 0} {$i < 1000} {incr i} { lappend out "allnet$i" }
        return $out
    }
    set o [lindex $args end]
    if {[regexp {_(p0|p1|carry)$} $o]} { return [list clk a b c] }
    return [_res_get_nets {*}$args]
}

rename get_cells _res_get_cells
proc get_cells {args} {
    set o [lindex $args end]
    if {[lsearch $args -of_objects] >= 0 && [string match "SLICE_*LUT" $o]} {
        return [expr {$o eq "SLICE_X2Y2/A5LUT" ? "lut0_sibling" : ""}]
    }
    return [_res_get_cells {*}$args]
}

rename get_property _act_base_get_property
proc get_property {name obj} {
    switch -- $name {
        STATIC_PROBABILITY {
            if {!$::MOCK_SAIF} { return 0.5 }
            if {[regexp {^allnet(\d+)$} $obj -> i]} { return [expr {$i < 300 ? 0.02 : ($i < 900 ? 0.5 : 0.97)}] }
            switch -- $obj { a { return 0.50 } b { return 0.02 } c { return 0.97 } clk { return 0.5 } }
            return ""
        }
        SIGNAL_RATE {
            if {!$::MOCK_SAIF} { return 12.5 }
            switch -- $obj { a { return 100.0 } b { return 5.0 } c { return 2.0 } clk { return 200.0 } }
            return ""
        }
        TOGGLE_RATE { return "" }
        TYPE { return [expr {$obj eq "clk" ? "GLOBAL_CLOCK" : "SIGNAL"}] }
        FLAT_PIN_COUNT { switch -- $obj { a { return 2 } b { return 5 } c { return 2 } clk { return 300 } } ; return 2 }
        LOC { switch -- $obj { lut0 - lut1 { return SLICE_X2Y2 } } ; return "" }
        BEL { switch -- $obj { lut0 { return SLICEL.A6LUT } lut1 { return SLICEL.B6LUT } } ; return "" }
    }
    return [_act_base_get_property $name $obj]
}

# Simulator: no xsim under tclsh; write a SAIF with the synthetic truth (1 ps timescale,
# 1 us duration): a SP 0.50 / 100 toggles (100 Mt/s), b 0.02 / 5, c 0.97 / 2, clk 0.5 / 200,
# plus 1000 nets for the histogram (300 at 0.02, 600 at 0.50, 100 at 0.97).
proc run_xsim {design top tbmod tbfiles simdir period_ns} {
    foreach f $tbfiles { if {![file exists $f]} { error "missing testbench $f" } }
    write_verilog -mode funcsim -force [file join $simdir netlist.v]
    set saif [file join $simdir activity.saif]
    set fh [open $saif w]
    puts $fh "(SAIFILE\n(SAIFVERSION \"2.0\")\n(DIVIDER / )\n(TIMESCALE 1 ps)\n(DURATION 1000000)"
    puts $fh "(INSTANCE $tbmod\n (INSTANCE dut\n  (NET"
    puts $fh "   (clk (T0 500000) (T1 500000) (TX 0) (TC 200))"
    puts $fh "   (a (T0 500000) (T1 500000) (TX 0) (TC 100))"
    puts $fh "   (b (T0 980000) (T1 20000) (TX 0) (TC 5))"
    puts $fh "   (c (T0 30000) (T1 970000) (TX 0) (TC 2))"
    for {set i 0} {$i < 1000} {incr i} {
        set t1 [expr {$i < 300 ? 20000 : ($i < 900 ? 500000 : 970000)}]
        puts $fh "   (\\allnet\\\[$i\\\] (T0 [expr {1000000 - $t1}]) (T1 $t1) (TX 0) (TC 1))"
    }
    puts $fh "  )\n )\n)\n)"
    close $fh
    return $saif
}

# lut0 sits on a fractured LUT6 site: its arc is booked at 0.302 ns (run-4 observation).
rename report_timing _res_report_timing
proc report_timing {args} {
    set out [_res_report_timing {*}$args]
    return [string map {"LUT6 (Prop_lut6_I2_O)  0.124" "LUT6 (Prop_lut6_I2_O)  0.302"} $out]
}
