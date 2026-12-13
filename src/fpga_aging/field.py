"""Amplitude-free consistency check of the power-law time dependence with field data.

For nu(t) = a t^n, a measured increment Delta between t1 and t1 + dt implies the
cumulative drift at t1:  D = Delta / ((1 + dt/t1)^n - 1).  This needs only the exponent n,
so it can be applied to a device of a different technology (here 40 nm Virtex-6) without
using any 28 nm or 16 nm amplitude.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .params import load_yaml
from .constants import DAYS_PER_CALENDAR_YEAR


def implied_cumulative_drift(delta: float, dt: float, t1: float, n: float) -> float:
    if dt <= 0 or t1 <= 0 or n <= 0:
        raise ValueError("dt, t1 and n must be positive")
    return abs(delta) / ((1.0 + dt / t1) ** n - 1.0)


def implied_exponent(delta: float, dt: float, t1: float, cumulative: float) -> float:
    """Exponent n for which an increment |delta| after t1 follows a cumulative drift D."""
    return math.log(1.0 + abs(delta) / abs(cumulative)) / math.log(1.0 + dt / t1)


@dataclass(frozen=True)
class FieldCheck:
    name: str
    delta_percent: float
    dt_years: float
    implied_D_min: float
    implied_D_max: float
    implied_n_min: float
    implied_n_max: float


def xfel_checks() -> list[FieldCheck]:
    p = load_yaml("lanzieri2024_virtex6_field.yaml")
    nlo, nhi = p["bti_exponent_range"]
    dlo, dhi = p["used_vs_unused_percent"]
    out = []
    for name, inc in p["increments"].items():
        if "median_shift_percent" in inc:
            delta = abs(inc["median_shift_percent"])
        else:
            rate_per_year = abs(inc["median_slope_hz_per_2h"]) * 12 * DAYS_PER_CALENDAR_YEAR / (inc["mean_frequency_mhz"] * 1e6)
            delta = 100.0 * rate_per_year * inc["dt_years"]
        dt = inc["dt_years"]
        t1s = inc["t1_years"]
        Ds = [implied_cumulative_drift(delta, dt, t1, n) for t1 in t1s for n in (nlo, nhi)]
        ns = [implied_exponent(delta, dt, t1, D) for t1 in t1s for D in (dlo, dhi)]
        out.append(FieldCheck(name, delta, dt, min(Ds), max(Ds), min(ns), max(ns)))
    return out
