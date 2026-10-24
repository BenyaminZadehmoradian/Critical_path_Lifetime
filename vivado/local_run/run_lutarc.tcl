# Study "lutarc": controlled experiment on Vivado's LUT arc delay (the 0.30 ns class).
#
# Question: on the critical paths of run 6 and the workload studies, Vivado books 26-31 % of the
# 7-series LUT arcs at ~0.30 ns instead of 0.124 ns, and no netlist property explained it
# (paper, limitations; book ch. 24, item 4). On UltraScale+ the arc delay follows the physical
# LUT input (A1 slowest ... A6 fastest; analyze_activity.py Q4b). Here every factor that could
# set the booked delay is fixed by hand and varied one at a time:
#   kind   L6   LUT6 (6 inputs) alone on <X>6LUT, LOCK_PINS I0:A1 .. I5:A6
#          L6R  the same with the reversed lock I0:A6 .. I5:A1 (logical vs physical pin)
#          L5   LUT5 alone on <X>6LUT, I0:A1 .. I4:A5 (A6 unused)
#          L5S  LUT5 on <X>6LUT plus a LUT2 on <X>5LUT of the same site sharing A1, A2
#               (fractured LUT site: both outputs used, A6 tied high by Vivado)
#          S5   LUT5 on <X>5LUT plus a LUT2 on <X>6LUT sharing A1, A2 (the 5LUT side)
#   site type SLICEL / SLICEM;  LUT letter A / D
# Each case sits in its own slice, its inputs come from dedicated flip-flops and its output
# goes to a flip-flop (all DONT_TOUCH), so every arc is the timing arc of one known cell.
# Per LUT input: the timing-arc properties DELAY_{SLOW,FAST}_MAX_{RISE,FALL} (UG912
# timing_arc; get_timing_arcs, UG835) and the LUT delay printed by report_timing on the worst
# path through that input (the number the earlier studies classified), plus the BEL, site and
# BEL pin Vivado actually used (constraint check).
#
# Usage (through start_run.py):  -tclargs <tier> <out_dir> [parts...]
#   tier quick: kind L6 and L5S, SLICEL, letter A, first part only; full: everything.
#   tier grid (lutarc-2): a LUT6 (XOR of six flip-flops) on about GRID_N slices spread over the
#     whole die, alternately with LOCK_PINS I0:A1..I5:A6 (L6) and with no pin lock (L6N, the
#     router chooses the physical pins, as in a normal design). Question: lutctx-1 found that the
#     0.30 ns arcs are a property of the LUT instance (timing-arc property = report value), not
#     selected by INIT, pin, sibling or output, but concentrated in some regions; every isolated
#     LUT of lutarc-1 had LOCK_PINS. Here location and pin lock are varied over the die.
# Default parts: xc7a35tcpg236-1 xczu3eg-sbva484-1-i.
# Outputs: lutarc.csv (one row per LUT input), lutarc_<part>.v, run_info.txt, events.jsonl

set here [file dirname [file normalize [info script]]]
source [file join $here .. export_timing_paths.tcl]

set tier    [expr {[llength $argv] > 0 ? [lindex $argv 0] : "quick"}]
set out_dir [expr {[llength $argv] > 1 ? [lindex $argv 1] : [file join $here lutarc]}]
set parts   [expr {[llength $argv] > 2 ? [lrange $argv 2 end] : {xc7a35tcpg236-1 xczu3eg-sbva484-1-i}}]
file mkdir $out_dir

source [file join $here lib_log.tcl]
log_open $out_dir
if {[catch {log "vivado_version: [version -short]"}]} { log "vivado_version: unknown" }
log "tier: $tier"
log "parts: $parts"
log "script_version: lutarc-3"
ev driver_start script [file tail [info script]] script_version lutarc-3 tier $tier parts $parts

# a part argument with '*' is a pattern (study S9: every speed grade / VCCINT option of a device)
set _exp {}
foreach p $parts {
    if {[string first "*" $p] >= 0} { foreach q [lsort [get_parts -quiet $p]] { lappend _exp $q } } else { lappend _exp $p }
}
set parts $_exp
if {![llength $parts]} { error "no installed part matches the part arguments" }
log "parts (expanded): $parts"
set part [lindex $parts 0]
source [file join $here lib.tcl]
source [file join $here lib_paths.tcl]

set PERIOD 10.0
set KINDS   [expr {$tier eq "full" ? {L6 L6R L5 L5S S5} : ($tier eq "grid" ? {L6 L6N} : {L6 L5S})}]
set GRID_N 800
set STYPES  [expr {$tier eq "full" ? {SLICEL SLICEM} : {SLICEL}}]
set LETTERS [expr {$tier eq "full" ? {A D} : {A}}]
if {$tier ni {full grid}} { set parts [lrange $parts 0 0] }
set ARC_PROPS {DELAY_SLOW_MAX_RISE DELAY_SLOW_MAX_FALL DELAY_FAST_MAX_RISE DELAY_FAST_MAX_FALL}

# kind -> {cell ref, number of inputs, BEL suffix of the cell, lock, sibling (0/1)}
set KIND_DEF {
    L6  {LUT6 6 6LUT {I0:A1 I1:A2 I2:A3 I3:A4 I4:A5 I5:A6} 0}
    L6R {LUT6 6 6LUT {I0:A6 I1:A5 I2:A4 I3:A3 I4:A2 I5:A1} 0}
    L6N {LUT6 6 6LUT {} 0}
    L5  {LUT5 5 6LUT {I0:A1 I1:A2 I2:A3 I3:A4 I4:A5} 0}
    L5S {LUT5 5 6LUT {I0:A1 I1:A2 I2:A3 I3:A4 I4:A5} 1}
    S5  {LUT5 5 5LUT {I0:A1 I1:A2 I2:A3 I3:A4 I4:A5} 1}
}
set INIT {LUT6 64'h6996966996696996 LUT5 32'h96696996 LUT2 4'h6}

# one case per slice: name kind stype letter site
proc plan_cases {sites_by_type} {
    global KINDS STYPES LETTERS
    set cases {}
    set used [dict create]
    foreach st $STYPES {
        set pool [dict get $sites_by_type $st]
        # take sites from the middle of the device, away from its edges
        set i [expr {[llength $pool] / 2}]
        foreach k $KINDS {
            foreach l $LETTERS {
                set s [lindex $pool $i]
                incr i
                lappend cases [list "${k}_${st}_${l}" $k $st $l $s]
            }
        }
    }
    return $cases
}

# tier grid: every k-th slice of the device in (X, Y) order, kinds alternating
proc plan_grid {sites_by_type} {
    global GRID_N KINDS
    set all [concat [dict get $sites_by_type SLICEL] [dict get $sites_by_type SLICEM]]
    set keyed {}
    foreach s $all { if {[regexp {^SLICE_X(\d+)Y(\d+)$} $s -> x y]} { lappend keyed [list [format %05d%05d $x $y] $s] } }
    set keyed [lsort -index 0 $keyed]
    set k [expr {max(1, [llength $keyed] / $GRID_N)}]
    set cases {}
    set i 0
    for {set j 0} {$j < [llength $keyed]} {incr j $k} {
        set s [lindex $keyed $j 1]
        set kind [lindex $KINDS [expr {$i % [llength $KINDS]}]]
        set st [expr {[lsearch -exact [dict get $sites_by_type SLICEM] $s] >= 0 ? "SLICEM" : "SLICEL"}]
        regexp {^SLICE_(X\d+Y\d+)$} $s -> xy
        lappend cases [list "${kind}_$xy" $kind $st A $s]
        incr i
    }
    return $cases
}

proc gen_top {file cases} {
    global KIND_DEF INIT
    set fh [open $file w]
    puts $fh "// generated by run_lutarc.tcl: one LUT case per slice (inputs and output on flip-flops)"
    puts $fh "`timescale 1ns / 1ps"
    puts $fh "module lutarc_top (input wire clk, input wire d, output wire \[[expr {[llength $cases] - 1}]:0\] q, output wire \[[expr {[llength $cases] - 1}]:0\] qs);"
    set i 0
    foreach c $cases {
        lassign $c name kind st letter site
        lassign [dict get $KIND_DEF $kind] ref n bel lock sib
        puts $fh "    wire \[5:0\] s_$name; wire o_$name, os_$name;"
        for {set k 0} {$k < $n} {incr k} {
            puts $fh "    (* dont_touch = \"yes\" *) FDRE #(.INIT(1'b0)) src_${name}_$k (.C(clk), .CE(1'b1), .R(1'b0), .D(d), .Q(s_$name\[$k\]));"
        }
        set ins {}
        for {set k 0} {$k < $n} {incr k} { lappend ins ".I$k\(s_$name\[$k\])" }
        puts $fh "    (* dont_touch = \"yes\" *) $ref #(.INIT([dict get $INIT $ref])) lut_$name ([join $ins ", "], .O(o_$name));"
        puts $fh "    (* dont_touch = \"yes\" *) FDRE #(.INIT(1'b0)) dst_$name (.C(clk), .CE(1'b1), .R(1'b0), .D(o_$name), .Q(q\[$i\]));"
        if {$sib} {
            puts $fh "    (* dont_touch = \"yes\" *) LUT2 #(.INIT([dict get $INIT LUT2])) sib_$name (.I0(s_$name\[0\]), .I1(s_$name\[1\]), .O(os_$name));"
            puts $fh "    (* dont_touch = \"yes\" *) FDRE #(.INIT(1'b0)) dsts_$name (.C(clk), .CE(1'b1), .R(1'b0), .D(os_$name), .Q(qs\[$i\]));"
        } else {
            puts $fh "    assign qs\[$i\] = 1'b0;"
        }
        incr i
    }
    puts $fh "endmodule"
    close $fh
}

proc arc_props {cell inpin} {
    global ARC_PROPS
    set arc ""
    catch {set arc [lindex [get_timing_arcs -from [get_pins $cell/$inpin] -to [get_pins $cell/O]] 0]}
    set out {}
    foreach p $ARC_PROPS {
        set v ""
        if {$arc ne ""} { catch {set v [get_property $p $arc]} }
        lappend out $v
    }
    return $out
}

# LUT delay on the worst setup path through <cell>/<inpin>, as report_timing prints it
# (7 series "LUT6 (Prop_lut6_I2_O)  0.124", UltraScale+ "(Prop_A6LUT_SLICEL_I2_O)" + next line)
proc report_arc {cell inpin} {
    set txt ""
    if {[catch {
        set p [get_timing_paths -setup -max_paths 1 -nworst 1 -through [get_pins $cell/$inpin]]
        set txt [report_timing -of_objects $p -return_string]
    }]} { return [list "" ""] }
    if {[regexp "\\((Prop_\[^)\]*_${inpin}_O\[56\]?)\\)\\s+(\[0-9.\]+)" $txt -> arcname d]} { return [list $arcname $d] }
    return [list "" ""]
}

proc sibling_used {site bel} {
    if {![regexp {^([A-H])([56])LUT$} $bel -> x d]} { return "?" }
    set other "${site}/${x}[expr {$d == 6 ? 5 : 6}]LUT"
    if {[catch {set c [get_cells -quiet -of_objects [get_bels -quiet $other]]}]} { return "?" }
    return [expr {[llength $c] > 0 ? 1 : 0}]
}

set csv [open [file join $out_dir lutarc.csv] w]
puts $csv [join {part case kind site_type letter site_req site bel_req bel lock cell ref logical_pin bel_pin
                 sibling_used slow_max_rise_ns slow_max_fall_ns fast_max_rise_ns fast_max_fall_ns report_arc report_delay_ns
                 in_route} ,]

ev plan phase parts units [llength $parts]
foreach p $parts {
    if {![part_ok $p]} { continue }
    set part $p
    log "part $p"
    ev unit_start unit $p part $p
    set t0 [clock seconds]
    if {[catch {
        # site list (needs an open design)
        fresh
        set vtmp [file join $out_dir "lutarc_probe.v"]
        set fh [open $vtmp w]; puts $fh "module lutarc_probe (input wire a, output wire o); assign o = ~a; endmodule"; close $fh
        read_verilog $vtmp
        synth_design -top lutarc_probe -part $part -mode out_of_context
        set by [dict create SLICEL {} SLICEM {}]
        foreach s [get_sites -filter {SITE_TYPE == SLICEL || SITE_TYPE == SLICEM}] {
            dict lappend by [get_property SITE_TYPE $s] $s
        }
        foreach st {SLICEL SLICEM} { dict set by $st [lsort -dictionary [dict get $by $st]] }
        set cases [expr {$tier eq "grid" ? [plan_grid $by] : [plan_cases $by]}]
        log "  cases: [llength $cases]"
        set vfile [file join $out_dir "lutarc_$p.v"]
        gen_top $vfile $cases

        fresh
        read_verilog $vfile
        synth_design -top lutarc_top -part $part -mode out_of_context -flatten_hierarchy none
        create_clock -name clk -period $PERIOD [get_ports clk]
        foreach c $cases {
            lassign $c name kind st letter site
            lassign [dict get $KIND_DEF $kind] ref n bel lock sib
            set cell [get_cells lut_$name]
            if {$lock ne ""} { set_property LOCK_PINS $lock $cell }
            set_property BEL "${letter}${bel}" $cell
            set_property LOC $site $cell
            if {$sib} {
                set other [expr {$bel eq "6LUT" ? "5LUT" : "6LUT"}]
                set sc [get_cells sib_$name]
                set_property LOCK_PINS {I0:A1 I1:A2} $sc
                set_property BEL "${letter}${other}" $sc
                set_property LOC $site $sc
            }
        }
        place_design
        route_design
        set nrow 0
        set nbad 0
        foreach c $cases {
            lassign $c name kind st letter site
            lassign [dict get $KIND_DEF $kind] ref n bel lock sib
            set cell [get_cells lut_$name]
            set loc ""; set gbel ""
            catch {set loc [get_property LOC $cell]}
            catch {set gbel [get_property BEL $cell]}
            regsub {^.*[/.]} $gbel "" gbel
            if {$loc ne $site || $gbel ne "${letter}${bel}"} { incr nbad }
            set sb [sibling_used $loc $gbel]
            for {set k 0} {$k < $n} {incr k} {
                set pin [get_pins lut_$name/I$k]
                set bp [regsub {^.*/} [bel_pin_of $pin] ""]
                set row [list $p $name $kind $st $letter $site $loc "${letter}${bel}" $gbel [_csv_escape $lock] lut_$name $ref I$k $bp $sb]
                foreach v [arc_props lut_$name I$k] { lappend row $v }
                foreach v [report_arc lut_$name I$k] { lappend row $v }
                # routing of the input net (ROUTE property, UG912): the last nodes reach this pin
                set rt ""
                catch {set rt [string trim [regsub -all {\s+} [get_property ROUTE [get_nets -quiet -of_objects $pin]] " "]]}
                lappend row [_csv_escape $rt]
                puts $csv [join $row ,]
                incr nrow
            }
            if {$sib} {
                set other [expr {$bel eq "6LUT" ? "5LUT" : "6LUT"}]
                set sc [get_cells sib_$name]
                set sloc ""; set sbel ""
                catch {set sloc [get_property LOC $sc]}
                catch {set sbel [get_property BEL $sc]}
                regsub {^.*[/.]} $sbel "" sbel
                for {set k 0} {$k < 2} {incr k} {
                    set pin [get_pins sib_$name/I$k]
                    set bp [regsub {^.*/} [bel_pin_of $pin] ""]
                    set row [list $p "${name}_sib" "${kind}_sib" $st $letter $site $sloc "${letter}${other}" $sbel "I0:A1 I1:A2" sib_$name LUT2 I$k $bp [sibling_used $sloc $sbel]]
                    foreach v [arc_props sib_$name I$k] { lappend row $v }
                    foreach v [report_arc sib_$name I$k] { lappend row $v }
                    lappend row ""
                    puts $csv [join $row ,]
                    incr nrow
                }
            }
        }
        flush $csv
        if {$nbad > 0} { log "  WARNING $nbad cases not placed on the requested site/BEL (see lutarc.csv)" }
        log "  exported $nrow arcs"
        ev unit_end unit $p part $p status ok arcs $nrow misplaced $nbad runtime_s [expr {[clock seconds] - $t0}]
    } err]} {
        log "  ERROR part $p: $err"
        ev unit_end unit $p part $p status error runtime_s [expr {[clock seconds] - $t0}] message $err
    }
}
close $csv
log "done"
log_close
