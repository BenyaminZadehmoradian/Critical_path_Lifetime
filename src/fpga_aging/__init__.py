"""Source-traceable FPGA critical-path ageing models.

Every numerical parameter lives in params/*.yaml with the page, table and
equation of its primary source. See docs/VERIFICATION.md.
"""

from .analysis import Sensitivities, required_delay_margin_percent, sensitivities
from .constants import HOURS_PER_YEAR, KB_EV_PER_K, SECONDS_PER_HOUR, celsius_to_kelvin
from .models import BTIDrift, HCIDrift, LognormalBTI, NaoussLUT, ValidityRange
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
    "bti_envelope_drift",
    "crossover_voltage",
    "relative_delay_increase",
    "solve_lifetime",
    "total_drift",
]
