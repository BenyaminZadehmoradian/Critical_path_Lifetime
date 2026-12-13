"""Tiers spreadwl and tightb of run_activity.tcl (activity-14, review 2026-10-31 V2/V3) under tclsh with mocked
Vivado, and the snapshot check at the default half period (run 20261028T073551Z, aes.tight on xc7a35t)."""

import csv
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
pytestmark = pytest.mark.skipif(shutil.which("tclsh") is None, reason="tclsh not installed")

from test_workload import REAL_XSIM, _run  # noqa: E402

PART = "xc7a35tcpg236-1"
DIRS = ("Default", "Explore", "ExtraTimingOpt", "ExtraNetDelay_high", "WLDrivenBlockPlacement", "tight")

# timing that, like xczu3eg in run 20261028T203546Z, keeps a residual positive slack while it is met:
# WNS 0.4 ns down to P = 7.2 ns, -0.3 ns below
STEP = r'''
rename get_property _gp_tb
proc get_property {name obj} {
    if {$name eq "SLACK"} { return [expr {$::MOCK_PERIOD >= 7.2 - 1e-9 ? 0.4 : -0.3}] }
    return [_gp_tb $name $obj]
}
'''


# WNS 0.1 ns < 2 % of 10 ns: 'tight' keeps pass 1, simulated at P = 10 ns (half period 5.0, the default)
SMALL = r'''
rename get_property _gp_sw
proc get_property {name obj} {
    if {$name eq "SLACK"} { return 0.1 }
    return [_gp_sw $name $obj]
}
'''


@pytest.fixture(scope="module")
def spreadwl(tmp_path_factory):
    return _run(tmp_path_factory.mktemp("spreadwl"), "spreadwl:aes", REAL_XSIM + SMALL)


@pytest.fixture(scope="module")
def tightb(tmp_path_factory):
    return _run(tmp_path_factory.mktemp("tightb"), "tightb:aes", REAL_XSIM + STEP)


def test_spreadwl_labels(spreadwl):
    info = (spreadwl / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done") and "ERROR" not in info
    labels = {r["design"] for r in csv.DictReader(open(spreadwl / "design_paths.csv", encoding="utf-8"))}
    assert labels == {f"aes.{i}.{w}.{PART}" for i in DIRS for w in ("random", "idle")}
    for lab in labels:
        assert (spreadwl / f"sim_{lab}" / "activity.saif").exists()
    # idle simulations pass WORKLOAD=2 to xelab
    cmds = (spreadwl / "cmds.txt").read_text(encoding="utf-8")
    assert "WORKLOAD=2" in cmds


def test_snapshot_check_at_default_half_period(spreadwl):
    # 'tight' stops at pass 1 (P = 10 ns, half period 5.0 = testbench default, not printed by xsim);
    # the check must accept it (activity-13 rejected it)
    per = [r for r in csv.DictReader(open(spreadwl / "periods.csv", encoding="utf-8")) if r["impl"] == "tight"]
    info = (spreadwl / "run_info.txt").read_text(encoding="utf-8")
    assert "snapshot is not this one" not in info
    assert len(per) == 1 and float(per[0]["period_ns"]) == 10.0
    # the xsim scope of that simulation carries no CLK_HALF_PERIOD, and its SAIF was accepted
    assert (spreadwl / f"sim_aes.tight.random.{PART}" / "activity.saif").exists()
    nets = [r for r in csv.DictReader(open(spreadwl / "net_activity.csv", encoding="utf-8"))
            if r["design"] == f"aes.tight.random.{PART}" and r["path_index"] != "ALL"]
    assert nets and all(r["saif"] == "1" for r in nets)


def test_tightb_search(tightb):
    info = (tightb / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done") and "ERROR" not in info
    per = [(float(r["period_ns"]), float(r["wns_ns"])) for r in csv.DictReader(open(tightb / "periods.csv", encoding="utf-8"))]
    P = [p for p, _ in per]
    # 10.0 -> ... -> 7.2 (met) -> 6.8 (failed) -> 7.0 (bisection, failed) -> pass limit -> 7.2 again (final)
    assert P[:8] == pytest.approx([10.0, 9.6, 9.2, 8.8, 8.4, 8.0, 7.6, 7.2])
    assert P[8:] == pytest.approx([6.8, 7.0, 7.2])
    assert per[-1][1] >= 0
    assert "shortest met period 7.2" in info
    labels = {r["design"] for r in csv.DictReader(open(tightb / "design_paths.csv", encoding="utf-8"))}
    assert labels == {f"aes.tightb.{w}.{PART}" for w in ("random", "idle")}
    rows = [r for r in csv.DictReader(open(tightb / "design_paths.csv", encoding="utf-8"))]
    assert {float(r["period_ns"]) for r in rows} == {7.2}
