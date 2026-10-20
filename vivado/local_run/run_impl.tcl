# Study "impl": every implementation setting that is fixed when a design is implemented, one
# at a time around a common baseline, on all eleven designs, plus two ageing guard-band
# strategies. Same outputs as run 5 (pins.csv, reports, ro_paths.csv, design_paths.csv), so
# analyze_resources.py's pin correction applies; analyze_impl.py adds per-condition rho and
# the aged worst slack (K = kappa*rho per path).
#
# Why: rho, the pin-corrected f_path and the aged slack were measured so far at default
# settings only (run 5) or on three designs without pins (run 4). A referee can ask whether
# a synthesis/placement/routing directive, the clock target, the utilisation, the speed or
# temperature grade or the package changes the result. This study answers it per design.
#
# Conditions (dict keys: synth_dir flatten retiming opt_dir place_dir phys_opt route_dir
# period_scale pblock_util grade guard part_index); all at the baseline clock period P
# (pass 1 at 10 ns, P = 10 - WNS) unless period_scale is set:
#   base, syn_perf, syn_area, syn_flat_full, syn_flat_none, syn_retime, opt_explore,
#   pl_explore, pl_timing, pl_spread, pl_altspread, pl_netdelay, phys_aggr, rt_explore,
#   rt_aggr, rt_delaycost, per_090, per_125, per_200, dens_85, dens_60, grade_hot,
#   guard_flat  (set_clock_uncertainty -setup kappa*g*P: the classic flat ageing margin),
#   guard_aware (set_max_delay per endpoint P - g*K_e*d_e for the AWARE_N worst base paths,
#                K_e = kappa*(1 - f_e(1-r))/(1 - f_RO(1-r)) from Vivado's logic/route split,
#                f_RO of this study's dual chain: ageing-aware over-constraint),
#   part_1..part_3 (the other parts given on the command line: speed grade / package / -1L).
# The guard constraints are removed after routing (set_clock_uncertainty 0, reset_path) so
# the exported slack is the true one; analyze_impl.py checks the requirement column.
#
# Usage (through start_run.py):  -tclargs <tier> <out_dir> <main part> [variant parts...]
#   tier quick: picorv32, conditions base/pl_explore/guard_flat/guard_aware; full: all.
# NOT RUN HERE: tested only against mocked Vivado commands (tests/test_campaign.py).

set here [file dirname [file normalize [info script]]]
source [file join $here .. export_timing_paths.tcl]

set tier    [expr {[llength $argv] > 0 ? [lindex $argv 0] : "quick"}]
# "<tier>:<design>,<design>,..." runs only those designs, in that order (used to resume a study
# whose Vivado process died: impl_a35t of the 2026-10 campaign crashed, rc 139, in serv/grade_hot)
set ONLY_DESIGNS {}
if {[regexp {^([a-z]+):(.+)$} $tier -> tier dl]} { set ONLY_DESIGNS [split $dl ,] }
set out_dir [expr {[llength $argv] > 1 ? [lindex $argv 1] : [file join $here impl]}]
set parts   [expr {[llength $argv] > 2 ? [lrange $argv 2 end] : {xc7a35tcpg236-1}}]
file mkdir $out_dir
file mkdir [file join $out_dir reports]
file mkdir [file join $out_dir dcp]

source [file join $here lib_log.tcl]
log_open $out_dir
if {[catch {log "vivado_version: [version -short]"}]} { log "vivado_version: unknown" }
log "tier: $tier"
log "parts: $parts"
log "script_version: impl-7"
ev driver_start script [file tail [info script]] script_version impl-7 tier $tier parts $parts

set part [lindex $parts 0]
source [file join $here lib.tcl]
source [file join $here lib_paths.tcl]

set N_RO 8
set N_MAX 16
set RO_PERIOD 1.0
set P0 10.0
set N_SLOW 1000
set N_FAST 200
set K_REPORT 50
set AWARE_N 300

set CONDS {
    base          {}
    syn_perf      {synth_dir PerformanceOptimized}
    syn_area      {synth_dir AreaOptimized_high}
    syn_flat_full {flatten full}
    syn_flat_none {flatten none}
    syn_retime    {retiming 1}
    opt_explore   {opt_dir Explore}
    pl_explore    {place_dir Explore}
    pl_timing     {place_dir ExtraTimingOpt}
    pl_spread     {place_dir SpreadLogic_high}
    pl_altspread  {place_dir AltSpreadLogic_high}
    pl_netdelay   {place_dir ExtraNetDelay_high}
    phys_aggr     {phys_opt AggressiveExplore}
    rt_explore    {route_dir Explore}
    rt_aggr       {route_dir AggressiveExplore}
    rt_delaycost  {route_dir HigherDelayCost}
    per_090       {period_scale 0.9}
    per_125       {period_scale 1.25}
    per_200       {period_scale 2.0}
    dens_85       {pblock_util 0.85}
    dens_60       {pblock_util 0.60}
    grade_hot     {grade hot}
    guard_flat    {guard flat}
    guard_aware   {guard aware}
    part_1        {part_index 1}
    part_2        {part_index 2}
    part_3        {part_index 3}
}
# tiers: full = every condition and design; guard = base, guard_flat, guard_aware on every
# design (the ageing guard-band comparison alone); quick = picorv32 with four conditions;
# spread = base, guard_flat and guard_aware, each under PLACE_VARIANTS placer directives
# (UG904, place_design -directive), to measure how much one strategy alone scatters when only
# the placer directive changes (impl-7). guard_aware always takes its endpoints and extra
# delays from "base" (Default directive) and re-places that routed netlist with the variant.
set PLACE_VARIANTS {pl_explore Explore pl_timing ExtraTimingOpt pl_netdelay ExtraNetDelay_high pl_wldriven WLDrivenBlockPlacement}
if {$tier eq "spread"} {
    set q {base {} guard_flat {guard flat} guard_aware {guard aware}}
    foreach {tag dir} $PLACE_VARIANTS {
        lappend q base.$tag [list place_dir $dir] guard_flat.$tag [list guard flat place_dir $dir] \
                  guard_aware.$tag [list guard aware place_dir $dir]
    }
    set CONDS $q
} elseif {$tier ne "full"} {
    set keep [expr {$tier eq "guard" ? {base guard_flat guard_aware} : {base pl_explore guard_flat guard_aware}}]
    set q {}
    foreach {n c} $CONDS { if {$n in $keep} { lappend q $n $c } }
    set CONDS $q
}
proc cfg {c key default} { return [expr {[dict exists $c $key] ? [dict get $c $key] : $default}] }
proc needs_synth {c} {
    foreach k {synth_dir flatten retiming part_index} { if {[dict exists $c $k]} { return 1 } }
    return 0
}

set pin_fh [open [file join $out_dir pins.csv] w]
puts $pin_fh "tag,path_index,pin,ref,bel_pin,fanout,nodes,out_site_pin,out_route_head"

# ---------------------------------------------------------------- chains (pin table, f_RO)
set ro_fh [open [file join $out_dir ro_paths.csv] w]
puts $ro_fh "part,corner,style,pin,mode,n_stages,placed_stages,$EXPORT_TIMING_HEADER"
set ro_variants {
    {lut6 1 {A1 A2 A3 A4 A5 A6} {column}}
    {dual 2 {-} {column free}}
    {lut1 0 {-} {column}}
}
set ok_parts {}
foreach p $parts {
    if {![part_ok $p]} { continue }
    lappend ok_parts $p
    set part $p
    set n_ro 0
    foreach v $ro_variants { lassign $v _s _sp pins modes; incr n_ro [expr {[llength $pins] * [llength $modes]}] }
    ev plan phase "ro_chains $p" units $n_ro
    foreach v $ro_variants {
        lassign $v style style_param pins modes
        foreach pin $pins {
            foreach mode $modes {
                set tag "ro_${p}_${style}_${pin}_${mode}"
                log $tag
                ev unit_start unit $tag part $p
                set t0 [clock seconds]
                if {[catch {
                    fresh
                    read_verilog [file join $here ro_chain.v]
                    synth_design -top ro_chain -part $part -generic N_STAGES=$N_RO -generic STYLE=$style_param
                    create_clock -name clk -period $RO_PERIOD [get_ports clk]
                    if {$pin ne "-"} { foreach c [chain_luts] { set_property LOCK_PINS "I0:$pin" $c } }
                    if {![info exists BASES_FOR($p)]} {
                        set BASES_FOR($p) [pick_bases $N_MAX]
                        log "  bases for $p: $BASES_FOR($p)"
                    }
                    set BASES $BASES_FOR($p)
                    set placed [fix_placement $mode]
                    implement
                    foreach corner {Slow Fast} {
                        select_corner $corner
                        set pth [lindex [get_timing_paths -setup -max_paths 1 \
                            -from [get_cells -hierarchical -filter {NAME =~ *launch_ff*}] \
                            -to   [get_cells -hierarchical -filter {NAME =~ *capture_ff*}]] 0]
                        if {$pth eq ""} { log "  no path at $corner"; continue }
                        set row [timing_path_row $pth]
                        puts $ro_fh "$p,$corner,$style,$pin,$mode,$N_RO,$placed,[join $row ,]"
                        write_text "${tag}_${corner}.txt" [report_timing -of_objects $pth -return_string]
                        write_pin_rows $pin_fh "${tag}_${corner}" 0 $pth
                        if {$style eq "dual" && $mode eq "column" && $corner eq "Slow"} {
                            set l [lindex $row end-1]; set r [lindex $row end]
                            if {$l ne "" && $r ne "" && $l + $r > 0} {
                                set FRO($p) [expr {$r / ($l + $r)}]
                                log "  f_RO proxy (dual column, Slow, whole path) $FRO($p)"
                            }
                        }
                    }
                    flush $ro_fh; flush $pin_fh
                    catch {select_corner ""}
                    ev unit_end unit $tag part $p status ok placed $placed runtime_s [expr {[clock seconds] - $t0}]
                } err]} {
                    log "  ERROR: $err"
                    ev unit_end unit $tag part $p status error runtime_s [expr {[clock seconds] - $t0}] message $err
                }
            }
        }
    }
}
close $ro_fh

# ---------------------------------------------------------------- designs
set D [file join $here designs]
proc vfiles {dir {exclude {}}} {
    set out {}
    foreach f [lsort [glob -nocomplain -directory $dir *.v]] {
        if {[lsearch -exact $exclude [file tail $f]] < 0} { lappend out $f }
    }
    return $out
}
set designs [list \
    [list picorv32 picorv32           [vfiles [file join $D picorv32]] {} {} clk {}] \
    [list aes      aes                [vfiles [file join $D aes]]      {} {} clk {}] \
    [list sha256   sha256             [vfiles [file join $D sha256]]   {} {} clk {}] \
    [list sha512   sha512             [vfiles [file join $D sha512]]   {} {} clk {}] \
    [list chacha   chacha             [vfiles [file join $D chacha]]   {} {} clk {}] \
    [list blake2s  blake2s            [vfiles [file join $D blake2s]]  {} {} clk {}] \
    [list fpu_add  double_adder       [vfiles [file join $D fpu_add]]  {} {} clk {}] \
    [list serv     serv_synth_wrapper [vfiles [file join $D serv]]     {} {} clk {}] \
    [list xgmii_tx axis_xgmii_tx_64   [vfiles [file join $D xgmii_tx]] {} {} clk {}] \
    [list biriscv  riscv_core         [vfiles [file join $D biriscv] {biriscv_defs.v}] {} [list [file join $D biriscv]] clk_i {}] \
    [list neorv32  neorv32_top        {} [lsort [glob -nocomplain -directory [file join $D neorv32] *.vhd]] {} clk_i {CLOCK_FREQUENCY=100000000 XBUS_EN=true IO_GPIO_NUM=8}] \
]
if {$tier eq "quick"} { set designs [lrange $designs 0 0] }
if {[llength $ONLY_DESIGNS]} {
    set sel {}
    foreach n $ONLY_DESIGNS {
        set hit [lsearch -inline -index 0 $designs $n]
        if {$hit eq ""} { log "ERROR unknown design $n" } else { lappend sel $hit }
    }
    set designs $sel
    log "designs: $ONLY_DESIGNS"
}

proc do_synth {d p c} {
    lassign $d name top vfs vhds incs clk gens
    foreach f $vfs { read_verilog $f }
    foreach f $vhds { read_vhdl -vhdl2008 -library neorv32 $f }
    set sargs [list -top $top -part $p -mode out_of_context]
    if {[llength $incs]} { lappend sargs -include_dirs $incs }
    foreach g $gens { lappend sargs -generic $g }
    if {[dict exists $c synth_dir]} { lappend sargs -directive [dict get $c synth_dir] }
    if {[dict exists $c flatten]} { lappend sargs -flatten_hierarchy [dict get $c flatten] }
    if {[cfg $c retiming 0]} { lappend sargs -retiming }
    synth_design {*}$sargs
}

proc do_impl {c} {
    opt_design -directive [cfg $c opt_dir Default]
    place_design -directive [cfg $c place_dir Default]
    if {[dict exists $c phys_opt]} { phys_opt_design -directive [dict get $c phys_opt] }
    route_design -directive [cfg $c route_dir Default]
}

proc worst_slack {} {
    set p [lindex [get_timing_paths -setup -max_paths 1 -nworst 1] 0]
    if {$p eq ""} { return "" }
    return [get_property SLACK $p]
}

set d_fh [open [file join $out_dir design_paths.csv] w]
puts $d_fh "design,part,corner,period_ns,wns_ns,path_index,$EXPORT_TIMING_HEADER"
set c_fh [open [file join $out_dir conditions.csv] w]
puts $c_fh "design,condition,part,period_ns,base_period_ns,wns_ns,slices,runtime_s,guard,guard_value_ns,n_guard_constraints,settings"

set main [lindex $ok_parts 0]
if {$main eq ""} { log "ERROR no part available" }
# units of the design phase = designs x conditions whose part is available (same test as below)
set n_cond 0
foreach {cname c} $CONDS {
    set pidx [cfg $c part_index 0]
    if {$pidx < [llength $parts] && [lsearch -exact $ok_parts [lindex $parts $pidx]] >= 0} { incr n_cond }
}
ev plan phase designs units [expr {[llength $designs] * $n_cond}] designs [llength $designs] conditions $n_cond
foreach d $designs {
    if {$main eq ""} { break }
    lassign $d name top vfs vhds incs clk gens
    set dcp [file join $out_dir dcp "${name}_synth.dcp"]
    set rdcp [file join $out_dir dcp "${name}_base_routed.dcp"]
    log "design $name"
    # ---- pass 1: baseline period
    set part $main
    if {[catch {
        fresh
        do_synth $d $main {}
        write_checkpoint -force $dcp
        create_clock -name clk -period $P0 [get_ports $clk]
        do_impl {}
        set w [worst_slack]
        if {$w eq ""} { error "no timed path after implementation (design optimised away?)" }
        set P [format %.3f [expr {$P0 - $w}]]
        set BASE_SLICES [used_slices]
        log "  pass 1: WNS $w at $P0 ns -> baseline period $P ns, slices $BASE_SLICES"
        ev pass1 design $name part $main period0_ns $P0 wns_ns $w period_ns $P slices $BASE_SLICES
    } err]} {
        log "  ERROR pass 1: $err"
        foreach {cname c} $CONDS {
            set pidx [cfg $c part_index 0]
            if {$pidx < [llength $parts] && [lsearch -exact $ok_parts [lindex $parts $pidx]] >= 0} {
                ev unit_end unit "$name/$cname" design $name condition $cname status skipped reason "pass 1 failed"
            }
        }
        continue
    }
    # endpoint name (string) -> extra delay; a dict of plain strings, because appending Vivado
    # objects and numbers to one Tcl list mixes object containers (impl-1 smoke run: 102 of 300
    # entries came back as 'null')
    set AWARE [dict create]
    foreach {cname c} $CONDS {
        set pidx [cfg $c part_index 0]
        if {$pidx >= [llength $parts]} { continue }
        set p [lindex $parts $pidx]
        if {[lsearch -exact $ok_parts $p] < 0} { log "  skip $cname: part $p not available"; continue }
        if {$cname eq "grade_hot"} {
            set gr [expr {[is_usp $p] ? "extended" : "industrial"}]
            dict set c grade $gr
        }
        set part $p
        set tag "${name}@${cname}"
        log "  condition $cname part $p"
        ev unit_start unit "$name/$cname" design $name condition $cname part $p
        set t0 [clock seconds]
        if {[catch {
            catch {close_design}
            catch {close_project}
            set reuse 0
            if {[cfg $c guard none] eq "aware" && [file exists $rdcp]} {
                # impl-2 smoke run: 102 of 300 endpoint names of the routed base design do not
                # exist in the synthesised netlist (cells renamed or replicated by opt/place),
                # so the over-constraint is applied to the base design's own optimised netlist:
                # routed base checkpoint, unrouted and unplaced, then placed and routed again
                open_checkpoint $rdcp
                route_design -unroute
                place_design -unplace
                set reuse 1
            } elseif {[needs_synth $c]} {
                fresh
                do_synth $d $p $c
            } else {
                open_checkpoint $dcp
            }
            set period [format %.3f [expr {$P * [cfg $c period_scale 1.0]}]]
            create_clock -name clk -period $period [get_ports $clk]
            if {[dict exists $c grade]} { set_operating_conditions -grade [dict get $c grade] }
            if {[cfg $c pblock_util 0] > 0} { log "    pblock: [constrain_density_from $BASE_SLICES [cfg $c pblock_util 0]]" }
            set guard [cfg $c guard none]
            set gval ""
            set ngc 0
            if {$guard eq "flat"} {
                set gval [format %.4f [expr {$KAPPA * [ageing_g $p] * $period}]]
                set_clock_uncertainty -setup $gval [get_clocks clk]
                set ngc 1
            } elseif {$guard eq "aware"} {
                if {[dict size $AWARE] == 0} { log "    WARNING no base paths for guard_aware" }
                set tot 0.0
                set nskip 0
                set skipped {}
                dict for {ep extra} $AWARE {
                    set obj [get_pins -quiet $ep]
                    if {[llength $obj] == 0} { set obj [get_ports -quiet $ep] }
                    if {[llength $obj] == 0} { incr nskip; if {[llength $skipped] < 5} { lappend skipped $ep }; continue }
                    if {[catch {set_max_delay [format %.4f [expr {$period - $extra}]] -to $obj} e]} {
                        incr nskip
                    } else { incr ngc; set tot [expr {$tot + $extra}] }
                }
                if {$nskip} { log "    guard_aware: $nskip endpoints not found (skipped), $ngc constrained; e.g. $skipped" } else { log "    guard_aware: all $ngc endpoints constrained (reuse of the routed base netlist: $reuse)" }
                if {$ngc} { set gval [format %.4f [expr {$tot / $ngc}]] }
            }
            if {$reuse} {
                # directives of the condition (Default unless a spread variant sets place_dir)
                place_design -directive [cfg $c place_dir Default]
                route_design -directive [cfg $c route_dir Default]
            } else {
                do_impl $c
            }
            if {$guard eq "flat"} { set_clock_uncertainty -setup 0.0 [get_clocks clk] }
            if {$guard eq "aware"} {
                dict for {ep extra} $AWARE {
                    set obj [get_pins -quiet $ep]
                    if {[llength $obj] == 0} { set obj [get_ports -quiet $ep] }
                    if {[llength $obj]} { catch {reset_path -to $obj} }
                }
            }
            set wns [worst_slack]
            set rt [expr {[clock seconds] - $t0}]
            puts $c_fh [join [list $name $cname $p $period $P $wns [used_slices] $rt $guard $gval $ngc [_csv_escape [string map {" " ";"} $c]]] ,]
            flush $c_fh
            log "    period $period WNS $wns slices [used_slices] ${rt}s"
            ev measured unit "$name/$cname" period_ns $period wns_ns $wns slices [used_slices] runtime_s $rt guard $guard n_guard_constraints $ngc
            foreach corner {Slow Fast} {
                if {[catch {select_corner $corner} err]} { log "    corner select failed: $err"; continue }
                set n [expr {$corner eq "Slow" ? $N_SLOW : $N_FAST}]
                set paths [get_timing_paths -setup -max_paths $n -nworst 1]
                set i 0
                set rpt ""
                foreach pth $paths {
                    set row [timing_path_row $pth]
                    puts $d_fh "$tag,$p,$corner,$period,$wns,$i,[join $row ,]"
                    if {$corner eq "Slow" && $i < $K_REPORT} {
                        append rpt "#### path $i\n" [report_timing -of_objects $pth -return_string] "\n"
                        write_pin_rows $pin_fh "des_${tag}_${p}_${corner}" $i $pth
                    }
                    # ageing-aware over-constraint from the base implementation
                    if {$cname eq "base" && $corner eq "Slow" && $i < $AWARE_N} {
                        set l [lindex $row end-1]; set r [lindex $row end]
                        set dd [get_property DATAPATH_DELAY $pth]
                        set fro [expr {[info exists FRO($p)] ? $FRO($p) : 0.78}]
                        if {$l ne "" && $r ne "" && $l + $r > 0} {
                            set f [expr {$r / ($l + $r)}]
                            set ke [expr {$KAPPA * (1.0 - $f * (1.0 - $R_MID)) / (1.0 - $fro * (1.0 - $R_MID))}]
                            # format %s makes a new plain string: a "[get_property ...]" word is the
                            # Vivado object itself, which prints "null" once the design is closed
                            # (impl-3 guard run: ~100 of 300 keys read back as "null")
                            set epname [format %s [get_property NAME [get_property ENDPOINT_PIN $pth]]]
                            dict set AWARE $epname [expr {[ageing_g $p] * $ke * $dd}]
                        }
                    }
                    incr i
                }
                flush $d_fh; flush $pin_fh
                if {$rpt ne ""} { write_text "des_${tag}_${p}_${corner}.txt" $rpt }
            }
            if {$cname eq "base"} { catch {select_corner ""}; write_checkpoint -force $rdcp }
            catch {select_corner ""}
            ev unit_end unit "$name/$cname" design $name condition $cname part $p status ok runtime_s [expr {[clock seconds] - $t0}]
        } err]} {
            log "    ERROR $cname: $err"
            ev unit_end unit "$name/$cname" design $name condition $cname part $p status error runtime_s [expr {[clock seconds] - $t0}] message $err
        }
    }
    file delete -force $dcp $rdcp
}
close $d_fh
close $c_fh
close $pin_fh
catch {file delete -force [file join $out_dir dcp]}
log "done"
log_close
