"""Run vivado/local_run/run_vivado.tcl under tclsh with mocked Vivado commands, then the
Python analysis, and check that known synthetic routing shares are recovered."""

import shutil
import subprocess
from pathlib import Path

import pytest

from fpga_aging import factor_bounds

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "vivado" / "local_run"
MOCK = ROOT / "tests" / "fixtures" / "vivado_mock.tcl"

pytestmark = pytest.mark.skipif(shutil.which("tclsh") is None, reason="tclsh not installed")


@pytest.fixture(scope="module")
def out_dir(tmp_path_factory):
    out = tmp_path_factory.mktemp("vivado_out")
    if not (LOCAL / "logic_mesh.v").exists():
        subprocess.run(["python", str(LOCAL / "gen_logic_mesh.py")], check=True)
    script = (
        f'source {{{MOCK}}}\n'
        f'set argv [list xc7a35tcpg236-1 {{{out}}}]\n'
        f'source {{{LOCAL / "run_vivado.tcl"}}}\n'
    )
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=60)
    assert r.returncode == 0, r.stderr
    return out


def test_driver_writes_all_rows(out_dir):
    rows = (out_dir / "ro_chain_paths.csv").read_text().strip().splitlines()
    assert len(rows) == 1 + 4 * 3
    info = (out_dir / "run_info.txt").read_text()
    assert "ERROR" not in info and "done" in info
    assert "Data Path Delay" in (out_dir / "report_example.txt").read_text()


def test_fixed_placement_sites(out_dir):
    info = (out_dir / "run_info.txt").read_text()
    # column mode, 8 stages: two slices, four LUT BELs each, in stage order
    assert "chain sites: SLICE_X20Y50 SLICE_X20Y50 SLICE_X20Y50 SLICE_X20Y50 SLICE_X20Y51" in info
    assert "missing site" not in info


def test_analysis_recovers_synthetic_shares(out_dir):
    import sys
    sys.path.insert(0, str(LOCAL))
    from analyze_local import analyse, path_shares, ro_shares

    ro = ro_shares(out_dir / "ro_chain_paths.csv")
    for mode, route in {"column": 0.15, "free": 0.30, "one_per_slice": 0.35, "spread": 1.50}.items():
        assert ro[mode]["f_ro"] == pytest.approx(route / (route + 0.10), abs=1e-3)
    fp = path_shares(out_dir / "mesh_paths.csv")
    assert sorted(fp) == pytest.approx([0.5, 0.6, 0.7])     # CARRY path excluded
    text = analyse(out_dir)
    assert "unconditional (report)" in text and "f_path median" in text


def test_measured_ro_range_narrows_envelope():
    base = factor_bounds()
    narrow = factor_bounds(f_path=0.6, f_ro_range=(0.6, 0.94))
    assert base.k_min <= narrow.k_min <= narrow.k_max <= base.k_max
    with pytest.raises(ValueError):
        factor_bounds(f_ro_range=(0.8, 0.2))
