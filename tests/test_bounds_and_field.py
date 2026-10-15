"""Edge/resource-mix bounds, field consistency check, and the Amouri comparison."""

import math

import pytest

from fpga_aging import (
    TimingPath,
    celsius_to_kelvin,
    factor_bounds,
    implied_cumulative_drift,
    implied_exponent,
    load_device,
    required_delay_margin_percent,
    resource_factor,
    solve_lifetime,
    xfel_checks,
)
from fpga_aging.params import load_yaml

ART = load_device("artix7")
EXP = ART.bti_models("exp")
T70 = celsius_to_kelvin(70)
PATH = TimingPath(10.0, 9.7)


# ---- delay factor K -------------------------------------------------------------
def test_k1_is_backward_compatible():
    assert PATH.failure_drift_percent_for(1.0) == pytest.approx(PATH.failure_drift_percent, abs=1e-12)
    assert solve_lifetime(PATH, EXP, T70, 1.0, delay_factor=1.0).t_fail_years == pytest.approx(47.94, abs=0.01)


def test_k_criterion_gives_zero_slack():
    for K in (0.5, 2.0, 4.0):
        r = solve_lifetime(PATH, EXP, T70, 1.0, delay_factor=K)
        nu = float(ART.bti["DC0_exp"].drift_percent(r.t_fail_h, T70, 1.0))
        assert PATH.T_req_ns - float(PATH.delay_ns(nu, delay_factor=K)) == pytest.approx(0.0, abs=1e-9)


def test_k2_lifetime_scaling():
    """Lifetime ratio = (nu*_K / nu*_1)^(1/n) exactly; ~K^(-1/n) for small drifts."""
    t1 = solve_lifetime(PATH, EXP, T70, 1.0).t_fail_years
    t2 = solve_lifetime(PATH, EXP, T70, 1.0, delay_factor=2.0).t_fail_years
    assert t2 == pytest.approx(3.60, abs=0.01)
    exact = (PATH.failure_drift_percent_for(2.0) / PATH.failure_drift_percent) ** (1 / 0.2620)
    assert t2 / t1 == pytest.approx(exact, rel=1e-9)
    assert t2 / t1 == pytest.approx(2 ** (-1 / 0.2620), rel=0.07)


# ---- sourced ratios ---------------------------------------------------------------
def test_routing_ratios_match_their_quoted_numbers():
    r = load_yaml("path_mapping_factors.yaml")["routing_to_lut_ratio"]
    assert r["sobas_max"]["value"] == pytest.approx(1.8 / 3.8, abs=1e-4)
    assert r["sobas_mean"]["value"] == pytest.approx(0.01 / 0.02)
    assert r["stott_ro"]["value"] == pytest.approx(10 / 15, abs=1e-4)
    assert r["range_used"] == [r["sobas_max"]["value"], r["stott_ro"]["value"]]


def test_resource_factor_limits():
    assert resource_factor(0.4, 0.4, 0.5) == pytest.approx(1.0)
    assert resource_factor(1.0, 0.0, 0.5) == pytest.approx(0.5)    # path all routing, RO all LUT
    assert resource_factor(0.0, 1.0, 0.5) == pytest.approx(2.0)    # path all LUT, RO all routing
    with pytest.raises(ValueError):
        resource_factor(1.2, 0.0, 0.5)


def test_factor_bounds_values():
    b = factor_bounds()
    assert b.k_min == pytest.approx(0.4737, abs=1e-4)
    assert b.k_central == 2.0
    assert b.k_max == pytest.approx(2 / 0.4737, rel=1e-3)
    # a known path routing share narrows the bound
    b_lut = factor_bounds(f_path=0.0)
    assert b_lut.k_min == pytest.approx(1.0) and b_lut.k_max == pytest.approx(b.k_max)


def test_required_margin_with_factors():
    m1 = required_delay_margin_percent(EXP, 20, celsius_to_kelvin(100), 1.05)
    assert required_delay_margin_percent(EXP, 20, celsius_to_kelvin(100), 1.05, 2.0) == pytest.approx(2 * m1)
    assert 2 * m1 == pytest.approx(6.67, abs=0.02)
    assert factor_bounds().k_max * m1 == pytest.approx(14.09, abs=0.05)


# ---- field consistency (XFEL, Virtex-6) ---------------------------------------------
def test_implied_drift_roundtrip():
    D = implied_cumulative_drift(0.05, 0.5, 6.5, 0.25)
    assert implied_exponent(0.05, 0.5, 6.5, D) == pytest.approx(0.25, rel=1e-10)


def test_xfel_increments_agree_and_sit_below_used_vs_unused_gap():
    checks = {c.name: c for c in xfel_checks()}
    s, c = checks["shutdown_pair"], checks["continuous_endpoint_windows"]
    # the two independent increments imply the same cumulative drift range
    assert s.implied_D_min == pytest.approx(2.31, abs=0.01) and s.implied_D_max == pytest.approx(2.97, abs=0.01)
    assert c.implied_D_min == pytest.approx(2.20, abs=0.01) and c.implied_D_max == pytest.approx(3.02, abs=0.01)
    # ...at or below the 3-5 % used-vs-unused gap (an estimate of unknown bias)
    for k in (s, c):
        assert k.implied_D_max <= 5.0 and k.implied_D_min < 3.0
    # attributing the whole gap to ageing would need n at or below the BTI range
    assert max(s.implied_n_max, c.implied_n_max) <= 0.2417 + 1e-4


# ---- Amouri placeholder vs measured ---------------------------------------------------
def test_amouri_case_study_placeholder_vs_measured():
    a = load_yaml("amouri2015_assumptions.yaml")["design_level_case_study"]
    assert (a["delay_increase_percent"], a["years"]) == (15.0, 5.0)
    m5 = required_delay_margin_percent(EXP, 5, celsius_to_kelvin(100), 1.05)
    assert m5 == pytest.approx(2.30, abs=0.01)
    # even the worst-edge (K = 2) measured value is far below the assumed 15 %
    assert 2 * m5 < a["delay_increase_percent"] / 3


# ---- measured edge factor (Coutet Fig. 105) ---------------------------------------------
def test_kappa_values_recomputed_from_fig105_readings():
    from fpga_aging import kappa_from_edges, measured_kappa_near_nominal

    e = load_yaml("path_mapping_factors.yaml")["edge_factor"]["coutet_fig105_read"]
    for k, v in e.items():
        assert kappa_from_edges(v["rise_ps"], v["fall_ps"]) == pytest.approx(v["kappa"], abs=2e-3)
        lo, hi = v["kappa_range"]
        ks = [kappa_from_edges(v["rise_ps"] + a, v["fall_ps"] + b) for a in (-1, 1) for b in (-1, 1)]
        assert min(ks) == pytest.approx(lo, abs=0.01) and max(ks) == pytest.approx(hi, abs=0.01)
    k, (lo, hi) = measured_kappa_near_nominal()
    assert k == pytest.approx((e["1.10V_DC0"]["kappa"] + e["1.10V_DC1"]["kappa"]) / 2, abs=0.01)
    assert hi < 2.0  # kappa = 2 is conservative near nominal voltage


def test_lifetime_at_measured_kappa():
    r = solve_lifetime(PATH, EXP, T70, 1.0, delay_factor=1.56)
    assert r.t_fail_years == pytest.approx(9.1, abs=0.3)


def test_slack_at_honours_delay_factor():
    r = solve_lifetime(PATH, EXP, T70, 1.0, delay_factor=2.0)
    nu = float(ART.bti["DC0_exp"].drift_percent(r.t_fail_h, T70, 1.0))
    assert float(PATH.slack_at_ns(nu, delay_factor=2.0)) == pytest.approx(0.0, abs=1e-9)


# ---- Sobas & Marc 2026: extrapolation risk of the 16 nm parameters ----------------------
def test_sobas2026_long_window_vs_thesis_fit():
    import math
    from fpga_aging.constants import KB_EV_PER_K as KB

    y = load_yaml("sobas2023_zynqusp_16nm.yaml")
    ref = y["sobas2026_long_window"]["short_path_DC1"]
    long_ = ref["HT_long_20000h"]
    T, V, t = celsius_to_kelvin(100), 0.90, 20 * 8760

    def drift(p):
        return p["A"] * math.exp(p["gamma_per_V"] * V) * math.exp(-p["Ea_eV"] / (KB * T)) * t ** p["n"]

    d_long = drift(long_)
    d_short = drift(ref["HT_short_1000h"])
    d_thesis = float(load_device("zynq_usp").bti["DC1_exp"].drift_percent(t, T, V))
    assert d_long == pytest.approx(-0.94, abs=0.01)
    assert d_thesis == pytest.approx(-1.14, abs=0.01)
    assert d_short < d_thesis < d_long < 0          # 8,000 h fit sits between the two windows
    # Table 2 reproduces from the printed Table 1 parameters only within the rounding of Ea
    T65, V13 = celsius_to_kelvin(65), 1.105
    def drift65(p, tt):
        return -p["A"] * math.exp(p["gamma_per_V"] * V13) * math.exp(-p["Ea_eV"] / (KB * T65)) * tt ** p["n"]
    tab = ref["table2_65C_1p3Vnom_percent"]
    assert drift65(long_, 15000) == pytest.approx(tab["h15000"]["long"], rel=0.2)
    assert drift65(long_, 30 * 8760) == pytest.approx(tab["y30"]["long"], rel=0.2)
    # the printed ratio short/long at 30 y is the quoted ~50 % overestimation
    assert tab["y30"]["short"] / tab["y30"]["long"] == pytest.approx(1.5, abs=0.05)
