"""Run vivado/local_run/run_sweep.tcl under tclsh with the mocked Vivado commands and check
that the analysis recovers the synthetic effects built into the mock:
speed grade scales LUT and net alike (f unchanged), Fast corner scales nets x0.6 and LUTs
x0.8, pin A6 removes 0.08 ns of net per stage, industrial grade +2 % on nets, the dual
style has 0.10 ns intra nets, SpreadLogic_high x1.3 on design nets, a missing part is
logged and skipped."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "vivado" / "local_run"
MOCK = ROOT / "tests" / "fixtures" / "vivado_mock.tcl"
sys.path.insert(0, str(LOCAL))

pytestmark = pytest.mark.skipif(shutil.which("tclsh") is None, reason="tclsh not installed")


@pytest.fixture(scope="module")
def sweep_dir(tmp_path_factory):
    out = tmp_path_factory.mktemp("sweep")
    script = (
        f'source {{{MOCK}}}\n'
        f'set argv [list full {{{out}}} xc7a35tcpg236-1 xc7a35tcpg236-2 xc7a200tsbg484-1]\n'
        f'source {{{LOCAL / "run_sweep.tcl"}}}\n'
    )
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=300)
    assert r.returncode == 0, r.stderr
    return out


def test_sweep_driver_completes_and_skips_missing_part(sweep_dir):
    info = (sweep_dir / "run_info.txt").read_text(encoding="utf-8")
    assert "done" in info
    assert "ERROR part xc7a200tsbg484-1 not available" in info
    assert "ERROR only" not in info and "ERROR:" not in info.replace("ERROR: [Coretcl", "")
    ro_rows = (sweep_dir / "ro_sweep.csv").read_text(encoding="utf-8").strip().splitlines()[1:]
    # part1: 2 grades x 5 variants x 3 modes x 2 n x 2 corners; part2: commercial only
    assert len(ro_rows) == 120 + 60
    des_rows = (sweep_dir / "design_sweep.csv").read_text(encoding="utf-8").strip().splitlines()[1:]
    assert len(des_rows) == 3 * 13 * 2 * 3        # 3 designs x 13 runnable conditions x 2 corners x 3 paths


def test_sweep_main_effects_recover_mock_multipliers(sweep_dir):
    from analyze_sweep import design_table, main_effects_ro, ro_table

    ro = ro_table(sweep_dir)
    eff = {(f, l): (v, d) for f, l, v, d in main_effects_ro(ro)}
    base = 0.15 / (0.15 + 0.124)
    assert eff[("baseline", "xc7a35tcpg236-1 / commercial / Slow / lut1 / - / column")][0] == pytest.approx(base, abs=1e-3)
    assert abs(eff[("part", "xc7a35tcpg236-2")][1]) < 0.01                     # speed grade: both scaled
    assert eff[("corner", "Fast")][0] == pytest.approx(0.09 / (0.09 + 0.0992), abs=1e-3)
    assert eff[("grade", "industrial")][0] == pytest.approx(0.153 / (0.153 + 0.124), abs=1e-3)
    assert eff[("pin (LUT6, vs A1)", "A6")][0] == pytest.approx(0.07 / (0.07 + 0.124), abs=1e-3)
    assert eff[("style", "dual (pin -)")][0] == pytest.approx(0.10 / (0.10 + 0.124), abs=1e-3)
    des = design_table(sweep_dir)
    b = des[("picorv32", "base", "Slow")]["f_path"]
    assert b == pytest.approx(0.6, abs=1e-6)                                   # median of 0.5, 0.6, 0.7
    assert des[("picorv32", "place_spread", "Slow")]["f_path"] == pytest.approx(1.56 / (0.8 + 1.56), abs=1e-6)
    assert des[("picorv32", "density_85", "Slow")]["f_path"] > b
    assert des[("picorv32", "speed_2", "Slow")]["f_path"] == pytest.approx(b, abs=1e-6)
    assert des[("picorv32", "period_tight", "Slow")]["period_ns"] == pytest.approx(0.8 * 9.75, abs=1e-3)


def test_sweep_summary_written(sweep_dir):
    from analyze_sweep import analyse

    text, rows = analyse(sweep_dir)
    assert "one factor at a time" in text and "Composition factor over the whole sweep" in text
    assert rows[0][:2] == ["all chain styles", "all"] and rows[0][2] < rows[0][3]
    assert "Input-pin delay at identical placement" in text
