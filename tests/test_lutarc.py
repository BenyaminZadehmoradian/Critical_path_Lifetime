"""run_lutarc.tcl under tclsh with a mocked Vivado whose arc delays follow a known rule, and
analyze_lutarc.py recovering that rule.

Mock truth: 7 series 0.124 ns on every input, 0.302 ns on a 6LUT whose 5LUT is used (fractured);
UltraScale+ by physical pin A1..A6 = 0.178 0.149 0.116 0.098 0.063 0.039 (6LUT), +0.02 on a 5LUT.
"""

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

MOCK = r'''
set ::OPEN 0
set ::PART ""
array set ::P {}
set ::CELLS {}
proc version {args} { return "mock" }
proc create_project {args} { set ::PART [lindex $args [expr {[lsearch $args -part] + 1}]]; set ::OPEN 1 }
proc close_project {args} { set ::OPEN 0 }
proc close_design {args} { set ::OPEN 0 }
proc read_verilog {f} {
    if {![file exists $f]} { error "missing $f" }
    set ::CELLS {}
    set fh [open $f r]; set t [read $fh]; close $fh
    foreach {m ref inst} [regexp -all -inline {(LUT[256]) #\([^)]*\)\) (\S+) \(} $t] {
        lappend ::CELLS $inst
        set ::P($inst,REF) $ref
    }
}
proc synth_design {args} {}
proc create_clock {args} {}
proc get_ports {args} { return [lindex $args end] }
proc place_design {args} {}
proc route_design {args} {}
proc opt_design {args} {}
proc get_sites {args} {
    set out {}
    for {set y 0} {$y < 40} {incr y} { foreach x {0 1} { lappend out SLICE_X${x}Y$y } }
    return $out
}
proc get_cells {args} {
    if {[lsearch $args -of_objects] >= 0} {
        set bel [lindex $args end]
        foreach c $::CELLS {
            if {[info exists ::P($c,LOC)] && "$::P($c,LOC)/$::P($c,BEL)" eq $bel} { return $c }
        }
        return {}
    }
    return [lindex $args end]
}
proc get_bels {args} { return [lindex $args end] }
proc get_pins {p} { return $p }
proc set_property {name value obj} { set ::P($obj,$name) $value }
proc get_property {name obj} {
    if {$name eq "SITE_TYPE"} { regexp {X(\d+)} $obj -> x; return [expr {$x == 0 ? "SLICEL" : "SLICEM"}] }
    if {[string match "arc:*" $obj]} {
        lassign [split [string range $obj 4 end] |] cell pin
        set d [_delay $cell $pin]
        if {[string match "*FAST*" $name]} { return [format %.3f [expr {$d / 2.0}]] }
        return $d
    }
    if {$name eq "BEL"} { return "SLICEL.$::P($obj,BEL)" }
    return $::P($obj,$name)
}
proc _phys {cell pin} {
    if {![info exists ::P($cell,LOCK_PINS)]} { return "A[expr {[string index $pin 1] + 1}]" }
    foreach m $::P($cell,LOCK_PINS) { lassign [split $m :] l p; if {$l eq $pin} { return $p } }
    return "?"
}
proc _delay {cell pin} {
    set bel $::P($cell,BEL)
    set site $::P($cell,LOC)
    regexp {^([A-H])([56])LUT$} $bel -> x k
    if {[string match "xc7*" $::PART]} {
        # grid truth: an unlocked LUT in slice column X1 is booked slow
        if {![info exists ::P($cell,LOCK_PINS)] && [string match "SLICE_X1Y*" $site]} { return 0.302 }
        set other "$site/${x}5LUT"
        if {$k == 6 && [llength [get_cells -of_objects $other]] > 0} { return 0.302 }
        return 0.124
    }
    set t {A1 0.178 A2 0.149 A3 0.116 A4 0.098 A5 0.063 A6 0.039}
    set d [dict get $t [_phys $cell $pin]]
    if {$k == 5} { set d [expr {$d + 0.02}] }
    return [format %.3f $d]
}
proc get_bel_pins {args} {
    set pin [lindex $args end]
    regexp {^(.*)/(I\d)$} $pin -> cell lp
    return [list "$::P($cell,LOC)/$::P($cell,BEL)/[_phys $cell $lp]"]
}
proc get_timing_arcs {args} {
    set from [lindex $args [expr {[lsearch $args -from] + 1}]]
    regexp {^(.*)/(I\d)$} $from -> cell pin
    return [list "arc:$cell|$pin"]
}
proc get_timing_paths {args} { return [list "path:[lindex $args end]"] }
proc report_timing {args} {
    set p [lindex $args [expr {[lsearch $args -of_objects] + 1}]]
    regexp {^path:(.*)/(I\d)$} $p -> cell pin
    set d [_delay $cell $pin]
    set ref $::P($cell,REF)
    if {[string match "xc7*" $::PART]} {
        return "    FDRE (Prop_fdre_C_Q)  0.456  0.456 r src/Q\n    $ref (Prop_[string tolower $ref]_${pin}_O)  $d  1.0 r $cell/O\n"
    }
    return "    $ref (Prop_$::P($cell,BEL)_SLICEL_${pin}_O)\n                 $d     0.694 r  $cell/O\n"
}
'''


@pytest.fixture(scope="module")
def study(tmp_path_factory):
    out = tmp_path_factory.mktemp("lutarc")
    script = MOCK + f'set argv [list full {{{out}}} xc7a35tcpg236-1 xczu3eg-sbva484-1-i]\n' \
        f'source {{{LOCAL / "run_lutarc.tcl"}}}\n'
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=300)
    assert r.returncode == 0, r.stderr[-3000:]
    return out


def test_driver(study):
    info = (study / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done") and "ERROR" not in info and "WARNING" not in info
    rows = list(csv.DictReader(open(study / "lutarc.csv", encoding="utf-8")))
    # per part: 5 kinds x 2 site types x 2 letters; inputs 6+6+5+5+5 plus 2 sibling arcs for L5S and S5
    assert len(rows) == 2 * 4 * (6 + 6 + 5 + 5 + 2 + 5 + 2)
    v = (study / "lutarc_xc7a35tcpg236-1.v").read_text(encoding="utf-8")
    assert v.count("dont_touch") > 0 and "LUT2 #(.INIT(4'h6)) sib_L5S_SLICEL_A" in v
    r = next(r for r in rows if r["case"] == "L6R_SLICEM_D" and r["logical_pin"] == "I0" and r["part"].startswith("xc7"))
    assert r["bel_pin"] == "A6" and r["site_type"] == "SLICEM" and r["bel"] == "D6LUT"


def test_analysis_recovers_truth(study):
    import analyze_lutarc as L

    md, table = L.analyse(study)
    rows = L.load(study)
    a7 = [r for r in rows if r["part"].startswith("xc7")]
    assert all(r["placed_ok"] for r in rows)
    assert {r["arc"] for r in a7 if r["kind"] == "L5S"} == {0.302}
    assert {r["arc"] for r in a7 if r["kind"] in ("L6", "L6R", "L5", "S5")} == {0.124}
    assert all(r["arc"] == r["rep"] for r in rows)
    us = [r for r in rows if r["part"].startswith("xczu")]
    for kind in ("L6", "L6R"):     # physical pin decides, not the logical one
        d = {r["bel_pin"]: r["arc"] for r in us if r["kind"] == kind and r["case"].endswith("SLICEL_A")}
        assert d == {"A1": 0.178, "A2": 0.149, "A3": 0.116, "A4": 0.098, "A5": 0.063, "A6": 0.039}
    assert "| L5S | 0.302 | 0.302 | 0.302 | 0.302 | 0.302 | - |" in md
    assert len(table) == 1 + 2 * (5 * 4 + 2 * 4)


def test_start_run_lutarc(tmp_path):
    import start_run
    import provenance as Pv

    assert start_run.main(["lutarc", "--tier", "full", "--purpose", "t", "--runs-dir", str(tmp_path),
                           "--parts", "xc7a35tcpg236-1", "xczu3eg-sbva484-1-i", "--dry-run", "--allow-dirty"]) == 0
    (d,) = list(tmp_path.iterdir())
    m = Pv.read_manifest(d)
    assert any(a.endswith("vivado/local_run/run_lutarc.tcl") for a in m["command_args"])
    assert "vivado/local_run/run_lutarc.tcl" in m["inputs_sha256"]


def test_grid_tier(tmp_path):
    import analyze_lutarc as L

    script = MOCK + f'set argv [list grid {{{tmp_path}}} xc7a35tcpg236-1]\n' f'source {{{LOCAL / "run_lutarc.tcl"}}}\n'
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=300)
    assert r.returncode == 0, r.stderr[-3000:]
    rows = list(csv.DictReader(open(tmp_path / "lutarc.csv", encoding="utf-8")))
    kinds = {x["kind"] for x in rows}
    assert kinds == {"L6", "L6N"} and len(rows) == 80 * 6
    assert all(x["lock"] == "" for x in rows if x["kind"] == "L6N")
    md, table = L.analyse(tmp_path)
    assert "(80 cases; per-case rows in lutarc_table.csv)" in md
    assert "| L6 | 240 | 0 | 0.000 | - |" in md
    assert "| L6N | 240 | 120 | 0.500 | X0-9:120/240 |" in md


def test_part_glob(tmp_path):
    """S9: a part argument with '*' is expanded with get_parts (here mocked to two speed grades)."""
    import analyze_lutarc as L

    mock = MOCK + 'proc get_parts {args} { return {xczu3eg-sbva484-2LV-e xczu3eg-sbva484-1-i} }\n'
    script = mock + f'set argv [list full {{{tmp_path}}} xczu3eg-sbva484-*]\n' f'source {{{LOCAL / "run_lutarc.tcl"}}}\n'
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=300)
    assert r.returncode == 0, r.stderr[-3000:]
    info = (tmp_path / "run_info.txt").read_text(encoding="utf-8")
    assert "parts (expanded): xczu3eg-sbva484-1-i xczu3eg-sbva484-2LV-e" in info
    rows = list(csv.DictReader(open(tmp_path / "lutarc.csv", encoding="utf-8")))
    assert {x["part"] for x in rows} == {"xczu3eg-sbva484-1-i", "xczu3eg-sbva484-2LV-e"}
    L.analyse(tmp_path)


def test_plan_2026_10_24():
    import run_campaign as C

    labels = [s[0] for s in C.PLAN_2026_10_24]
    assert len(labels) == len(set(labels))
    tiers = {s[5].split(":")[0] for s in C.PLAN_2026_10_24}
    assert tiers <= {"grid", "full", "quick", "mix", "mitigate", "workload", "seeds", "simlen", "power", "clock", "kpaths"}
    for s in C.PLAN_2026_10_24:
        assert s[1] in C.ANALYSES or s[6]
        for script in s[6]:
            assert (LOCAL / script).exists(), script
    assert C.main(["--plan", "2026-10-24", "--list"]) == 0


def test_start_run_grid_tier(tmp_path):
    import start_run

    assert start_run.main(["lutarc", "--tier", "grid", "--purpose", "t", "--runs-dir", str(tmp_path), "--label", "lutgrid",
                           "--parts", "xc7a35tcpg236-1", "xczu3eg-sbva484-1-i", "--dry-run", "--allow-dirty"]) == 0


def test_plan_tiers_accepted_by_start_run():
    import argparse
    import run_campaign as C
    import start_run

    for s in C.PLAN_2026_10_24:
        try:
            start_run._tier(s[5])
        except argparse.ArgumentTypeError as e:  # pragma: no cover
            raise AssertionError(f"{s[0]}: {e}")
