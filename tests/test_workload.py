"""Workload-sensitivity tier of run_activity.tcl (activity-9) under tclsh with mocked Vivado.

1. tier workload with the mocked simulator: three designs x three workloads, rows and sim dirs
   labelled <design>.<workload>, monitor plan consistent, analyses read every label.
2. the real run_xsim with a recording `exec`: the xelab command carries the documented generic
   (UG900 -generic_top) of each workload, and tiers quick/full keep the activity-8 commands.
"""

import csv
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
        foreach {m k v} [regexp -all -inline {(CLK_HALF_PERIOD|WORKLOAD|FIRMWARE|ACTIVE_PERCENT|KEEPALIVE_N|SEED)=([^ \}]+)} $cmd] {
            if {$k eq "CLK_HALF_PERIOD"} { set v [expr {double($v)}]; regsub {0+$} $v "" v; regsub {\.$} $v "" v }
            if {$k eq "FIRMWARE"} { set v "\"$v\"" }
            # xsim prints only generics that differ from the testbench default (CLK_HALF_PERIOD 5.0, WORKLOAD 0)
            if {!($k eq "WORKLOAD" && $v eq "0") && !($k eq "CLK_HALF_PERIOD" && $v eq "5")} { lappend g "$k=$v" }
        }
        set ::TOP [expr {$g eq {} ? "/$::TBMOD /glbl" : "/\\$::TBMOD\([join $g ,]\)  /glbl"}]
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
    info = (wl_study / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done") and "ERROR" not in info
    labels = {f"{d}.{w}" for d in DESIGNS for w in WLS}
    des = (wl_study / "design_paths.csv").read_text(encoding="utf-8").strip().splitlines()[1:]
    assert {r.split(",")[0] for r in des} == labels
    for lab in labels:
        assert (wl_study / f"sim_{lab}" / "activity.saif").exists()
        assert (wl_study / "reports" / f"des_{lab}_Slow.txt").exists()
    # the same implementation is exported once per workload: identical path rows per design
    for d in DESIGNS:
        rows = {w: [r.split(",", 1)[1] for r in des if r.startswith(f"{d}.{w},")] for w in WLS}
        assert rows["random"] == rows["constant"] == rows["idle"] and rows["random"]
    act = (wl_study / "net_activity.csv").read_text(encoding="utf-8").splitlines()
    assert sum(1 for l in act if ",ALL,bin" in l) == 9 * 20


def test_workload_tier_events(wl_study):
    ev = [json.loads(l) for l in (wl_study / "events.jsonl").read_text(encoding="utf-8").splitlines()]
    (plan,) = [e for e in ev if e["type"] == "plan"]
    assert plan["units"] == 12 and plan["workloads"] == "random constant idle"
    ends = [e for e in ev if e["type"] == "unit_end"]
    assert len(ends) == 12 and all(e["status"] == "ok" for e in ends)
    assert {e["unit"] for e in ends if "workload" in e} == {f"{d}.{w}" for d in DESIGNS for w in WLS}
    assert next(e for e in ev if e["type"] == "driver_start")["script_version"] == "activity-16"


def test_workload_analyses(wl_study):
    import analyze_activity as A
    import analyze_aged as G

    paths, _ = A.load_activity(wl_study)
    info = A.apply_saif(wl_study, paths)
    assert set(info) == {f"{d}.{w}" for d in DESIGNS for w in WLS}
    assert all(v["matched"] == v["rows"] > 0 for v in info.values())
    md, table, _ = G.analyse(wl_study)
    assert {row[0] for row in table[1:]} == set(info)


def test_real_xsim_commands(tmp_path):
    out = tmp_path / "wl"
    out.mkdir()
    _run(out, "workload", REAL_XSIM)
    xelab = [l for l in (out / "cmds.txt").read_text(encoding="utf-8").splitlines() if l.startswith("xelab")]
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
    xelab = [l for l in (out / "cmds.txt").read_text(encoding="utf-8").splitlines() if l.startswith("xelab")]
    assert len(xelab) == 3 and not any("WORKLOAD=" in l for l in xelab)
    rv = [l for l in xelab if "tb_picorv32_activity" in l]
    assert len(rv) == 1 and "firmware.hex" in rv[0] and "firmware_const" not in rv[0]
    des = (out / "design_paths.csv").read_text(encoding="utf-8").strip().splitlines()[1:]
    assert {r.split(",")[0] for r in des} == set(DESIGNS)


def test_firmware_variants():
    sys.path.insert(0, str(LOCAL / "tb"))
    import make_picorv32_firmware as F

    assert F.selftest()
    for name, prog in F.VARIANTS.items():
        words = [int(l, 16) for l in (LOCAL / "tb" / name).read_text(encoding="utf-8").split()]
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
    rows = [l.split(" ", 1) for l in (out / "cwds.txt").read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 27
    dirs = {Path(d).resolve() for _, d in rows}
    assert dirs == {(out / f"sim_{d}.{w}").resolve() for d in DESIGNS for w in WLS}
    info = (out / "run_info.txt").read_text(encoding="utf-8")
    assert "ERROR" not in info and info.count("saif ok") == 9


def test_wrong_snapshot_is_rejected(tmp_path):
    """A top scope with another clock (the other study's snapshot) must not be accepted."""
    out = tmp_path / "bad"
    out.mkdir()
    bad = REAL_XSIM.replace('puts $fh "SCOPES_TOP: $::TOP"',
                            'puts $fh "SCOPES_TOP: [string map {CLK_HALF_PERIOD= CLK_HALF_PERIOD=9} $::TOP]"')
    _run(out, "workload", bad)
    info = (out / "run_info.txt").read_text(encoding="utf-8")
    assert info.count("simulated snapshot is not this one") == 9 and "saif ok" not in info


def test_timing_tier(tmp_path):
    """tier timing: per design one functional and one SDF-annotated timing simulation (UG900)."""
    out = tmp_path / "tim"
    out.mkdir()
    sdf_mock = REAL_XSIM + 'set ::SDF {}\nproc write_sdf {args} { lappend ::SDF $args; close [open [lindex $args end] w] }\n'
    _run(out, "timing", sdf_mock)
    info = (out / "run_info.txt").read_text(encoding="utf-8")
    assert "ERROR" not in info and info.count("saif ok") == 6
    assert info.count("timing simulation: 0 timing-violation messages") == 3
    labels = {f"{d}.{m}" for d in DESIGNS for m in ("func", "timing")}
    des = (out / "design_paths.csv").read_text(encoding="utf-8").strip().splitlines()[1:]
    assert {r.split(",")[0] for r in des} == labels
    xelab = [l for l in (out / "cmds.txt").read_text(encoding="utf-8").splitlines() if l.startswith("xelab")]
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
    ev = [json.loads(l) for l in (out / "events.jsonl").read_text(encoding="utf-8").splitlines()]
    assert next(e for e in ev if e["type"] == "plan")["units"] == 9
    assert sum(1 for e in ev if e["type"] == "timing_check") == 3


def _saif(path, nets, tb="tb_aes"):
    path.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(f"   ({n} (T0 {t0}) (T1 {t1}) (TX 0) (TC {tc}))" for n, (t0, t1, tc) in nets.items())
    path.write_text(f"(SAIFILE\n(SAIFVERSION \"2.0\")\n(DIVIDER / )\n(TIMESCALE 1 ps)\n(DURATION 1000000)\n"
                    f"(INSTANCE {tb}\n (INSTANCE dut\n  (NET\n{body}\n  )\n )\n)\n)\n", encoding="utf-8")


def test_compare_timesim(tmp_path):
    import compare_timesim as C

    f = {"a": (500000, 500000, 100), "b": (980000, 20000, 4)}
    _saif(tmp_path / "sim_aes.func" / "activity.saif", f)
    _saif(tmp_path / "sim_aes.timing" / "activity.saif", {"a": (499000, 501000, 400), "b": (980000, 20000, 12)})
    (tmp_path / "sim_aes.func" / "step3_xsim.log").write_text("aes op 0 result 431a1d17 at 1\n", encoding="utf-8")
    (tmp_path / "sim_aes.timing" / "step3_xsim.log").write_text(
        "aes op 0 result 431a1d17 at 1\nWARNING: Timing violation in scope x $setuphold (posedge C)\n", encoding="utf-8")
    _saif(tmp_path / "sim_sha256.func" / "activity.saif", f, "tb_sha256")
    _saif(tmp_path / "sim_sha256.timing" / "activity.saif", {"a": (300000, 700000, 90), "b": (980000, 20000, 4)}, "tb_sha256")
    (tmp_path / "sim_sha256.func" / "step3_xsim.log").write_text("sha256 op 0 digest ca18983e at 1\n", encoding="utf-8")
    (tmp_path / "sim_sha256.timing" / "step3_xsim.log").write_text("sha256 op 0 digest f986ded3 at 1\n", encoding="utf-8")
    md, rows = C.analyse(tmp_path)
    r = {x["design"]: x for x in rows}
    assert r["aes"]["usable"] == 1 and r["aes"]["toggles_ratio_all"] == pytest.approx(412 / 104, abs=1e-3)
    assert r["aes"]["timing_check_messages"] == 1 and r["aes"]["testbench_results_equal"] == "yes"
    assert r["sha256"]["usable"] == 0 and r["sha256"]["nets_dsp_gt_tol"] == 1
    assert r["sha256"]["testbench_results_equal"] == "no"


@pytest.mark.parametrize("tier,variants,designs", [
    ("mix", ["random", "mix90", "mix50", "mix10", "idle"], ["aes", "sha256"]),
    ("mitigate", ["random", "idle", "idle_toggle", "keep64", "keep1024"], ["aes", "sha256"]),
    ("seeds", ["seed0", "seed1", "seed2", "seed3", "seed4"], ["aes", "sha256"]),
    ("simlen", ["len50", "len100", "len200", "len400", "len800"], ["aes", "picorv32", "sha256"]),
    ("workload:sha512,chacha,blake2s", ["random", "constant", "idle"], ["sha512", "chacha", "blake2s"]),
])
def test_new_tiers(tmp_path, tier, variants, designs):
    """S3-S6 variants: labels, generics on the xelab line, snapshot guard, simulated time."""
    out = tmp_path / "t"
    out.mkdir()
    _run(out, tier, REAL_XSIM)
    info = (out / "run_info.txt").read_text(encoding="utf-8")
    assert "ERROR" not in info and info.count("saif ok") == len(variants) * len(designs), info[-2000:]
    labels = {f"{d}.{v}" for d in designs for v in variants}
    des = (out / "design_paths.csv").read_text(encoding="utf-8").strip().splitlines()[1:]
    assert {r.split(",")[0] for r in des} == labels
    xelab = [l for l in (out / "cmds.txt").read_text(encoding="utf-8").splitlines() if l.startswith("xelab")]
    assert len(xelab) == len(labels)
    if tier == "mix":
        assert sum("ACTIVE_PERCENT=10" in l for l in xelab) == 2 and sum("WORKLOAD=5" in l for l in xelab) == 6
    if tier == "mitigate":
        assert sum("KEEPALIVE_N=1024" in l and "WORKLOAD=4" in l for l in xelab) == 2
        assert sum("WORKLOAD=3" in l for l in xelab) == 2
    if tier == "seeds":
        assert sum("SEED=" in l for l in xelab) == 8 and not any("SEED=0" in l for l in xelab)
    if tier == "simlen":
        runs = sorted(int(x) for x in __import__("re").findall(r"run (\d+) us", "".join(
            p.read_text(encoding="utf-8") for p in out.glob("sim_aes.len*/sim.tcl"))))
        assert runs == [50, 100, 200, 400, 800]
    if tier.startswith("workload:"):
        assert any("work.tb_chacha" in l for l in xelab) and any("work.tb_blake2s" in l for l in xelab)


def test_kpaths_tier(tmp_path):
    out = tmp_path / "k"
    out.mkdir()
    _run(out, "kpaths", REAL_XSIM)
    info = (out / "run_info.txt").read_text(encoding="utf-8")
    assert "ERROR" not in info and "reports for" in info


POWER_MOCK = r'''
set ::READ_SAIF {}
rename read_saif _mock_read_saif
proc read_saif {args} { lappend ::READ_SAIF $args; return "INFO: matched" }
proc report_power {args} {
    set f [lindex $args [expr {[lsearch $args -file] + 1}]]
    set fh [open $f w]
    puts $fh "| Total On-Chip Power (W)  | 0.104 |\n| Dynamic (W)              | 0.033 |\n| Device Static (W)        | 0.071 |\n| Junction Temperature (C) | 25.5 |"
    close $fh
}
proc report_switching_activity {args} {
    set f [lindex $args [expr {[lsearch $args -file] + 1}]]
    set fh [open $f w]; puts $fh "| Name | Static Probability | Signal Rate |"; foreach n [lindex $args end] { puts $fh "| $n | 0.5 | 12.5 |" }; close $fh
}
'''


def test_power_tier(tmp_path):
    out = tmp_path / "p"
    out.mkdir()
    _run(out, "power", REAL_XSIM + POWER_MOCK)
    info = (out / "run_info.txt").read_text(encoding="utf-8")
    assert "ERROR" not in info and info.count("saif ok") == 3, info[-1500:]
    rows = list(csv.DictReader(open(out / "power.csv", encoding="utf-8")))
    assert len(rows) == 3 * 2 * 3 and {r["mode"] for r in rows} == {"vectorless", "saif"}
    assert all(r["tj_C"] == "25.5" and r["total_W"] == "0.104" for r in rows)
    plain = (out / "sim_aes.random" / "activity_plain.saif").read_text(encoding="utf-8")
    assert "(INSTANCE tb_aes\n" in plain or "(INSTANCE  tb_aes\n" in plain
    assert (out / "reports" / "swact_aes.random_saif.txt").exists()


def test_clock_tier(tmp_path):
    out = tmp_path / "c"
    out.mkdir()
    _run(out, "clock", REAL_XSIM)
    info = (out / "run_info.txt").read_text(encoding="utf-8")
    assert "ERROR" not in info and "clock source HD.CLK_SRC" in info, info[-1500:]
    for d in ("aes", "picorv32", "sha256"):
        for k in ("setup", "hold"):
            assert (out / "reports" / f"clk_{k}_{d}.random_Slow.txt".replace("_Slow", "")).exists()
    assert len((out / "hold_paths.csv").read_text(encoding="utf-8").splitlines()) > 1


def test_analyze_power(tmp_path):
    import analyze_power as AP

    out = tmp_path / "p"
    out.mkdir()
    _run(out, "power", REAL_XSIM + POWER_MOCK)
    md, pt, vt = AP.analyse(out)
    assert len(pt) == 1 + 18 and all(r[8] == 0.5 for r in pt[1:] if r[3] == 25.0)   # mock Tj 25.5 at every ambient
    assert "## S7" in md and any(r[1] == "vectorless" and r[2] > 0 for r in vt[1:])
    assert AP.g_envelope("7s", 100.0) > AP.g_envelope("7s", 25.0) > 0


CLK_REPORT = """#### path 0
Slack (MET) :             0.500ns  (required time - arrival time)
    Location             Delay type                Incr(ns)  Path(ns)    Netlist Resource(s)
  -------------------------------------------------------------------    -------------------
                         (clock clk rise edge)        0.000     0.000 r
    BUFGCTRL_X0Y0        BUFG (Prop_bufg_I_O)         0.100     0.100 r  clk_BUFG_inst/O
                         net (fo=100, routed)         1.000     1.100    clk_BUFG
                         net (fo=10, routed)          0.400     1.500    clk_leaf_a
    SLICE_X0Y0           FDRE                                         r  a_reg/C
  -------------------------------------------------------------------    -------------------
    SLICE_X0Y0           FDRE (Prop_fdre_C_Q)         0.456     1.956 r  a_reg/Q
                         net (fo=1, routed)           1.000     2.956    a
    SLICE_X1Y0           FDRE                                         r  b_reg/D
  -------------------------------------------------------------------    -------------------

                         (clock clk rise edge)       10.000    10.000 r
    BUFGCTRL_X0Y0        BUFG (Prop_bufg_I_O)         0.100    10.100 r  clk_BUFG_inst/O
                         net (fo=100, routed)         1.000    11.100    clk_BUFG
                         net (fo=10, routed)          0.300    11.400    clk_leaf_b
    SLICE_X1Y0           FDRE                                         r  b_reg/C
                         clock pessimism              0.100    11.500
  -------------------------------------------------------------------
                         required time                         11.500
                         arrival time                          -2.956
  -------------------------------------------------------------------
                         slack                                  0.500
"""


def test_analyze_clock_math(tmp_path):
    import analyze_aged as AG
    import analyze_clock as AC

    seg = AC.segments(CLK_REPORT.split("\n", 1)[1])
    a, b, c = (AC.seg_elements(s) for s in seg)
    assert [e["kind"] for e in a] == ["cell", "net", "net"] and [e["kind"] for e in b] == ["cell", "net"]
    (tmp_path / "reports").mkdir()
    (tmp_path / "reports" / "clk_setup_x.txt").write_text(CLK_REPORT, encoding="utf-8")
    (tmp_path / "reports" / "clk_hold_x.txt").write_text(CLK_REPORT, encoding="utf-8")
    res = AC.report_slacks(tmp_path, "x", "setup", {"a": 0.5}, "7s")
    (idx, slack, aged, ncommon, nclk), = res
    assert nclk == 2                                            # clk_leaf_a and clk_leaf_b after the common path
    assert slack == 0.5 and ncommon == 2                        # BUFG output pin and clk_BUFG are common
    aL = AG.a_logic("7s")
    aR = AG.R_MID * aL
    w = 1.0                                                     # static model
    da, db, dc = aR * 0.4, aL * 0.456 + aR * 1.0, aR * 0.3
    assert aged["static"] == pytest.approx(0.5 - da - db + dc)
    hold = AC.report_slacks(tmp_path, "x", "hold", {"a": 0.5}, "7s")[0][2]
    assert hold["static"] == pytest.approx(0.5 + da + db - dc)
    assert aged["wp224"] > aged["static"]
