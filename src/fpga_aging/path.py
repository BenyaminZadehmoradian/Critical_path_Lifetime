"""Path-level lifetime: map RO frequency drift to path delay and solve slack = 0.

Mapping (Coutet 2020 Eq. 105, p.167): nu_f = tau0/tau - 1, hence
    d(t) = d0 / (1 + nu_f(t))          with nu_f dimensionless.
Failure when d(t) = T_req, i.e. nu_f = d0/T_req - 1 = -s0/T_req.
Applying the RO ratio to a whole application path is the author's own
extension (p.168) and is an assumption, not a measurement.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import brentq

from .constants import HOURS_PER_YEAR, SECONDS_PER_HOUR
from .models import BTIDrift, HCIDrift


@dataclass(frozen=True)
class TimingPath:
    T_req_ns: float
    d0_ns: float

    def __post_init__(self):
        # review 2026-12-13 C3: d0 = 0 divided by zero, NaN propagated into a "lifetime"
        for name in ("T_req_ns", "d0_ns"):
            v = getattr(self, name)
            if not (isinstance(v, (int, float)) and math.isfinite(v) and v > 0):
                raise ValueError(f"{name} must be a finite positive number of ns, got {v!r}")

    @property
    def slack_ns(self) -> float:
        return self.T_req_ns - self.d0_ns

    @property
    def failure_drift_percent(self) -> float:
        """Exact allowable RO drift (negative), from Eq. (105)."""
        if self.d0_ns <= 0 or self.T_req_ns <= 0:
            raise ValueError("delays must be positive")
        return 100.0 * (self.d0_ns / self.T_req_ns - 1.0)

    def failure_drift_percent_for(self, delay_factor: float = 1.0) -> float:
        """Allowable RO drift (negative) when the path delay increases K times faster
        than the RO-mean delay: d(t) = d0 * (1 + K * g_RO(t)), g_RO = -nu/(1+nu).
        K = 1 reduces exactly to `failure_drift_percent` (Eq. 105)."""
        if delay_factor <= 0:
            raise ValueError("delay_factor must be positive")
        g_star = self.slack_ns / (delay_factor * self.d0_ns)
        return -100.0 * g_star / (1.0 + g_star)

    def delay_ns(self, drift_percent, delay_factor: float = 1.0):
        nu = np.asarray(drift_percent, dtype=float) / 100.0
        if delay_factor == 1.0:
            return self.d0_ns / (1.0 + nu)
        return self.d0_ns * (1.0 + delay_factor * (-nu / (1.0 + nu)))

    def slack_at_ns(self, drift_percent, delay_factor: float = 1.0):
        return self.T_req_ns - self.delay_ns(drift_percent, delay_factor)


def relative_delay_increase(drift_percent):
    """Exact Delta tau / tau0 = -nu/(1+nu) (dimensionless), from Eq. (105)."""
    nu = np.asarray(drift_percent, dtype=float) / 100.0
    return -nu / (1.0 + nu)


@dataclass
class LifetimeResult:
    t_fail_h: float
    governing: str
    criterion_percent: float
    warnings: list[str] = field(default_factory=list)

    @property
    def t_fail_years(self) -> float:
        return self.t_fail_h / HOURS_PER_YEAR


def bti_envelope_drift(models: list[BTIDrift], t_h, T_K: float, V: float):
    """Pointwise most negative drift among the given BTI models (DC0/DC1 envelope)."""
    stack = np.vstack([np.atleast_1d(m.drift_percent(t_h, T_K, V)) for m in models])
    return stack.min(axis=0)


def total_drift(models, hci, t_h, T_K, V, f_Hz):
    d = bti_envelope_drift(models, t_h, T_K, V)
    if hci is not None and f_Hz:
        d = d + np.atleast_1d(hci.drift_percent(np.asarray(t_h) * SECONDS_PER_HOUR, T_K, V, f_Hz))
    return d


def solve_lifetime(
    path: TimingPath,
    models: list[BTIDrift],
    T_K: float,
    V: float,
    hci: HCIDrift | None = None,
    f_Hz: float = 0.0,
    t_max_h: float = 1e12,
    delay_factor: float = 1.0,
) -> LifetimeResult:
    """Solve total_drift(t) = failure criterion (Coutet Eqs. 118-119 with a path criterion).

    delay_factor K maps RO-mean delay increase to path delay increase (see bounds.py);
    K = 1 is Coutet's own assumption (identical edges, path composition = RO)."""
    # review 2026-12-13 C3: reject inputs the equations are not defined for
    for name, v, ok in (("T_K", T_K, T_K > 0), ("V", V, V > 0), ("f_Hz", f_Hz, f_Hz >= 0),
                        ("delay_factor", delay_factor, delay_factor > 0), ("t_max_h", t_max_h, t_max_h > 0)):
        if not (math.isfinite(v) and ok):
            raise ValueError(f"{name} out of range: {v!r}")
    crit = path.failure_drift_percent_for(delay_factor)
    warnings: list[str] = []
    # review 2026-12-13 C1/C2: with zero or negative slack the criterion is a positive drift; the closed form
    # took |criterion| and returned a positive lifetime (-500 ps gave 21.75 years). The path fails at t = 0.
    if path.slack_ns <= 0:
        return LifetimeResult(0.0, "already failing", crit, ["negative or zero slack at beginning of life"])
    for m in models:
        warnings += m.check(T_K, V)
    if hci is not None and f_Hz:
        warnings += hci.check(T_K, V)

    if hci is None or not f_Hz:
        times = {m.name: m.time_to_drift_h(crit, T_K, V) for m in models}
        gov = min(times, key=lambda k: times[k])
        warnings += _time_warnings(models, times[gov])
        return LifetimeResult(times[gov], gov, crit, sorted(set(warnings)))

    def g(log_t):
        return float(total_drift(models, hci, 10.0**log_t, T_K, V, f_Hz)[0]) - crit

    lo, hi = -6.0, math.log10(t_max_h)
    if g(hi) > 0:
        return LifetimeResult(math.inf, "not reached", crit, sorted(set(warnings)))
    log_t = brentq(g, lo, hi, xtol=1e-12, rtol=1e-12)
    t = 10.0**log_t
    per = {m.name: float(m.drift_percent(t, T_K, V)) for m in models}
    gov = min(per, key=lambda k: per[k]) + " + HCI"
    warnings += _time_warnings(models, t)
    return LifetimeResult(t, gov, crit, sorted(set(warnings)))


def _time_warnings(models, t_h: float) -> list[str]:
    out: list[str] = []
    for m in models:
        out += m.validity.check_time(t_h, m.name)
    return out


def crossover_voltage(m1: BTIDrift, m2: BTIDrift, T_K: float, V_lo: float, V_hi: float, t_h: float = 1e5):
    """Voltage at which two BTI models give equal drift at time t_h (None if no sign change)."""

    def f(V):
        return float(m1.drift_percent(t_h, T_K, V) - m2.drift_percent(t_h, T_K, V))

    if f(V_lo) * f(V_hi) > 0:
        return None
    return brentq(f, V_lo, V_hi, xtol=1e-12)
