"""Campaign 2026-10 drivers (run_impl.tcl, run_ulmro.tcl) under tclsh with mocked Vivado
commands, their analyses, analyze_aged.py on the archived run 6, and the campaign plan."""

import csv
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "vivado" / "local_run"
FIX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(LOCAL))

tcl = pytest.mark.skipif(shutil.which("tclsh") is None, reason="tclsh not installed")
MOCKS = [FIX / "vivado_mock.tcl", FIX / "vivado_mock_resources.tcl", FIX / "vivado_mock_campaign.tcl"]


def run_tcl(driver, args):
    script = "".join(f"source {{{m}}}\n" for m in MOCKS)
    script += "set argv [list " + " ".join(f"{{{a}}}" for a in args) + "]\n"
    script += f"source {{{LOCAL / driver}}}\n"
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=900)
    assert r.returncode == 0, r.stderr[-3000:]
    return r


@pytest.fixture(scope="module")
def impl_study(tmp_path_factory):
    out = tmp_path_factory.mktemp("impl")
    run_tcl("run_impl.tcl", ["full", str(out), "xc7a35tcpg236-1", "xc7a35tcpg236-2", "xc7a200tsbg484-1"])
    return out


@pytest.fixture(scope="module")
def ulm_study(tmp_path_factory):
    out = tmp_path_factory.mktemp("ulm")
    run_tcl("run_ulmro.tcl", ["quick", str(out), "xc7z010clg400-1"])
    return out


@tcl
def test_impl_driver(impl_study):
    info = (impl_study / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done"), info[-2000:]
    assert "ERROR part xc7a200tsbg484-1 not available" in info
    bad = [l for l in info.splitlines() if "ERROR" in l and "xc7a200t" not in l]
    assert not bad, bad[:5]
    conds = list(csv.DictReader(open(impl_study / "conditions.csv", encoding="utf-8")))
    names = {c["condition"] for c in conds}
    # 26 conditions, part_2 and part_3 need parts that are missing / not given
    assert {"base", "guard_flat", "guard_aware", "part_1", "grade_hot", "dens_85", "syn_retime"} <= names
    assert "part_2" not in names and "part_3" not in names
    assert len({c["design"] for c in conds}) == 11
    flat = [c for c in conds if c["condition"] == "guard_flat"][0]
    assert float(flat["guard_value_ns"]) == pytest.approx(1.56 * 0.0334 * float(flat["period_ns"]), rel=1e-3)
    aware = [c for c in conds if c["condition"] == "guard_aware"][0]
    assert int(aware["n_guard_constraints"]) == 3          # three mock paths
    assert not (impl_study / "dcp").exists()               # checkpoints deleted


@tcl
def test_impl_analysis(impl_study):
    import analyze_impl as AI

    text, rows = AI.analyse(impl_study)
    hdr = rows[0]
    base = [dict(zip(hdr, r)) for r in rows[1:] if r[1] == "base" and r[0] == "picorv32"][0]
    assert base["f_path"] is not None and base["rho_corr"] is not None
    assert base["aged_wns_ns"] < base["wns_ns"]
    assert 0 < base["aged_margin"] < 0.1
    assert "Guard-band strategies" in text and "syn_perf" in text


@tcl
def test_ulm_driver_and_analysis(ulm_study, tmp_path):
    info = (ulm_study / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done") and "ERROR" not in info, info[-2000:]
    rows = list(csv.DictReader(open(ulm_study / "ulmro_sites.csv", encoding="utf-8")))
    assert len(rows) == 48
    r0 = rows[0]
    assert r0["n0_belpin"] == "A1" and r0["n3_belpin"] == "A5" and r0["n2_belpin"] == "A6" and r0["n1_belpin"] == "A4"
    assert r0["fb_belpin"] == "A6"
    import analyze_ulmro as U

    x = int(r0["x"])
    p = U.site_period(r0, "slow_max")
    net = 2 * (300 + 150 + 100 + 250) / 1000 * (0.9 if x % 2 else 1.0)
    assert p == pytest.approx(net + 4 * (0.124 + 0.130), rel=1e-3)
    # pattern file: measured = half the Vivado frequency, odd columns 5 % faster
    pat = tmp_path / "pat.csv"
    with open(pat, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["slice_x", "slice_y", "f_rel_systematic", "f_mean_MHz"])
        for r in rows:
            w.writerow([r["x"], r["y"], 1, 0.5 * 1000 / U.site_period(r, "slow_max")])
    text, _ = U.analyse(ulm_study, pat)
    assert "measured / Vivado frequency median 0.500" in text
    assert "per-site correlation of the relative patterns 1.000" in text


def test_aged_on_run6():
    import analyze_aged as AG

    text, table, weights = AG.analyse(LOCAL / "results_run6")
    rows = {r[0]: r for r in table[1:]}
    assert set(rows) == {"aes", "picorv32", "sha256"}
    for d, r in rows.items():
        assert r[7] > r[8] >= 0, d                     # activity lowers the margin
        assert 0.03 < r[7] < 0.06, d                   # all-static margin near kappa*g*rho
    assert AG.a_logic("7s") * (1 - 0.30 * (1 - 0.57)) == pytest.approx(1.56 * 0.0334, rel=1e-9)


def test_campaign_plan():
    import run_campaign as C
    import provenance as PV
    import start_run as S

    labels = [s[0] for s in C.STUDIES]
    assert len(labels) == len(set(labels))
    for label, kind, parts, cost, purpose in C.STUDIES:
        assert kind in S.DRIVER and kind in PV.INPUTS and kind in C.ANALYSES, label
        for f in PV.INPUTS[kind]:
            assert (ROOT / f).exists(), f
        for script in C.ANALYSES[kind]:
            assert (LOCAL / script).exists(), script
    assert C.main(["--list"]) == 0


@tcl
def test_impl_guard_tier(tmp_path):
    """tier guard: base / guard_flat / guard_aware on every design; guard_aware reuses the
    routed base netlist so every endpoint name exists (impl-2 smoke run: 102 of 300 missing)."""
    run_tcl("run_impl.tcl", ["guard", str(tmp_path), "xc7a35tcpg236-1"])
    info = (tmp_path / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done") and "not found" not in info
    assert info.count("reuse of the routed base netlist: 1") == 11
    conds = list(csv.DictReader(open(tmp_path / "conditions.csv", encoding="utf-8")))
    assert {c["condition"] for c in conds} == {"base", "guard_flat", "guard_aware"}
    assert len(conds) == 33
    assert not (tmp_path / "dcp").exists()


@tcl
def test_impl_design_subset(tmp_path):
    """tier full:<designs> runs only those designs, in the given order (resume after a crash)."""
    run_tcl("run_impl.tcl", ["guard:xgmii_tx,serv", str(tmp_path), "xc7a35tcpg236-1"])
    conds = list(csv.DictReader(open(tmp_path / "conditions.csv", encoding="utf-8")))
    assert [c["design"] for c in conds][::3] == ["xgmii_tx", "serv"]
    import start_run as S
    assert S._tier("full:serv,biriscv") == "full:serv,biriscv"
    with pytest.raises(__import__("argparse").ArgumentTypeError):
        S._tier("full:../x")


@tcl
def test_impl_spread_tier(tmp_path):
    """tier spread: base / guard_flat / guard_aware under the default and four placer
    directives; guard_aware reuses the routed base netlist and is placed with the variant."""
    run_tcl("run_impl.tcl", ["spread:serv", str(tmp_path), "xc7a35tcpg236-1"])
    info = (tmp_path / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done") and "ERROR" not in info, info[-2000:]
    assert info.count("reuse of the routed base netlist: 1") == 5
    conds = list(csv.DictReader(open(tmp_path / "conditions.csv", encoding="utf-8")))
    names = [c["condition"] for c in conds]
    assert len(names) == 15 and names[:3] == ["base", "guard_flat", "guard_aware"]
    assert {"base.pl_explore", "guard_flat.pl_wldriven", "guard_aware.pl_netdelay"} <= set(names)
    aw = [c for c in conds if c["condition"] == "guard_aware.pl_timing"][0]
    assert "place_dir;ExtraTimingOpt" in aw["settings"] and aw["guard"] == "aware"
    import start_run as S
    assert S._tier("spread") == "spread"


def test_weight_models_s2():
    import analyze_aged as AG

    r0, f0 = AG.naouss_shift(0.0)
    assert (round(r0, 3), round(f0, 3)) == (-2.642, 6.117)            # Naouss 2026 Eq. 14, Table 3, 3000 h
    assert round(max(AG.naouss_shift(0.5)), 3) == 2.099
    W = AG.WEIGHT_MODELS
    assert W["static"](0.5) == 1 and W["wp224"](0.5) == 0.1 and W["sobas"](0.5) == pytest.approx(1 / 3)
    assert W["wp224"](0.01) == 1 and W["naouss_worst"](0.0) == 1 and W["naouss_worst"](None) == 1
    assert W["naouss_worst"](0.5) == pytest.approx(2.099 / 6.117, abs=1e-3)
    text, table, weights = AG.analyse(LOCAL / "results_run6")
    for row in weights[1:]:
        m = dict(zip(weights[0], row))
        assert m["margin_static"] >= m["margin_naouss_mean"] and m["margin_sobas"] >= m["margin_wp224"]
