"""Bounding the RO-to-path assumption: edge factor (kappa) and resource-mix factor (rho).

Path relative delay increase = K * RO-mean relative delay increase, K = kappa * rho.
All inputs are in params/path_mapping_factors.yaml with their sources.
"""

from __future__ import annotations

from dataclasses import dataclass

from .params import load_yaml


def resource_factor(f_path: float, f_ro: float, r: float) -> float:
    """rho = (1 - f_path(1-r)) / (1 - f_ro(1-r)); f = routing share of delay, r = routing/LUT
    relative-degradation ratio. rho = 1 when the path has the RO's composition."""
    for name, v in (("f_path", f_path), ("f_ro", f_ro)):
        if not 0.0 <= v <= 1.0:
            raise ValueError(f"{name} must be in [0, 1]")
    if not 0.0 < r <= 1.0:
        raise ValueError("r must be in (0, 1]")
    return (1.0 - f_path * (1.0 - r)) / (1.0 - f_ro * (1.0 - r))


def kappa_from_edges(rise: float, fall: float) -> float:
    """Edge factor = slower-edge increase / mean increase (equal nominal edges)."""
    mean = 0.5 * (rise + fall)
    if mean <= 0:
        raise ValueError("mean edge increase must be positive")
    return max(rise, fall) / mean


def measured_kappa_near_nominal() -> tuple[float, tuple[float, float]]:
    e = load_yaml("path_mapping_factors.yaml")["edge_factor"]
    return float(e["measured_near_nominal"]), tuple(e["measured_near_nominal_range"])


@dataclass(frozen=True)
class FactorBounds:
    k_min: float
    k_central: float   # = kappa_max with r-ratio 1: the single-edge limit (2), not the measured 1.56 (C12)
    k_max: float
    r_min: float
    r_max: float
    kappa_min: float
    kappa_max: float


def factor_bounds(f_path: float | None = None, f_ro_range: tuple[float, float] | None = None) -> FactorBounds:
    """Envelope of K over kappa in [1, 2] (operating-voltage range, see params), r in the
    sourced range, and the unknown RO routing share f_RO in [0, 1]. If f_path is None it is
    also left free in [0, 1]. f_ro_range overrides the RO routing share range, e.g. with
    values estimated from Vivado (vivado/local_run/). k_central = 2 is NOT a measured central value: it is the
    single-edge limit (the name is kept for compatibility, review 2026-12-13 C12), path composition equal to
    the RO; conservative with respect to kappa ~ 1.56 read from Coutet Fig. 105 at 1.10 V."""
    p = load_yaml("path_mapping_factors.yaml")
    kmin, kmax = p["edge_factor"]["range_used"]
    rmin, rmax = p["routing_to_lut_ratio"]["range_used"]
    fro_lo, fro_hi = p["ro_routing_share_range"] if f_ro_range is None else f_ro_range
    if not 0.0 <= fro_lo <= fro_hi <= 1.0:
        raise ValueError("f_ro_range must satisfy 0 <= lo <= hi <= 1")
    fpaths = [0.0, 1.0] if f_path is None else [f_path]
    rhos = [resource_factor(fp, fr, r) for fp in fpaths for fr in (fro_lo, fro_hi) for r in (rmin, rmax)]
    return FactorBounds(
        k_min=kmin * min(rhos),
        k_central=kmax * 1.0,
        k_max=kmax * max(rhos),
        r_min=rmin,
        r_max=rmax,
        kappa_min=kmin,
        kappa_max=kmax,
    )
