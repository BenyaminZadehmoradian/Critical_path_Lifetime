"""Run vivado/local_run/run_resources.tcl under tclsh with mocked Vivado commands and check
that analyze_resources.py recovers the synthetic truth of tests/fixtures/vivado_mock_resources.tcl:
pin offsets A1..A6 = 0.08/0.06/0.04/0.03/0.01/0 ns booked in the net on 7 series and in the
LUT on xczu parts, the corrected net shares, all eleven designs on both parts."""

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

A7, ZU = "xc7a35tcpg236-1", "xczu3eg-sbva484-1-i"
TRUTH = {"A1": 0.08, "A2": 0.06, "A3": 0.04, "A4": 0.03, "A5": 0.01, "A6": 0.0}


@pytest.fixture(scope="module")
def study(tmp_path_factory):
    out = tmp_path_factory.mktemp("res")
    script = (
        f'source {{{FIX / "vivado_mock.tcl"}}}\n'
        f'source {{{FIX / "vivado_mock_resources.tcl"}}}\n'
        f'set argv [list full {{{out}}} {A7} {ZU} xc7a200tsbg484-1]\n'
        f'source {{{LOCAL / "run_resources.tcl"}}}\n'
    )
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=600)
    assert r.returncode == 0, r.stderr[-3000:]
    return out


def test_driver_completes(study):
    info = (study / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done")
    assert "ERROR part xc7a200tsbg484-1 not available" in info
    assert "ERROR:" not in info.replace("ERROR: [Coretcl", "") and "ERROR only" not in info
    ro = (study / "ro_paths.csv").read_text(encoding="utf-8").strip().splitlines()[1:]
    assert len(ro) == 2 * 8 * 3 * 3                  # parts x (lut1, A1..A6, dual) x placements x corners
    des = (study / "design_paths.csv").read_text(encoding="utf-8").strip().splitlines()[1:]
    designs = {r.split(",")[0] for r in des}
    assert len(designs) == 11 and "neorv32" in designs and "biriscv" in designs
    assert len(des) == 11 * 2 * 2 * 3               # designs x parts x corners x 3 mock paths
    pins = (study / "pins.csv").read_text(encoding="utf-8")
    assert "SLICE_X2Y2/A6LUT/A3" in pins and "EE2BEG0" in pins
    assert "SLICE_X2Y2/AMUX,CLBLM_L_AMUX" in pins and "SLICE_X2Y2/B,CLBLM_L_B" in pins


def test_pin_table_and_booking(study):
    import analyze_resources as R

    recs = R.chain_records(study, R.load_pins(study))
    tab = R.pin_table(recs)
    for p, v in TRUTH.items():
        assert tab[(A7, "Slow")][p]["dnet"] == pytest.approx(v, abs=1e-3), p     # 7 series: in the net
        assert tab[(A7, "Slow")][p]["dlut"] == pytest.approx(0, abs=1e-3)
        assert tab[(ZU, "Slow")][p]["dlut"] == pytest.approx(v, abs=1e-3), p     # UltraScale+: in the LUT
        assert tab[(ZU, "Slow")][p]["dnet"] == pytest.approx(0, abs=1e-3)
    assert tab[(A7, "Fast")]["A1"]["dnet"] == pytest.approx(0.08 * 0.6, abs=1e-3)


def test_corrections(study):
    import analyze_resources as R

    pins = R.load_pins(study)
    recs = R.chain_records(study, pins)
    tab = R.pin_table(recs)
    ch = R.chain_shares(recs, tab)
    a1 = ch[(A7, "Slow", "lut6", "A1", "column")]
    a6 = ch[(A7, "Slow", "lut6", "A6", "column")]
    assert a1["f"] > a6["f"] and a6["f_corr"] == pytest.approx(a6["f"])
    # corrected net of an A1 stage equals the net of an A6 stage at the same placement
    assert a1["f_corr"] * (a1["net"] + a1["lut"]) == pytest.approx(a6["net"], abs=1e-3)
    zu = ch[(ZU, "Slow", "lut6", "A1", "column")]
    assert zu["f_corr"] == pytest.approx(zu["f"])                 # nothing to move on UltraScale+
    des = R.design_shares(R.design_records(study, pins, tab))
    d = des[("picorv32", A7, "Slow")]
    # paths: nets 0.30+0.04, 0.40, 0.50; LUTs 0.124 x2; FF 0.456 -> corrected removes 0.04
    tot = 0.34 + 0.40 + 0.50 + 0.248 + 0.456
    assert d["f"] == pytest.approx((0.34 + 0.40 + 0.50) / tot, abs=2e-3)
    assert d["f_corr"] == pytest.approx((0.30 + 0.40 + 0.50) / tot, abs=2e-3)
    assert d["n_carry"] == 1


def test_summary(study):
    import analyze_resources as R

    text, rows = R.analyse(study)
    assert "Pin delay relative to A6" in text and "Table 3.3" in text
    assert "correlation with Table 3.3" in text
    assert "Routing-node fit" in text
    assert {r[0] for r in rows} == {A7, ZU}
    assert all(r[13] <= r[14] for r in rows)


def test_lut_output_table(study):
    import analyze_resources as R

    assert R.out_category("SLICE_X2Y2/AMUX") == "xMUX"
    assert R.out_category("SLICE_X2Y2/B") == "direct" and R.out_category("SLICE_X0Y0/C_O") == "direct"
    assert R.out_category("intrasite") == "intrasite" and R.out_category("?") == "?"
    assert R.route_category("CLBLM_L_AMUX") == "xMUX" and R.route_category("CLBLL_LL_A") == "direct"
    tab = R.lut_output_table(study, R.load_pins(study))
    # mock: lut0 -> AMUX, lut1 -> B; every design path has both LUTs (carry paths only lut0)
    assert tab[(A7, "Slow", "xMUX")]["n"] > 0 and tab[(A7, "Slow", "direct")]["n"] > 0
    assert tab[(A7, "Slow", "xMUX")]["n"] > tab[(A7, "Slow", "direct")]["n"]
    et = R.lut_edge_table(study)
    assert et and all(k[2] in ("r->r", "r->f", "f->r", "f->f", "?->r", "?->f") for k in et)
    text, _ = R.analyse(study)
    assert "LUT arc delay by slice output" in text and "input -> output edge" in text


def test_unwrap_ultrascale_report():
    """UltraScale+ prints the delays of a cell on the next line (run 5 on xczu3eg)."""
    import analyze_resources as R

    txt = ("    SLICE_X16Y58         FDRE (Prop_BFF_SLICEM_C_Q)\n"
           "                                                      0.095     3.262 r  ff/Q\n"
           "                         net (fo=1, routed)           0.053     3.315    q\n"
           "    SLICE_X16Y59                                                      r  u/I0\n"
           "    SLICE_X16Y59         LUT6 (Prop_A6LUT_SLICEM_I0_O)\n"
           "                                                      0.179     3.656 r  u/O\n"
           "                         net (fo=1, routed)           0.186     3.842    n[1]\n")
    st = R.parse_stages(txt)
    assert st[0]["ref"] == "FDRE" and st[0]["cell_ns"] == 0.095
    assert st[1]["ref"] == "LUT6" and st[1]["cell_ns"] == 0.179 and st[1]["in_pin"] == "u/I0"
    assert "Prop_A6LUT_SLICEM_I0_O)  0.179" in R.unwrap(txt)
