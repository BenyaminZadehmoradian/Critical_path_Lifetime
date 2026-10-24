# Study "lutctx": the context of every LUT arc on the critical paths (the 7-series 0.30 ns class).
#
# lutarc-1 showed that no single-LUT configuration (pin, lock, fracturing, site type, position)
# makes Vivado book 0.30 ns: an isolated LUT6 is 0.124 ns on every input. The class appears only
# inside routed designs (run 6: 26-31 % of the LUT arcs of the worst paths). Run 5 already
# excluded logical/physical pin, LUT size, fan-out, fracturing, slice output pin and edge as
# single selectors. This study records, for every LUT arc of the 100 worst setup paths, the
# remaining readable context, so that the analysis can test each property as a selector:
#   cell     REF, INIT, BEL, site, site type, sibling LUT used, output BEL pin (O5/O6)
#   arc      timing-arc properties (UG912: DELAY_SLOW_MAX_RISE/FALL, SENSE, ...), the delay and
#            edge report_timing prints on this path
#   input    physical pin, driver cell REF/pin on the path, driver in the same site, input-net
#            fan-out and route head
#   output   output-net fan-out, slice output pin and first route node (run-5 format), the next
#            cell REF/pin on the path (e.g. CARRY4/S[2], FDRE/D, LUT6/I3), next cell in the same site
# Implementation exactly as run 6 / activity (two passes, period = 10 - WNS), designs aes,
# picorv32, sha256; parts xc7a35tcpg236-1 (where the class exists) and xczu3eg-sbva484-1-i
# (control: no class).
#
# Usage (through start_run.py):  -tclargs <tier> <out_dir> [parts...]
#   tier quick: aes on the first part; full: three designs on every part.
# Outputs: lutctx.csv (one row per LUT arc on the K worst paths), lutctx_arcprops.txt,
#          run_info.txt, events.jsonl

set here [file dirname [file normalize [info script]]]
source [file join $here .. export_timing_paths.tcl]

set tier    [expr {[llength $argv] > 0 ? [lindex $argv 0] : "quick"}]
set out_dir [expr {[llength $argv] > 1 ? [lindex $argv 1] : [file join $here lutctx]}]
set parts   [expr {[llength $argv] > 2 ? [lrange $argv 2 end] : {xc7a35tcpg236-1 xczu3eg-sbva484-1-i}}]
file mkdir $out_dir

source [file join $here lib_log.tcl]
log_open $out_dir
if {[catch {log "vivado_version: [version -short]"}]} { log "vivado_version: unknown" }
log "tier: $tier"
log "parts: $parts"
log "script_version: lutctx-1"
ev driver_start script [file tail [info script]] script_version lutctx-1 tier $tier parts $parts

set part [lindex $parts 0]
source [file join $here lib.tcl]
source [file join $here lib_paths.tcl]

set K 100
set P0 10.0
set D [file join $here designs]
set DESIGNS [expr {$tier eq "full" ? {aes picorv32 sha256} : {aes}}]
if {$tier ne "full"} { set parts [lrange $parts 0 0] }
set ARC_PROPS {DELAY_SLOW_MAX_RISE DELAY_SLOW_MAX_FALL DELAY_FAST_MAX_RISE DELAY_FAST_MAX_FALL SENSE}
set ARC_LOGGED 0

proc vfiles {dir} { return [lsort [glob -nocomplain -directory $dir *.v]] }
proc prop {name obj} { set v ""; catch {set v [get_property $name $obj]}; return $v }
proc cell_of {pin} { set c ""; catch {set c [lindex [get_cells -quiet -of_objects $pin] 0]}; return $c }

proc arc_values {cell inpin outpin} {
    global ARC_PROPS ARC_LOGGED out_dir
    set arc ""
    catch {set arc [lindex [get_timing_arcs -from [get_pins $inpin] -to [get_pins $outpin]] 0]}
    if {$arc ne "" && !$ARC_LOGGED} {
        set all {}
        catch {set all [list_property $arc]}
        set fh [open [file join $out_dir lutctx_arcprops.txt] w]; puts $fh $all; close $fh
        set ARC_LOGGED 1
    }
    set out {}
    foreach p $ARC_PROPS { lappend out [expr {$arc eq "" ? "" : [prop $p $arc]}] }
    return $out
}

# report_timing of one path -> dict cell -> {in_pin delay edge} for its LUT arcs
proc report_luts {path} {
    set out [dict create]
    if {[catch {set txt [report_timing -of_objects $path -return_string]}]} { return $out }
    foreach {m ref pin d e cell} [regexp -all -inline {(LUT[1-6](?:_2)?) \((?:Prop_lut[1-6](?:_2)?|Prop_[A-H][56]LUT_SLICE[LM])_(I\d)_O[56]?\)\s+([0-9.]+)\s+[0-9.]+\s+([rf])\s+(\S+)/O[56]?\M} $txt] {
        dict set out $cell [list $pin $d $e]
    }
    return $out
}

proc sibling_used {site bel} {
    if {![regexp {^([A-H])([56])LUT$} $bel -> x d]} { return "?" }
    set other "${site}/${x}[expr {$d == 6 ? 5 : 6}]LUT"
    if {[catch {set c [get_cells -quiet -of_objects [get_bels -quiet $other]]}]} { return "?" }
    return [expr {[llength $c] > 0 ? 1 : 0}]
}

set csv [open [file join $out_dir lutctx.csv] w]
puts $csv [join {part design period_ns path_index cell ref init bel site site_type sibling_used out_bel_pin
                 in_pin bel_pin prev_ref prev_pin prev_same_site in_net_fanout
                 out_net_fanout out_site_pin out_route_head next_ref next_pin next_same_site
                 slow_max_rise_ns slow_max_fall_ns fast_max_rise_ns fast_max_fall_ns sense
                 report_delay_ns report_edge order_ok} ,]

set units [expr {[llength $parts] * [llength $DESIGNS]}]
ev plan phase designs units $units
foreach p $parts {
    if {![part_ok $p]} { continue }
    set part $p
    foreach name $DESIGNS {
        log "design $name part $p"
        ev unit_start unit "$p/$name" part $p design $name
        set t0 [clock seconds]
        if {[catch {
            set period $P0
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
            set paths [get_timing_paths -setup -max_paths $K -nworst 1]
            set n 0
            set i 0
            foreach pth $paths {
                set rep [report_luts $pth]
                set pins [get_pins -quiet -of_objects $pth]
                for {set j 0} {$j < [llength $pins]} {incr j} {
                    set pin [lindex $pins $j]
                    set cell [cell_of $pin]
                    if {$cell eq ""} { continue }
                    set ref [prop REF_NAME $cell]
                    if {![string match "LUT*" $ref] || [prop DIRECTION $pin] ne "IN"} { continue }
                    # path pins are in path order (driver, LUT input, LUT output, load, ...);
                    # the output must be a pin of the same cell, otherwise the row is flagged
                    set opin [lindex $pins [expr {$j + 1}]]
                    set order_ok [expr {[string first "$cell/" $opin] == 0}]
                    set ppin [expr {$j > 0 ? [lindex $pins [expr {$j - 1}]] : ""}]
                    set npin [lindex $pins [expr {$j + 2}]]
                    set site [prop LOC $cell]
                    set bel [prop BEL $cell]
                    regsub {^.*[/.]} $bel "" bel
                    set pcell [expr {$ppin eq "" ? "" : [cell_of $ppin]}]
                    set ncell [expr {$npin eq "" ? "" : [cell_of $npin]}]
                    set inet ""; catch {set inet [lindex [get_nets -quiet -of_objects $pin] 0]}
                    set onet ""; catch {set onet [lindex [get_nets -quiet -of_objects $opin] 0]}
                    set ifo [expr {$inet eq "" ? "" : [expr {[prop FLAT_PIN_COUNT $inet] - 1}]}]
                    set ofo [expr {$onet eq "" ? "" : [expr {[prop FLAT_PIN_COUNT $onet] - 1}]}]
                    lassign [lut_out_info $cell] osp orh
                    set obp [regsub {^.*/} [bel_pin_of $opin] ""]
                    set row [list $p $name $period $i [_csv_escape $cell] $ref [prop INIT $cell] $bel $site \
                                 [prop SITE_TYPE [get_sites -quiet $site]] [sibling_used $site $bel] $obp \
                                 [regsub {^.*/} $pin ""] [regsub {^.*/} [bel_pin_of $pin] ""] \
                                 [expr {$pcell eq "" ? "" : [prop REF_NAME $pcell]}] [regsub {^.*/} $ppin ""] \
                                 [expr {$pcell eq "" ? "" : [expr {[prop LOC $pcell] eq $site}]}] $ifo \
                                 $ofo [_csv_escape $osp] [_csv_escape $orh] \
                                 [expr {$ncell eq "" ? "" : [prop REF_NAME $ncell]}] [regsub {^.*/} $npin ""] \
                                 [expr {$ncell eq "" ? "" : [expr {[prop LOC $ncell] eq $site}]}]]
                    foreach v [arc_values $cell $pin $opin] { lappend row $v }
                    set r [expr {[dict exists $rep $cell] ? [dict get $rep $cell] : {"" "" ""}}]
                    lappend row [lindex $r 1] [lindex $r 2] $order_ok
                    puts $csv [join $row ,]
                    incr n
                }
                incr i
            }
            flush $csv
            log "  exported $n LUT arcs of $i paths"
            ev unit_end unit "$p/$name" part $p design $name status ok arcs $n runtime_s [expr {[clock seconds] - $t0}]
        } err]} {
            log "  ERROR $name: $err"
            ev unit_end unit "$p/$name" part $p design $name status error runtime_s [expr {[clock seconds] - $t0}] message $err
        }
    }
}
close $csv
log "done"
log_close
