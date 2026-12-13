"""Internal consistency checks of the implementation (not of the sources)."""

import math

import numpy as np
import pytest

from fpga_aging import (
    HOURS_PER_YEAR,
    TimingPath,
    celsius_to_kelvin,
    load_bti_statistical,
    load_device,
    relative_delay_increase,
    solve_lifetime,
    total_drift,
)

ART = load_device("artix7")
EXP = ART.bti_models("exp")
PATH = TimingPath(10.0, 9.7)


def test_closed_form_equals_numeric_root():
    T = celsius_to_kelvin(85)
    r_closed = solve_lifetime(PATH, EXP, T, 1.0)
    # tiny HCI frequency -> numeric path, must match the closed form
    r_num = solve_lifetime(PATH, EXP, T, 1.0, hci=ART.hci, f_Hz=1e-30)
    assert r_num.t_fail_h == pytest.approx(r_closed.t_fail_h, rel=1e-8)


def test_eq105_round_trip():
    for nu in (-0.5, -3.0, -10.0):
        tau_ratio = 1 + float(relative_delay_increase(nu))
        assert 1 / tau_ratio - 1 == pytest.approx(nu / 100, rel=1e-12)


def test_exact_mapping_gives_failure_at_zero_slack():
    r = solve_lifetime(PATH, EXP, celsius_to_kelvin(70), 1.0)
    d = float(total_drift(EXP, None, r.t_fail_h, celsius_to_kelvin(70), 1.0, 0)[0])
    assert float(PATH.slack_at_ns(d)) == pytest.approx(0.0, abs=1e-9)


@pytest.mark.parametrize("model", list(ART.bti))
def test_hotter_and_higher_voltage_age_faster(model):
    m = ART.bti[model]
    t = 1e4
    assert abs(m.drift_percent(t, 380, 1.1)) > abs(m.drift_percent(t, 340, 1.1))
    assert abs(m.drift_percent(t, 360, 1.2)) > abs(m.drift_percent(t, 360, 1.0))


def test_exp_and_pow_forms_agree_inside_range():
    """Coutet p.163: both voltage forms behave almost identically on 1.0–1.5 V."""
    T = celsius_to_kelvin(90)
    for stress in ("DC0", "DC1"):
        e, p = ART.bti[f"{stress}_exp"], ART.bti[f"{stress}_pow"]
        for V in (1.1, 1.3, 1.5):
            r = float(e.drift_percent(1e4, T, V) / p.drift_percent(1e4, T, V))
            assert 0.75 < r < 1.33


def test_lognormal_cdf_at_median_is_half():
    s = load_bti_statistical()
    T, V = celsius_to_kelvin(100), 1.05
    assert float(s.cdf(s.median_h(T, V), T, V)) == pytest.approx(0.5)


def test_hazard_matches_numerical_derivative():
    s = load_bti_statistical()
    T, V = celsius_to_kelvin(100), 1.05
    t = 500 * HOURS_PER_YEAR
    h = 1e-3 * t
    dF = (float(s.cdf(t + h, T, V)) - float(s.cdf(t - h, T, V))) / (2 * h)
    assert float(s.hazard_per_h(t, T, V)) == pytest.approx(dF / (1 - float(s.cdf(t, T, V))), rel=1e-4)


def test_validity_warning_outside_range():
    r = solve_lifetime(PATH, EXP, celsius_to_kelvin(25), 0.9)
    assert any("outside" in w for w in r.warnings)
    r_in = solve_lifetime(PATH, EXP, celsius_to_kelvin(70), 1.0)
    assert not any("outside" in w for w in r_in.warnings)
    # 47.9 years is far beyond the 11,650 h campaign: the time extrapolation is reported (review 2026-12-13 M1)
    assert any("extrapolated in time" in w for w in r_in.warnings)


def test_infinite_lifetime_when_criterion_not_reached():
    big = TimingPath(10.0, 1.0)  # needs -90 % drift, reached only after ~1.9e7 years
    r = solve_lifetime(big, EXP, celsius_to_kelvin(70), 1.0, hci=ART.hci, f_Hz=1e8, t_max_h=1e6)
    assert math.isinf(r.t_fail_h) and r.governing == "not reached"
