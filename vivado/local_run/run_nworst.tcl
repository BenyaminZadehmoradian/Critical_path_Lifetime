# Study S19b: the paths behind the worst path of each endpoint (report_timing -nworst N).
#
# Why: S19 found every candidate endpoint for the aged worst path inside the reported paths, but the
# activity drivers list only the worst path per endpoint (get_timing_paths -nworst 1). A second path to the
# same endpoint with less slack after ageing is not listed. This driver implements the designs of the
# activity studies with the same flow (out of context, two passes, period = P0 - WNS of pass 1, lib.tcl
# implement) and lists up to NW paths to each of the NE worst endpoints, with the element-by-element
# report of every listed path. scripts/s19b_nworst.py applies the S19 bound to the extra paths.
# Vivado implementation is repeatable for identical inputs (S21: 4 of 4 units identical in two runs), so
# the period and WNS are compared with the activity runs to show that the same netlist was analysed.
#
# Usage (through start_run.py):  -tclargs <tier> <out_dir> [parts...]
#   tier quick: aes, first part; full: aes, picorv32, sha256, every part.
# Outputs (out_dir):
#   nworst_paths.csv     design,part,period_ns,wns_ns,endpoint_index,rank,slack_ns,datapath_delay_ns,
#                        requirement_ns,skew_ns,startpoint,endpoint
#   reports/nworst_<design>.<part>.txt   report_timing of every listed path ("#### path <e>.<r>")
#   run_info.txt, events.jsonl
# NOT RUN HERE: written in the cloud copy; the user runs it with Vivado on the local machine.

set here [file dirname [file normalize [info script]]]
set tier    [expr {[llength $argv] > 0 ? [lindex $argv 0] : "quick"}]
set out_dir [expr {[llength $argv] > 1 ? [lindex $argv 1] : [file join $here nworst]}]
set parts   [expr {[llength $argv] > 2 ? [lrange $argv 2 end] : {xc7a35tcpg236-1 xczu3eg-sbva484-1-i}}]
file mkdir $out_dir
file mkdir [file join $out_dir reports]

source [file join $here lib_log.tcl]
log_open $out_dir
if {[catch {log "vivado_version: [version -short]"}]} { log "vivado_version: unknown" }
log "tier: $tier"
log "parts: $parts"
log "script_version: nworst-1"
set DESIGNS [expr {$tier eq "full" ? {aes picorv32 sha256} : {aes}}]
log "designs: $DESIGNS"
ev driver_start script [file tail [info script]] script_version nworst-1 tier $tier parts $parts

set part [lindex $parts 0]
source [file join $here lib.tcl]
source [file join $here lib_paths.tcl]

set P0 10.0
set NE 50
set NW 10
set D [file join $here designs]
if {$tier ne "full"} { set parts [lrange $parts 0 0] }
proc vfiles {dir} { return [lsort [glob -nocomplain -directory $dir *.v]] }
proc prop {p name} {
    set v ""
    catch {set v [get_property $name $p]}
    return $v
}
proc csvq {s} { return "\"[string map {\" \"\"} $s]\"" }

set fh [open [file join $out_dir nworst_paths.csv] w]
puts $fh "design,part,period_ns,wns_ns,endpoint_index,rank,slack_ns,datapath_delay_ns,requirement_ns,skew_ns,startpoint,endpoint"
close $fh

foreach part $parts {
    if {![part_ok $part]} { log "ERROR part $part not available"; continue }
    foreach name $DESIGNS {
        set label "${name}.${part}"
        log "design $label"
        ev unit_start unit $label design $name part $part
        set t0 [clock seconds]
        if {[catch {
            set period $P0
            set wns 0
            foreach pass {1 2} {
                fresh
                foreach f [vfiles [file join $D $name]] { read_verilog $f }
                synth_design -top $name -part $part -mode out_of_context
                create_clock -name clk -period $period [get_ports clk]
                implement
                set wns [get_property SLACK [get_timing_paths -setup -max_paths 1 -nworst 1]]
                log "  pass $pass: period $period ns, WNS $wns ns"
                if {$pass == 1} { set period [format %.3f [expr {$period - $wns}]] }
            }
            select_corner Slow
            set eps [get_timing_paths -setup -max_paths $NE -nworst 1]
            set rpt ""
            set n 0
            set fh [open [file join $out_dir nworst_paths.csv] a]
            set e 0
            foreach ep $eps {
                set pin [get_property ENDPOINT_PIN $ep]
                set r 0
                foreach p [get_timing_paths -setup -to $pin -max_paths $NW -nworst $NW] {
                    puts $fh "$name,$part,$period,$wns,$e,$r,[prop $p SLACK],[prop $p DATAPATH_DELAY],[prop $p REQUIREMENT],[prop $p SKEW],[csvq [prop $p STARTPOINT_PIN]],[csvq $pin]"
                    append rpt "#### path $e.$r\n" [report_timing -of_objects $p -return_string] "\n"
                    incr r
                    incr n
                }
                incr e
            }
            close $fh
            write_text "nworst_${label}.txt" $rpt
            log "  endpoints $e, paths $n"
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
