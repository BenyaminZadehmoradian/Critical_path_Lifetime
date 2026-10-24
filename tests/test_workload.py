"""Workload-sensitivity tier of run_activity.tcl (activity-9) under tclsh with mocked Vivado.

1. tier workload with the mocked simulator: three designs x three workloads, rows and sim dirs
   labelled <design>.<workload>, monitor plan consistent, analyses read every label.
2. the real run_xsim with a recording `exec`: the xelab command carries the documented generic
   (UG900 -generic_top) of each workload, and tiers quick/full keep the activity-8 commands.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "vivado" / "local_run"
FIX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(LOCAL))

pytestmark = pytest.mark.skipif(shutil.which("tclsh") is None, reason="tclsh not installed")

DESIGNS = ("aes", "picorv32", "sha256")
WLS = ("random", "constant", "idle")

MOCKS = (f'source {{{FIX / "vivado_mock.tcl"}}}\n'
         f'source {{{FIX / "vivado_mock_resources.tcl"}}}\n'
         f'source {{{FIX / "vivado_mock_activity.tcl"}}}\n')

# The real run_xsim, with exec recording each simulator command and the mocked SAIF written at xsim.
REAL_XSIM = r'''
rename run_xsim mock_run_xsim
set ::env(XILINX_VIVADO) /opt/mock_vivado
set ::CMDS {}
set ::CWDS {}
rename exec _real_exec
proc exec {args} {
    if {[lindex $args 0] ne "-ignorestderr"} { return [_real_exec {*}$args] }
    set args [lrange $args 1 end]
    set cmd [lrange $args 0 [expr {[lsearch -exact $args "<"] - 1}]]
    set logf [lindex $args [expr {[lsearch -exact $args ">"] + 1}]]
    lappend ::CMDS $cmd
    lappend ::CWDS [lindex $cmd 0] [pwd]
    close [open $logf w]
    if {[lindex $cmd 0] eq "xelab"} {
        regexp {work\.(\S+)} $cmd -> ::TBMOD
        # the scope name xsim prints: overridden generics, numbers without trailing zeros
        set g {}
        foreach {m k v} [regexp -all -inline {(CLK_HALF_PERIOD|WORKLOAD|FIRMWARE)=([^ \}]+)} $cmd] {
            if {$k eq "CLK_HALF_PERIOD"} { set v [expr {double($v)}]; regsub {0+$} $v "" v; regsub {\.$} $v "" v }
            if {$k eq "FIRMWARE"} { set v "\"$v\"" }
            if {!($k eq "WORKLOAD" && $v eq "0")} { lappend g "$k=$v" }
        }
        set ::TOP "/\\$::TBMOD\([join $g ,]\)  /glbl"
    }
    if {[lindex $cmd 0] eq "xsim"} {
        mock_run_xsim x x $::TBMOD {} [file dirname [lindex $cmd end]] 0
        set fh [open $logf w]; puts $fh "## catch {puts \"SCOPES_TOP: \[get_scopes /*\]\"}"; puts $fh "SCOPES_TOP: $::TOP"; close $fh
    }
    return ""
}
'''


def _run(out, tier, extra=""):
    script = MOCKS + extra + f'set argv [list {tier} {{{out}}} xc7a35tcpg236-1]\n' \
        f'source {{{LOCAL / "run_activity.tcl"}}}\n'
    if extra:
        script += f'set fh [open {{{out / "cmds.txt"}}} w]; foreach c $::CMDS {{ puts $fh $c }}; close $fh\n'
        script += f'set fh [open {{{out / "cwds.txt"}}} w]; foreach {{t d}} $::CWDS {{ puts $fh "$t $d" }}; close $fh\n'
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=900)
    assert r.returncode == 0, r.stderr[-3000:]
    return out


@pytest.fixture(scope="module")
def wl_study(tmp_path_factory):
    return _run(tmp_path_factory.mktemp("wl"), "workload")


def test_workload_tier_labels(wl_study):
    info = (wl_study / "run_info.txt").read_text()
    assert info.rstrip().endswith("done") and "ERROR" not in info
    labels = {f"{d}.{w}" for d in DESIGNS for w in WLS}
    des = (wl_study / "design_paths.csv").read_text().strip().splitlines()[1:]
    assert {r.split(",")[0] for r in des} == labels
    for lab in labels:
        assert (wl_study / f"sim_{lab}" / "activity.saif").exists()
        assert (wl_study / "reports" / f"des_{lab}_Slow.txt").exists()
    # the same implementation is exported once per workload: identical path rows per design
    for d in DESIGNS:
        rows = {w: [r.split(",", 1)[1] for r in des if r.startswith(f"{d}.{w},")] for w in WLS}
        assert rows["random"] == rows["constant"] == rows["idle"] and rows["random"]
    act = (wl_study / "net_activity.csv").read_text().splitlines()
    assert sum(1 for l in act if ",ALL,bin" in l) == 9 * 20


def test_workload_tier_events(wl_study):
    ev = [json.loads(l) for l in (wl_study / "events.jsonl").read_text().splitlines()]
    (plan,) = [e for e in ev if e["type"] == "plan"]
    assert plan["units"] == 12 and plan["workloads"] == "random constant idle"
    ends = [e for e in ev if e["type"] == "unit_end"]
    assert len(ends) == 12 and all(e["status"] == "ok" for e in ends)
    assert {e["unit"] for e in ends if "workload" in e} == {f"{d}.{w}" for d in DESIGNS for w in WLS}
    assert next(e for e in ev if e["type"] == "driver_start")["script_version"] == "activity-11"


def test_workload_analyses(wl_study):
    import analyze_activity as A
    import analyze_aged as G

    paths, _ = A.load_activity(wl_study)
    info = A.apply_saif(wl_study, paths)
    assert set(info) == {f"{d}.{w}" for d in DESIGNS for w in WLS}
    assert all(v["matched"] == v["rows"] > 0 for v in info.values())
    md, table = G.analyse(wl_study)
    assert {row[0] for row in table[1:]} == set(info)


def test_real_xsim_commands(tmp_path):
    out = tmp_path / "wl"
    out.mkdir()
    _run(out, "workload", REAL_XSIM)
    xelab = [l for l in (out / "cmds.txt").read_text().splitlines() if l.startswith("xelab")]
    assert len(xelab) == 9
    by_tb = {}
    for l in xelab:
        tb = "aes" if "work.tb_aes" in l else "sha256" if "work.tb_sha256" in l else "picorv32"
        by_tb.setdefault(tb, []).append(l)
    for tb in ("aes", "sha256"):
        assert [("WORKLOAD=0" in l, "WORKLOAD=1" in l, "WORKLOAD=2" in l) for l in by_tb[tb]] == \
            [(True, False, False), (False, True, False), (False, False, True)]
        assert not any("FIRMWARE=" in l for l in by_tb[tb])
    fw = [l.split("FIRMWARE=")[1].split()[0].rstrip("}") for l in by_tb["picorv32"]]
    assert [Path(f).name for f in fw] == ["firmware.hex", "firmware_const.hex", "firmware_idle.hex"]
    assert not any("WORKLOAD=" in l for l in by_tb["picorv32"])


def test_full_tier_commands_unchanged(tmp_path):
    out = tmp_path / "full"
    out.mkdir()
    _run(out, "full", REAL_XSIM)
    xelab = [l for l in (out / "cmds.txt").read_text().splitlines() if l.startswith("xelab")]
    assert len(xelab) == 3 and not any("WORKLOAD=" in l for l in xelab)
    rv = [l for l in xelab if "tb_picorv32_activity" in l]
    assert len(rv) == 1 and "firmware.hex" in rv[0] and "firmware_const" not in rv[0]
    des = (out / "design_paths.csv").read_text().strip().splitlines()[1:]
    assert {r.split(",")[0] for r in des} == set(DESIGNS)


def test_firmware_variants():
    sys.path.insert(0, str(LOCAL / "tb"))
    import make_picorv32_firmware as F

    assert F.selftest()
    for name, prog in F.VARIANTS.items():
        words = [int(l, 16) for l in (LOCAL / "tb" / name).read_text().split()]
        assert words == prog, name
    assert F.PROG_IDLE == [0x0000006F]


def test_start_run_accepts_workload(tmp_path):
    import start_run
    import provenance as P

    assert start_run.main(["activity", "--tier", "workload", "--purpose", "t", "--runs-dir", str(tmp_path),
                           "--dry-run", "--allow-dirty"]) == 0
    (d,) = list(tmp_path.iterdir())
    m = P.read_manifest(d)
    for f in ("firmware_const.hex", "firmware_idle.hex"):
        assert f"vivado/local_run/tb/{f}" in m["inputs_sha256"]


def test_simulator_runs_in_its_own_dir(tmp_path):
    """xsim.dir/ (library and snapshot, UG900) lives in the working directory: each simulation
    must run in its own sim dir so that parallel studies cannot share it (2026-10-22 incident)."""
    out = tmp_path / "wl"
    out.mkdir()
    _run(out, "workload", REAL_XSIM)
    rows = [l.split(" ", 1) for l in (out / "cwds.txt").read_text().splitlines()]
    assert len(rows) == 27
    dirs = {Path(d).resolve() for _, d in rows}
    assert dirs == {(out / f"sim_{d}.{w}").resolve() for d in DESIGNS for w in WLS}
    info = (out / "run_info.txt").read_text()
    assert "ERROR" not in info and info.count("saif ok") == 9


def test_wrong_snapshot_is_rejected(tmp_path):
    """A top scope with another clock (the other study's snapshot) must not be accepted."""
    out = tmp_path / "bad"
    out.mkdir()
    bad = REAL_XSIM.replace('puts $fh "SCOPES_TOP: $::TOP"',
                            'puts $fh "SCOPES_TOP: [string map {CLK_HALF_PERIOD= CLK_HALF_PERIOD=9} $::TOP]"')
    _run(out, "workload", bad)
    info = (out / "run_info.txt").read_text()
    assert info.count("simulated snapshot is not this one") == 9 and "saif ok" not in info


def test_timing_tier(tmp_path):
    """tier timing: per design one functional and one SDF-annotated timing simulation (UG900)."""
    out = tmp_path / "tim"
    out.mkdir()
    sdf_mock = REAL_XSIM + 'set ::SDF {}\nproc write_sdf {args} { lappend ::SDF $args; close [open [lindex $args end] w] }\n'
    _run(out, "timing", sdf_mock)
    info = (out / "run_info.txt").read_text()
    assert "ERROR" not in info and info.count("saif ok") == 6
    assert info.count("timing simulation: 0 timing-violation messages") == 3
    labels = {f"{d}.{m}" for d in DESIGNS for m in ("func", "timing")}
    des = (out / "design_paths.csv").read_text().strip().splitlines()[1:]
    assert {r.split(",")[0] for r in des} == labels
    xelab = [l for l in (out / "cmds.txt").read_text().splitlines() if l.startswith("xelab")]
    assert len(xelab) == 6
    tim = [l for l in xelab if "-maxdelay" in l]
    assert len(tim) == 3
    for l in tim:
        for opt in ("-transport_int_delays", "-pulse_r 0", "-pulse_int_r 0", "-pulse_e 0", "-pulse_int_e 0",
                    "simprims_ver"):
            assert opt in l
        assert "unisims_ver" not in l
    for l in set(xelab) - set(tim):
        assert "unisims_ver" in l and "simprims_ver" not in l and "WORKLOAD=" not in l
    ev = [json.loads(l) for l in (out / "events.jsonl").read_text().splitlines()]
    assert next(e for e in ev if e["type"] == "plan")["units"] == 9
    assert sum(1 for e in ev if e["type"] == "timing_check") == 3


def _saif(path, nets, tb="tb_aes"):
    path.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(f"   ({n} (T0 {t0}) (T1 {t1}) (TX 0) (TC {tc}))" for n, (t0, t1, tc) in nets.items())
    path.write_text(f"(SAIFILE\n(SAIFVERSION \"2.0\")\n(DIVIDER / )\n(TIMESCALE 1 ps)\n(DURATION 1000000)\n"
                    f"(INSTANCE {tb}\n (INSTANCE dut\n  (NET\n{body}\n  )\n )\n)\n)\n")


def test_compare_timesim(tmp_path):
    import compare_timesim as C

    f = {"a": (500000, 500000, 100), "b": (980000, 20000, 4)}
    _saif(tmp_path / "sim_aes.func" / "activity.saif", f)
    _saif(tmp_path / "sim_aes.timing" / "activity.saif", {"a": (499000, 501000, 400), "b": (980000, 20000, 12)})
    (tmp_path / "sim_aes.func" / "step3_xsim.log").write_text("aes op 0 result 431a1d17 at 1\n")
    (tmp_path / "sim_aes.timing" / "step3_xsim.log").write_text(
        "aes op 0 result 431a1d17 at 1\nWARNING: Timing violation in scope x $setuphold (posedge C)\n")
    _saif(tmp_path / "sim_sha256.func" / "activity.saif", f, "tb_sha256")
    _saif(tmp_path / "sim_sha256.timing" / "activity.saif", {"a": (300000, 700000, 90), "b": (980000, 20000, 4)}, "tb_sha256")
    (tmp_path / "sim_sha256.func" / "step3_xsim.log").write_text("sha256 op 0 digest ca18983e at 1\n")
    (tmp_path / "sim_sha256.timing" / "step3_xsim.log").write_text("sha256 op 0 digest f986ded3 at 1\n")
    md, rows = C.analyse(tmp_path)
    r = {x["design"]: x for x in rows}
    assert r["aes"]["usable"] == 1 and r["aes"]["toggles_ratio_all"] == pytest.approx(412 / 104, abs=1e-3)
    assert r["aes"]["timing_check_messages"] == 1 and r["aes"]["testbench_results_equal"] == "yes"
    assert r["sha256"]["usable"] == 0 and r["sha256"]["nets_dsp_gt_tol"] == 1
    assert r["sha256"]["testbench_results_equal"] == "no"
