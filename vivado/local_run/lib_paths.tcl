# Shared helpers of the 2026-10 campaign drivers (run_impl.tcl, run_ulmro.tcl). Copied from
# run_resources.tcl (resources-3) so that the archived run-5 driver stays unchanged.
# Requires: a `log` proc, export_timing_paths.tcl (_csv_escape) and lib.tcl.

proc part_ok {p} {
    if {[catch {create_project -in_memory -part $p} err]} {
        log "ERROR part $p not available: $err"
        catch {close_project}
        return 0
    }
    catch {close_project}
    return 1
}

proc select_min_corner {} {
    config_timing_corners -corner Slow -delay_type min
    config_timing_corners -corner Fast -delay_type none
}

proc bel_pin_of {pin} {
    if {[catch {set b [get_bel_pins -quiet -of_objects $pin]}] || [llength $b] == 0} { return "?" }
    return [lindex $b 0]
}

# Slice output pin and first route node of the net driven by a LUT cell (run-5 format).
proc lut_out_info {cell} {
    set sp "?"
    set rh "?"
    set op ""
    if {[catch {
        foreach q [get_pins -quiet -of_objects $cell -filter {DIRECTION == OUT}] {
            if {[string first "$cell/" $q] == 0 && [get_property DIRECTION $q] eq "OUT"} { set op $q; break }
        }
    }] || $op eq ""} { return [list $sp $rh] }
    if {[catch {set onet [lindex [get_nets -quiet -of_objects $op] 0]}] || $onet eq ""} { return [list $sp $rh] }
    set site ""
    catch {set site [get_property LOC $cell]}
    if {![catch {set sps [get_site_pins -quiet -of_objects $onet]}]} {
        if {[llength $sps] == 0} { set sp "intrasite" }
        foreach s $sps {
            set d ""
            catch {set d [get_property DIRECTION $s]}
            if {$d eq "OUT" && ($site eq "" || [string first "$site/" $s] == 0)} { set sp $s; break }
        }
    }
    if {![catch {set r [get_property ROUTE $onet]}]} {
        set rh [lindex [string trim [string map {"\{" " " "\}" " "} $r]] 0]
        if {$rh eq ""} { set rh "-" }
    }
    return [list $sp $rh]
}

# One row per input pin on the path (pins.csv format of run 5).
proc write_pin_rows {fh tag idx pth} {
    if {[catch {set pins [get_pins -quiet -of_objects $pth]} err]} {
        log "  pins of path failed: $err"
        return
    }
    foreach pin $pins {
        if {[catch {set dir [get_property DIRECTION $pin]}] || $dir ne "IN"} { continue }
        set ref ""
        catch {set ref [get_property REF_NAME [get_cells -quiet -of_objects $pin]]}
        set fo ""
        set nodes ""
        if {![catch {set net [get_nets -quiet -of_objects $pin]}] && [llength $net]} {
            catch {set fo [expr {[get_property FLAT_PIN_COUNT [lindex $net 0]] - 1}]}
            if {$fo eq "1"} {
                catch {set nodes [join [get_nodes -quiet -of_objects [lindex $net 0]] ";"]}
            }
        }
        set osp ""
        set orh ""
        if {[string match "LUT*" $ref]} {
            lassign [lut_out_info [get_cells -quiet -of_objects $pin]] osp orh
        }
        puts $fh [join [list $tag $idx [_csv_escape $pin] $ref [bel_pin_of $pin] $fo $nodes $osp $orh] ,]
    }
}

# Logic / route split of a path from its report ("Data Path Delay:" line), {} if absent.
proc path_split {pth} {
    set l ""
    set r ""
    if {![catch {set rpt [report_timing -of_objects $pth -return_string]}]} {
        regexp {Data Path Delay:[^\n]*?logic\s+([0-9.]+)\s*ns[^\n]*?route\s+([0-9.]+)\s*ns} $rpt -> l r
    }
    return [list $l $r]
}

# Ageing constants of the campaign (paper: sec. margins and K = kappa*rho), by family.
#   g: 20-year static-stress delay increase at the data-sheet limit, K = 1 (DC0/DC1 envelope)
#      28 nm Coutet 2020, 100 degC, 1.05 V: 3.34 %;  16 nm Sobas 2023, 100 degC, 0.90 V: 1.234 %
#   kappa: edge factor measured at 1.10 V (Coutet Fig. 105): 1.56 (also used for 16 nm, where
#      no edge-resolved measurement is published - stated in the analysis)
#   r: routing/LUT ageing ratio, centre of the sourced range [0.47, 0.67] (Sobas)
proc is_usp {p} { return [regexp {^xc(zu|au|ku[0-9]+p|vu[0-9]+p)} $p] }
proc ageing_g {p} { return [expr {[is_usp $p] ? 0.01234 : 0.0334}] }
set KAPPA 1.56
set R_MID 0.57
