"""Reproduce every number printed in paper/main.tex from the parameter files."""

import pytest
from scipy.optimize import brentq

from fpga_aging import (
    HOURS_PER_YEAR,
    SECONDS_PER_HOUR,
    TimingPath,
    celsius_to_kelvin,
    crossover_voltage,
    load_device,
    load_naouss,
    relative_delay_increase,
    solve_lifetime,
)

ART = load_device("artix7")
T70 = celsius_to_kelvin(70.0)
PATH = TimingPath(T_req_ns=10.0, d0_ns=9.70)
EXP = ART.bti_models("exp")


def test_R20_failure_threshold():
    assert PATH.failure_drift_percent == pytest.approx(-3.0, abs=1e-12)


def test_R22_dc0_amplitude():
    assert abs(ART.bti["DC0_exp"].amplitude(T70, 1.0)) == pytest.approx(0.1008906, rel=1e-5)


def test_R23_bti_lifetime():
    r = solve_lifetime(PATH, EXP, T70, 1.0)
    assert "DC0" in r.governing
    assert r.t_fail_h == pytest.approx(4.199e5, rel=1e-3)
    assert r.t_fail_years == pytest.approx(47.94, abs=0.01)


@pytest.mark.parametrize(
    "years,loss,inc_ps,res_ps",
    [(1, 1.088, 106.7, 193.3), (5, 1.659, 163.7, 136.3), (10, 1.990, 196.9, 103.1),
     (20, 2.386, 237.1, 62.9), (40, 2.861, 285.7, 14.3)],
)
def test_slack_table(years, loss, inc_ps, res_ps):
    d = float(ART.bti["DC0_exp"].drift_percent(years * HOURS_PER_YEAR, T70, 1.0))
    assert -d == pytest.approx(loss, abs=6e-4)
    inc = float(relative_delay_increase(d)) * PATH.d0_ns * 1000
    assert inc == pytest.approx(inc_ps, abs=0.06)
    assert float(PATH.slack_at_ns(d)) * 1000 == pytest.approx(res_ps, abs=0.06)


def test_first_order_vs_exact_3_percent():
    assert float(relative_delay_increase(-3.0)) * 100 == pytest.approx(3.093, abs=1e-3)


def test_dc0_dc1_crossover_at_70C():
    v = crossover_voltage(ART.bti["DC0_exp"], ART.bti["DC1_exp"], T70, 1.0, 1.5)
    # The report text says "approximately 1.29 V"; the exact value is 1.284 V.
    assert v == pytest.approx(1.284, abs=1e-3)


def test_R26_hci_10y():
    d = abs(float(ART.hci.drift_percent(10 * HOURS_PER_YEAR * SECONDS_PER_HOUR, T70, 1.0, 1e8)))
    assert d == pytest.approx(0.002245, rel=1e-3)


def test_combined_lifetime():
    r = solve_lifetime(PATH, EXP, T70, 1.0, hci=ART.hci, f_Hz=1e8)
    assert r.t_fail_years == pytest.approx(47.66, abs=0.01)
    # 70 °C is outside the HCI fitted range (Tj < 60 °C): must be flagged
    assert any("HCI" in w and "outside" in w for w in r.warnings)


def test_naouss_example():
    n = load_naouss()
    assert float(n.fall_ps(3000, 0.5)) == pytest.approx(2.474, abs=1e-3)
    assert float(n.rise_ps(3000, 0.5)) == pytest.approx(1.675, abs=1e-3)
    t = brentq(lambda T: 5 * n.fall_ps(T, 0.5) + 5 * n.rise_ps(T, 0.5) - 20, 500, 1e5)
    assert t == pytest.approx(2868, abs=1)
