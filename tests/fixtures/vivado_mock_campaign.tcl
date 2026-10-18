# Additions to vivado_mock.tcl + vivado_mock_resources.tcl for the 2026-10 campaign drivers
# (run_impl.tcl, run_ulmro.tcl). Synthetic truth of the Ulm RO:
#   net delay (ps) at SLOW_MAX into A1 300, A5 150, A6 100, A4 250, feedback 120; odd X columns
#   are 10 % faster on every net; corners scale SLOW_MIN 0.8, FAST_MAX 0.45, FAST_MIN 0.36.
#   LUT arc rise 0.124, fall 0.130 ns at SLOW_MAX (same scaling).
# Checkpoints: write_checkpoint writes a file; open_checkpoint re-opens the last design.

set ::MOCK_UNC 0.0
set ::MOCK_MAXDELAY 0
proc write_checkpoint {args} { set f [lindex $args end]; set fh [open $f w]; puts $fh mock; close $fh }
proc open_checkpoint {f} {
    if {![file exists $f]} { error "missing checkpoint $f" }
    set ::MOCK_OPEN 1
    set ::MOCK_CORNER Slow
    set ::MOCK_PIN -
    set ::MOCK_PLACE_DIR Default
    set ::MOCK_PBLOCK 0
}
proc get_clocks {args} { return clk }
proc set_clock_uncertainty {args} { set ::MOCK_UNC [lindex $args end-1] }
proc set_max_delay {args} { incr ::MOCK_MAXDELAY }
proc reset_path {args} {}
proc get_drc_checks {args} { return LUTLP-1 }

set ::_corner_scale [dict create SLOW_MAX 1.0 SLOW_MIN 0.8 FAST_MAX 0.45 FAST_MIN 0.36]
array set ::_ulm_net {lut_D/I0 300 lut_C/I4 150 lut_B/I5 100 lut_A/I3 250 lut_D/I5 120}

rename get_pins _res_get_pins
proc get_pins {args} {
    set p [lindex $args end]
    if {[regexp {^ro_X\d+Y\d+/lut_[A-D]/(I\d|O)$} $p]} { return $p }
    return [_res_get_pins {*}$args]
}
rename get_nets _res_get_nets
proc get_nets {args} {
    set p [lindex $args end]
    if {[regexp {^(ro_X\d+Y\d+)/lut_[A-D]/I\d$} $p]} { return "flat:$p" }
    if {[regexp {^ro_X\d+Y\d+/c\[\d\]$} $p]} { return "seg:$p" }
    return [_res_get_nets {*}$args]
}
rename get_bel_pins _res_get_bel_pins
proc get_bel_pins {args} {
    set p [lindex $args end]
    if {[regexp {^ro_X(\d+)Y(\d+)/lut_([A-D])/I(\d)$} $p -> x y l i]} { return "SLICE_X${x}Y${y}/${l}6LUT/A[expr {$i + 1}]" }
    return [_res_get_bel_pins {*}$args]
}
proc get_net_delays {args} {
    set to [lindex $args [expr {[lsearch $args -to] + 1}]]
    set ic [expr {[lsearch $args -interconnect_only] >= 0}]
    return [list "nd:$ic:$to"]
}
proc get_timing_arcs {args} { return [list "arc:[lindex $args [expr {[lsearch $args -from] + 1}]]"] }
proc list_property {obj} { return {CLASS DELAY_FAST_MAX_FALL DELAY_FAST_MAX_RISE DELAY_SLOW_MAX_FALL DELAY_SLOW_MAX_RISE FROM_PIN TO_PIN} }
proc get_tiles {args} { return "tile_of:[lindex $args end]" }
rename get_property _res_get_property
proc get_property {name obj} {
    if {[regexp {^nd:(\d):ro_X(\d+)Y\d+/(lut_[A-D]/I\d)$} $obj -> ic x key]} {
        set v [expr {$::_ulm_net($key) * [dict get $::_corner_scale $name] * ($x % 2 ? 0.9 : 1.0)}]
        if {$ic} { set v [expr {$v - 50}] }
        return [format %.1f $v]
    }
    if {[regexp {^arc:ro_X(\d+)Y\d+/lut_[A-D]/I\d$} $obj -> x]} {
        if {![regexp {^DELAY_(SLOW|FAST)_(MAX|MIN)_(RISE|FALL)$} $name -> sf mm rf]} { return "" }
        set base [expr {$rf eq "RISE" ? 0.124 : 0.130}]
        return [format %.4f [expr {$base * [dict get $::_corner_scale ${sf}_$mm]}]]
    }
    if {[string match "tile_of:*" $obj] && $name eq "TILE_TYPE"} {
        regexp {X(\d+)} $obj -> x
        return [expr {($x / 2) % 2 ? "CLBLM_L" : "CLBLL_L"}]
    }
    if {[string match "SLICE_X*" $obj] && $name eq "SITE_TYPE"} {
        regexp {X(\d+)} $obj -> x
        return [expr {(($x / 2) % 2) && $x % 2 == 0 ? "SLICEM" : "SLICEL"}]
    }
    if {[string match "flat:*" $obj] && $name eq "ROUTE"} { return "{ OUT LOGIC_OUTS IMUX PIN }" }
    if {$name eq "NAME"} { return $obj }
    if {$name eq "UNCERTAINTY"} { return [expr {0.035 + $::MOCK_UNC}] }
    return [_res_get_property $name $obj]
}
