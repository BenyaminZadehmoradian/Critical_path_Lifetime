"""Run 4 (sensitivity sweep, Vivado 2025.2.1): numbers pinned from the real reports.

The analysis is re-run from results_run4/ and compared with the values adopted in
params/path_mapping_factors.yaml (vivado_sta_run4), so neither can drift silently.
"""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "vivado" / "local_run"
sys.path.insert(0, str(LOCAL))
sys.path.insert(0, str(ROOT / "src"))

import analyze_sweep as A  # noqa: E402
import provenance as P  # noqa: E402
from fpga_aging.params import load_yaml  # noqa: E402

RUN4 = LOCAL / "results_run4"
R_LO, R_HI = 0.4737, 0.6667


@pytest.fixture(scope="module")
def data():
    return A.ro_table(RUN4), A.design_table(RUN4), (RUN4 / "run_info.txt").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def block():
    return load_yaml("path_mapping_factors.yaml")["vivado_sta_run4"]


def test_study_complete_and_pinned(block):
    m = P.read_manifest(RUN4)
    assert m["status"] == "complete" and m["tool"]["error_lines"] == 0 and m["tool"]["finished"]
    assert P.sha256_file(RUN4 / P.MANIFEST) == block["source_manifest_sha256"]


def test_counts(data, block):
    ro, des, _ = data
    assert len([k for k in ro if k[5] != "spread"]) == block["ro_combinations"] == 150
    assert len(des) == block["design_runs"] == 84
    assert all(v["n_paths"] >= 1587 for v in des.values())


def test_baseline_is_first_part(data):
    ro, _, info = data
    assert A.baseline_key(ro, info)[:3] == ("xc7a35tcpg236-1", "commercial", "Slow")
    eff = {(f, l): v for f, l, v, _ in A.main_effects_ro(ro, info)}
    assert eff[("baseline", "xc7a35tcpg236-1 / commercial / Slow / lut1 / - / column")] == pytest.approx(0.709, abs=5e-4)


def test_ranges_match_params(data, block):
    ro, des, _ = data
    fro = [d["f_ro"] for k, d in ro.items() if k[5] != "spread"]
    fp = [v["f_path"] for v in des.values()]
    assert [round(min(fro), 3), round(max(fro), 3)] == block["f_ro_range"]
    assert [round(min(fp), 3), round(max(fp), 3)] == block["f_path_range"]
    for name, key in (("all chain styles", "rho_all_styles"),
                      ("two stages per LUT6_2 (Coutet Fig. 111 packing)", "rho_coutet_packing"),
                      ("LUT1 (router picks the pin)", "rho_lut1")):
        flt = dict(A.RO_SUBSETS)[name]
        lo, hi = A.rho_range([d["f_ro"] for k, d in ro.items() if k[5] != "spread" and flt(k)], fp, R_LO, R_HI)
        assert [round(lo, 3), round(hi, 3)] == block[key], name
    met = [v["f_path"] for v in des.values() if v["wns_ns"] >= 0]
    assert len(met) == 62
    lo, hi = A.rho_range(fro, met, R_LO, R_HI)
    assert [round(lo, 3), round(hi, 3)] == block["rho_timing_met_only"]


def test_pin_delay_is_booked_as_net(data, block):
    ro, _, _ = data
    ps = A.pin_separation(ro)
    assert len(ps) == 30
    assert all(r["lut_spread_ns"] == 0 for r in ps)            # same LUT cell delay on every pin
    assert all(r["a1_minus_a6"] > r["a3_minus_a6"] > 0 for r in ps)
    for part, (lo, hi) in block["pin_delay_a1_minus_a6_ns"].items():
        v = [r["a1_minus_a6"] for r in ps if r["part"] == part and r["corner"] == "Slow"]
        assert [round(min(v), 3), round(max(v), 3)] == [lo, hi], part
    # LUT1 nets track the fast pin A6, not A1: the router picks the pin of a LUT1
    assert all(abs(r["net_lut1"] - r["net_a6"]) < 0.04 for r in ps)


def test_industrial_grade_has_no_effect(data):
    ro, des, _ = data
    for k, d in ro.items():
        if k[1] == "industrial":
            c = ro[(k[0], "commercial") + k[2:]]
            assert (d["lut_ns"], d["net_ns"]) == (c["lut_ns"], c["net_ns"])
    assert {(d, c) for d, c, _ in A.identical_to_base(des) if c == "grade_ind"} == \
        {("aes", "grade_ind"), ("picorv32", "grade_ind"), ("sha256", "grade_ind")}
