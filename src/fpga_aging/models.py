"""Empirical ageing models, implemented exactly as published.

All drift values are relative frequency drifts in PERCENT (negative = slower),
which is the convention of Coutet (2020) Eqs. (103)-(104) and (115) and of
Sobas (2023) Eq. (4.16).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from .constants import KB_EV_PER_K, ZERO_CELSIUS_K


@dataclass(frozen=True)
class ValidityRange:
    Tj_C: tuple[float, float] | None = None
    V_V: tuple[float, float] | None = None
    t_max_h: float | None = None   # longest stress time behind the fit (review 2026-12-13 M1)

    # one tolerance for every bound (review 2026-12-13 C10): inputs typed to the printed precision
    TOL = 1e-9

    def check(self, T_K: float, V: float, label: str) -> list[str]:
        warnings = []
        t_c = T_K - ZERO_CELSIUS_K
        if self.Tj_C is not None and not (self.Tj_C[0] - self.TOL <= t_c <= self.Tj_C[1] + self.TOL):
            warnings.append(
                f"{label}: Tj = {t_c:.1f} °C is outside the fitted range "
                f"{self.Tj_C[0]:g}–{self.Tj_C[1]:g} °C"
            )
        if self.V_V is not None and not (self.V_V[0] - self.TOL <= V <= self.V_V[1] + self.TOL):
            warnings.append(
                f"{label}: V = {V:.3f} V is outside the fitted range "
                f"{self.V_V[0]:g}–{self.V_V[1]:g} V"
            )
        return warnings

    def check_time(self, t_h: float, label: str) -> list[str]:
        """Warn when the answer lies beyond the longest stress time of the data behind the fit."""
        if self.t_max_h is None or not math.isfinite(t_h) or t_h <= self.t_max_h:
            return []
        return [f"{label}: t = {t_h:.3g} h is {t_h / self.t_max_h:.3g} x the longest stress time of the fit "
                f"({self.t_max_h:g} h); the power law is extrapolated in time"]


@dataclass(frozen=True)
class BTIDrift:
    """Coutet Eq. (103) (form='exp') or Eq. (104) (form='pow').

    nu_f[%] = A * AFV(V) * exp(-Ea/(kB*T)) * t^n, t in hours.
    """

    name: str
    stress: str
    form: str
    A: float
    n: float
    Ea_eV: float
    gamma_per_V: float | None = None
    alpha: float | None = None
    source: str = ""
    validity: ValidityRange = field(default_factory=ValidityRange)

    def __post_init__(self):
        if self.form not in ("exp", "pow"):
            raise ValueError(f"unknown voltage form {self.form!r}")
        if self.form == "exp" and self.gamma_per_V is None:
            raise ValueError("exp form needs gamma_per_V")
        if self.form == "pow" and self.alpha is None:
            raise ValueError("pow form needs alpha")

    def voltage_factor(self, V: float) -> float:
        if self.form == "exp":
            assert self.gamma_per_V is not None   # guaranteed by __post_init__ (narrowing for mypy, C13)
            return math.exp(self.gamma_per_V * V)
        assert self.alpha is not None
        return V ** self.alpha

    def amplitude(self, T_K: float, V: float) -> float:
        """a(V,T) = A * AFV * AFT, in percent / h^n (negative)."""
        return self.A * self.voltage_factor(V) * math.exp(-self.Ea_eV / (KB_EV_PER_K * T_K))

    def drift_percent(self, t_h, T_K: float, V: float):
        t = np.asarray(t_h, dtype=float)
        return self.amplitude(T_K, V) * np.power(t, self.n)

    def time_to_drift_h(self, drift_percent: float, T_K: float, V: float) -> float:
        """Closed-form inverse: time [h] at which |nu_f| reaches |drift_percent|."""
        a = abs(self.amplitude(T_K, V))
        return (abs(drift_percent) / a) ** (1.0 / self.n)

    def check(self, T_K: float, V: float) -> list[str]:
        return self.validity.check(T_K, V, self.name)


@dataclass(frozen=True)
class HCIDrift:
    """Coutet Eq. (115): nu_f[%] = A exp(-alpha/V) exp(-Ea/(kB T)) (f t)^n.

    f in Hz, t in seconds (see params file for why seconds).
    """

    A: float
    n: float
    Ea_eV: float
    alpha_V: float
    source: str = ""
    validity: ValidityRange = field(default_factory=ValidityRange)
    usable_as_is: bool = False

    def drift_percent(self, t_s, T_K: float, V: float, f_Hz: float):
        t = np.asarray(t_s, dtype=float)
        pref = self.A * math.exp(-self.alpha_V / V) * math.exp(-self.Ea_eV / (KB_EV_PER_K * T_K))
        return pref * np.power(f_Hz * t, self.n)

    def check(self, T_K: float, V: float) -> list[str]:
        w = self.validity.check(T_K, V, "HCI Eq.(115)")
        if not self.usable_as_is:
            w.append(
                "HCI Eq.(115): the author states it gives the trend of the drifts, "
                "not a model usable as is (Coutet 2020, p.177)"
            )
        return w


@dataclass(frozen=True)
class NaoussLUT:
    """Naouss thesis Eqs. (4.8) and (4.11): per-LUT delay change in ps, T in hours."""

    m: float
    A: float
    B: float
    Kf: float
    C: float
    D: float
    Kr: float

    def fall_ps(self, T_h, duty):
        T = np.asarray(T_h, dtype=float)
        a = duty
        return (
            self.A * np.power((1 - a) * T, 2 * self.m)
            + self.B * np.power(a * T, self.m)
            + self.Kf * np.power(T, self.m)
        )

    def rise_ps(self, T_h, duty):
        T = np.asarray(T_h, dtype=float)
        a = duty
        return (
            self.C * np.power(a * T, 2 * self.m)
            + self.D * np.power((1 - a) * T, self.m)
            + self.Kr * np.power(T, self.m)
        )


@dataclass(frozen=True)
class LognormalBTI:
    """Coutet Eq. (108): F(t) = Phi((ln t - mu0 + gamma V - Ea/(kB T)) / sigma), t in hours."""

    mu0: float
    sigma: float
    Ea_eV: float
    gamma_per_V: float
    criterion_percent: float = 10.0

    def ln_median_h(self, T_K: float, V: float) -> float:
        return self.mu0 - self.gamma_per_V * V + self.Ea_eV / (KB_EV_PER_K * T_K)

    def quantile_h(self, p: float, T_K: float, V: float) -> float:
        from scipy.stats import norm

        return math.exp(self.ln_median_h(T_K, V) + self.sigma * norm.ppf(p))

    def median_h(self, T_K: float, V: float) -> float:
        """Eq. (113)."""
        return math.exp(self.ln_median_h(T_K, V))

    def mttf_h(self, T_K: float, V: float) -> float:
        """Eq. (112): MTTF = exp(mu0 - gamma V + Ea/(kB T) + sigma^2/2)."""
        return math.exp(self.ln_median_h(T_K, V) + self.sigma**2 / 2.0)

    def cdf(self, t_h, T_K: float, V: float):
        from scipy.stats import norm

        t = np.asarray(t_h, dtype=float)
        return norm.cdf((np.log(t) - self.ln_median_h(T_K, V)) / self.sigma)

    def hazard_per_h(self, t_h, T_K: float, V: float):
        """Eq. (114)."""
        from scipy.stats import norm

        t = np.asarray(t_h, dtype=float)
        z = (np.log(t) - self.ln_median_h(T_K, V)) / self.sigma
        # in log space (review 2026-12-13 C11): pdf/sf gave 0/0 = NaN far in the tail
        return np.exp(norm.logpdf(z) - norm.logsf(z)) / (t * self.sigma)
