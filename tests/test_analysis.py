"""Self-check against the source's own worst-condition statement, and sensitivities."""

import math

import pytest

from fpga_aging import (
    TimingPath,
    celsius_to_kelvin,
    load_device,
    required_delay_margin_percent,
    sensitivities,
    solve_lifetime,
)

ART = load_device("artix7")


def test_model_reproduces_coutet_worst_condition_p183():
    """p.183: >12,000 h at 115 °C, Vnom+50 %, constant stress -> drifts reached -10 %.
    The DC1 fit (mean of 16 ROs, RMS 0.35 %/point) gives -8.8 %: same order, below the
    stated maximum, as expected for a mean model versus an extreme value."""
    d = float(ART.bti["DC1_exp"].drift_percent(12000, celsius_to_kelvin(115), 1.5))
    assert -10.5 < d < -7.5
    assert d == pytest.approx(-8.83, abs=0.02)


def test_required_margin_datasheet_corner():
    # Artix-7 DS181 extended/industrial max Tj = 100 °C, VCCINT max 1.05 V, 20 years
    m = required_delay_margin_percent(ART.bti_models("exp"), 20, celsius_to_kelvin(100), 1.05)
    assert m == pytest.approx(3.34, abs=0.02)
    assert m < 10.0  # well inside the customary 10 % design margin (Coutet p.167)


def test_sensitivities_match_finite_differences():
    m = ART.bti["DC0_exp"]
    T, V, crit = celsius_to_kelvin(70), 1.0, -3.0
    s = sensitivities(m, crit, T, V)
    path = TimingPath(10.0, 9.7)
    t0 = solve_lifetime(path, [m], T, V).t_fail_h
    # voltage
    dV = 1e-4
    t1 = solve_lifetime(path, [m], T, V + dV).t_fail_h
    assert (math.log(t1) - math.log(t0)) / dV == pytest.approx(s.dlnT_dV_per_V, rel=1e-3)
    # temperature
    dT = 1e-3
    t2 = solve_lifetime(path, [m], T + dT, V).t_fail_h
    assert (math.log(t2) - math.log(t0)) / dT == pytest.approx(s.dlnT_dTj_per_K, rel=1e-3)
    # headline numbers used in the report
    assert s.factor_amplitude(0.10) == pytest.approx(0.695, abs=0.002)
    assert s.factor_voltage(0.05) == pytest.approx(0.791, abs=0.002)
    assert s.factor_temperature(4.0, T, m) == pytest.approx(0.876, abs=0.002)
    assert s.factor_exponent(-0.012) == pytest.approx(1.86, abs=0.02)
