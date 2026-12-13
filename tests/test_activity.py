"""Run vivado/local_run/run_activity.tcl under tclsh with mocked Vivado/xsim commands and check
that analyze_activity.py recovers the synthetic truth of tests/fixtures/vivado_mock_activity.tcl."""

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


@pytest.fixture(scope="module")
def study(tmp_path_factory):
    out = tmp_path_factory.mktemp("act")
    script = (
        f'source {{{FIX / "vivado_mock.tcl"}}}\n'
        f'source {{{FIX / "vivado_mock_resources.tcl"}}}\n'
        f'source {{{FIX / "vivado_mock_activity.tcl"}}}\n'
        f'set argv [list full {{{out}}} xc7a35tcpg236-1]\n'
        f'source {{{LOCAL / "run_activity.tcl"}}}\n'
    )
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=600)
    assert r.returncode == 0, r.stderr[-3000:]
    return out


def test_driver_completes(study):
    info = (study / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done")
    assert "ERROR" not in info and "failed" not in info
    assert "saif ok" in info
    des = (study / "design_paths.csv").read_text(encoding="utf-8").strip().splitlines()[1:]
    assert {r.split(",")[0] for r in des} == {"picorv32", "aes", "sha256"}
    for d in ("aes", "picorv32", "sha256"):
        assert (study / f"sim_{d}" / "activity.saif").exists()
        assert (study / f"sim_{d}" / "netlist.v").exists()
    act = (study / "net_activity.csv").read_text(encoding="utf-8").splitlines()
    assert act[0].startswith("design,path_index,net,fanout,type,static_probability")
    assert sum(1 for l in act if ",ALL,bin" in l) == 3 * 20
    arcs = (study / "arcs.csv").read_text(encoding="utf-8")
    assert "aes,0,lut0,LUT6,SLICE_X2Y2,A6LUT,1,lut0/I2,SLICE_X2Y2/A6LUT/A3" in arcs
    assert "aes,0,lut1,LUT6,SLICE_X2Y2,B6LUT,0,lut1/I0,SLICE_X2Y2/B6LUT/A6" in arcs


def test_analysis_recovers_truth(study):
    import analyze_activity as A

    saif = (study / "sim_aes" / "activity.saif").read_text(encoding="utf-8")
    assert "\\allnet\\[7\\]" in saif                     # escaped identifiers as xsim writes them
    paths, hist = A.load_activity(study)
    info = A.apply_saif(study, paths)
    assert info["aes"]["nets_all"] == 1004 and info["aes"]["duration_s"] == pytest.approx(1e-6)
    assert info["aes"]["matched"] == info["aes"]["rows"] == 12          # 3 paths x (clk, a, b, c)
    ps = A.path_net_stats(paths)
    for d in ("aes", "picorv32", "sha256"):
        s = ps[d]
        assert s["saif"] is True
        assert s["nets"] == 9                                   # 3 paths x 3 data nets (clock excluded)
        assert s["sp_static_share"] == pytest.approx(2 / 3)     # b (0.02) and c (0.97)
        assert s["sp_mid_share"] == pytest.approx(1 / 3)        # a (0.50)
        assert s["rate_max_mts"] == pytest.approx(100.0)
        assert s["tpc_max"] == pytest.approx(100.0 / (1000.0 / s["period_ns"]))
    md, table, _ = A.analyse(study)
    assert "SAIF aes: 1004 nets, simulated 1.0 us, path-net rows matched 12/12" in md
    a = A.arc_classes(study)["aes"]
    assert a["arcs"] == 5                                       # p0, p1: 2 LUT arcs; carry: 1
    assert a["share_slow"] == pytest.approx(3 / 5)
    assert a["slow_on_fractured"] == pytest.approx(1.0) and a["fast_on_fractured"] == pytest.approx(0.0)
    assert a["edge_dependent_groups"] == 0
    assert "## Q4 LUT arc classes" in md and table[0][0] == "design" and len(table) == 4
    # whole-design histogram from the SAIF: 400 of 1004 nets static (300 at 0.02, 100 at 0.97, b, c)
    assert "| aes | 1004 | 0.400 |" in md


def test_start_run_activity_kind(tmp_path):
    import start_run
    import provenance as P

    assert start_run.main(["activity", "--tier", "full", "--purpose", "t", "--runs-dir", str(tmp_path),
                           "--dry-run", "--allow-dirty"]) == 0
    (d,) = list(tmp_path.iterdir())
    m = P.read_manifest(d)
    assert any(a.endswith("vivado/local_run/run_activity.tcl") for a in m["command_args"])
    assert "vivado/local_run/tb/firmware.hex" in m["inputs_sha256"]


def test_firmware_encoder_selftest():
    sys.path.insert(0, str(LOCAL / "tb"))
    import make_picorv32_firmware as F

    assert F.selftest()
    words = [int(l, 16) for l in (LOCAL / "tb" / "firmware.hex").read_text(encoding="utf-8").split()]
    assert words == F.PROG


def test_parse_saif_xsim_generic_top_name(tmp_path):
    """xsim names the top "tb_aes(CLK_HALF_PERIOD=4.948)" when -generic_top is used (run-6
    smoke test 4); testbench nets must be dropped and dut nets kept without the prefix."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "vivado" / "local_run"))
    import analyze_activity as a
    f = tmp_path / "x.saif"
    f.write_text("(SAIFILE (TIMESCALE 1 ps) (DURATION 1000)\n"
                 "(INSTANCE tb_aes\\(CLK_HALF_PERIOD\\=4\\.948\\)\n"
                 " (NET (clk (T0 500) (T1 500) (TC 20)))\n"
                 " (INSTANCE dut (NET (core/x\\[0\\] (T0 900) (T1 100) (TC 3))))))\n", encoding="utf-8")
    nets, dur = a.parse_saif(f, strip="tb_aes/dut")
    assert set(nets) == {"core/x[0]"}
    assert nets["core/x[0]"] == (900.0, 100.0, 3.0)
    assert abs(dur - 1e-9) < 1e-18
