"""Estimate the time to zero slack for one timing path.

Example (the report's illustrative path):
    python scripts/estimate_lifetime.py --device artix7 --treq 10 --d0 9.70 --tj 70 --vccint 1.0

Inputs come from your design: T_req and d0 from Vivado report_timing (post-route),
Tj from report_power or a thermal model, VCCINT as actually applied, and optionally
the toggle rate of the path from a SAIF file (for the HCI term).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fpga_aging.cli import estimate_main as main  # noqa: E402

if __name__ == "__main__":
    main()
