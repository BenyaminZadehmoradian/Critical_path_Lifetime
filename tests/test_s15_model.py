"""Model v2 of study S15: published values of Sobas & Marc MR 2023 reproduced by the 16 nm duty model."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
S13 = ROOT / "studies" / "S13_coutet_dynamic_stress" / "weights.csv"
pytestmark = pytest.mark.skipif(not S13.exists(), reason="S13 results missing")


def test_recovery_fraction_at_half_duty():
    import s15_element_model_v2 as M
    rc = M.P["f16"]["duty_model"]["recovery"]
    rf0 = 1 / (1 + rc["B0"] * 1.0 ** rc["beta0"])
    rf1 = 1 / (1 + rc["B1"] * 1.0 ** rc["beta1"])
    assert round(rf0, 2) == 0.52 and round(rf1, 2) == 0.45          # MR 2023 p. 6


def test_static_edges_against_fig6_reading():
    import s15_element_model_v2 as M
    fall0, _ = M.edges16(0.0, 373.15, 0.85, 4000)
    _, rise1 = M.edges16(1.0, 373.15, 0.85, 4000)
    assert abs(fall0 - 1.649) < 0.15 and abs(rise1 - 1.320) < 0.15   # S14 kappa.csv (Fig. 6, 4000 h)


def test_duty_factor_endpoints():
    import s15_element_model_v2 as M
    x, y = M.duty28("Tj 115 degC, 1.10 V, 25 Hz")
    assert abs(y[0] - 9.54 / 6.22) < 1e-3
    f, ymax = M.make_dfun(x, y)
    assert f(None) == ymax and f(0.02) == pytest.approx(y[0]) and f(0.97) == pytest.approx(y[-1])
