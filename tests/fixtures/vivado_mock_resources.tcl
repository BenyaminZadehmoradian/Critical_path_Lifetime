# Additions to vivado_mock.tcl for run_resources.tcl (source after vivado_mock.tcl).
#
# Synthetic truth the analysis must recover:
#  * pin delay relative to A6 (ns): A1 0.08, A2 0.06, A3 0.04, A4 0.03, A5 0.01, A6 0
#    (times the net multiplier). On 7-series parts it is added to the NET into the LUT;
#    on xczu* parts it is added to the LUT cell delay instead (net unchanged).
#  * LUT1 chains are routed to A6; LUT6_2 chains use A1 for I0 and A2 for I1.
#  * design paths: FF -> net 0.30 -> LUT (A3) -> net 0.40 -> LUT (A6) -> net 0.50 -> FF,
#    plus the pin offsets above on the two LUT inputs (7 series: in the nets).
#  * fan-out-1 nets have two routing nodes (EE2BEG, IMUX).

set ::MOCK_HOLD 0
array set ::MOCK_PINOFF {A1 0.08 A2 0.06 A3 0.04 A4 0.03 A5 0.01 A6 0.0 - 0.0}
proc _is_usp {} { return [string match "xczu*" $::MOCK_PART] }
proc _pin_off {p} { return [expr {$::MOCK_PINOFF($p) * [_net_mult]}] }
proc _chain_pin {} {
    if {$::MOCK_STYLE == 0} { return A6 }
    if {$::MOCK_STYLE == 2} { return A1 }
    return $::MOCK_PIN
}

rename config_timing_corners _base_config_timing_corners
proc config_timing_corners {args} {
    _need_design
    set c [lindex $args [expr {[lsearch $args -corner] + 1}]]
    set t [lindex $args [expr {[lsearch $args -delay_type] + 1}]]
    if {$t eq "min"} { set ::MOCK_CORNER $c; set ::MOCK_HOLD 1 }
    if {$t eq "max"} { set ::MOCK_CORNER $c; set ::MOCK_HOLD 0 }
}
proc read_vhdl {args} { if {![file exists [lindex $args end]]} { error "missing [lindex $args end]" } }
rename synth_design _base_synth_design
proc synth_design {args} { set ::MOCK_HOLD 0; _base_synth_design {*}$args }

proc get_bel_pins {args} {
    set pin [lindex $args end]
    if {[regexp {g_stage\[(\d+)\]\.u_lut/(I\d)} $pin -> i lp]} {
        if {$::MOCK_STYLE == 2} { return "SLICE_X1Y1/A6LUT/[expr {$lp eq "I0" ? "A1" : "A2"}]" }
        return "SLICE_X1Y1/A6LUT/[_chain_pin]"
    }
    if {[string match "*lut0/I2" $pin]} { return "SLICE_X2Y2/A6LUT/A3" }
    if {[string match "*lut1/I0" $pin]} { return "SLICE_X2Y2/B6LUT/A6" }
    if {[string match "*carry0/S1" $pin]} { return "SLICE_X2Y2/CARRY4/S1" }
    return {}
}
proc get_nets {args} { return "net_of_[lindex $args end]" }
proc get_nodes {args} { return [list INT_X1Y1/EE2BEG0 INT_X2Y1/IMUX_L5] }
proc get_pins {args} {
    set p [lindex $args end]
    if {$p eq "ro_path"} {
        set out [list launch_ff_reg/C launch_ff_reg/Q launch_ff_inst/I0 launch_ff_inst/O]
        set ncells [expr {$::MOCK_STYLE == 2 ? $::MOCK_N / 2 : $::MOCK_N}]
        for {set i 0} {$i < $ncells} {incr i} {
            lappend out "g_stage\[$i\].u_lut/I0"
            if {$::MOCK_STYLE == 2} { lappend out "g_stage\[$i\].u_lut/I1" }
            lappend out "g_stage\[$i\].u_lut/O"
        }
        return [concat $out capture_ff_reg/D]
    }
    if {[string match "*_carry" $p]} { return {r0/C r0/Q lut0/I2 lut0/O carry0/S1 carry0/O r1/D} }
    return {r0/C r0/Q lut0/I2 lut0/O lut1/I0 lut1/O r1/D}
}
rename get_cells _base_get_cells
proc get_cells {args} {
    set o [lindex $args end]
    if {[lsearch $args -of_objects] >= 0 && [string first "/" $o] >= 0} { return [file dirname $o] }
    return [_base_get_cells {*}$args]
}
rename get_property _base_get_property
proc get_property {name obj} {
    if {$name eq "DIRECTION"} {
        return [expr {[regexp {/(I\d|D|S\d|CI|DI\d)$} $obj] ? "IN" : ([regexp {/C$} $obj] ? "IN" : "OUT")}]
    }
    if {$name eq "FLAT_PIN_COUNT"} { return 2 }
    if {$name eq "REF_NAME" && [regexp {^lut[01]$} $obj]} { return LUT6 }
    return [_base_get_property $name $obj]
}
rename get_timing_paths _base_get_timing_paths
proc get_timing_paths {args} { return [_base_get_timing_paths {*}$args] }

rename report_timing _base_report_timing
proc report_timing {args} {
    set p [lindex $args [expr {[lsearch $args -of_objects] + 1}]]
    set lut [expr {0.124 * [_lut_mult]}]
    set usp [_is_usp]
    set hdr "Timing Report\n    Location  Delay type  Incr(ns)  Path(ns)  Netlist Resource(s)\n"
    if {$p eq "ro_path"} {
        upvar #0 mode mode
        set base [expr {[_stage_net $mode] * [_net_mult]}]
        set at 5.0
        set out $hdr
        append out [format "    SLICE_X0Y0  FDRE (Prop_fdre_C_Q)  0.456 %9.3f r  launch_ff_reg/Q\n" [set at [expr {$at + 0.456}]]]
        append out [format "                net (fo=1, routed)    0.500 %9.3f    launch_ff\n" [set at [expr {$at + 0.5}]]]
        append out "    SLICE_X0Y0                                    r  launch_ff_inst/I0\n"
        append out [format "    SLICE_X0Y0  LUT1 (Prop_lut1_I0_O)  %.3f %9.3f r  launch_ff_inst/O\n" $lut [set at [expr {$at + $lut}]]]
        append out [format "                net (fo=1, routed)    0.600 %9.3f    n\[0\]\n" [set at [expr {$at + 0.6}]]]
        set ncells [expr {$::MOCK_STYLE == 2 ? $::MOCK_N / 2 : $::MOCK_N}]
        for {set i 0} {$i < $::MOCK_N} {incr i} {
            if {$::MOCK_STYLE == 2} {
                set cell [expr {$i / 2}]
                set ip [expr {$i % 2 ? "I1" : "I0"}]
                set bp [expr {$i % 2 ? "A2" : "A1"}]
                set o [expr {$i % 2 ? "O6" : "O5"}]
                set ref LUT6_2
            } else {
                set cell $i; set ip I0; set bp [_chain_pin]; set o O
                set ref [expr {$::MOCK_STYLE == 1 ? "LUT6" : "LUT1"}]
            }
            set off [_pin_off $bp]
            set l [expr {$usp ? $lut + $off : $lut}]
            if {$i > 0} {
                set nd [expr {$usp ? $base : $base + $off}]
                append out [format "                net (fo=1, routed)    %.3f %9.3f    g_stage\[%d\].u_lut/%s\n" $nd [set at [expr {$at + $nd}]] $cell $ip]
            }
            append out "    SLICE_X1Y1                                    r  g_stage\[$cell\].u_lut/$ip\n"
            append out [format "    SLICE_X1Y1  %s (Prop_%s_%s_O)  %.3f %9.3f r  g_stage\[%d\].u_lut/%s\n" $ref [string tolower $ref] $ip $l [set at [expr {$at + $l}]] $cell $o]
        }
        append out [format "                net (fo=1, routed)    0.300 %9.3f    n\[%d\]\n" [set at [expr {$at + 0.3}]] $::MOCK_N]
        append out "    SLICE_X3Y3                                    r  capture_ff_reg/D\n"
        append out "  -------------------------------------------------------------------\n                         arrival time                          $at\n"
        append out "    SLICE_X9Y9  FDRE (Prop_fdre_C_Q)  0.456 99.0 r  other_reg/Q\n"
        return $out
    }
    if {[regexp {_(p0|p1|carry)$} $p -> k]} {
        set m [_net_mult]
        set o3 [_pin_off A3]
        set o6 [_pin_off A6]
        set n1 [expr {0.30 * $m + ($usp ? 0 : $o3)}]
        set n2 [expr {0.40 * $m + ($usp ? 0 : $o6)}]
        set l1 [expr {$lut + ($usp ? $o3 : 0)}]
        set l2 [expr {$lut + ($usp ? $o6 : 0)}]
        set out $hdr
        append out "    SLICE_X2Y2  FDRE (Prop_fdre_C_Q)  0.456  5.456 r  r0/Q\n"
        append out [format "                net (fo=1, routed)    %.3f  6.0    a\n" $n1]
        append out "    SLICE_X2Y2                                    r  lut0/I2\n"
        append out [format "    SLICE_X2Y2  LUT6 (Prop_lut6_I2_O)  %.3f  6.2 r  lut0/O\n" $l1]
        append out [format "                net (fo=1, routed)    %.3f  6.6    b\n" $n2]
        if {$k eq "carry"} {
            append out "    SLICE_X2Y2                                    r  carry0/S1\n"
            append out "    SLICE_X2Y2  CARRY4 (Prop_carry4_S1_O)  0.300  7.0 r  carry0/O\n"
        } else {
            append out "    SLICE_X2Y2                                    r  lut1/I0\n"
            append out [format "    SLICE_X2Y2  LUT6 (Prop_lut6_I0_O)  %.3f  6.8 r  lut1/O\n" $l2]
        }
        append out [format "                net (fo=1, routed)    %.3f  7.3    c\n" [expr {0.50 * $m}]]
        append out "    SLICE_X3Y3                                    r  r1/D\n"
        append out "  -------------------------------------------------------------------\n                         arrival time                          7.3\n"
        return [_base_report_timing {*}$args]$out
    }
    return [_base_report_timing {*}$args]
}

# Slice output of the design LUTs (run-6 finding A5): lut0 leaves through AMUX, lut1 through
# the direct B output.
proc get_site_pins {args} {
    set n [lindex $args end]
    if {[string match "*lut0/O" $n]} { return [list SLICE_X2Y2/AMUX SLICE_X3Y2/B1] }
    if {[string match "*lut1/O" $n]} { return [list SLICE_X2Y2/B SLICE_X4Y2/C2] }
    return {}
}
rename get_property _res2_get_property
proc get_property {name obj} {
    if {$name eq "LOC" && [regexp {^lut[01]$} $obj]} { return SLICE_X2Y2 }
    if {$name eq "DIRECTION" && [regexp {^SLICE_} $obj]} { return [expr {[regexp {/[A-D](MUX)?$} $obj] ? "OUT" : "IN"}] }
    if {$name eq "ROUTE" && [string match "*lut0/O" $obj]} { return "{ CLBLM_L_AMUX CLBLM_LOGIC_OUTS20 NE2BEG0 }" }
    if {$name eq "ROUTE" && [string match "*lut1/O" $obj]} { return "{ CLBLM_L_B CLBLM_LOGIC_OUTS1 EE2BEG1 }" }
    return [_res2_get_property $name $obj]
}
