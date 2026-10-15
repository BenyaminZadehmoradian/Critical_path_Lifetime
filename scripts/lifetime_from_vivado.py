"""Estimate time to zero slack for every path exported by vivado/export_timing_paths.tcl.

    python scripts/lifetime_from_vivado.py paths.csv --device artix7 --tj 70 --vccint 1.0 -o results/my_design.csv

Mapping from Vivado quantities to the model (an explicit assumption):
    d0     = DATAPATH_DELAY                 (the part that ages, per Coutet Eq. 105 / p.168)
    budget = DATAPATH_DELAY + SLACK         (everything else held fixed: clock skew,
                                             uncertainty, setup time — clock-network
                                             ageing is NOT modelled)
    failure when d(t) = budget  ->  nu_fail = -SLACK / budget
"""

import argparse
import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fpga_aging import TimingPath, celsius_to_kelvin, load_device, solve_lifetime  # noqa: E402
from fpga_aging.params import DEVICE_FILES  # noqa: E402

FLAG_COLUMNS = ("n_carry", "n_dsp", "n_bram", "n_clock", "n_other")


def analyse(rows, device, tj_c, vccint, form="exp"):
    dev = load_device(device)
    V = vccint if vccint is not None else dev.vnom_V
    T = celsius_to_kelvin(tj_c)
    out = []
    for r in rows:
        d0 = float(r["datapath_delay_ns"])
        slack = float(r["slack_ns"])
        rec = dict(r)
        notes = []
        if slack <= 0:
            rec.update(years=0.0, criterion_percent=float("nan"), governing="already failing")
            notes.append("negative or zero slack at beginning of life")
        else:
            path = TimingPath(T_req_ns=d0 + slack, d0_ns=d0)
            res = solve_lifetime(path, dev.bti_models(form), T, V)
            rec.update(years=res.t_fail_years, criterion_percent=res.criterion_percent,
                       governing=res.governing)
            notes += res.warnings
        flagged = [c[2:].upper() for c in FLAG_COLUMNS if c in r and r[c] not in ("", "0")]
        if flagged:
            notes.append("contains " + "/".join(flagged) + ": ageing not resolved by the RO-based model")
        rec["notes"] = "; ".join(sorted(set(notes)))
        out.append(rec)
    out.sort(key=lambda x: x["years"])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv_in")
    ap.add_argument("--device", choices=sorted(DEVICE_FILES), default="artix7")
    ap.add_argument("--tj", type=float, required=True, help="junction temperature, °C")
    ap.add_argument("--vccint", type=float, help="V (default: device Vnom)")
    ap.add_argument("--form", choices=["exp", "pow"], default="exp")
    ap.add_argument("-o", "--out", help="output CSV")
    a = ap.parse_args(argv)

    with open(a.csv_in, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    res = analyse(rows, a.device, a.tj, a.vccint, a.form)

    if a.out:
        keys = list(res[0].keys()) if res else []
        with open(a.out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader()
            w.writerows(res)

    print(f"{len(res)} paths, Tj = {a.tj:g} °C, device = {a.device}")
    for r in res[:10]:
        yrs = r["years"]
        ys = "inf" if math.isinf(yrs) else f"{yrs:.4g}"
        print(f"  {ys:>10} y  slack {float(r['slack_ns'])*1000:7.1f} ps  "
              f"d0 {float(r['datapath_delay_ns']):6.3f} ns  {r['endpoint']}"
              + (f"  [{r['notes']}]" if r["notes"] else ""))
    return res


if __name__ == "__main__":
    main()
