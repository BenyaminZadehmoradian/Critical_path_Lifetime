"""Derived analyses: required end-of-life delay margin and analytic sensitivities.

Lifetime under a single power-law model is T = (|crit| / |a(V,T_J)|)^(1/n), so
    d ln T / d ln |a|  = -1/n
    d ln T / d V       = -gamma/n            (exponential voltage form)
    d ln T / d T_J     = -Ea / (n kB T_J^2)
    d ln T / d n       = -(1/n^2) ln(|crit|/|a|)
These are exact for the closed-form solution and are used to quantify how
parameter and operating-point errors propagate into the predicted lifetime.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .constants import HOURS_PER_YEAR, KB_EV_PER_K
from .models import BTIDrift
from .path import bti_envelope_drift, relative_delay_increase


def required_delay_margin_percent(
    models: list[BTIDrift], years: float, T_K: float, V: float, delay_factor: float = 1.0
) -> float:
    """Relative path-delay increase (%) after `years` under the DC0/DC1 envelope.
    delay_factor K maps the RO-mean increase (exact Eq. 105) to the path (bounds.py)."""
    d = float(bti_envelope_drift(models, years * HOURS_PER_YEAR, T_K, V)[0])
    return 100.0 * delay_factor * float(relative_delay_increase(d))


@dataclass(frozen=True)
class Sensitivities:
    dlnT_dlnA: float
    dlnT_dV_per_V: float
    dlnT_dTj_per_K: float
    dlnT_dn: float
    n: float
    crit_over_a: float

    def factor_amplitude(self, rel_err: float) -> float:
        """Lifetime multiplier for a relative amplitude error (e.g. 0.10 = +10 %)."""
        return (1.0 + rel_err) ** self.dlnT_dlnA

    def factor_voltage(self, dV: float) -> float:
        return math.exp(self.dlnT_dV_per_V * dV)

    def factor_temperature(self, dT: float, T_K: float, model: BTIDrift) -> float:
        """Exact (not linearised) lifetime multiplier for a T_J offset dT."""
        return math.exp(-model.Ea_eV / (model.n * KB_EV_PER_K) * (1.0 / T_K - 1.0 / (T_K + dT)))

    def factor_exponent(self, dn: float) -> float:
        """Exact lifetime multiplier when the time exponent changes by dn."""
        return self.crit_over_a ** (1.0 / (self.n + dn) - 1.0 / self.n)


def sensitivities(model: BTIDrift, crit_percent: float, T_K: float, V: float) -> Sensitivities:
    if model.form != "exp":
        raise ValueError("analytic voltage sensitivity implemented for the exponential form only")
    a = abs(model.amplitude(T_K, V))
    assert model.gamma_per_V is not None
    return Sensitivities(
        dlnT_dlnA=-1.0 / model.n,
        dlnT_dV_per_V=-model.gamma_per_V / model.n,
        dlnT_dTj_per_K=-model.Ea_eV / (model.n * KB_EV_PER_K * T_K**2),
        dlnT_dn=-(1.0 / model.n**2) * math.log(abs(crit_percent) / a),
        n=model.n,
        crit_over_a=abs(crit_percent) / a,
    )
