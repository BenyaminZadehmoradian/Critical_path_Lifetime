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
# Tested against Vivado 2025.2.1 (xc7a35t and xczu3eg): every Vivado study of vivado/local_run/ sources this
# file and writes its rows with timing_path_row (run_impl.tcl, run_activity.tcl, ...; studies RUN3-RUN6, S13-S32).
# The unit tests run it against mocked Vivado commands (tests/fixtures/vivado_mock.tcl).
#
# Scope (review 2026-12-13 V3): setup paths only, one path per endpoint (-nworst 1), as lifetime_from_vivado.py
# ages data paths against the setup requirement. Hold, several paths per endpoint and the element-level split of
# model v2 come from the study drivers (vivado/local_run/lib_deep.tcl, run_activity.tcl), not from this script.

proc _csv_escape {s} {
    if {[string first "," $s] >= 0 || [string first "\"" $s] >= 0} {
        return "\"[string map {\" \"\"} $s]\""
    }
    return $s
}

set EXPORT_TIMING_HEADER "startpoint,endpoint,group,corner,requirement_ns,datapath_delay_ns,slack_ns,skew_ns,uncertainty_ns,logic_levels,n_lut,n_carry,n_dsp,n_bram,n_clock,n_other,logic_ns,route_ns"

# Class of a 7-series / UltraScale primitive from its library cell name.
# OTHER collects every primitive whose ageing the RO-based model does not resolve; lifetime_from_vivado.py flags
# such paths. On real paths these are mostly the wide multiplexers MUXF7/MUXF8/MUXF9 and the LUT-based memories
# (distributed RAM RAMD32/RAMD64E/RAMS32/RAMS64E, shift registers SRL16E/SRLC32E) (review 2026-12-13 V2).
# URAM288 is block memory and is counted with BRAM. The column set stays fixed because every study driver writes it.
proc cell_class {ref} {
    switch -regexp -- $ref {
        {^LUT[1-6]}                 { return LUT }
        {^(CARRY4|CARRY8)$}         { return CARRY }
        {^DSP48}                    { return DSP }
        {^(RAMB|FIFO|URAM)}         { return BRAM }
        {^(BUFG|BUFH|BUFR|BUFIO|BUFCE|MMCM|PLL)} { return CLOCK }
        {^(FD|LD)}                  { return REG }
        default                     { return OTHER }
    }
}

# One CSV row (list of fields) for one timing path object.
proc timing_path_row {p} {
    set counts [dict create LUT 0 CARRY 0 DSP 0 BRAM 0 CLOCK 0 OTHER 0]
    # Cells on the path, classified by library cell name (REF_NAME, UG953 primitive
    # names). PRIMITIVE_GROUP values were found not to be the ones assumed in the first
    # version (a real Vivado 2025.2 run classified LUT1/FDRE as OTHER).
    if {[catch {set cells [get_cells -of_objects $p]}]} { set cells {} }
    foreach c $cells {
        dict incr counts [cell_class [get_property REF_NAME $c]]
    }
    dict unset counts REG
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
