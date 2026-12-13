"""run_incontext.tcl (study S21) under tclsh with mocked Vivado commands, then the S21 analysis on its output."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "vivado" / "local_run"
sys.path.insert(0, str(ROOT / "scripts"))
pytestmark = pytest.mark.skipif(shutil.which("tclsh") is None, reason="tclsh not installed")
SAMPLE = ROOT / "tests" / "data" / "clk_hold_7s_sample.txt"

MOCK = r'''
proc version {args} { return "mock" }
proc create_project {args} {}
proc close_project {args} {}
proc close_design {args} {}
proc read_verilog {f} { if {![file exists $f]} { error "missing $f" } }
proc synth_design {args} { set ::GEN [lindex $args [expr {[lsearch $args -generic] + 1}]] }
proc create_clock {args} {}
proc get_ports {args} { return [lindex $args end] }
proc get_package_pins {args} { return {W5 V4} }
proc set_property {args} { lappend ::PROPS $args }
proc get_nets {args} { return {} }
proc get_pins {args} { return {} }
proc opt_design {args} {}
proc place_design {args} {}
proc route_design {args} {}
proc config_timing_corners {args} {}
proc get_timing_paths {args} {
    if {[lindex $args [expr {[lsearch $args -max_paths] + 1}]] == 1} { return p0 }
    return {p0 p1}
}
proc get_property {name obj} { return 0.250 }
proc report_timing {args} { return $::REPORT }
proc report_clock_utilization {args} { return "mock clock utilization" }
proc get_cells {args} { if {[string match "*BUFGCE\"*" $args] && [string match "*GATED=1*" $::GEN]} { return u_bufgce } ; if {[string match "*BUFG\"*" $args]} { return bufg0 } ; return {} }
'''


def test_incontext_driver_and_analysis(tmp_path):
    rep = SAMPLE.read_text(encoding="utf-8").split("#### path 1")[0].split("#### path 0\n", 1)[1]
    out = tmp_path / "run"
    script = (MOCK + "set ::REPORT {" + rep.replace("{", "(").replace("}", ")") + "}\n"
              f"set argv [list full {{{out}}} xc7a35tcpg236-1]\nset argc 3\nsource {{{LOCAL / 'run_incontext.tcl'}}}\n")
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=120, cwd=ROOT)
    assert r.returncode == 0, r.stderr[-2000:]
    rows = (out / "timing_summary.csv").read_text(encoding="utf-8").strip().splitlines()
    assert len(rows) == 1 + 4                                    # aes, sha256 x bufg, bufgce
    assert (out / "reports" / "clk_hold_aes.bufgce.xc7a35tcpg236-1.txt").exists()
    assert (out / "run_info.txt").read_text(encoding="utf-8").rstrip().endswith("done")
    import s21_incontext_clock as S
    res = S.analyse(out)
    assert len(res) == 8                                         # 4 labels x setup, hold
    hold = [x for x in res if x[5] == "hold"][0]
    assert hold[7] == pytest.approx(0.058)                       # fresh worst hold slack of the sample
    assert hold[8] > hold[7]                                     # hold: data ageing adds slack (skew change small)


def test_legacy_report_names_checked_by_device(tmp_path):
    """incontext-1 runs: reports without the part in the name are used only for the part in their header."""
    import s21_incontext_clock as S
    rep = tmp_path / "reports"
    rep.mkdir()
    (rep / "clk_hold_aes.bufg.txt").write_text("| Design            : ic_aes\n| Device            : xczu3eg-sbva484\n", encoding="utf-8")
    a = {"design": "aes", "variant": "bufg", "part": "xc7a35tcpg236-1"}
    z = {"design": "aes", "variant": "bufg", "part": "xczu3eg-sbva484-1-i"}
    assert S.report_for(tmp_path, "hold", a) is None
    assert S.report_for(tmp_path, "hold", z) == rep / "clk_hold_aes.bufg.txt"
