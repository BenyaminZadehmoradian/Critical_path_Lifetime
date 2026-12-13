"""run_lutctx.tcl under tclsh with a mocked Vivado in which the 0.30 ns class is set by a known
context rule (the LUT drives a CARRY4), and analyze_lutctx.py finding that rule."""

import csv
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "vivado" / "local_run"
sys.path.insert(0, str(LOCAL))

pytestmark = pytest.mark.skipif(shutil.which("tclsh") is None, reason="tclsh not installed")

# path k: ff_k/Q -> lutA_k/I(k%6) -> lutA_k/O -> (k odd: carry_k/S[1], else lutB_k/I0) ...
MOCK = r'''
set ::PART ""
proc version {args} { return "mock" }
proc create_project {args} { set ::PART [lindex $args [expr {[lsearch $args -part] + 1}]] }
proc close_project {args} {}
proc close_design {args} {}
proc read_verilog {f} {}
proc synth_design {args} {}
proc create_clock {args} {}
proc get_ports {args} { return [lindex $args end] }
proc opt_design {args} {}
proc place_design {args} {}
proc route_design {args} {}
proc config_timing_corners {args} {}
proc get_sites {args} { return [lindex $args end] }
proc get_bels {args} { return [lindex $args end] }
proc get_pins {args} {
    if {[lsearch $args -of_objects] >= 0} {
        set o [lindex $args end]
        if {[regexp {^path(\d+)$} $o -> k]} {
            set p [list ff$k/C ff$k/Q lutA$k/I[expr {($k / 2) % 6}] lutA$k/O]
            if {$k % 2} { lappend p "carry$k/S\[1\]" "carry$k/CO\[3\]" dst$k/D } else { lappend p lutB$k/I0 lutB$k/O dst$k/D }
            return $p
        }
    }
    return [lindex $args end]
}
proc get_cells {args} {
    set o [lindex $args end]
    if {[regexp {^([^/]+)/} $o -> c]} { return $c }
    return {}
}
proc get_nets {args} { return "net_[lindex $args end]" }
proc get_site_pins {args} { return {} }
proc get_bel_pins {args} {
    set pin [lindex $args end]
    if {[regexp {/I(\d)$} $pin -> i]} { return "SLICE/A6LUT/A[expr {$i + 1}]" }
    return "SLICE/A6LUT/O6"
}
proc get_timing_paths {args} {
    if {[lsearch $args -max_paths] >= 0 && [lindex $args [expr {[lsearch $args -max_paths] + 1}]] == 1} { return path0 }
    set out {}
    for {set k 0} {$k < 40} {incr k} { lappend out path$k }
    return $out
}
proc _d {cell} {
    regexp {(\d+)$} $cell -> k
    if {[string match "lutA*" $cell] && $k % 2} { return 0.302 }
    return 0.124
}
proc report_timing {args} {
    set p [lindex $args [expr {[lsearch $args -of_objects] + 1}]]
    regexp {(\d+)$} $p -> k
    set t "    FDRE (Prop_fdre_C_Q)  0.456  0.456 r  ff$k/Q\n"
    append t "    LUT6 (Prop_lut6_I[expr {($k / 2) % 6}]_O)  [_d lutA$k]  1.0 r  lutA$k/O\n"
    if {!($k % 2)} { append t "    LUT6 (Prop_lut6_I0_O)  0.124  1.3 f  lutB$k/O\n" }
    return $t
}
proc get_timing_arcs {args} {
    set from [lindex $args [expr {[lsearch $args -from] + 1}]]
    regexp {^([^/]+)/} $from -> c
    return "arc:$c"
}
proc list_property {o} { return {DELAY_SLOW_MAX_RISE SENSE} }
proc get_property {name obj} {
    if {[string match "arc:*" $obj]} {
        set c [string range $obj 4 end]
        if {$name eq "SENSE"} { return non_unate }
        return [_d $c]
    }
    switch -- $name {
        SLACK { return 0.5 }
        REF_NAME {
            if {[string match "lut*" $obj]} { return LUT6 }
            if {[string match "carry*" $obj]} { return CARRY4 }
            return FDRE
        }
        DIRECTION { return [expr {[regexp {/(I\d|D|S\[\d\])$} $obj] ? "IN" : "OUT"}] }
        LOC { return SLICE_X1Y1 }
        BEL { return SLICEL.A6LUT }
        INIT { return 64'h6996966996696996 }
        SITE_TYPE { return SLICEL }
        FLAT_PIN_COUNT { return 3 }
    }
    return ""
}
'''


@pytest.fixture(scope="module")
def study(tmp_path_factory):
    out = tmp_path_factory.mktemp("lutctx")
    script = MOCK + f'set argv [list full {{{out}}} xc7a35tcpg236-1]\n' f'source {{{LOCAL / "run_lutctx.tcl"}}}\n'
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=300)
    assert r.returncode == 0, r.stderr[-3000:]
    return out


def test_driver(study):
    info = (study / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done") and "ERROR" not in info
    rows = list(csv.DictReader(open(study / "lutctx.csv", encoding="utf-8")))
    # 3 designs x 40 paths x (1 LUT arc on odd paths, 2 on even paths)
    assert len(rows) == 3 * (20 + 40)
    r = next(r for r in rows if r["cell"] == "lutA1")
    assert r["next_ref"] == "CARRY4" and r["next_pin"] == "S[1]" and r["prev_ref"] == "FDRE"
    assert r["report_delay_ns"] == "0.302" and r["order_ok"] == "1" and r["bel_pin"] == "A1"
    assert r["sense"] == "non_unate" and r["slow_max_rise_ns"] == "0.302"


def test_analysis_finds_selector(study):
    import analyze_lutctx as L

    md, table = L.analyse(study)
    best = next(t for t in table[1:] if t[1] == "next_ref")
    assert float(best[2]) == 1.0
    assert float(next(t for t in table[1:] if t[1] == "bel_pin")[2]) < 1.0
    assert "| next_ref | 1.000 |" in md
