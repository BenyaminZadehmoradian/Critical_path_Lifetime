# Deep export of one routed implementation (run_activity.tcl activity-15, tiers deep / deepq; review of
# 2026-11-18, docs/review_2026-11-18/SIMULATION_PLAN.md items V4-V7). Requires log, write_text, _csv_escape,
# bel_pin_of, out_dir. Written once per implementation (the paths do not depend on the workload).
#
#   V4  every exported endpoint is reported (not only the 100 worst), and the DEEP_NW worst paths per endpoint
#       for the worst DEEP_KN paths overall;
#   V5  for every endpoint the worst path that ENDS on a rising and on a falling edge (get_timing_paths
#       -rise_to / -fall_to, UG835); report_timing prints the edge (r/f) at every pin;
#   V6  for every LUT on a reported path: INIT and the net on every input pin (deep_luts.csv);
#   V7  for every net on a reported path: its parent net and all its segments (deep_nets.csv), so that a net
#       that the simulation netlist names differently (distributed-RAM macro pins) can be matched to the SAIF.
#
# Outputs: deep_paths.csv, deep_nets.csv, deep_luts.csv, reports/deep_<set>_<impl>.txt ("#### path <i>").
# Sets: rise, fall, nworst; and 'any' (worst per endpoint, either edge) only if rise or fall could not be
# obtained (the log says which endpoint selection worked).
set DEEP_K  2000      ;# endpoints per set
set DEEP_NW 10        ;# paths per endpoint in set nworst
set DEEP_KN 2000      ;# paths in set nworst

proc deep_open {} {
    global out_dir
    foreach {f h} {deep_paths.csv "impl,set,path_index,slack_ns,requirement_ns,datapath_delay_ns,skew_ns,startpoint,endpoint"
                   deep_nets.csv  "impl,net,parent,segments,fanout,type,driver_pin,driver_ref"
                   deep_luts.csv  "impl,cell,ref,init,site,bel,inputs,output_net"} {
        set fh [open [file join $out_dir $f] w]; puts $fh $h; close $fh
    }
}

proc _dp {p name} { set v ""; catch {set v [get_property $name $p]}; return $v }

# data pins of the sequential cells: the endpoint selection of -rise_to / -fall_to
proc deep_endpoints {} {
    set e {}
    if {![catch {set e [all_registers -data_pins]}] && [llength $e] > 0} { return [list $e "all_registers -data_pins"] }
    set flt {DIRECTION == IN && IS_LEAF == 1 && (REF_PIN_NAME == D || REF_PIN_NAME =~ DI* || REF_PIN_NAME =~ D\[*)}
    if {![catch {set e [get_pins -quiet -hier -filter $flt]}] && [llength $e] > 0} { return [list $e "get_pins D / DI*"] }
    return [list {} none]
}

proc deep_export {impl} {
    global out_dir DEEP_K DEEP_NW DEEP_KN
    set t0 [clock seconds]
    lassign [deep_endpoints] eps how
    set sets {}
    set ok 1
    foreach {tag opt} {rise -rise_to fall -fall_to} {
        set ps {}
        if {[llength $eps] == 0 || [catch {set ps [get_timing_paths -setup -max_paths $DEEP_K -nworst 1 $opt $eps]} err] || [llength $ps] == 0} {
            log "  deep: set $tag not available ([expr {[info exists err] ? $err : {no endpoints}}])"
            set ok 0
        } else {
            lappend sets $tag $ps
        }
    }
    if {!$ok} {
        lappend sets any [get_timing_paths -setup -max_paths $DEEP_K -nworst 1]
    }
    if {[catch {lappend sets nworst [get_timing_paths -setup -max_paths $DEEP_KN -nworst $DEEP_NW]} err]} {
        log "  deep: set nworst failed: $err"
    }
    set pf [open [file join $out_dir deep_paths.csv] a]
    set allp {}
    set counts {}
    foreach {tag ps} $sets {
        set rpt ""
        set i 0
        foreach p $ps {
            puts $pf "$impl,$tag,$i,[_dp $p SLACK],[_dp $p REQUIREMENT],[_dp $p DATAPATH_DELAY],[_dp $p SKEW],[_csv_escape [_dp $p STARTPOINT_PIN]],[_csv_escape [_dp $p ENDPOINT_PIN]]"
            append rpt "#### path $i\n" [report_timing -of_objects $p -return_string] "\n"
            lappend allp $p
            incr i
        }
        write_text "deep_${tag}_${impl}.txt" $rpt
        lappend counts "$tag $i"
    }
    close $pf
    # nets of all reported paths: parent and segments
    set nets {}
    catch {set nets [lsort -unique [get_nets -quiet -of_objects $allp]]}
    set nf [open [file join $out_dir deep_nets.csv] a]
    foreach n $nets {
        set par [_dp $n PARENT]
        set segs {}
        catch {set segs [get_nets -quiet -segments $n]}
        set fo ""
        catch {set fo [expr {[get_property FLAT_PIN_COUNT $n] - 1}]}
        set drv ""
        set dref ""
        catch {
            set drv [lindex [get_pins -quiet -leaf -of_objects $n -filter {DIRECTION == OUT}] 0]
            if {$drv ne ""} { set dref [get_property REF_NAME [get_cells -quiet -of_objects $drv]] }
        }
        puts $nf "$impl,[_csv_escape $n],[_csv_escape $par],[_csv_escape [join $segs |]],$fo,[_dp $n TYPE],[_csv_escape $drv],$dref"
    }
    close $nf
    # LUT cells of all reported paths: INIT and the net on every input pin
    set cells {}
    catch {set cells [lsort -unique [get_cells -quiet -of_objects $allp]]}
    set lf [open [file join $out_dir deep_luts.csv] a]
    set nl 0
    foreach c $cells {
        set ref [_dp $c REF_NAME]
        if {![string match "LUT*" $ref]} { continue }
        set ins {}
        set outn ""
        foreach pin [lsort -dictionary [get_pins -quiet -of_objects $c]] {
            set pn [_dp $pin REF_PIN_NAME]
            set net [get_nets -quiet -of_objects $pin]
            if {[_dp $pin DIRECTION] eq "IN"} {
                lappend ins "$pn=$net@[bel_pin_of $pin]"
            } else {
                set outn $net
            }
        }
        set bel [_dp $c BEL]
        regsub {^.*[/.]} $bel "" bel
        puts $lf "$impl,[_csv_escape $c],$ref,[_dp $c INIT],[_dp $c LOC],$bel,[_csv_escape [join $ins |]],[_csv_escape $outn]"
        incr nl
    }
    close $lf
    log "  deep ($impl): endpoints by '$how'; paths [join $counts {, }]; [llength $nets] nets, $nl LUTs; [expr {[clock seconds] - $t0}] s"
}
