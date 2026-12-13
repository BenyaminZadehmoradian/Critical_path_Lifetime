"""Tier spread of run_activity.tcl (activity-13, review 2026-10-28 SYNTHESIS item 1) under tclsh with mocked Vivado:
five placer directives (two passes) plus one tight-closure implementation per design, each simulated with the
random workload; labels <design>.<impl>.random.<part>; periods.csv; read by the S15 analysis."""

import csv
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "scripts"))
pytestmark = pytest.mark.skipif(shutil.which("tclsh") is None, reason="tclsh not installed")

from test_workload import _run  # noqa: E402

DIRS = ("Default", "Explore", "ExtraTimingOpt", "ExtraNetDelay_high", "WLDrivenBlockPlacement", "tight")
PART = "xc7a35tcpg236-1"


@pytest.fixture(scope="module")
def spread(tmp_path_factory):
    return _run(tmp_path_factory.mktemp("spread"), "spread:aes,picorv32")


def test_labels_and_periods(spread):
    labels = {r["design"] for r in csv.DictReader(open(spread / "design_paths.csv", encoding="utf-8"))}
    assert labels == {f"{d}.{i}.random.{PART}" for d in ("aes", "picorv32") for i in DIRS}
    for lab in labels:
        assert (spread / "reports" / f"des_{lab}_Slow.txt").exists()
        assert (spread / f"sim_{lab}" / "activity.saif").exists()
    per = list(csv.DictReader(open(spread / "periods.csv", encoding="utf-8")))
    for d in ("aes", "picorv32"):
        for i in DIRS[:-1]:
            assert len([r for r in per if r["design"] == d and r["impl"] == i]) == 2
        t = [r for r in per if r["design"] == d and r["impl"] == "tight"]
        # mocked WNS 0.25 ns stays above 2 % of the period: all four passes, period lowered each time
        assert len(t) == 4 and all(float(a["period_ns"]) > float(b["period_ns"]) for a, b in zip(t, t[1:]))
    assert (spread / "run_info.txt").read_text(encoding="utf-8").rstrip().endswith("done")
    log = (spread / "run_info.txt").read_text(encoding="utf-8")
    assert "tight pass 4" in log and "WLDrivenBlockPlacement pass 2" in log


def test_s15_reads_spread(spread):
    import s15_element_model_v2 as M
    one = lambda f, v: 1.0
    x, y = M.duty28(M.P["f28"]["duty_table"]["condition"])
    d, dmax = M.make_dfun(x, y)
    cfg = {"7s": {"g": M.P["f28"]["g_delay"], "f_ro": M.P["f28"]["f_RO"], "r": M.P["f28"]["r"],
                  "cases": {"v2_bound": (lambda v: dmax, one), "v2_activity": (d, M.ffac28)}}}
    rec = M.analyse_run(spread, cfg)
    assert {r["design"] for r in rec} == {f"{d}.{i}.random.{PART}" for d in ("aes", "picorv32") for i in DIRS}
    assert all(r["margin_v2_bound"] >= r["margin_v2_activity"] - 1e-12 for r in rec)
