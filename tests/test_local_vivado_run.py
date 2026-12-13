"""Run vivado/local_run/run_vivado.tcl under tclsh with mocked Vivado commands, then the
Python analysis, and check that known synthetic delays are recovered. Also pins the
parser to the text of a real Vivado 2025.2.1 report (run 1)."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from fpga_aging import factor_bounds

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "vivado" / "local_run"
MOCK = ROOT / "tests" / "fixtures" / "vivado_mock.tcl"
sys.path.insert(0, str(LOCAL))

needs_tcl = pytest.mark.skipif(shutil.which("tclsh") is None, reason="tclsh not installed")


@pytest.fixture(scope="module")
def out_dir(tmp_path_factory):
    out = tmp_path_factory.mktemp("vivado_out")
    script = (
        f'source {{{MOCK}}}\n'
        f'set argv [list xc7a35tcpg236-1 {{{out}}}]\n'
        f'source {{{LOCAL / "run_vivado.tcl"}}}\n'
    )
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=120)
    assert r.returncode == 0, r.stderr
    return out


@needs_tcl
def test_driver_runs_without_errors(out_dir):
    info = (out_dir / "run_info.txt").read_text(encoding="utf-8")
    assert "ERROR" not in info and "done" in info
    assert len((out_dir / "ro_chain_paths.csv").read_text(encoding="utf-8").strip().splitlines()) == 1 + 4 * 3
    assert len(list((out_dir / "reports").glob("ro_*_*.txt"))) == 12
    rows = (out_dir / "design_paths.csv").read_text(encoding="utf-8").strip().splitlines()
    assert len(rows) == 1 + 3 * 3


@needs_tcl
def test_sites_come_from_the_device_and_avoid_masked_block(out_dir):
    import re
    info = (out_dir / "run_info.txt").read_text(encoding="utf-8")
    m = re.search(r"bases \(X Y\): near (\d+) (\d+), far (\d+) (\d+)", info)
    assert m
    x0, y0, x1, y1 = map(int, m.groups())
    for x, y in ((x0, y0), (x1, y1)):
        assert not (10 <= x <= 29 and y <= 99) and x <= 65 and y + 15 <= 149
    assert x1 > x0
    # every fixed stage was applied (placed_stages column)
    for line in (out_dir / "ro_chain_paths.csv").read_text(encoding="utf-8").splitlines()[1:]:
        mode, n, placed = line.split(",")[:3]
        assert int(placed) == (0 if mode == "free" else int(n))


@needs_tcl
def test_classification_by_ref_name(out_dir):
    import csv
    with open(out_dir / "ro_chain_paths.csv", encoding="utf-8") as fh:
        r = next(csv.DictReader(fh))
    assert int(r["n_lut"]) == int(r["n_stages"]) + 1 and int(r["n_other"]) == 0
    with open(out_dir / "design_paths.csv", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert sum(int(x["n_carry"]) for x in rows) == 3


@needs_tcl
def test_analysis_recovers_synthetic_values(out_dir):
    from analyze_local import analyse, design_shares, ro_regression, ro_shares

    ro = ro_shares(out_dir)
    reg = ro_regression(out_dir / "ro_chain_paths.csv")
    for mode, net in {"column": 0.15, "free": 0.30, "one_per_slice": 0.35, "spread": 1.50}.items():
        assert ro[mode]["lut_ns"] == pytest.approx(0.124)
        assert ro[mode]["net_ns"] == pytest.approx(net)
        assert ro[mode]["f_ro"] == pytest.approx(net / (net + 0.124), abs=1e-9)
        assert reg[mode] == pytest.approx(net / (net + 0.124), abs=1e-6)
    des = design_shares(out_dir / "design_paths.csv")
    assert set(des) == {"picorv32", "aes", "sha256"}
    for d in des.values():
        assert sorted(d["crit"]) == pytest.approx([0.5, 0.6, 0.7])
        assert sorted(d["lut_only"]) == pytest.approx([0.5, 0.6])
    text = analyse(out_dir)
    assert "unconditional (report)" in text and "design medians" in text


def test_parser_on_real_vivado_report_text():
    """Excerpt of reports/ro_column_8 from the real Vivado 2025.2.1 run 1 (free placement)."""
    from analyze_local import parse_chain_report

    text = """
    SLICE_X0Y0           LUT1 (Prop_lut1_I0_O)        0.124     5.727 r  launch_ff_inst/O
                         net (fo=1, routed)           0.633     6.360    n[0]
    SLICE_X1Y1           LUT1 (Prop_lut1_I0_O)        0.124     6.484 r  g_stage[0].u_lut/O
                         net (fo=1, routed)           0.264     6.748    n[1]
    SLICE_X1Y1           LUT1 (Prop_lut1_I0_O)        0.124     6.872 r  g_stage[1].u_lut/O
                         net (fo=1, routed)           0.585     7.457    n[2]
    SLICE_X0Y1           LUT1 (Prop_lut1_I0_O)        0.124    10.980 r  g_stage[2].u_lut/O
                         net (fo=1, routed)           0.000    10.980    n[3]
"""
    luts, nets = parse_chain_report(text)
    assert luts == [0.124, 0.124, 0.124]
    assert nets == [0.264, 0.585]          # n[0] (from the launch side) and n[3] (to the FF) excluded


def test_measured_ro_range_narrows_envelope():
    base = factor_bounds()
    narrow = factor_bounds(f_path=0.6, f_ro_range=(0.6, 0.94))
    assert base.k_min <= narrow.k_min <= narrow.k_max <= base.k_max
    with pytest.raises(ValueError):
        factor_bounds(f_ro_range=(0.8, 0.2))


# ---- real Vivado 2025.2.1 run 3 (committed data) --------------------------------------
RUN3 = LOCAL / "results_run3"


def test_run3_placements_applied_and_no_errors():
    info = (RUN3 / "run_info.txt").read_text(encoding="utf-8")
    assert "ERROR" not in info and "done" in info and "script_version: 2.1" in info
    for line in (RUN3 / "ro_chain_paths.csv").read_text(encoding="utf-8").splitlines()[1:]:
        mode, n, placed = line.split(",")[:3]
        assert int(placed) == (0 if mode == "free" else int(n))


def test_run3_values_match_params_and_paper():
    import numpy as np
    from analyze_local import design_shares, ro_shares
    from fpga_aging import resource_factor
    from fpga_aging.params import load_yaml

    p = load_yaml("path_mapping_factors.yaml")
    ref = p["vivado_sta_run3"]
    ro = ro_shares(RUN3)
    for m, v in ref["ro_chain_net_share"].items():
        assert ro[m]["f_ro"] == pytest.approx(v, abs=5e-4)
        assert ro[m]["lut_ns"] == pytest.approx(ref["lut1_delay_ns"])
    des = design_shares(RUN3 / "design_paths.csv")
    for n, v in ref["critical_path_net_share"].items():
        if n == "design_medians_range":
            continue
        assert float(np.median(des[n]["crit"])) == pytest.approx(v["median"], abs=5e-4)
    meds = sorted(float(np.median(d["crit"])) for d in des.values())
    fp = (meds[0], meds[-1])
    assert fp == pytest.approx(ref["critical_path_net_share"]["design_medians_range"], abs=5e-4)
    r = p["routing_to_lut_ratio"]["range_used"]
    fro_all = [ref["ro_chain_net_share"][m] for m in ref["dense_placements"]]
    fro = (min(fro_all), max(fro_all))
    rho = [resource_factor(a, b, c) for a in fp for b in fro for c in r]
    assert (min(rho), max(rho)) == pytest.approx(ref["rho_dense"], abs=2e-3)
    assert resource_factor(0.74, 0.70, 0.5) == pytest.approx(ref["rho_at_centre"], abs=0.01)
    # margin range quoted in the paper: K = 1.56 rho, 20 y, 100 °C, 1.05 V
    from fpga_aging import celsius_to_kelvin, load_device, required_delay_margin_percent
    m1 = required_delay_margin_percent(load_device("artix7").bti_models("exp"), 20, celsius_to_kelvin(100), 1.05)
    assert 1.56 * min(rho) * m1 == pytest.approx(4.4, abs=0.05)
    assert 1.56 * max(rho) * m1 == pytest.approx(6.2, abs=0.05)
    # direction of the proxy bias: moving LUT delay from net to logic lowers rho
    from analyze_local import design_shares_shifted
    fro0 = ro["column"]["f_ro"]
    fro5 = (ro["column"]["net_ns"] - 0.05) / (ro["column"]["net_ns"] + ro["column"]["lut_ns"])
    fp0 = design_shares_shifted(RUN3 / "design_paths.csv", "picorv32", 0.0)
    fp5 = design_shares_shifted(RUN3 / "design_paths.csv", "picorv32", 0.05)
    assert (fro5, fp5) == pytest.approx((0.584, 0.692), abs=2e-3)
    assert resource_factor(fp5, fro5, 0.5) < resource_factor(fp0, fro0, 0.5)
