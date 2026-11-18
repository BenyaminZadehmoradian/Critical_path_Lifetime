# Review 2026-10-28, SYNTHESIS item 4 (reviewer R6): free-running and gated clock domains from one clock
# input, with paths crossing between them, in context.
#
# Why: S21 aged the clock tree of single-domain designs (plain BUFG, or one BUFGCE that is enabled). The case
# in which asymmetric clock ageing can create a hold violation (Arasu et al., ISQED 2014) is a gated clock
# held disabled for long periods next to a free-running one from the same source: the gated tree sits at a
# static level (DC stress, largest duty factor) while the free tree toggles (duty 0.5), and the paths that
# cross between the two see the difference of the two branch ageings as skew. Design:
# designs_incontext/ic_xdomain.v (IBUF -> BUFG -> registers fa*, IBUF -> BUFGCE(CE = port clk_en) ->
# registers gb*; paths fa->fa, fa->gb, gb->gb, gb->fa).
#
# Implementation as run_incontext.tcl (two passes, period = P0 - WNS of pass 1; clock port on a clock-capable
# pin, lib_incontext.tcl). For each part, setup and hold of the K worst paths of every group
# (fa->fa, fa->gb, gb->gb, gb->fa: get_timing_paths -from/-to the register groups) with the clock paths
# expanded (report_timing -path_type full_clock_expanded, UG906), at the Slow and Fast corners (min_max).
# Usage (through start_run.py):  -tclargs <tier> <out_dir> [parts...]
#   tier quick: first part only; full: every part.
#   tier spread (xdomain-3, review 2026-11-18 item V9): every part, the design implemented under the five
#     placer directives of the activity studies (two passes each) and once with the Default directive at the
#     shortest period that meets timing (search as tier tightb of run_activity.tcl). Reports and rows carry
#     the implementation: xd_<check>_<group>.<impl>.<part>.txt, column impl.
# Outputs (out_dir):
#   timing_summary.csv                         part,period_ns,wns_ns,whs_ns,clock_buffers,clock_pin
#   path_props.csv                             group,check,part,path_index,<UG912 TIMING_PATH properties incl.
#                                              CLOCK_PESSIMISM> (lib_incontext.tcl)
#   reports/xd_<check>_<group>.<part>.txt      the reports ("#### path <i>")
#   reports/clock_util.<part>.txt, reports/clock_pin_<part>.txt, run_info.txt, events.jsonl
# The ageing analysis (gated tree at the static duty factor, free tree at duty 0.5, data paths fresh for
# hold, CLOCK_PESSIMISM from Vivado) is done afterwards in the cloud copy.
# NOT RUN HERE: written in the cloud copy; tested against mocked Vivado commands (tests/test_xdomain.py).

set here [file dirname [file normalize [info script]]]
set tier    [expr {[llength $argv] > 0 ? [lindex $argv 0] : "quick"}]
set out_dir [expr {[llength $argv] > 1 ? [lindex $argv 1] : [file join $here xdomain]}]
set parts   [expr {[llength $argv] > 2 ? [lrange $argv 2 end] : {xc7a35tcpg236-1 xczu3eg-sbva484-1-i}}]
file mkdir $out_dir
file mkdir [file join $out_dir reports]

source [file join $here lib_log.tcl]
log_open $out_dir
if {[catch {log "vivado_version: [version -short]"}]} { log "vivado_version: unknown" }
log "tier: $tier"
log "parts: $parts"
log "script_version: xdomain-3"
ev driver_start script [file tail [info script]] script_version xdomain-3 tier $tier parts $parts

set part [lindex $parts 0]
source [file join $here lib.tcl]
source [file join $here lib_paths.tcl]
source [file join $here lib_incontext.tcl]

set K 100
set P0 10.0
set DI [file join $here designs_incontext]
if {$tier ni {full spread}} { set parts [lrange $parts 0 0] }
# register groups: free-running domain (BUFG) and gated domain (BUFGCE)
# registers: PRIMITIVE_GROUP REGISTER (UG912 v2026.1, Table 1 Cell Primitives)
set GROUPS {fa_fa {fa fa} fa_gb {fa gb} gb_gb {gb gb} gb_fa {gb fa}}
# Run 20261029T062904Z_xdomain (xdomain-1): the PRIMITIVE_GROUP filter matched none of the 224 FDRE on
# xc7a35t ("no registers"), so the registers are selected by REF_NAME (FD*, the flip-flop primitives) and
# the cell name; the count of each group is logged.
proc regs {prefix} { return [get_cells -quiet -hier -filter "REF_NAME =~ FD* && NAME =~ *${prefix}*_reg*"] }

set sfh [open [file join $out_dir timing_summary.csv] w]
puts $sfh "part,period_ns,wns_ns,whs_ns,clock_buffers,clock_pin,impl,passes"
close $sfh
set pfh [open [file join $out_dir path_props.csv] w]
puts $pfh "group,check,part,path_index,[path_props_header],impl"
close $pfh

set IMPLS [expr {$tier eq "spread" ? {{Default Default 2pass} {Explore Explore 2pass} {ExtraTimingOpt ExtraTimingOpt 2pass}
                                      {ExtraNetDelay_high ExtraNetDelay_high 2pass} {WLDrivenBlockPlacement WLDrivenBlockPlacement 2pass}
                                      {tightb Default tightb}} : {{"" "" 2pass}}}]
set TIGHT_FRAC 0.02
set TIGHTB_MAX 10
set TIGHTB_BRACKET 0.01
foreach part $parts {
    if {![part_ok $part]} { log "ERROR part $part not available"; continue }
  foreach impl $IMPLS {
    lassign $impl itag pdir imode
    set sfx [expr {$itag eq "" ? $part : "$itag.$part"}]
    set label "xdomain.$sfx"
    log "design $label"
    ev unit_start unit $label design xdomain part $part impl $itag
    set t0 [clock seconds]
    if {[catch {
        set period $P0
        set wns 0
        set pin ""
        set npass [expr {$imode eq "tightb" ? $TIGHTB_MAX + 1 : 2}]
        set best_ok ""
        set worst_fail ""
        set final 0
        for {set pass 1} {$pass <= $npass} {incr pass} {
            fresh
            read_verilog [file join $DI ic_xdomain.v]
            synth_design -top ic_xdomain -part $part
            create_clock -name clk -period $period [get_ports clk]
            set pin [place_clock_pin clk]
            if {$pdir eq ""} {
                implement
            } else {
                opt_design
                place_design -directive $pdir
                route_design
            }
            set wns [get_property SLACK [get_timing_paths -setup -max_paths 1 -nworst 1]]
            log "  [expr {$itag eq {} ? {} : "$itag "}]pass $pass: period $period ns, WNS $wns ns"
            if {$imode eq "tightb"} {
                # search of the shortest met period, as tier tightb of run_activity.tcl (activity-14)
                if {$final || $wns eq ""} { break }
                if {$wns >= 0} {
                    if {$best_ok eq "" || $period < $best_ok} { set best_ok $period }
                } elseif {$worst_fail eq "" || $period > $worst_fail} { set worst_fail $period }
                set done [expr {$wns >= 0 && $wns < $TIGHT_FRAC * $period}]
                if {$best_ok ne "" && $worst_fail ne "" && ($best_ok - $worst_fail) < $TIGHTB_BRACKET * $best_ok} { set done 1 }
                if {$pass >= $TIGHTB_MAX} { set done 1 }
                if {$done} {
                    if {$best_ok eq "" || ($wns >= 0 && $period == $best_ok)} { break }
                    set period $best_ok
                    set final 1
                    log "  tightb: shortest met period $best_ok ns, implemented again"
                } elseif {$worst_fail eq "" || $best_ok eq ""} {
                    set period [format %.3f [expr {max($period - $wns, $period / 2.0)}]]
                } else {
                    set period [format %.3f [expr {($best_ok + $worst_fail) / 2.0}]]
                }
            } elseif {$pass == 1} {
                set period [format %.3f [expr {$period - $wns}]]
            } else { break }
        }
        set passes [expr {min($pass, $npass)}]
        foreach c {Slow Fast} { config_timing_corners -corner $c -delay_type min_max }
        set whs [get_property SLACK [get_timing_paths -hold -max_paths 1 -nworst 1]]
        foreach {grp ft} $GROUPS {
            lassign $ft f t
            set from [regs $f]
            set to [regs $t]
            if {[llength $from] == 0 || [llength $to] == 0} { log "  WARNING group $grp: no registers ($f [llength $from], $t [llength $to])"; continue }
            foreach {kind opt} {setup -setup hold -hold} {
                set rpt ""
                set i 0
                set pfh [open [file join $out_dir path_props.csv] a]
                foreach p [get_timing_paths $opt -from $from -to $to -max_paths $K -nworst 1] {
                    append rpt "#### path $i\n" [report_timing -of_objects $p -path_type full_clock_expanded -return_string] "\n"
                    puts $pfh "$grp,$kind,$part,$i,[path_props_row $p],$itag"
                    incr i
                }
                close $pfh
                write_text "xd_${kind}_${grp}.${sfx}.txt" $rpt
                log "  $grp $kind: $i paths"
            }
        }
        write_text "clock_util.${sfx}.txt" [report_clock_utilization -return_string]
        set sfh [open [file join $out_dir timing_summary.csv] a]
        puts $sfh "$part,$period,$wns,$whs,[clock_buffers],$pin,$itag,$passes"
        close $sfh
        select_corner Slow
    } err]} {
        log "ERROR $label: $err"
        ev unit_error unit $label part $part error $err
    }
    ev unit_end unit $label part $part seconds [expr {[clock seconds] - $t0}]
  }
}

ev driver_end
log "done"
log_close
