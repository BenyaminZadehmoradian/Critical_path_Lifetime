# Study S21: in-context clock tree. Setup and hold with the routed global clock (BUFG) and with a gated
# clock (BUFGCE), for the aged-skew analysis of scripts/s21_incontext_clock.py.
#
# Why: S10 (tier clock of run_activity.tcl) found that out of context Vivado books the clock path as one
# estimated 'net (unset)' even with HD.CLK_SRC (UG905), so the clock tree could not be aged. Here the
# designs are synthesized in context (top-level I/O, IBUF + BUFG inserted by Vivado) through the wrappers
# designs_incontext/ic_<design>.v: GATED=0 plain global clock, GATED=1 BUFGCE with the enable on a port.
# The clock port is placed on a clock-capable package pin (IS_CLK_CAPABLE) so that the IBUF-BUFG route
# is the dedicated one.
#
# Implementation as the activity studies: two passes, period = P0 - WNS of pass 1.
# Usage (through start_run.py):  -tclargs <tier> <out_dir> [parts...]
#   tier quick: aes, both variants, first part; full: aes and sha256, both variants, every part.
# Outputs (out_dir):
#   timing_summary.csv                      design,variant,part,period_ns,wns_ns,whs_ns,clock_buffers
#   reports/clk_setup_<label>.txt, reports/clk_hold_<label>.txt   label = <design>.<variant>.<part>
#                                           (incontext-1 used <design>.<variant>: the reports of the second
#                                           part overwrote those of the first)
#                                           K worst setup / hold paths, -path_type full_clock_expanded
#   reports/clock_util_<label>.txt          report_clock_utilization
#   run_info.txt, events.jsonl
# NOT RUN HERE: written in the cloud copy; the user runs it with Vivado on the local machine.

set here [file dirname [file normalize [info script]]]
set tier    [expr {[llength $argv] > 0 ? [lindex $argv 0] : "quick"}]
set out_dir [expr {[llength $argv] > 1 ? [lindex $argv 1] : [file join $here incontext]}]
set parts   [expr {[llength $argv] > 2 ? [lrange $argv 2 end] : {xc7a35tcpg236-1 xczu3eg-sbva484-1-i}}]
file mkdir $out_dir
file mkdir [file join $out_dir reports]

source [file join $here lib_log.tcl]
log_open $out_dir
if {[catch {log "vivado_version: [version -short]"}]} { log "vivado_version: unknown" }
log "tier: $tier"
log "parts: $parts"
log "script_version: incontext-2"
log "designs: [expr {$tier eq {full} ? {aes sha256} : {aes}}]"
ev driver_start script [file tail [info script]] script_version incontext-2 tier $tier parts $parts

set part [lindex $parts 0]
source [file join $here lib.tcl]
source [file join $here lib_paths.tcl]

set K 100
set P0 10.0
set D  [file join $here designs]
set DI [file join $here designs_incontext]
set DESIGNS [expr {$tier eq "full" ? {aes sha256} : {aes}}]
if {$tier ne "full"} { set parts [lrange $parts 0 0] }
proc vfiles {dir} { return [lsort [glob -nocomplain -directory $dir *.v]] }

proc place_clock_pin {} {
    global part
    # 7-series: IS_CLK_CAPABLE + IS_GENERAL_PURPOSE matches the MRCC/SRCC pins. On UltraScale+ (incontext-1
    # run 20261027T113555Z, zu3eg) that filter matched nothing, so further filters are tried in order and the
    # one used is logged; the chosen pin's properties are written to reports/clock_pin_<part>.txt.
    set pin ""
    set used ""
    foreach flt {{IS_CLK_CAPABLE == 1 && IS_GENERAL_PURPOSE == 1} {IS_GLOBAL_CLK == 1 && IS_GENERAL_PURPOSE == 1}
                 {IS_CLK_CAPABLE == 1 && BANK_TYPE !~ *PS*} {IS_GLOBAL_CLK == 1} {IS_CLK_CAPABLE == 1}} {
        catch {set pin [lindex [lsort -dictionary [get_package_pins -quiet -filter $flt]] 0]}
        if {$pin ne ""} { set used $flt; break }
    }
    if {$pin ne "" && ![catch {set_property PACKAGE_PIN $pin [get_ports clk]}]} {
        log "  clock port on clock-capable pin $pin (filter: $used)"
        catch {write_text "clock_pin_${part}.txt" [report_property -return_string [get_package_pins $pin]]}
    } else {
        log "  WARNING no clock-capable pin found; CLOCK_DEDICATED_ROUTE FALSE"
        catch {set_property CLOCK_DEDICATED_ROUTE FALSE [get_nets -quiet -of_objects [get_pins -quiet -hier -filter {REF_PIN_NAME == O && PARENT_CELL =~ *clk_IBUF*}]]}
    }
}

proc clock_buffers {} {
    set n {}
    foreach t {BUFG BUFGCE BUFGCTRL BUFG_PS BUFGCE_DIV} {
        set c [llength [get_cells -quiet -hier -filter "REF_NAME == $t"]]
        if {$c} { lappend n "$t:$c" }
    }
    return [join $n " "]
}

set sfh [open [file join $out_dir timing_summary.csv] w]
puts $sfh "design,variant,part,period_ns,wns_ns,whs_ns,clock_buffers"
close $sfh

foreach part $parts {
    if {![part_ok $part]} { log "ERROR part $part not available"; continue }
    foreach name $DESIGNS {
        foreach {variant gated} {bufg 0 bufgce 1} {
            set label "${name}.${variant}.${part}"
            log "design $label part $part"
            ev unit_start unit $label design $name part $part variant $variant
            set t0 [clock seconds]
            if {[catch {
                set period $P0
                set wns 0
                foreach pass {1 2} {
                    fresh
                    foreach f [vfiles [file join $D $name]] { read_verilog $f }
                    read_verilog [file join $DI ic_${name}.v]
                    synth_design -top ic_${name} -part $part -generic GATED=$gated
                    create_clock -name clk -period $period [get_ports clk]
                    place_clock_pin
                    implement
                    set wns [get_property SLACK [get_timing_paths -setup -max_paths 1 -nworst 1]]
                    log "  pass $pass: period $period ns, WNS $wns ns"
                    if {$pass == 1} { set period [format %.3f [expr {$period - $wns}]] }
                }
                foreach c {Slow Fast} { config_timing_corners -corner $c -delay_type min_max }
                set whs [get_property SLACK [get_timing_paths -hold -max_paths 1 -nworst 1]]
                foreach {kind opt} {setup -setup hold -hold} {
                    set rpt ""
                    set i 0
                    foreach p [get_timing_paths $opt -max_paths $K -nworst 1] {
                        append rpt "#### path $i\n" [report_timing -of_objects $p -path_type full_clock_expanded -return_string] "\n"
                        incr i
                    }
                    write_text "clk_${kind}_${label}.txt" $rpt
                    log "  $kind: $i paths reported"
                }
                write_text "clock_util_${label}.txt" [report_clock_utilization -return_string]
                set sfh [open [file join $out_dir timing_summary.csv] a]
                puts $sfh "$name,$variant,$part,$period,$wns,$whs,[clock_buffers]"
                close $sfh
                select_corner Slow
            } err]} {
                log "ERROR $label $part: $err"
                ev unit_error unit $label part $part error $err
            }
            ev unit_end unit $label part $part seconds [expr {[clock seconds] - $t0}]
        }
    }
}

ev driver_end
log "done"
log_close
