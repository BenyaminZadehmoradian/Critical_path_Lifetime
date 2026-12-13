"""Unit checks of the helpers of studies S22 (per-design margins) and S25 (model variants)."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

NETLIST = r'''
// header comment with sim_x.random
module top (clk, a, y);
  input clk; input a; output y;
  wire n1;
  (* SOFT_HLUTNM = "x" *)
  LUT2 #(
    .INIT(4'h8))
    \u_and[0]_i_1
       (.I0(a),
        .I1(1'b1),
        .O(n1));
  sub core
       (.x(n1),
        .y(y));
endmodule
module sub (x, y);
  input x; output y;
  wire \bus[3] ;
  LUT6 #(.INIT(64'h0000000000000001)) g0
       (.I0(x), .I1(\bus[3] ), .I2(x), .I3(x), .I4(x), .I5(x), .O(y));
endmodule
'''


def test_lut_pins_hierarchy_escapes_constants(tmp_path):
    import s25_model_variants as S
    f = tmp_path / "netlist.v"
    f.write_text(NETLIST, encoding="utf-8")
    pins = S.lut_pins(f, "top")
    assert pins["u_and[0]_i_1"] == {"I0": "a", "O": "n1"}          # constant input dropped
    assert pins["core/g0"]["I1"] == "core/bus[3]"                     # escaped bus net, hierarchy prefix
    assert pins["core/g0"]["O"] == "core/y"


def test_margin_definitions():
    import s25_model_variants as S
    res = [(0.2, 0.3), (0.5, 0.1)]                                    # (slack, ageing)
    mP, mC, wns = S.margin(res, 10.0)
    assert wns == pytest.approx(0.2)
    assert mP == pytest.approx(100 * (0.2 - (-0.1)) / 10.0)
    assert mC == pytest.approx(100 * 0.3 / 9.8)


def test_workload_classes():
    import s22_per_design_margins as S
    assert S.workload_class("") == "random"
    assert S.workload_class("seed0") == "random"
    assert S.workload_class("idle") == "idle"
