# Run 6: switching activity and LUT arc classes of the critical paths (Vivado + xsim only).
#
# Why (docs/IDEA_AUDIT_2026-10.md, findings A3, A5, A7):
#  * The margins of the paper use the STATIC-stress (DC0/DC1) drift, i.e. every node of the
#    path is assumed to sit at a constant logic level for the whole mission. Whether the
#    nodes of real critical paths are static, and how often they toggle (HCI), has never
#    been measured here. A post-implementation functional simulation of each design under
#    its own testbench gives, per net of the 100 worst paths, the static probability and
#    the signal rate (SAIF -> read_saif), with the user's Vivado tools only.
#  * Run 4 showed that 30 % of the LUT arcs on critical paths are booked at ~0.30 ns
#    (0.124 ns otherwise) independently of the pin. This run records, for every LUT on the
#    reported paths, its BEL, whether the sibling LUT of the same site is used (fractured
#    LUT6), the physical input pin and the arc delay/edge, to identify that class.
#
# Usage (repository root, Vivado + xsim on the PATH), through start_run.py:
#   python3 vivado/local_run/start_run.py activity --tier quick|full --purpose "..."
#   tier quick -> aes only;  full -> picorv32, aes, sha256
#   tier workload (activity-9, activity-12: own xsim.dir per simulation) -> the three designs, each implemented once and simulated under
#     three workloads (random = the run-6 workload, constant, idle; see tb/tb_bus_activity.v and
#     tb/make_picorv32_firmware.py). Rows and sim dirs are labelled <design>.<workload>.
#   tier timing (activity-12) -> the three designs, each implemented once and simulated with the
#     run-6 workload twice: functional netlist (write_verilog -mode funcsim, zero delay) and
#     timing netlist with the slow-corner SDF (write_verilog -mode timesim -sdf_anno, write_sdf;
#     xelab -maxdelay and the transport/pulse options of Vivado's own post-implementation timing
#     simulation, UG900), so that glitches reach the SAIF. Labels <design>.func / <design>.timing.
#     Both run at the implemented period, or at period - WNS when WNS < 0 (no timing violation).
#   tier spread (activity-13, review 2026-10-28 SYNTHESIS item 1) -> the six designs, each implemented
#     under the five placer directives of study C7 (UG904 place_design -directive Default, Explore,
#     ExtraTimingOpt, ExtraNetDelay_high, WLDrivenBlockPlacement; two passes as the other tiers) and once
#     more with the Default directive and the period iterated until |WNS| < 2 % of the period (at most
#     four passes; label 'tight'); every implementation simulated with the random workload for 50 us
#     (study S6: converged). Labels <design>.<impl>.random.<part> (part in the label: no collision
#     between the runs of the two parts, cf. the S21 report-name bug). periods.csv records every pass.
#   tier spreadwl (activity-14, review 2026-10-31 V2) -> the implementations of tier spread, rebuilt with
#     the same flow (Vivado is deterministic for the same inputs, version and machine; the random workload
#     is simulated again to show that the S28 implementation is reproduced) and simulated with the idle
#     workload as well; 50 us each. Labels <design>.<impl>.<random|idle>.<part>.
#   tier tightb (activity-14, review 2026-10-31 V3) -> one Default implementation per design whose period
#     is searched for the shortest period that meets timing: P <- P - WNS while WNS >= 0 (stop when
#     WNS < 2 % of P), and after the first failing period a bisection between the shortest met and the
#     longest failed period until the bracket is < 1 % of P; at most TIGHTB_MAX passes. If the last pass is
#     not the shortest met period, that period is implemented once more (deterministic) and used.
#     Simulated with the random and idle workloads (50 us). Labels <design>.tightb.<workload>.<part>.
#   tiers of activity-15 (review 2026-11-18, docs/review_2026-11-18/SIMULATION_PLAN.md):
#   deep (V4-V7, V13) -> eight designs (the six plus serv and xgmii_tx), the five spread implementations,
#     'tight' and 'tightb', random and idle workload (50 us), and the deep export of lib_deep.tcl once per
#     implementation: every endpoint reported for the rising- and the falling-edge end, 10 paths per endpoint,
#     LUT INIT and input nets, parent and segments of every path net. deepq: aes, Default and tightb only
#     (smoke test of the export commands).
#   tightx (V10, V11) -> the 'tightb' implementation of the eight designs with the random and idle workload
#     (functional), the random workload as timing simulation (SDF), and report_power with each functional
#     SAIF at three ambient temperatures (power.csv).
#   clktree (V8) -> the eight designs with the clock through an instantiated global buffer (wrappers
#     designs_clk/ck_<design>.v, still out of context, so that no package pins are needed and the testbench
#     is unchanged apart from the module name), period searched as 'tightb'; random and idle workload; setup
#     and hold reports with expanded clock paths and clk_props.csv (CLOCK_PESSIMISM). Label <design>.ck.<wl>.<part>.
#   dhry (V12) -> picorv32, the seven implementations, running Dhrystone (tb/dhrystone, firmware_dhry.hex,
#     128 KiB memory) for 2000 us. Label picorv32.<impl>.dhry.<part>.
# Part: xc7a35tcpg236-1 (the paper's device). Simulation: write_verilog -mode funcsim of
# the routed design, xvlog/xelab/xsim with the design's testbench (vivado/local_run/tb/),
# SAIF of every net under tb/dut, read_saif on the routed design.
#
# Outputs (out_dir):
#   design_paths.csv   2000 worst setup paths per design (slow corner), as run 5
#   net_activity.csv   every net of the K worst paths: fan-out, type (the activity itself is
#                      read from sim_<design>/activity.saif by analyze_activity.py; Vivado
#                      has no STATIC_PROBABILITY net property, found in the run-6 smoke test)
#   arcs.csv           every LUT cell on the K worst paths: site, BEL, sibling-LUT used,
#                      physical BEL pin of the path input, LUT type
#   reports/des_<design>_Slow.txt    reports of the K worst paths ("#### path <i>")
#   sim_<design>/      netlist, simulation logs, SAIF (kept for inspection)
#   run_info.txt
#
# NOT RUN HERE: tested only against mocked Vivado commands (tests/test_activity.py).

set here [file dirname [file normalize [info script]]]
source [file join $here .. export_timing_paths.tcl]

set tier    [expr {[llength $argv] > 0 ? [lindex $argv 0] : "quick"}]
# <tier>:<design>,<design> restricts the designs (e.g. workload:sha512,chacha,blake2s)
set DESIGN_SEL {}
if {[regexp {^([a-z]+):(.+)$} $tier -> tname dsel]} { set tier $tname; set DESIGN_SEL [split $dsel ,] }
set out_dir [expr {[llength $argv] > 1 ? [lindex $argv 1] : [file join $here activity]}]
set parts   [expr {[llength $argv] > 2 ? [lrange $argv 2 end] : {xc7a35tcpg236-1}}]
file mkdir $out_dir
file mkdir [file join $out_dir reports]

source [file join $here lib_log.tcl]
log_open $out_dir
if {[catch {log "vivado_version: [version -short]"}]} { log "vivado_version: unknown" }
log "tier: $tier"
log "parts: $parts"
log "script_version: activity-16"
ev driver_start script [file tail [info script]] script_version activity-16 tier $tier parts $parts

set part [lindex $parts 0]
source [file join $here lib.tcl]
source [file join $here lib_deep.tcl]
source [file join $here lib_incontext.tcl]
# testbenches of processor cores: they take a FIRMWARE generic instead of WORKLOAD
set CPU_TBS {tb_picorv32_activity tb_serv_activity}

set K_REPORT 100
set P0 10.0
set SIM_US 200         ;# simulated time; the testbenches loop forever (no $finish)
set EXTRA_GENERICS {}  ;# bus testbenches: ACTIVE_PERCENT / KEEPALIVE_N / SEED of the current variant
set TB [file join $here tb]

# ---------------------------------------------------------------- simulation
# Everything that touches the simulator goes through this proc so the tests can mock it.
# Returns the SAIF file path, or "" on failure (logged).
if {[info procs run_xsim] eq ""} {
proc run_xsim {design top tbmod tbfiles simdir period_ns} {
    global SIM_US here WORKLOAD SIMMODE EXTRA_GENERICS
    # All paths absolute: the simulator steps run with the sim dir as working directory (below).
    set simdir [file normalize $simdir]
    set tbfiles [lmap f $tbfiles {file normalize $f}]
    set netlist [file join $simdir netlist.v]
    set sdf [file join $simdir netlist.sdf]
    if {$SIMMODE eq "timing"} {
        # Stimulus 0.4 period after the rising edge (IN_DLY, tb/*.v, 2026-12-12): with the stimulus of the
        # functional runs the unconstrained top-level input paths of the out-of-context implementations violated
        # setup/hold of the input registers (activity-15 tightx; see docs/review_2026-11-18/TIMING_SIM_STIMULUS.md).
        # UG900 post-implementation timing simulation: netlist with $sdf_annotate + SDF of the
        # slow process corner (max delays, the sign-off corner of the aged timing)
        if {[catch {
            write_verilog -mode timesim -sdf_anno true -sdf_file $sdf -force $netlist
            write_sdf -mode timesim -process_corner slow -force $sdf
        } err]} {
            log "  write_verilog/write_sdf (timesim) failed: $err"
            return ""
        }
    } elseif {[catch {write_verilog -mode funcsim -force $netlist} err]} {
        log "  write_verilog failed: $err"
        return ""
    }
    set glbl [file join $::env(XILINX_VIVADO) data verilog src glbl.v]
    set half [format %.3f [expr {$period_ns / 2.0}]]
    # only the picorv32 testbench has a FIRMWARE generic (xelab rejects unknown generics)
    # WORKLOAD "" (tiers quick/full) leaves the commands exactly as in activity-8
    set fwmap {"" firmware.hex random firmware.hex constant firmware_const.hex idle firmware_idle.hex dhry firmware_dhry.hex}
    set fwfile [expr {[dict exists $fwmap $WORKLOAD] ? [dict get $fwmap $WORKLOAD] : "firmware.hex"}]
    set fw [expr {$tbmod in $::CPU_TBS ? [list -generic_top "FIRMWARE=[file normalize [file join $here tb $fwfile]]"] : {}}]
    # Dhrystone needs 128 KiB of memory (MEM_AW = 15 address bits of 32-bit words); the other firmwares keep 16 KiB
    if {$tbmod in $::CPU_TBS && $WORKLOAD eq "dhry"} { lappend fw -generic_top "MEM_AW=15" }
    if {$tbmod ni $::CPU_TBS && $WORKLOAD ne ""} {
        lappend fw -generic_top "WORKLOAD=[dict get $::WL_CODE $WORKLOAD]"
    }
    if {$tbmod ni $::CPU_TBS} { foreach g $EXTRA_GENERICS { lappend fw -generic_top $g } }
    set saif [file join $simdir activity.saif]
    set batch [file join $simdir sim.tcl]
    set fh [open $batch w]
    # Smoke test 3 (2026-10-17): "log_saif [get_objects -r /tb_aes/dut/*]" found no object
    # (Simtcl 6-54) and -onerror quit ended xsim before "run": empty SAIF, DURATION 0.
    # Now: print the scopes xsim sees, try the dut scope, then the whole design, and only
    # call log_saif with a non-empty list.
    puts $fh "open_saif {$saif}"
    puts $fh "catch {puts \"SCOPES_TOP: \[get_scopes /*\]\"}"
    puts $fh "catch {puts \"SCOPES_TB: \[get_scopes /$tbmod/*\]\"}"
    puts $fh "set objs {}"
    puts $fh "if {\[catch {current_scope /$tbmod/dut; set objs \[get_objects -r *\]} e\]} { puts \"TRY1: \$e\" }"
    puts $fh "if {\[llength \$objs\] == 0} { if {\[catch {current_scope /; set objs \[get_objects -r /$tbmod/dut/*\]} e\]} { puts \"TRY2: \$e\" } }"
    puts $fh "if {\[llength \$objs\] == 0} { if {\[catch {current_scope /; set objs \[get_objects -r *\]} e\]} { puts \"TRY3: \$e\" } }"
    puts $fh "catch {current_scope /}"
    puts $fh "puts \"N_OBJECTS: \[llength \$objs\]\""
    puts $fh "if {\[llength \$objs\] > 0} { log_saif \$objs }"
    puts $fh "run $SIM_US us"
    puts $fh "close_saif"
    # exit (Tcl built-in) rather than quit: quit has no entry in xsim's help (audit_commands.py)
    puts $fh "exit"
    close $fh
    if {$SIMMODE eq "timing"} {
        # the options Vivado itself passes to xelab for a post-implementation timing simulation:
        # max delays of the SDF, transport interconnect delays, no pulse rejection (glitches kept)
        set elab [list xelab --timescale 1ns/1ps -debug typical --relax -maxdelay -transport_int_delays \
                      -pulse_r 0 -pulse_int_r 0 -pulse_e 0 -pulse_int_e 0 -L simprims_ver -L secureip \
                      -generic_top "CLK_HALF_PERIOD=$half" -generic_top "IN_DLY=[expr {0.8 * $half}]" {*}$fw \
                      -s act_snap work.$tbmod work.glbl]
    } else {
        set elab [list xelab --timescale 1ns/1ps -debug typical -L unisims_ver -L unimacro_ver -L secureip \
                      -generic_top "CLK_HALF_PERIOD=$half" {*}$fw \
                      -s act_snap work.$tbmod work.glbl]
    }
    set cmds [list \
        [list xvlog --work work $netlist $glbl {*}$tbfiles] \
        $elab \
        [list xsim act_snap -onfinish stop -onerror quit -tclbatch $batch]]
    # xvlog/xelab/xsim keep their library and snapshot in xsim.dir/ of the working directory
    # (UG900). Two studies started from the same directory shared xsim.dir/work and
    # xsim.dir/act_snap; on 2026-10-22 one xsim loaded the other study's snapshot (FATAL_ERROR in
    # a process of the other testbench). Each simulation now runs in its own sim dir.
    set cwd [pwd]
    cd $simdir
    set i 0
    set fail ""
    foreach c $cmds {
        incr i
        set logf [file join $simdir "step${i}_[lindex $c 0].log"]
        set rc [catch {exec -ignorestderr {*}$c < /dev/null > $logf 2>@1} err]
        if {$rc} { set fail "  simulation step [lindex $c 0] failed (see $logf): $err"; break }
    }
    cd $cwd
    if {$fail ne ""} { log $fail; return "" }
    if {![file exists $saif]} { log "  no SAIF written"; return "" }
    # The snapshot xsim ran must be this one: top scope = this testbench with this clock and
    # workload generic (xsim prints overridden generics in the scope name; WORKLOAD=0 is the default).
    set lfh [open [file join $simdir step3_xsim.log] r]; set xlog [read $lfh]; close $lfh
    # xsim prints only generics that differ from the default: at P = 10 ns (half period 5.0, the testbench
    # default) the scope is '/tb_aes' without CLK_HALF_PERIOD (run 20261028T073551Z, aes.tight on xc7a35t)
    set half_default [expr {abs($half - 5.0) < 1e-9}]
    set want [expr {$half_default ? [list "${tbmod}"] : [list "${tbmod}(CLK_HALF_PERIOD="]}]
    if {$WORKLOAD ne "" && $tbmod ni $::CPU_TBS && [dict get $::WL_CODE $WORKLOAD] != 0} {
        lappend want "WORKLOAD=[dict get $::WL_CODE $WORKLOAD]"
    }
    if {$tbmod ni $::CPU_TBS} { foreach g $EXTRA_GENERICS { lappend want $g } }
    if {$tbmod in $::CPU_TBS} { lappend want "$fwfile\"" }
    set top_line ""
    regexp {SCOPES_TOP: (/[^\n]*)} $xlog -> top_line
    foreach w $want {
        if {[string first $w $top_line] < 0} {
            log "  ERROR simulated snapshot is not this one: top scope '$top_line' lacks '$w'"
            return ""
        }
    }
    # xsim prints the generic without trailing zeros (1.550 -> 1.55): compare as numbers
    if {$half_default} {
        if {[regexp {CLK_HALF_PERIOD=([0-9.]+)} $top_line -> got] && abs($got - $half) > 1e-9} {
            log "  ERROR simulated snapshot is not this one: top scope '$top_line', expected CLK_HALF_PERIOD=$half"
            return ""
        }
    } elseif {![regexp {CLK_HALF_PERIOD=([0-9.]+)} $top_line -> got] || abs($got - $half) > 1e-9} {
        log "  ERROR simulated snapshot is not this one: top scope '$top_line', expected CLK_HALF_PERIOD=$half"
        return ""
    }
    if {[string match "*FATAL_ERROR*" $xlog]} { log "  ERROR xsim FATAL_ERROR (see step3_xsim.log)"; return "" }
    if {$SIMMODE eq "timing"} {
        # setup/hold checks of the simprims flip-flops report "Timing violation"; none expected
        set nviol [regexp -all -nocase {timing violation} $xlog]
        log "  timing simulation: $nviol timing-violation messages in step3_xsim.log"
        ev timing_check unit $design violations $nviol
    }
    return $saif
}
}

proc bel_pin_of {pin} {
    if {[catch {set b [get_bel_pins -quiet -of_objects $pin]}] || [llength $b] == 0} { return "?" }
    return [lindex $b 0]
}

# part_ok as in run_resources.tcl
proc part_ok {p} {
    if {[catch {create_project -in_memory -part $p} err]} {
        log "ERROR part $p not available: $err"
        catch {close_project}
        return 0
    }
    catch {close_project}
    return 1
}

proc sibling_lut_used {site bel} {
    # the two LUT BELs of a LUT site are <X>5LUT and <X>6LUT (7 series A-D, UltraScale+ A-H)
    if {![regexp {^([A-H])([56])LUT$} $bel -> x d]} { return "?" }
    set other "${site}/${x}[expr {$d == 6 ? 5 : 6}]LUT"
    if {[catch {set c [get_cells -quiet -of_objects [get_bels -quiet $other]]}]} { return "?" }
    return [expr {[llength $c] > 0 ? 1 : 0}]
}

proc net_type {net} {
    if {[catch {set t [get_property TYPE $net]}] || $t eq ""} { return "?" }
    return $t
}

# ---------------------------------------------------------------- S7/S8: power, vectorless, Tj
# Vectorless first (UG907 "Vectorless Power Analysis": Vivado's default input activity propagated
# through the netlist), then the SAIF of this simulation (read_saif, UG835), each at three ambient
# temperatures (set_operating_conditions -ambient_temp; Tj from Vivado's thermal model, UG907
# "Junction Temperature"). The switching activity Vivado assigns to the nets of the K worst paths is
# written with report_switching_activity for the comparison with the SAIF (analyze_power.py).
set AMBIENTS {25 50 85}
proc power_value {text label} {
    if {[regexp "\\|\\s*${label}\\s*\\|\\s*(\[0-9.\]+)" $text -> v]} { return $v }
    return ""
}
proc power_analysis {label tbmod saif paths} {
    global out_dir K_REPORT AMBIENTS
    set pnets {}
    set i 0
    foreach pth $paths {
        if {$i >= $K_REPORT} { break }
        foreach n [get_nets -quiet -of_objects $pth] { lappend pnets $n }
        incr i
    }
    set pnets [lsort -unique $pnets]
    set pf [open [file join $out_dir power.csv] a]
    foreach mode {vectorless saif} {
        if {$mode eq "saif"} {
            if {$saif eq ""} { log "  power: no SAIF, mode saif skipped"; break }
            # xsim names the top instance "tb_x(CLK_HALF_PERIOD=...)" (escaped), which read_saif
            # cannot match (run-6 smoke test 4): a copy with the plain module name is read instead
            set fh [open $saif r]; set t [read $fh]; close $fh
            regsub {\(INSTANCE\s+([A-Za-z0-9_]+)\\\([^\n]*} $t "(INSTANCE  \\1" t
            set clean [file join [file dirname $saif] activity_plain.saif]
            set fh [open $clean w]; puts -nonewline $fh $t; close $fh
            catch {reset_switching_activity -all}
            if {[catch {set r [read_saif -strip_path "$tbmod/dut" $clean]} err]} {
                log "  read_saif failed: $err"
                break
            }
            log "  read_saif ($label): [string range [regsub -all {\s+} $r { }] 0 300]"
        }
        foreach amb $AMBIENTS {
            if {[catch {set_operating_conditions -ambient_temp $amb} err]} { log "  set_operating_conditions failed: $err" }
            set rf [file join $out_dir reports "power_${label}_${mode}_${amb}C.txt"]
            if {[catch {report_power -file $rf} err]} { log "  report_power failed: $err"; continue }
            set fh [open $rf r]; set t [read $fh]; close $fh
            puts $pf [join [list $label $mode $amb [power_value $t "Total On-Chip Power \\(W\\)"] \
                [power_value $t "Dynamic \\(W\\)"] [power_value $t "Device Static \\(W\\)"] \
                [power_value $t "Junction Temperature \\(C\\)"]] ,]
        }
        set sw [file join $out_dir reports "swact_${label}_${mode}.txt"]
        if {[catch {report_switching_activity -static_probability -signal_rate -file $sw $pnets} err]} {
            log "  report_switching_activity failed: $err"
        }
    }
    close $pf
    log "  power: [llength $pnets] path nets, ambient $AMBIENTS"
}

# ---------------------------------------------------------------- S10: clock tree and hold
# HD.CLK_SRC on the clock port (UG905, out-of-context designs) gives Vivado the clock-buffer site for
# its clock delay/skew estimate. Result of study S10 (2026-10-26): the clock path is still booked as one
# estimated 'net (fo=N, unset)', not as a routed BUFG tree, so clock-tree ageing needs an in-context
# design. Setup and hold reports with the clock paths expanded (report_timing -path_type
# full_clock_expanded) are kept for analyze_clock.py.
proc clock_source_site {} {
    foreach t {BUFGCTRL BUFGCE} {
        set s [lindex [lsort -dictionary [get_sites -quiet -filter "SITE_TYPE == $t"]] 0]
        if {$s ne ""} { return $s }
    }
    return ""
}
proc clock_reports {label part period} {
    global K_REPORT out_dir
    foreach c {Slow Fast} { config_timing_corners -corner $c -delay_type min_max }
    set hf [open [file join $out_dir hold_paths.csv] a]
    foreach {kind opt} {setup -setup hold -hold} {
        set ps [get_timing_paths $opt -max_paths 2000 -nworst 1]
        set rpt ""
        set i 0
        foreach p $ps {
            if {$kind eq "hold"} { puts $hf "$label,$part,$period,$i,[get_property SLACK $p],[get_property CORNER $p]" }
            if {$i < $K_REPORT && [file exists [file join $out_dir clk_props.csv]]} {
                set cpf [open [file join $out_dir clk_props.csv] a]; puts $cpf "$label,$kind,$i,[path_props_row $p]"; close $cpf
            }
            if {$i < $K_REPORT} {
                append rpt "#### path $i\n" [report_timing -of_objects $p -path_type full_clock_expanded -return_string] "\n"
            }
            incr i
        }
        write_text "clk_${kind}_${label}.txt" $rpt
        log "  clock: $kind [llength $ps] paths, worst slack [expr {[llength $ps] ? [get_property SLACK [lindex $ps 0]] : {}}]"
    }
    close $hf
    select_corner Slow
}

# ---------------------------------------------------------------- designs
set D [file join $here designs]
proc vfiles {dir} { return [lsort [glob -nocomplain -directory $dir *.v]] }
# name top tb_module tb_files
set ALL_DESIGNS [list \
    [list aes      aes      tb_aes                [list [file join $TB tb_bus_activity.v]]] \
    [list picorv32 picorv32 tb_picorv32_activity [list [file join $TB tb_picorv32_activity.v]]] \
    [list serv     serv_synth_wrapper tb_serv_activity [list [file join $TB tb_serv_activity.v]]] \
    [list xgmii_tx axis_xgmii_tx_64 tb_xgmii_tx [list [file join $TB tb_axis_activity.v]]] \
    [list sha256   sha256   tb_sha256             [list [file join $TB tb_bus_activity.v]]] \
    [list sha512   sha512   tb_sha512             [list [file join $TB tb_bus_activity.v]]] \
    [list chacha   chacha   tb_chacha             [list [file join $TB tb_bus_activity.v]]] \
    [list blake2s  blake2s  tb_blake2s            [list [file join $TB tb_bus_activity.v]]] \
]
# workload codes of the bus testbenches (tb/tb_bus_activity.v)
set WL_CODE {random 0 constant 1 idle 2 idle_toggle 3 keepalive 4 mix 5}
# Variants per tier: {label-suffix workload sim-mode extra-generics simulated-us}.
# quick/full/workload/timing are unchanged (activity-8 .. -11); the others are studies S3, S4, S6, S11.
set TIER_VARIANTS {
    quick    {{"" "" func {} 200}}
    full     {{"" "" func {} 200}}
    workload {{random random func {} 200} {constant constant func {} 200} {idle idle func {} 200}}
    timing   {{func "" func {} 200} {timing "" timing {} 200}}
    mix      {{random random func {} 200} {mix90 mix func {ACTIVE_PERCENT=90} 200}
              {mix50 mix func {ACTIVE_PERCENT=50} 200} {mix10 mix func {ACTIVE_PERCENT=10} 200}
              {idle idle func {} 200}}
    mitigate {{random random func {} 200} {idle idle func {} 200} {idle_toggle idle_toggle func {} 200}
              {keep64 keepalive func {KEEPALIVE_N=64} 200} {keep1024 keepalive func {KEEPALIVE_N=1024} 200}}
    seeds    {{seed0 random func {} 200} {seed1 random func {SEED=1} 200} {seed2 random func {SEED=2} 200}
              {seed3 random func {SEED=3} 200} {seed4 random func {SEED=4} 200}}
    simlen   {{len50 random func {} 50} {len100 random func {} 100} {len200 random func {} 200}
              {len400 random func {} 400} {len800 random func {} 800}}
    kpaths   {{random random func {} 200}}
    power    {{random random func {} 200}}
    clock    {{random random func {} 200}}
    spread   {{random random func {} 50}}
    spreadwl {{random random func {} 50} {idle idle func {} 50}}
    tightb   {{random random func {} 50} {idle idle func {} 50}}
    deep     {{random random func {} 50} {idle idle func {} 50}}
    deepq    {{random random func {} 50} {idle idle func {} 50}}
    tightx   {{random random func {} 50} {idle idle func {} 50} {timing random timing {} 50}}
    clktree  {{random random func {} 50} {idle idle func {} 50}}
    dhry     {{dhry dhry func {} 2000}}
}
if {![dict exists $TIER_VARIANTS $tier]} { log "ERROR unknown tier $tier"; set tier quick }
set VARIANTS [dict get $TIER_VARIANTS $tier]
# designs per tier: bus-only tiers have no picorv32 (its firmware has no seed, mix or keep-alive)
set dnames [dict get {quick {aes} full {aes picorv32 sha256} workload {aes picorv32 sha256}
                      timing {aes picorv32 sha256} mix {aes sha256} mitigate {aes sha256}
                      seeds {aes sha256} simlen {aes picorv32 sha256} kpaths {aes picorv32 sha256}
                      power {aes picorv32 sha256} clock {aes picorv32 sha256}
                      spread {aes picorv32 sha256 sha512 chacha blake2s}
                      spreadwl {aes picorv32 sha256 sha512 chacha blake2s}
                      tightb {aes picorv32 sha256 sha512 chacha blake2s}
                      deep {aes picorv32 sha256 sha512 chacha blake2s serv xgmii_tx} deepq {aes}
                      tightx {aes picorv32 sha256 sha512 chacha blake2s serv xgmii_tx}
                      clktree {aes picorv32 sha256 sha512 chacha blake2s serv xgmii_tx}
                      dhry {picorv32}} $tier]
if {$DESIGN_SEL ne {}} { set dnames $DESIGN_SEL }
set designs {}
foreach d $ALL_DESIGNS { if {[lindex $d 0] in $dnames} { lappend designs $d } }
if {$tier in {mix mitigate seeds}} {
    set keep {}
    foreach d $designs { if {[lindex $d 0] ne "picorv32"} { lappend keep $d } }
    set designs $keep
}
if {$tier eq "kpaths"} { set K_REPORT 1000 }
# Implementations per design: {tag place-directive mode}; mode 2pass = period P0, then P0 - WNS (all tiers),
# tight = the period iterated until |WNS| < TIGHT_FRAC * period, at most TIGHT_MAX passes.
set TIGHT_FRAC 0.02
set TIGHT_MAX 4
# tightb: bisection search (review 2026-10-31 audit finding 3: 'tight' ended at |WNS| 2.8-9.4 % of P on zu3eg)
set TIGHTB_MAX 10
set TIGHTB_BRACKET 0.01
set SPREAD_IMPLS {{Default Default 2pass} {Explore Explore 2pass} {ExtraTimingOpt ExtraTimingOpt 2pass}
                  {ExtraNetDelay_high ExtraNetDelay_high 2pass} {WLDrivenBlockPlacement WLDrivenBlockPlacement 2pass}
                  {tight Default tight}}
set IMPLS [dict get [dict create tightb {{tightb Default tightb}} tightx {{tightb Default tightb}} \
                         clktree {{ck Default tightb}} deepq {{Default Default 2pass} {tightb Default tightb}} \
                         spread $SPREAD_IMPLS spreadwl $SPREAD_IMPLS \
                         deep [concat $SPREAD_IMPLS {{tightb Default tightb}}] dhry [concat $SPREAD_IMPLS {{tightb Default tightb}}]] \
           [expr {$tier in {tightb tightx clktree deepq spread spreadwl deep dhry} ? $tier : "tightb"}]]
if {$tier ni {tightb tightx clktree deepq spread spreadwl deep dhry}} { set IMPLS {{"" "" 2pass}} }
# tiers whose labels carry the part
set PART_TIERS {spread spreadwl tightb deep deepq tightx clktree dhry}
log "designs: [join [lmap d $designs {lindex $d 0}] { }]"
set WORKLOADS [lmap v $VARIANTS {lindex $v 0}]
# tiers quick/full: one unit per design and plain labels, as in activity-8
set PLAIN_TIER [expr {[llength $VARIANTS] == 1 && [lindex $VARIANTS 0 0] eq ""}]
set WORKLOAD ""
set SIMMODE func
foreach fwf {firmware.hex firmware_const.hex firmware_idle.hex} {
    if {$tier eq "workload" || $fwf eq "firmware.hex"} {
        if {![file exists [file join $TB $fwf]]} { log "ERROR missing tb/$fwf (run tb/make_picorv32_firmware.py)" }
    }
}


set d_fh [open [file join $out_dir design_paths.csv] w]
puts $d_fh "design,part,corner,period_ns,wns_ns,path_index,$EXPORT_TIMING_HEADER"
set a_fh [open [file join $out_dir net_activity.csv] w]
puts $a_fh "design,path_index,net,fanout,type,static_probability,toggle_rate,signal_rate,sim_period_ns,saif"
if {$tier in {power tightx}} { set fh [open [file join $out_dir power.csv] w]; puts $fh "design,mode,ambient_C,total_W,dynamic_W,static_W,tj_C"; close $fh }
if {$tier in {clock clktree}} {
    set fh [open [file join $out_dir hold_paths.csv] w]; puts $fh "design,part,period_ns,path_index,slack_ns,corner"; close $fh
    set fh [open [file join $out_dir clk_props.csv] w]; puts $fh "design,check,path_index,[path_props_header]"; close $fh
}
if {$tier in {deep deepq}} { deep_open }
if {$tier eq "dhry" && ![file exists [file join $TB firmware_dhry.hex]]} { log "ERROR missing tb/firmware_dhry.hex (tb/dhrystone/build.sh)" }
set pf_fh [open [file join $out_dir periods.csv] w]
puts $pf_fh "design,impl,place_directive,part,pass,period_ns,wns_ns,wns_over_period"
set c_fh [open [file join $out_dir arcs.csv] w]
puts $c_fh "design,path_index,cell,ref,site,bel,sibling_lut_used,in_pin,bel_pin"

if {![part_ok $part]} { log "ERROR only part $part requested and not available" }

# tier workload: one unit per design (implementation) plus one per design and workload
set n_units [expr {$PLAIN_TIER ? [llength $designs] : [llength $designs] * (1 + [llength $IMPLS] * [llength $WORKLOADS])}]
ev plan phase designs units $n_units workloads [join $WORKLOADS " "]
foreach d $designs {
    lassign $d name top tbmod tbfiles
    log "design $name part $part"
    ev unit_start unit $name design $name part $part
    set t0 [clock seconds]
    if {[catch {
      foreach impl $IMPLS {
        lassign $impl itag pdir imode
        set period $P0
        set wns 0
        set npass [expr {$imode eq "tight" ? $TIGHT_MAX : $imode eq "tightb" ? $TIGHTB_MAX + 1 : 2}]
        set best_ok ""
        set worst_fail ""
        set final 0
        for {set pass 1} {$pass <= $npass} {incr pass} {
            fresh
            foreach f [vfiles [file join $D $name]] { read_verilog $f }
            set synth_top $top
            if {$tier eq "clktree"} {
                # clock through an instantiated global buffer (designs_clk/ck_<top>.v, same ports as <top>)
                read_verilog [file join $here designs_clk ck_${top}.v]
                set synth_top ck_$top
            }
            synth_design -top $synth_top -part $part -mode out_of_context
            create_clock -name clk -period $period [get_ports clk]
            if {$tier eq "clock"} {
                set bsite [clock_source_site]
                set_property HD.CLK_SRC $bsite [get_ports clk]
                if {$pass == 1} { log "  clock source HD.CLK_SRC $bsite" }
            }
            if {$pdir eq ""} {
                implement
            } else {
                opt_design
                place_design -directive $pdir
                route_design
            }
            set wns [get_property SLACK [get_timing_paths -setup -max_paths 1 -nworst 1]]
            log "  [expr {$itag eq {} ? {} : "$itag "}]pass $pass: period $period ns, WNS $wns ns, slices [used_slices]"
            if {$wns ne ""} {
                ev measured unit $name impl $itag pass $pass period_ns $period wns_ns $wns slices [used_slices]
                puts $pf_fh "$name,$itag,$pdir,$part,$pass,$period,$wns,[format %.4f [expr {$wns / $period}]]"
                flush $pf_fh
            }
            if {$imode eq "tight"} {
                if {$wns eq "" || abs($wns) < $TIGHT_FRAC * $period} { break }
                if {$pass < $npass} { set period [format %.3f [expr {$period - $wns}]] }
            } elseif {$imode eq "tightb"} {
                if {$final || $wns eq ""} { break }
                if {$wns >= 0} {
                    if {$best_ok eq "" || $period < $best_ok} { set best_ok $period }
                } elseif {$worst_fail eq "" || $period > $worst_fail} { set worst_fail $period }
                set done [expr {$wns >= 0 && $wns < $TIGHT_FRAC * $period}]
                if {$best_ok ne "" && $worst_fail ne "" && ($best_ok - $worst_fail) < $TIGHTB_BRACKET * $best_ok} { set done 1 }
                if {$pass >= $TIGHTB_MAX} { set done 1 }
                if {$done} {
                    if {$best_ok eq "" || ($wns >= 0 && $period == $best_ok)} { break }
                    # the shortest met period was an earlier pass: implement it again and use it
                    set period $best_ok
                    set final 1
                    log "  tightb: shortest met period $best_ok ns (longest failed [expr {$worst_fail eq {} ? {none} : $worst_fail}] ns), implemented again"
                } elseif {$worst_fail eq "" || $best_ok eq ""} {
                    # P - WNS, at most halving the period in one step
                    set period [format %.3f [expr {max($period - $wns, $period / 2.0)}]]
                } else {
                    set period [format %.3f [expr {($best_ok + $worst_fail) / 2.0}]]
                }
            } elseif {$pass == 1} { set period [format %.3f [expr {$period - $wns}]] }
        }
        select_corner Slow
        set paths [get_timing_paths -setup -max_paths 2000 -nworst 1]
        if {$tier in {deep deepq}} {
            if {[catch {deep_export "$name.$itag.$part"} derr]} { log "  ERROR deep export ($name.$itag.$part): $derr" }
            select_corner Slow
        }
        if {$tier eq "clktree"} { log "  clock buffers: [clock_buffers]" }
        set first_variant 1
        foreach v $VARIANTS {
          lassign $v wl WORKLOAD SIMMODE EXTRA_GENERICS SIM_US
          set label [expr {$itag eq "" ? $name : "$name.$itag"}]
          if {$wl ne ""} { append label ".$wl" }
          if {$tier in $PART_TIERS} { append label ".$part" }
          # tier timing: no negative slack in the simulation (period - WNS); other tiers as before
          set simp [expr {$tier eq "timing" && $wns < 0 ? [format %.3f [expr {$period - $wns}]] : $period}]
          if {$tier eq "timing"} { log "  simulation clock period $simp ns" }
          set t1 [clock seconds]
          if {$wl ne ""} { log "  workload $wl"; ev unit_start unit $label design $name part $part workload $wl }
          if {[catch {
            set simdir [file join $out_dir sim_$label]
            file mkdir $simdir
            set sim_tbfiles $tbfiles
            if {$tier eq "clktree"} {
                # the testbench instantiates '<top> dut'; the netlist's top module is ck_<top>
                set sim_tbfiles {}
                foreach tf $tbfiles {
                    set tfh [open $tf r]; set ttext [read $tfh]; close $tfh
                    set nsub [regsub -all "\\m${top}(\\s+)dut\\M" $ttext "ck_${top}\\1dut" ttext]
                    set cf [file join $simdir "ck_[file tail $tf]"]
                    set tfh [open $cf w]; puts -nonewline $tfh $ttext; close $tfh
                    lappend sim_tbfiles $cf
                    if {$nsub != 1} { log "  WARNING clktree: $nsub instantiations of '$top dut' replaced in [file tail $tf]" }
                }
            }
            set saif [run_xsim $label $top $tbmod $sim_tbfiles $simdir $simp]
            set have_saif 0
            # a SAIF without any NET section (nothing logged, or DURATION 0) is a failed simulation
            if {$saif ne ""} {
                set sfh [open $saif r]; set stext [read $sfh]; close $sfh
                if {![string match "*(NET*" $stext] || [regexp {\(DURATION\s+0\s*\)} $stext]} {
                    log "  ERROR empty SAIF (no NET / DURATION 0): see [file join $simdir step3_xsim.log]"
                    set saif ""
                }
            }
            # The activity is read from the SAIF by analyze_activity.py, not by Vivado: read_saif is
            # not needed (Vivado has no STATIC_PROBABILITY net property to read back) and fails on
            # xsim's top-scope name "tb_aes(CLK_HALF_PERIOD=...)" (run-6 smoke test 4).
            if {$saif ne "" && [regexp {\(TIMESCALE\s+1\s+ps\)} $stext] && [regexp {\(DURATION\s+([0-9]+)} $stext -> dur]} {
                # simulated time shorter than requested = the testbench stopped ($finish on TRAP)
                if {$dur < 0.99 * $SIM_US * 1e6} {
                    log "  WARNING short simulation: [expr {$dur / 1e6}] us of $SIM_US us (see [file join $simdir step3_xsim.log])"
                }
            }
            if {$saif ne ""} {
                set have_saif 1
                log "  saif ok ([file size $saif] bytes)"
            }
            # histogram of the static probability over every net of the design
            set hist [dict create]
            set nall 0
            foreach n [get_nets -hierarchical] {
                if {[catch {set sp [get_property STATIC_PROBABILITY $n]}] || $sp eq ""} { continue }
                incr nall
                set bin [expr {int(floor(double($sp) * 20.0))}]
                if {$bin > 19} { set bin 19 }
                dict incr hist $bin
            }
            for {set b 0} {$b < 20} {incr b} {
                set cnt [expr {[dict exists $hist $b] ? [dict get $hist $b] : 0}]
                puts $a_fh "$label,ALL,bin$b,$cnt,$nall,[format %.3f [expr {$b / 20.0}]],,,$simp,$have_saif"
            }
            set i 0
            set rpt ""
            foreach pth $paths {
                puts $d_fh "$label,$part,Slow,$period,$wns,$i,[join [timing_path_row $pth] ,]"
                if {$i < $K_REPORT} {
                    append rpt "#### path $i\n" [report_timing -of_objects $pth -return_string] "\n"
                    # nets
                    if {![catch {set nets [get_nets -quiet -of_objects $pth]}]} {
                        foreach n $nets {
                            set fo ""; set sp ""; set tr ""; set sr ""
                            catch {set fo [expr {[get_property FLAT_PIN_COUNT $n] - 1}]}
                            catch {set sp [get_property STATIC_PROBABILITY $n]}
                            catch {set tr [get_property TOGGLE_RATE $n]}
                            catch {set sr [get_property SIGNAL_RATE $n]}
                            puts $a_fh "$label,$i,[_csv_escape $n],$fo,[net_type $n],$sp,$tr,$sr,$simp,$have_saif"
                        }
                    }
                    # LUT cells and the physical pin the path enters through
                    if {![catch {set pins [get_pins -quiet -of_objects $pth]}]} {
                        foreach pin $pins {
                            if {[catch {set dir [get_property DIRECTION $pin]}] || $dir ne "IN"} { continue }
                            set cell [get_cells -quiet -of_objects $pin]
                            if {[llength $cell] == 0} { continue }
                            set ref ""
                            catch {set ref [get_property REF_NAME $cell]}
                            if {![string match "LUT*" $ref]} { continue }
                            set site ""; set bel ""
                            catch {set site [get_property LOC $cell]}
                            catch {set bel [get_property BEL $cell]}
                            regsub {^.*[/.]} $bel "" bel
                            puts $c_fh "$label,$i,[_csv_escape $cell],$ref,$site,$bel,[sibling_lut_used $site $bel],[_csv_escape $pin],[bel_pin_of $pin]"
                        }
                    }
                }
                incr i
            }
            flush $d_fh; flush $a_fh; flush $c_fh
            write_text "des_${label}_Slow.txt" $rpt
            if {$tier eq "power" || ($tier eq "tightx" && $SIMMODE eq "func")} { power_analysis $label $tbmod [expr {$have_saif ? $saif : ""}] $paths }
            if {$tier eq "clock" || ($tier eq "clktree" && $first_variant)} { clock_reports $label $part $period }
            set first_variant 0
            log "  exported [llength $paths] paths, reports for [expr {min($i, $K_REPORT)}], saif=$have_saif"
            if {$wl ne ""} { ev unit_end unit $label design $name part $part workload $wl status ok saif $have_saif runtime_s [expr {[clock seconds] - $t1}] }
          } werr]} {
            if {$wl eq ""} { error $werr }    ;# tiers quick/full: the design unit fails, as in activity-8
            log "  ERROR ($label): $werr"
            ev unit_end unit $label design $name part $part workload $wl status error runtime_s [expr {[clock seconds] - $t1}] message $werr
          }
        }
      }
        catch {select_corner ""}
        # tiers quick/full: one unit per design as in activity-8; tier workload: this closes the
        # design unit (implementation + its workload units, which report their own status)
        if {$PLAIN_TIER} {
            ev unit_end unit $name design $name part $part status ok saif $have_saif runtime_s [expr {[clock seconds] - $t0}]
        } else {
            ev unit_end unit $name design $name part $part status ok phase design runtime_s [expr {[clock seconds] - $t0}]
        }
    } err]} {
        log "  ERROR: $err"
        ev unit_end unit $name design $name part $part status error runtime_s [expr {[clock seconds] - $t0}] message $err
    }
}
close $d_fh
close $a_fh
close $c_fh
close $pf_fh

log "done"
log_close
