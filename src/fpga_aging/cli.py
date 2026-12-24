"""Command-line tools (installed as fpga-aging-path, fpga-aging-vivado and fpga-aging-margin; scripts/ keeps thin wrappers).

Review 2026-12-13 I1: the tools lived only in scripts/ and reached the package through sys.path.
"""

import argparse
import csv
import math

from . import HOURS_PER_YEAR, TimingPath, celsius_to_kelvin, load_device, solve_lifetime
from .element import ElementModel
from .params import DEVICE_FILES, default_delay_factor
from .vivado_report import parse_timing_report, read_saif

ESTIMATE_DOC = """Estimate the time to zero slack for one timing path.

Example (the report's illustrative path):
    python scripts/estimate_lifetime.py --device artix7 --treq 10 --d0 9.70 --tj 70 --vccint 1.0

Inputs come from your design: T_req and d0 from Vivado report_timing (post-route),
Tj from report_power or a thermal model, VCCINT as actually applied, and optionally
the toggle rate of the path from a SAIF file (for the HCI term).
"""

VIVADO_DOC = """Estimate time to zero slack for every path exported by vivado/export_timing_paths.tcl.

    python scripts/lifetime_from_vivado.py paths.csv --device artix7 --tj 70 --vccint 1.0 -o results/my_design.csv

Mapping from Vivado quantities to the model (an explicit assumption):
    d0     = DATAPATH_DELAY                 (the part that ages, per Coutet Eq. 105 / p.168)
    budget = DATAPATH_DELAY + SLACK         (everything else held fixed: clock skew,
                                             uncertainty, setup time — clock-network
                                             ageing is NOT modelled)
    failure when d(t) = budget  ->  nu_fail = -SLACK / budget

Two lifetimes are reported per path (see params/path_mapping_factors.yaml):
    years_ro_mean     K = 1  RO-mean mapping (Coutet's assumption: identical edges)
    years_worst_edge  K = --delay-factor (default 2 at 28 nm, single-edge limit; 3.93 at 16 nm, edge factor at 20 y)
Paths are sorted by years_worst_edge. route_share_vivado is informational only: on
7 series Vivado books part of the LUT delay as net delay (UG906 v2022.2 p.236).
"""




def _sig2(x: float) -> str:
    if x == 0 or not math.isfinite(x):
        return f"{x:g}"
    return f"{float(f'{x:.2g}'):g}"


def estimate_main(argv=None):
    ap = argparse.ArgumentParser(description=ESTIMATE_DOC, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--device", choices=sorted(DEVICE_FILES), required=True)
    ap.add_argument("--treq", type=float, required=True, help="timing requirement, ns")
    ap.add_argument("--d0", type=float, required=True, help="beginning-of-life path delay, ns")
    ap.add_argument("--tj", type=float, required=True, help="junction temperature, °C")
    ap.add_argument("--vccint", type=float, help="core voltage, V (default: device Vnom)")
    ap.add_argument("--form", choices=["exp", "pow"], default="exp",
                    help="voltage acceleration form (pow exists for Artix-7 only)")
    ap.add_argument("--delay-factor", type=float, default=None,
                    help="K: path delay increase / RO-mean increase. Default per device: 2 (28 nm, single-edge "
                         "limit; measured 1.56) and 3.93 (16 nm, edge factor at 20 years); 1 = Coutet's "
                         "identical-edge assumption; see params/path_mapping_factors.yaml")
    ap.add_argument("--toggle-hz", type=float, default=0.0,
                    help="effective toggle rate for HCI (Artix-7 only); 0 disables HCI")
    a = ap.parse_args(argv)
    if a.delay_factor is None:
        a.delay_factor = default_delay_factor(a.device)

    dev = load_device(a.device)
    V = a.vccint if a.vccint is not None else dev.vnom_V
    models = dev.bti_models(a.form)
    if not models:
        ap.error(f"no '{a.form}' models for {a.device}")
    hci = dev.hci if a.toggle_hz else None
    if a.toggle_hz and hci is None:
        ap.error(f"no HCI model for {a.device}")
    try:
        path = TimingPath(a.treq, a.d0)
        r = solve_lifetime(path, models, celsius_to_kelvin(a.tj), V, hci=hci, f_Hz=a.toggle_hz,
                           delay_factor=a.delay_factor)
    except ValueError as e:   # review 2026-12-13 C3: clear message instead of a traceback or NaN
        ap.error(str(e))

    print(f"Device            : {dev.family}")
    print(f"Operating point   : Tj = {a.tj:g} °C, VCCINT = {V:g} V" +
          (f", toggle = {a.toggle_hz:g} Hz" if a.toggle_hz else ""))
    print(f"Delay factor K    : {a.delay_factor:g}")
    print(f"Initial slack     : {path.slack_ns * 1000:.1f} ps  ->  failure at {r.criterion_percent:.3f} % RO drift")
    # two significant digits (review 2026-12-13 M2): a 10 % error in the drift criterion moves the lifetime by
    # about 1/n = 3.8 times that, and the amplitude between data sets spans a factor 0.54-2.4
    print(f"Time to zero slack: {_sig2(r.t_fail_years)} years  ({_sig2(r.t_fail_h)} h)"
          + ("" if r.t_fail_h == 0 else "  [extrapolation; see warnings]" if any("extrapolated" in w for w in r.warnings) else ""))
    print(f"Governing model   : {r.governing}")
    if not a.toggle_hz and path.slack_ns > 0:
        # each stress state separately (review 2026-12-13 M3): DC0 and DC1 differ by up to 40x at 1.0 V
        for m in models:
            t = m.time_to_drift_h(r.criterion_percent, celsius_to_kelvin(a.tj), V)
            print(f"  {m.name:<28}: {_sig2(t / HOURS_PER_YEAR)} years")
    if r.warnings:
        print("Warnings:")
        for w in r.warnings:
            print("  -", w)
    return r




FLAG_COLUMNS = ("n_carry", "n_dsp", "n_bram", "n_clock", "n_other")


REQUIRED_COLUMNS = ("datapath_delay_ns", "slack_ns")
OUT_COLUMNS = ("years_ro_mean", "years_worst_edge", "criterion_percent", "governing", "route_share_vivado", "notes")


def _num(r, key, line):
    """Numeric field; review 2026-12-13 C5: inf/NaN/text stop with the CSV line instead of a NaN lifetime."""
    try:
        v = float(r[key])
    except (TypeError, ValueError):
        raise ValueError(f"line {line}: column {key} is not a number: {r.get(key)!r}") from None
    if not math.isfinite(v):
        raise ValueError(f"line {line}: column {key} is not finite: {r[key]!r}")
    return v


def _flag_set(value) -> bool:
    """CARRY/DSP/... count columns: '0', '0.0', '' mean none (review 2026-12-13 C5: '0.0' was flagged)."""
    if value in ("", None):
        return False
    try:
        return float(value) != 0.0
    except ValueError:
        return True


def analyse(rows, device, tj_c, vccint, form="exp", delay_factor=None):
    """years_ro_mean is K = 1; years_worst_edge is K = delay_factor (default per device, default_delay_factor)."""
    if delay_factor is None:
        delay_factor = default_delay_factor(device)
    if rows:
        missing = [c for c in REQUIRED_COLUMNS if c not in rows[0]]
        if missing:
            raise ValueError("missing column(s): " + ", ".join(missing))
    dev = load_device(device)
    V = vccint if vccint is not None else dev.vnom_V
    T = celsius_to_kelvin(tj_c)
    out = []
    for i, r in enumerate(rows, start=2):   # line 1 is the header
        d0 = _num(r, "datapath_delay_ns", i)
        slack = _num(r, "slack_ns", i)
        if d0 <= 0:
            raise ValueError(f"line {i}: datapath_delay_ns must be positive, got {d0}")
        rec = dict(r)
        notes = []
        if slack <= 0:
            rec.update(years_ro_mean=0.0, years_worst_edge=0.0, criterion_percent=float("nan"),
                       governing="already failing")
            notes.append("negative or zero slack at beginning of life")
        else:
            path = TimingPath(T_req_ns=d0 + slack, d0_ns=d0)
            res = solve_lifetime(path, dev.bti_models(form), T, V)
            res2 = solve_lifetime(path, dev.bti_models(form), T, V, delay_factor=delay_factor)
            rec.update(years_ro_mean=res.t_fail_years, years_worst_edge=res2.t_fail_years,
                       criterion_percent=res.criterion_percent, governing=res.governing)
            notes += res.warnings + res2.warnings
        lg, rt = r.get("logic_ns", ""), r.get("route_ns", "")
        try:
            tot = float(lg) + float(rt)
            rec["route_share_vivado"] = float(rt) / tot if tot > 0 else ""
        except (TypeError, ValueError):
            rec["route_share_vivado"] = ""
        flagged = [c[2:].upper() for c in FLAG_COLUMNS if c in r and _flag_set(r[c])]
        if flagged:
            notes.append("contains " + "/".join(flagged) + ": ageing not resolved by the RO-based model"
                         + (" (OTHER: e.g. MUXF7/8, distributed RAM, SRL)" if "OTHER" in flagged else ""))
        rec["notes"] = "; ".join(sorted(set(notes)))
        out.append(rec)
    out.sort(key=lambda x: x["years_worst_edge"])
    return out


def vivado_main(argv=None):
    ap = argparse.ArgumentParser(description=VIVADO_DOC, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv_in")
    ap.add_argument("--device", choices=sorted(DEVICE_FILES), default="artix7")
    ap.add_argument("--tj", type=float, required=True, help="junction temperature, °C")
    ap.add_argument("--vccint", type=float, help="V (default: device Vnom)")
    ap.add_argument("--form", choices=["exp", "pow"], default="exp")
    ap.add_argument("--delay-factor", type=float, default=None,
                    help="K of the second lifetime column (default per device: 2 at 28 nm, single-edge limit, "
                         "measured 1.56; 3.93 at 16 nm, edge factor at 20 years)")
    ap.add_argument("-o", "--out", help="output CSV")
    a = ap.parse_args(argv)
    if a.delay_factor is None:
        a.delay_factor = default_delay_factor(a.device)
    if not (math.isfinite(a.delay_factor) and a.delay_factor > 0):
        ap.error("--delay-factor must be positive")

    with open(a.csv_in, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        header = list(reader.fieldnames or [])
    try:
        res = analyse(rows, a.device, a.tj, a.vccint, a.form, a.delay_factor)
    except ValueError as e:
        ap.error(f"{a.csv_in}: {e}")

    if a.out:
        keys = list(res[0].keys()) if res else header + list(OUT_COLUMNS)   # header even when empty (C5)
        with open(a.out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader()
            w.writerows(res)

    print(f"{len(res)} paths, Tj = {a.tj:g} °C, device = {a.device}")
    print(f"  worst-edge (K={a.delay_factor:g}) / RO-mean (K=1) years to zero slack")
    for r in res[:10]:
        fmt = lambda y: "inf" if math.isinf(y) else f"{y:.4g}"  # noqa: E731
        ys = f"{fmt(r['years_worst_edge'])} / {fmt(r['years_ro_mean'])}"
        print(f"  {ys:>18} y  slack {float(r['slack_ns'])*1000:7.1f} ps  "
              f"d0 {float(r['datapath_delay_ns']):6.3f} ns  {r.get('endpoint', '')}"
              + (f"  [{r['notes']}]" if r["notes"] else ""))
    return res


MARGIN_DOC = """End-of-life BTI margin of a routed design with the element model v2 (fixed conditions: 20 years, Tj 100 degC, data-sheet supply).

    fpga-aging-margin timing.txt --part xc7a35tcpg236-1 --lut-pins lut_pins.csv --saif activity.saif --strip tb/dut

timing.txt and lut_pins.csv: vivado/export_element_report.tcl. Without --saif only the activity-independent bound is given.
The margin is (WNS - aged WNS) / (requirement - WNS) over the reported paths, for the mean device. It does not contain the
spread between devices and data sets (study S31) nor gated clock domains (S38)."""


def margin_main(argv=None):
    ap = argparse.ArgumentParser(description=MARGIN_DOC, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("report", help="text of report_timing (setup)")
    ap.add_argument("--part", required=True, help="e.g. xc7a35tcpg236-1 or xczu3eg-sbva484-1-i")
    ap.add_argument("--lut-pins", help="CSV pin,bel_pin (7 series; without it every LUT input is taken as the slowest pin)")
    ap.add_argument("--saif", help="activity of the routed netlist")
    ap.add_argument("--strip", help="instance path of the design in the SAIF, e.g. tb/dut (required with --saif)")
    a = ap.parse_args(argv)
    if a.saif and not a.strip:
        ap.error("--saif needs --strip")
    try:
        model = ElementModel(a.part)
        with open(a.report, encoding="utf-8") as fh:
            paths = parse_timing_report(fh.read())
        pins = None
        if a.lut_pins:
            with open(a.lut_pins, newline="", encoding="utf-8") as fh:
                pins = {r["pin"]: r["bel_pin"].rsplit("/", 1)[-1] for r in csv.DictReader(fh)}
        out = {"bound": model.margin(paths, None, pins)}
        if a.saif:
            with open(a.saif, encoding="utf-8", errors="replace") as fh:
                out["activity"] = model.margin(paths, read_saif(fh, a.strip), pins)
    except (ValueError, KeyError, OSError) as e:
        ap.error(str(e))
    b = out["bound"]
    print(f"{len(paths)} paths, {a.part}; fresh WNS {b.wns:.3f} ns, critical delay {b.critical_delay:.3f} ns; 20 years, 100 °C")
    for name, r in out.items():
        print(f"  {name:8s} margin {r.margin_pct:.2f} % of the critical delay, aged WNS {r.aged_wns:.3f} ns, "
              f"worst aged path {paths[r.worst_index].destination}")
    if "activity" in out:
        m = out["activity"].matched_share
        print(f"  path nets with activity: {100 * m:.1f} %" + ("  WARNING: below 90 %, check --strip" if m < 0.9 else ""))
    if model.family == "f28" and pins is None:
        print("  note: no --lut-pins, every LUT input counted as the slowest pin (margin on the high side)")
    return out


def estimate_entry() -> int:
    """Console-script entry: the result object must not reach sys.exit."""
    estimate_main()
    return 0


def vivado_entry() -> int:
    vivado_main()
    return 0


def margin_entry() -> int:
    margin_main()
    return 0
