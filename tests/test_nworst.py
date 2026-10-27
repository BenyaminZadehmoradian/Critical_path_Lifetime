"""run_nworst.tcl (study S19b) under tclsh with mocked Vivado commands, then the S19b analysis on its output."""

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
proc synth_design {args} {}
proc create_clock {args} {}
proc get_ports {args} { return [lindex $args end] }
proc opt_design {args} {}
proc place_design {args} {}
proc route_design {args} {}
proc config_timing_corners {args} {}
proc get_timing_paths {args} {
    if {[lsearch $args -to] >= 0} { return {q0 q1 q2} }
    if {[lindex $args [expr {[lsearch $args -max_paths] + 1}]] == 1} { return p0 }
    return {p0 p1}
}
proc get_property {name obj} {
    switch $name {
        SLACK { return [dict get {p0 0.347 p1 0.5 q0 0.347 q1 0.36 q2 3.0} $obj] }
        DATAPATH_DELAY { return 9.0 }
        REQUIREMENT { return 10.0 }
        SKEW { return -0.1 }
        ENDPOINT_PIN { return "r_reg/D" }
        STARTPOINT_PIN { return "s_reg/C" }
    }
    return 0
}
proc report_timing {args} { return $::REPORT }
'''


def test_nworst_driver_and_analysis(tmp_path):
    rep = SAMPLE.read_text().split("#### path 1")[0].split("#### path 0\n", 1)[1]
    out = tmp_path / "run"
    script = (MOCK + "set ::REPORT {" + rep.replace("{", "(").replace("}", ")") + "}\n"
              f"set argv [list full {{{out}}} xc7a35tcpg236-1]\nset argc 3\nsource {{{LOCAL / 'run_nworst.tcl'}}}\n")
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=120, cwd=ROOT)
    assert r.returncode == 0, r.stderr[-2000:]
    rows = (out / "nworst_paths.csv").read_text().strip().splitlines()
    assert len(rows) == 1 + 3 * 2 * 3                            # 3 designs x 2 endpoints x 3 paths
    assert (out / "reports" / "nworst_aes.xc7a35tcpg236-1.txt").read_text().count("#### path 1.2") == 1
    assert (out / "run_info.txt").read_text().rstrip().endswith("done")
    import s19b_nworst as S
    s19 = [{"design": "aes", "family": "7s", "model": m, "wns_ns": "0.347", "aged_wns_ns": "-0.072"}
           for m in ("v2_bound", "v1_static")]
    res, detail = S.analyse(out, s19)
    aes = [x for x in res if x[0] == "aes" and x[2] == "v2_bound"][0]
    assert aes[8] == 2                                           # both endpoints are candidates (bound < W)
    assert aes[9] == 4                                           # two further paths per candidate
    assert [x for x in res if x[0] == "sha256"][0][-1] == "not matched to S19"
    assert all(d[7] != "" for d in detail if d[6] < d[8])        # aged slack computed below the bound
