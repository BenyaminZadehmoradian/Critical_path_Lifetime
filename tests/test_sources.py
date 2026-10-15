"""Reproduce numbers PUBLISHED IN THE SOURCES from the transcribed parameters.

If a parameter were mistyped in params/*.yaml, or a unit convention were wrong,
these independent published values would not be reproduced.
"""

import math

import pytest
from scipy.stats import norm

from fpga_aging import (
    HOURS_PER_YEAR,
    SECONDS_PER_HOUR,
    celsius_to_kelvin,
    load_bti_statistical,
    load_device,
    load_naouss,
)
from fpga_aging.params import load_yaml

ART = load_device("artix7")
ZUS = load_device("zynq_usp")
STAT = load_bti_statistical()


# --- Coutet Table 30 (p.174) from Table 29 + Eq. (108) -----------------------------
@pytest.mark.parametrize(
    "key,p",
    [("t50", 0.5), ("t10", 0.10), ("t1", 0.01), ("t0_1", 0.001)],
)
def test_coutet_table30_quantiles(key, p):
    pub = ART.raw["bti_statistical"]["published_table30_years"][key]
    T, V = celsius_to_kelvin(100.0), 1.05  # 100 °C, Vnom + 5 %
    years = STAT.quantile_h(p, T, V) / HOURS_PER_YEAR
    assert years == pytest.approx(pub, rel=0.005)


def test_coutet_table30_mttf_discrepancy_is_documented():
    """Published MTTF (1586 y) is not Eq. (112); it equals t50*exp(sigma/4)."""
    T, V = celsius_to_kelvin(100.0), 1.05
    t50 = STAT.median_h(T, V) / HOURS_PER_YEAR
    eq112 = STAT.mttf_h(T, V) / HOURS_PER_YEAR
    assert eq112 == pytest.approx(1789, abs=2)
    assert t50 * math.exp(STAT.sigma / 4) == pytest.approx(1586, rel=0.002)
    assert abs(eq112 - 1586) / 1586 > 0.10


# --- Coutet Table 35 (p.181) internal consistency -----------------------------------
def test_coutet_table35_quantiles_consistent_with_table34_sigma():
    pub = ART.raw["hci_statistical"]["published_table35_years"]
    sigma_implied = math.log(pub["t0_1"] / pub["t50"]) / norm.ppf(0.001)
    assert sigma_implied == pytest.approx(1.52, abs=0.01)  # Table 34, p.180, 10 % criterion
    # same exp(sigma/4) pattern for the published MTTF
    assert pub["MTTF"] / pub["t50"] == pytest.approx(math.exp(sigma_implied / 4), rel=0.001)


# --- Coutet Eq. (111) statement, p.172 ----------------------------------------------
def test_coutet_eq111_values_stated_in_text():
    dc1 = ART.bti["DC1_exp"]
    assert dc1.Ea_eV / dc1.n == pytest.approx(0.6, abs=0.01)
    assert dc1.gamma_per_V / dc1.n == pytest.approx(18, abs=0.2)


# --- Coutet HCI time unit (p.178): max observed drift ~0.7 % after >16,000 h ---------
def test_hci_time_unit_seconds_reproduces_max_observed_drift():
    hci = ART.hci
    T, V, f = celsius_to_kelvin(-30.0), 1.5, 800e6
    d_s = abs(float(hci.drift_percent(16000 * SECONDS_PER_HOUR, T, V, f)))
    d_h = abs(float(hci.drift_percent(16000, T, V, f)))
    assert d_s == pytest.approx(0.7, rel=0.1)
    assert d_h < 0.05  # hours would be ~40x too small


# --- Sobas Table 4.4 (p.157): a(V,T) rows for both devices ----------------------------
@pytest.mark.parametrize(
    "dev,model,vnom,col",
    [
        ("zynq_usp", "DC0_exp", 0.85, "DC0"),
        ("zynq_usp", "DC1_exp", 0.85, "DC1"),
        ("artix7", "DC0_exp", 1.0, "Artix_DC0"),
        ("artix7", "DC1_exp", 1.0, "Artix_DC1"),
    ],
)
@pytest.mark.parametrize("row,vfac,tc", [("Vnom_25C", 1.0, 25.0), ("Vnom1p2_115C", 1.2, 115.0)])
def test_sobas_table44_amplitudes(dev, model, vnom, col, row, vfac, tc):
    pub = load_yaml("sobas2023_zynqusp_16nm.yaml")["bti_drift"]["published_amplitudes_x1e3"][row][col]
    m = load_device(dev).bti[model]
    a = m.amplitude(celsius_to_kelvin(tc), vfac * vnom) * 1e3
    # Table values are printed to 2-3 significant digits
    assert a == pytest.approx(pub, rel=0.03)


def test_sobas_stated_ratios_p157():
    """'ten times lower at Vnom, 25 °C; 1.5 times lower at 1.2 Vnom, 115 °C' (p.157)."""
    za = ZUS.bti["DC0_exp"].amplitude(celsius_to_kelvin(25), 0.85)
    aa = ART.bti["DC0_exp"].amplitude(celsius_to_kelvin(25), 1.0)
    assert aa / za == pytest.approx(10, rel=0.15)
    zb = ZUS.bti["DC0_exp"].amplitude(celsius_to_kelvin(115), 1.02)
    ab = ART.bti["DC0_exp"].amplitude(celsius_to_kelvin(115), 1.2)
    assert ab / zb == pytest.approx(1.5, rel=0.1)


# --- Naouss Eq. (4.5), p.63: A = z * (B + Kf)^2 ---------------------------------------
def test_naouss_fall_coefficients_satisfy_eq45():
    p = load_yaml("naouss2016_cyclone3_65nm.yaml")["nbti_lut"]
    n = load_naouss()
    assert n.A == pytest.approx(p["z_fall_per_ps"] * (n.B + n.Kf) ** 2, rel=0.01)


def test_naouss_sign_behaviour_p72():
    """Duty ~0: fall degrades, rise improves. Duty ~1: rise degrades, fall improves."""
    n = load_naouss()
    assert n.fall_ps(3000, 0.0) > 0 and n.rise_ps(3000, 0.0) < 0
    assert n.rise_ps(3000, 1.0) > 0 and n.fall_ps(3000, 1.0) < 0
