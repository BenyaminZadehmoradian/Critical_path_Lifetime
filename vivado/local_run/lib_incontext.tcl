# Shared helpers of the in-context drivers (run_incontext.tcl, run_xdomain.tcl).
# Requires: a `log` proc, write_text (lib.tcl), the globals part and out_dir.

# Clock port on a clock-capable package pin, so that the IBUF -> BUFG route is the dedicated one.
# 7 series: IS_CLK_CAPABLE + IS_GENERAL_PURPOSE matches the MRCC/SRCC pins (run 20261027T133615Z: pin A16,
# PIN_FUNC IO_L12P_T1_MRCC_16). On UltraScale+ (zu3eg) that filter matched nothing in run 20261027T113555Z
# and the route was non-dedicated; the global-clock pins of UltraScale+ carry GC or HDGC in their pin
# function name, so those filters are tried next (not yet confirmed on a run: the log names the filter
# used, and reports/clock_pin_<part>.txt lists every property of the chosen pin for checking).
# Run 20261029T062904Z_xdomain (xdomain-1) chose A3 = IO_L12N_T1U_N11_GC_66, the N side of the pair, and
# place_design stopped with DRC PLIO-9 ("clock source has been LOCed to a N-Type CCIO"): the GC filters
# now require IS_MASTER == 1 (the P side; A3 reports IS_MASTER 0 and DIFF_PAIR_PIN A4).
proc place_clock_pin {{port clk}} {
    global part
    set pin ""
    set used ""
    foreach flt {{IS_CLK_CAPABLE == 1 && IS_GENERAL_PURPOSE == 1}
                 {IS_BONDED == 1 && IS_MASTER == 1 && PIN_FUNC =~ *_GC_*}
                 {IS_BONDED == 1 && IS_MASTER == 1 && PIN_FUNC =~ *HDGC*}
                 {IS_GLOBAL_CLK == 1 && IS_GENERAL_PURPOSE == 1}
                 {IS_CLK_CAPABLE == 1 && BANK_TYPE !~ *PS*}
                 {IS_GLOBAL_CLK == 1}
                 {IS_CLK_CAPABLE == 1}} {
        set pin ""
        catch {set pin [lindex [lsort -dictionary [get_package_pins -quiet -filter $flt]] 0]}
        if {$pin ne ""} { set used $flt; break }
    }
    if {$pin ne "" && ![catch {set_property PACKAGE_PIN $pin [get_ports $port]}]} {
        log "  clock port on clock-capable pin $pin (filter: $used)"
        catch {write_text "clock_pin_${part}.txt" [report_property -return_string [get_package_pins $pin]]}
        return $pin
    }
    log "  WARNING no clock-capable pin found; CLOCK_DEDICATED_ROUTE FALSE"
    catch {set_property CLOCK_DEDICATED_ROUTE FALSE [get_nets -quiet -of_objects [get_pins -quiet -hier -filter {REF_PIN_NAME == O && PARENT_CELL =~ *clk_IBUF*}]]}
    return ""
}

proc clock_buffers {} {
    set n {}
    foreach t {BUFG BUFGCE BUFGCTRL BUFG_PS BUFGCE_DIV} {
        set c [llength [get_cells -quiet -hier -filter "REF_NAME == $t"]]
        if {$c} { lappend n "$t:$c" }
    }
    return [join $n " "]
}

# One CSV row per timing path with the TIMING_PATH properties of UG912 (v2026.1, TIMING_PATH object):
# SLACK, CORNER, DATAPATH_DELAY, SKEW, CLOCK_PESSIMISM (the clock pessimism removal Vivado applied: it is
# computed inside the routed clock tree and cannot be recovered from the reported elements, UG906 "Clock
# Pessimism Removal"), STARTPOINT_CLOCK_DELAY, ENDPOINT_CLOCK_DELAY, REQUIREMENT, UNCERTAINTY.
set PATH_PROPS {SLACK CORNER DATAPATH_DELAY SKEW CLOCK_PESSIMISM STARTPOINT_CLOCK_DELAY ENDPOINT_CLOCK_DELAY REQUIREMENT UNCERTAINTY}
proc path_props_header {} { return [join [lmap p $::PATH_PROPS {string tolower $p}] ,] }
proc path_props_row {p} {
    set v {}
    foreach k $::PATH_PROPS {
        set x ""
        catch {set x [get_property $k $p]}
        lappend v $x
    }
    return [join $v ,]
}
