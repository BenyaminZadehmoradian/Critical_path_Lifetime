"""Source-traceable FPGA critical-path ageing models.

Every numerical parameter lives in params/*.yaml with the page, table and
equation of its primary source. See docs/VERIFICATION.md.
"""

from .bounds import FactorBounds, factor_bounds, kappa_from_edges, measured_kappa_near_nominal, resource_factor
from .element import ElementModel, MarginResult
from .field import FieldCheck, implied_cumulative_drift, implied_exponent, xfel_checks
from .analysis import Sensitivities, required_delay_margin_percent, sensitivities
from .constants import HOURS_PER_YEAR, KB_EV_PER_K, SECONDS_PER_HOUR, celsius_to_kelvin
from .models import BTIDrift, HCIDrift, LognormalBTI, NaoussLUT, ValidityRange
from .vivado_report import parse_timing_report, read_saif
from .params import load_bti_statistical, load_device, load_naouss
from .path import (
    LifetimeResult,
    TimingPath,
    bti_envelope_drift,
    crossover_voltage,
    relative_delay_increase,
    solve_lifetime,
    total_drift,
)

__all__ = [
    "FactorBounds",
    "factor_bounds",
    "resource_factor",
    "kappa_from_edges",
    "measured_kappa_near_nominal",
    "ElementModel",
    "MarginResult",
    "FieldCheck",
    "implied_cumulative_drift",
    "implied_exponent",
    "xfel_checks",
    "Sensitivities",
    "required_delay_margin_percent",
    "sensitivities",
    "HOURS_PER_YEAR",
    "KB_EV_PER_K",
    "SECONDS_PER_HOUR",
    "celsius_to_kelvin",
    "BTIDrift",
    "HCIDrift",
    "LognormalBTI",
    "NaoussLUT",
    "ValidityRange",
    "load_bti_statistical",
    "load_device",
    "load_naouss",
    "LifetimeResult",
    "TimingPath",
    "parse_timing_report",
    "read_saif",
    "bti_envelope_drift",
    "crossover_voltage",
    "relative_delay_increase",
    "solve_lifetime",
    "total_drift",
]
