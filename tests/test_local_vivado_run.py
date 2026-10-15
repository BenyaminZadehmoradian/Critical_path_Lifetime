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
    info = (out_dir / "run_info.txt").read_text()
    assert "ERROR" not in info and "done" in info
    assert len((out_dir / "ro_chain_paths.csv").read_text().strip().splitlines()) == 1 + 4 * 3
    assert len(list((out_dir / "reports").glob("ro_*_*.txt"))) == 12
    rows = (out_dir / "design_paths.csv").read_text().strip().splitlines()
    assert len(rows) == 1 + 3 * 3


@needs_tcl
def test_sites_come_from_the_device_and_avoid_masked_block(out_dir):
    import re
    info = (out_dir / "run_info.txt").read_text()
    m = re.search(r"bases \(X Y\): near (\d+) (\d+), far (\d+) (\d+)", info)
    assert m
    x0, y0, x1, y1 = map(int, m.groups())
    for x, y in ((x0, y0), (x1, y1)):
        assert not (10 <= x <= 29 and y <= 99) and x <= 65 and y + 15 <= 149
    assert x1 > x0
    # every fixed stage was applied (placed_stages column)
    for line in (out_dir / "ro_chain_paths.csv").read_text().splitlines()[1:]:
        mode, n, placed = line.split(",")[:3]
        assert int(placed) == (0 if mode == "free" else int(n))


@needs_tcl
def test_classification_by_ref_name(out_dir):
    import csv
    with open(out_dir / "ro_chain_paths.csv") as fh:
        r = next(csv.DictReader(fh))
    assert int(r["n_lut"]) == int(r["n_stages"]) + 1 and int(r["n_other"]) == 0
    with open(out_dir / "design_paths.csv") as fh:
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
    assert "unconditional (report)" in text and "p10–p90 of critical paths" in text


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
