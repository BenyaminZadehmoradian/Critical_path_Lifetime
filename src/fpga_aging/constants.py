"""Physical constants and unit conventions used throughout the package."""

# Boltzmann constant in eV/K. Exact value in the 2019 SI redefinition
# (CODATA 2018): k = 1.380649e-23 J/K, e = 1.602176634e-19 C.
# Source: NIST CODATA, https://physics.nist.gov/cgi-bin/cuu/Value?tkev
KB_EV_PER_K = 8.617333262e-5

# Year length used to convert hours to years. 365 days is the convention that
# reproduces Coutet (2020) Table 30 to within 0.1 % (see tests/test_sources.py).
HOURS_PER_YEAR = 365.0 * 24.0

SECONDS_PER_HOUR = 3600.0

# Calendar year for converting field measurements dated in calendar time (field.py, Lanzieri 2024 slopes).
# Kept apart from HOURS_PER_YEAR on purpose (review 2026-12-13 C9): the 365-day year reproduces Coutet's
# Table 30, the field data are in calendar time.
DAYS_PER_CALENDAR_YEAR = 365.25

ZERO_CELSIUS_K = 273.15


def celsius_to_kelvin(t_c: float) -> float:
    return t_c + ZERO_CELSIUS_K
