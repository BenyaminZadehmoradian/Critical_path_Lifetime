# Export the worst setup timing paths of an open, routed Vivado design to CSV,
# for scripts/lifetime_from_vivado.py.
#
# Usage in the Vivado Tcl console, after opening the routed design:
#   source vivado/export_timing_paths.tcl
#   export_timing_paths paths.csv 100
#
# Property names are those documented for the TIMING_PATH object in AMD UG912
# ("Vivado Design Suite Properties Reference Guide") and for leaf cells
# (PRIMITIVE_SUBGROUP) in UG912/UG953. Delays are in ns, as Vivado reports them.
#
# The logic/route split is parsed from the "Data Path Delay:" line of
# report_timing -of_objects <path> -return_string (both options documented in UG835
# v2022.2, report_timing). The exact text of that line is not documented in UG835/UG906,
# so the regexp is tolerant and leaves the columns empty if it does not match.
# UG906 v2022.2 p.236: on 7 series the variable part of LUT delay is reported as NET
# delay, so route_ns overstates the true routing share.
#
# NOT TESTED HERE: this script has not been run against Vivado in this project
# (no Vivado licence on the build server). Check the first rows of the CSV against
# report_timing for one path before trusting the output.

proc _csv_escape {s} {
    if {[string first "," $s] >= 0 || [string first "\"" $s] >= 0} {
        return "\"[string map {\" \"\"} $s]\""
    }
    return $s
}

set EXPORT_TIMING_HEADER "startpoint,endpoint,group,corner,requirement_ns,datapath_delay_ns,slack_ns,skew_ns,uncertainty_ns,logic_levels,n_lut,n_carry,n_dsp,n_bram,n_clock,n_other,logic_ns,route_ns"

# One CSV row (list of fields) for one timing path object.
proc timing_path_row {p} {
    set counts [dict create LUT 0 CARRY 0 DSP 0 BRAM 0 CLOCK 0 OTHER 0]
    # Cells on the path; fall back to zero counts if the query is not supported.
    if {[catch {set cells [get_cells -of_objects $p]}]} { set cells {} }
    foreach c $cells {
        set grp [get_property PRIMITIVE_GROUP $c]
        set sub [get_property PRIMITIVE_SUBGROUP $c]
        if {$grp eq "CLOCK"} {
            dict incr counts CLOCK
        } elseif {$sub eq "LUT" || $sub eq "CARRY" || $sub eq "DSP" || $sub eq "BRAM"} {
            dict incr counts $sub
        } elseif {$grp ne "REGISTER"} {
            dict incr counts OTHER
        }
    }
    set logic_ns ""
    set route_ns ""
    if {![catch {set rpt [report_timing -of_objects $p -return_string]}]} {
        regexp {Data Path Delay:[^\n]*?logic\s+([0-9.]+)\s*ns[^\n]*?route\s+([0-9.]+)\s*ns} $rpt -> logic_ns route_ns
    }
    return [list \
        [_csv_escape [get_property STARTPOINT_PIN $p]] \
        [_csv_escape [get_property ENDPOINT_PIN $p]] \
        [_csv_escape [get_property GROUP $p]] \
        [get_property CORNER $p] \
        [get_property REQUIREMENT $p] \
        [get_property DATAPATH_DELAY $p] \
        [get_property SLACK $p] \
        [get_property SKEW $p] \
        [get_property UNCERTAINTY $p] \
        [get_property LOGIC_LEVELS $p] \
        [dict get $counts LUT] [dict get $counts CARRY] [dict get $counts DSP] \
        [dict get $counts BRAM] [dict get $counts CLOCK] [dict get $counts OTHER] \
        $logic_ns $route_ns]
}

proc export_timing_paths {out_file {n_paths 100}} {
    global EXPORT_TIMING_HEADER
    set paths [get_timing_paths -setup -max_paths $n_paths -nworst 1]
    set fh [open $out_file w]
    puts $fh $EXPORT_TIMING_HEADER
    foreach p $paths {
        puts $fh [join [timing_path_row $p] ","]
    }
    close $fh
    puts "Wrote [llength $paths] paths to $out_file"
}
