"""Estimate the time to zero slack for one timing path.

Example (the report's illustrative path):
    python scripts/estimate_lifetime.py --device artix7 --treq 10 --d0 9.70 --tj 70 --vccint 1.0

Inputs come from your design: T_req and d0 from Vivado report_timing (post-route),
Tj from report_power or a thermal model, VCCINT as actually applied, and optionally
the toggle rate of the path from a SAIF file (for the HCI term).
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fpga_aging import TimingPath, celsius_to_kelvin, load_device, solve_lifetime  # noqa: E402
from fpga_aging.params import DEVICE_FILES  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--device", choices=sorted(DEVICE_FILES), required=True)
    ap.add_argument("--treq", type=float, required=True, help="timing requirement, ns")
    ap.add_argument("--d0", type=float, required=True, help="beginning-of-life path delay, ns")
    ap.add_argument("--tj", type=float, required=True, help="junction temperature, °C")
    ap.add_argument("--vccint", type=float, help="core voltage, V (default: device Vnom)")
    ap.add_argument("--form", choices=["exp", "pow"], default="exp",
                    help="voltage acceleration form (pow exists for Artix-7 only)")
    ap.add_argument("--delay-factor", type=float, default=2.0,
                    help="K: path delay increase / RO-mean increase. 2 = single-edge limit (default), "
                         "1 = Coutet's identical-edge assumption; see params/path_mapping_factors.yaml")
    ap.add_argument("--toggle-hz", type=float, default=0.0,
                    help="effective toggle rate for HCI (Artix-7 only); 0 disables HCI")
    a = ap.parse_args(argv)

    dev = load_device(a.device)
    V = a.vccint if a.vccint is not None else dev.vnom_V
    models = dev.bti_models(a.form)
    if not models:
        ap.error(f"no '{a.form}' models for {a.device}")
    hci = dev.hci if a.toggle_hz else None
    if a.toggle_hz and hci is None:
        ap.error(f"no HCI model for {a.device}")
    path = TimingPath(a.treq, a.d0)
    r = solve_lifetime(path, models, celsius_to_kelvin(a.tj), V, hci=hci, f_Hz=a.toggle_hz,
                       delay_factor=a.delay_factor)

    print(f"Device            : {dev.family}")
    print(f"Operating point   : Tj = {a.tj:g} °C, VCCINT = {V:g} V" +
          (f", toggle = {a.toggle_hz:g} Hz" if a.toggle_hz else ""))
    print(f"Delay factor K    : {a.delay_factor:g}")
    print(f"Initial slack     : {path.slack_ns * 1000:.1f} ps  ->  failure at {r.criterion_percent:.3f} % RO drift")
    print(f"Time to zero slack: {r.t_fail_years:.4g} years  ({r.t_fail_h:.4g} h)")
    print(f"Governing model   : {r.governing}")
    if r.warnings:
        print("Warnings:")
        for w in r.warnings:
            print("  -", w)
    return r


if __name__ == "__main__":
    main()
