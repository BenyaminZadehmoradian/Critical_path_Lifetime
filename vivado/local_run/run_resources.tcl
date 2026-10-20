# Run 5: resource-level decomposition of oscillator stages and critical paths into LUT
# input pin, LUT cell and routing, after the method of Sobas 2023 (thesis §3.5.2,
# pp.113-118: Vivado BEL pins A1..A6 and routing nodes per RO, Table 3.3).
#
# Why: on 7 series Vivado books the pin-dependent part of the LUT delay as NET delay
# (UG906 v2022.2 p.236); run 4 showed it is 0.39-0.57 ns per stage on pin A1. Knowing the
# physical pin of every LUT input on a path lets the analysis move that part back to the
# LUT (A6-referenced), for the oscillator chains and the design paths alike, so rho no
# longer rests on the biased net share. On UltraScale+ the same measurement shows where
# Vivado books the pin delay, and the 16 nm part is the one Sobas used (ZU3EG, p.58), so
# his published pin delays (Table 3.3, p.118) are a direct check of the extraction.
#
# Usage (repository root, Vivado on the PATH), preferably through start_run.py:
#   vivado -mode batch -nojournal -log <out>/vivado.log -source vivado/local_run/run_resources.tcl \
#          -tclargs <tier> <out_dir> [parts...]
#   tier: quick -> first part only, RO chains + picorv32
#         full  -> every part, RO chains + all designs in designs/
# Default parts: xc7a35tcpg236-1 (28 nm, Coutet) xczu3eg-sbva484-1-i (16 nm, Sobas).
# A part that is not installed is logged as ERROR and skipped.
#
# Outputs (out_dir):
#   ro_paths.csv         one row per chain implementation and corner (path totals)
#   design_paths.csv     2000 worst paths (one per endpoint) per design, part and corner
#   pins.csv             every input pin on every reported path: physical BEL pin,
#                        fan-out of its net, routing nodes of fan-out-1 nets; for LUT cells
#                        the slice output pin and first route node of the LUT output (A5)
#   reports/ro_<part>_<style>_<pin>_<mode>_<corner>.txt        full timing report
#   reports/des_<design>_<part>_<corner>.txt                     reports of the K worst paths,
#                                                                separated by "#### path <i>"
#   run_info.txt
# Corners: Slow and Fast (setup, max delays) for everything, plus SlowMin (hold, min
# delays) for the chains, which is the delay Sobas used from Vivado (regression 1, p.116).
#
# NOT RUN HERE: tested only against mocked Vivado commands (tests/test_resources.py).

set here [file dirname [file normalize [info script]]]
source [file join $here .. export_timing_paths.tcl]

set tier    [expr {[llength $argv] > 0 ? [lindex $argv 0] : "quick"}]
set out_dir [expr {[llength $argv] > 1 ? [lindex $argv 1] : [file join $here resources]}]
set parts   [expr {[llength $argv] > 2 ? [lrange $argv 2 end] : {xc7a35tcpg236-1 xczu3eg-sbva484-1-i}}]
file mkdir $out_dir
file mkdir [file join $out_dir reports]

source [file join $here lib_log.tcl]
log_open $out_dir
if {[catch {log "vivado_version: [version -short]"}]} { log "vivado_version: unknown" }
log "tier: $tier"
log "parts: $parts"
log "script_version: resources-4"
ev driver_start script [file tail [info script]] script_version resources-4 tier $tier parts $parts

set part [lindex $parts 0]
source [file join $here lib.tcl]

set N_RO 8
set N_MAX 16
set RO_PERIOD 1.0
set K_REPORT 100        ;# design paths with a full report and pin rows
set P0 10.0

proc part_ok {p} {
    if {[catch {create_project -in_memory -part $p} err]} {
        log "ERROR part $p not available: $err"
        catch {close_project}
        return 0
    }
    catch {close_project}
    return 1
}

# Hold analysis (min delays) at the slow corner only.
proc select_min_corner {} {
    config_timing_corners -corner Slow -delay_type min
    config_timing_corners -corner Fast -delay_type none
}

proc bel_pin_of {pin} {
    if {[catch {set b [get_bel_pins -quiet -of_objects $pin]}] || [llength $b] == 0} { return "?" }
    return [lindex $b 0]
}

# Slice output used by a LUT cell (run-6 finding A5: the ~0.30 ns LUT arc class is not
# the fractured LUT6, the pin, the LUT size, the fan-out, the load or the edge; remaining
# hypothesis: output through the slice output mux xMUX instead of the direct A/B/C/D pin).
# Returns {site_pin route_head}: the OUT site pin of the cell's output net on the cell's own
# site ("intrasite" if the net never leaves the site), and the first node of the net ROUTE.
proc lut_out_info {cell} {
    set sp "?"
    set rh "?"
    set op ""
    if {[catch {
        foreach q [get_pins -quiet -of_objects $cell -filter {DIRECTION == OUT}] {
            if {[string first "$cell/" $q] == 0 && [get_property DIRECTION $q] eq "OUT"} { set op $q; break }
        }
    }] || $op eq ""} { return [list $sp $rh] }
    if {[catch {set onet [lindex [get_nets -quiet -of_objects $op] 0]}] || $onet eq ""} { return [list $sp $rh] }
    set site ""
    catch {set site [get_property LOC $cell]}
    if {![catch {set sps [get_site_pins -quiet -of_objects $onet]}]} {
        if {[llength $sps] == 0} { set sp "intrasite" }
        foreach s $sps {
            set d ""
            catch {set d [get_property DIRECTION $s]}
            if {$d eq "OUT" && ($site eq "" || [string first "$site/" $s] == 0)} { set sp $s; break }
        }
    }
    if {![catch {set r [get_property ROUTE $onet]}]} {
        set rh [lindex [string trim [string map {"\{" " " "\}" " "} $r]] 0]
        if {$rh eq ""} { set rh "-" }
    }
    return [list $sp $rh]
}

# One row per input pin on the path: physical BEL pin, fan-out, nodes of fan-out-1 nets,
# and for LUT cells the slice output pin / first route node of the LUT output.
proc write_pin_rows {fh tag idx pth} {
    if {[catch {set pins [get_pins -quiet -of_objects $pth]} err]} {
        log "  pins of path failed: $err"
        return
    }
    foreach pin $pins {
        if {[catch {set dir [get_property DIRECTION $pin]}] || $dir ne "IN"} { continue }
        set ref ""
        catch {set ref [get_property REF_NAME [get_cells -quiet -of_objects $pin]]}
        set fo ""
        set nodes ""
        if {![catch {set net [get_nets -quiet -of_objects $pin]}] && [llength $net]} {
            catch {set fo [expr {[get_property FLAT_PIN_COUNT [lindex $net 0]] - 1}]}
            if {$fo eq "1"} {
                catch {set nodes [join [get_nodes -quiet -of_objects [lindex $net 0]] ";"]}
            }
        }
        set osp ""
        set orh ""
        if {[string match "LUT*" $ref]} {
            lassign [lut_out_info [get_cells -quiet -of_objects $pin]] osp orh
        }
        puts $fh [join [list $tag $idx [_csv_escape $pin] $ref [bel_pin_of $pin] $fo $nodes $osp $orh] ,]
    }
}

set pin_fh [open [file join $out_dir pins.csv] w]
puts $pin_fh "tag,path_index,pin,ref,bel_pin,fanout,nodes,out_site_pin,out_route_head"

# ---------------------------------------------------------------- oscillator chains
set ro_fh [open [file join $out_dir ro_paths.csv] w]
puts $ro_fh "part,corner,style,pin,mode,n_stages,placed_stages,$EXPORT_TIMING_HEADER"

set ro_variants {
    {lut1 0 {-}}
    {lut6 1 {A1 A2 A3 A4 A5 A6}}
    {dual 2 {-}}
}
set ro_parts [expr {$tier eq "full" ? $parts : [list [lindex $parts 0]]}]
set ok_parts {}
foreach p $ro_parts {
    if {![part_ok $p]} { continue }
    lappend ok_parts $p
    set part $p
    set n_ro 0
    foreach v $ro_variants { lassign $v _s _sp pins; incr n_ro [expr {[llength $pins] * 3}] }
    ev plan phase "ro_chains $p" units $n_ro
    foreach v $ro_variants {
        lassign $v style style_param pins
        foreach pin $pins {
            foreach mode {column one_per_slice free} {
                set tag "ro_${p}_${style}_${pin}_${mode}"
                log $tag
                ev unit_start unit $tag part $p
                set t0 [clock seconds]
                if {[catch {
                    fresh
                    read_verilog [file join $here ro_chain.v]
                    synth_design -top ro_chain -part $part -generic N_STAGES=$N_RO -generic STYLE=$style_param
                    create_clock -name clk -period $RO_PERIOD [get_ports clk]
                    if {$pin ne "-"} {
                        foreach c [chain_luts] { set_property LOCK_PINS "I0:$pin" $c }
                    }
                    if {![info exists BASES_FOR($p)]} {
                        set BASES_FOR($p) [pick_bases $N_MAX]
                        log "  bases for $p: $BASES_FOR($p)"
                    }
                    set BASES $BASES_FOR($p)
                    set placed [fix_placement $mode]
                    set n_cells [llength [chain_luts]]
                    if {$mode ne "free" && $placed != $n_cells} { log "  ERROR only $placed of $n_cells cells placed" }
                    implement
                    log "  chain sites: [chain_sites]"
                    foreach corner {Slow Fast SlowMin} {
                        if {[catch {
                            if {$corner eq "SlowMin"} { select_min_corner } else { select_corner $corner }
                        } err]} { log "  corner select failed: $err"; continue }
                        set kind [expr {$corner eq "SlowMin" ? "-hold" : "-setup"}]
                        set paths [get_timing_paths $kind -max_paths 1 \
                            -from [get_cells -hierarchical -filter {NAME =~ *launch_ff*}] \
                            -to   [get_cells -hierarchical -filter {NAME =~ *capture_ff*}]]
                        if {[llength $paths] == 0} { log "  no path at corner $corner"; continue }
                        set pth [lindex $paths 0]
                        puts $ro_fh "$p,$corner,$style,$pin,$mode,$N_RO,$placed,[join [timing_path_row $pth] ,]"
                        flush $ro_fh
                        write_text "${tag}_${corner}.txt" [report_timing -of_objects $pth -return_string]
                        write_pin_rows $pin_fh "${tag}_${corner}" 0 $pth
                        flush $pin_fh
                    }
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
# name top {verilog files} {vhdl files} {include dirs} clock_port {generics}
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
if {$tier ne "full"} { set designs [lrange $designs 0 0] }

set d_fh [open [file join $out_dir design_paths.csv] w]
puts $d_fh "design,part,corner,period_ns,wns_ns,path_index,$EXPORT_TIMING_HEADER"

set des_parts [expr {$tier eq "full" ? $ok_parts : [lrange $ok_parts 0 0]}]
ev plan phase designs units [expr {[llength $des_parts] * [llength $designs]}] designs [llength $designs] parts [llength $des_parts]
foreach p $des_parts {
    set part $p
    foreach d $designs {
        lassign $d name top vfs vhds incs clk gens
        log "design $name part $p"
        ev unit_start unit "$name@$p" design $name part $p
        set t0 [clock seconds]
        if {[catch {
            set period $P0
            set wns 0
            foreach pass {1 2} {
                fresh
                foreach f $vfs { read_verilog $f }
                foreach f $vhds { read_vhdl -vhdl2008 -library neorv32 $f }
                set sargs [list -top $top -part $part -mode out_of_context]
                if {[llength $incs]} { lappend sargs -include_dirs $incs }
                foreach g $gens { lappend sargs -generic $g }
                synth_design {*}$sargs
                create_clock -name clk -period $period [get_ports $clk]
                implement
                set wns [get_property SLACK [get_timing_paths -setup -max_paths 1 -nworst 1]]
                log "  pass $pass: period $period ns, WNS $wns ns, slices [used_slices]"
                if {$wns ne ""} { ev measured unit "$name@$p" pass $pass period_ns $period wns_ns $wns slices [used_slices] }
                # no timing path: the design was optimised away (run 5: neorv32 with all
                # interfaces disabled by default generics synthesised to 1 slice)
                if {$wns eq ""} { error "no timed path after implementation (design optimised away?)" }
                if {$pass == 1} { set period [format %.3f [expr {$period - $wns}]] }
            }
            foreach corner {Slow Fast} {
                if {[catch {select_corner $corner} err]} { log "  corner select failed: $err"; continue }
                set paths [get_timing_paths -setup -max_paths 2000 -nworst 1]
                set i 0
                set rpt ""
                foreach pth $paths {
                    puts $d_fh "$name,$p,$corner,$period,$wns,$i,[join [timing_path_row $pth] ,]"
                    if {$i < $K_REPORT} {
                        append rpt "#### path $i\n" [report_timing -of_objects $pth -return_string] "\n"
                        write_pin_rows $pin_fh "des_${name}_${p}_${corner}" $i $pth
                    }
                    incr i
                }
                flush $d_fh
                flush $pin_fh
                write_text "des_${name}_${p}_${corner}.txt" $rpt
                log "  corner $corner: exported [llength $paths] paths, reports for [expr {min($i, $K_REPORT)}]"
            }
            catch {select_corner ""}
            ev unit_end unit "$name@$p" design $name part $p status ok runtime_s [expr {[clock seconds] - $t0}]
        } err]} {
            log "  ERROR: $err"
            ev unit_end unit "$name@$p" design $name part $p status error runtime_s [expr {[clock seconds] - $t0}] message $err
        }
    }
}
close $d_fh
close $pin_fh

log "done"
log_close
