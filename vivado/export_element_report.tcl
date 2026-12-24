# Inputs of the element model v2 tool (fpga-aging-margin) from an open, routed design.
#
#   source vivado/export_element_report.tcl
#   export_element_report timing.txt lut_pins.csv 2000 10
#
# timing.txt    report_timing text of the worst setup paths (max_paths, nworst per endpoint), slow corner as set in the project
# lut_pins.csv  pin,bel_pin: physical LUT pin (A1..A6) of every LUT input on these paths (needed on 7 series, UG906)
#
# The commands are those of vivado/local_run/lib_deep.tcl (run on Vivado 2025.2.1); this wrapper itself has not been run in Vivado yet.

proc export_element_report {timing_file pins_file {max_paths 2000} {nworst 10}} {
    set paths [get_timing_paths -setup -max_paths $max_paths -nworst $nworst]
    if {[llength $paths] == 0} { error "no setup path" }
    set fh [open $timing_file w]
    foreach p $paths { puts $fh [report_timing -of_objects $p -return_string] }
    close $fh
    set fh [open $pins_file w]
    puts $fh "pin,bel_pin"
    set n 0
    foreach c [lsort -unique [get_cells -quiet -of_objects $paths]] {
        if {![string match "LUT*" [get_property REF_NAME $c]]} { continue }
        foreach pin [get_pins -quiet -of_objects $c -filter {DIRECTION == IN}] {
            set b [get_bel_pins -quiet -of_objects $pin]
            if {[llength $b] == 0} { continue }
            puts $fh "\"$pin\",[lindex $b 0]"
            incr n
        }
    }
    close $fh
    puts "[llength $paths] paths, $n LUT pins"
}
