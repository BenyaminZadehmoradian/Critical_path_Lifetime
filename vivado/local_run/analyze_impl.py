"""Analysis of an "impl" study (run_impl.tcl): effect of every implementation setting on
f_path, rho and the aged worst slack, per design, against the baseline condition.

    python3 vivado/local_run/analyze_impl.py <study dir>

Writes SUMMARY_impl.md and impl_table.csv (inside the study while it is not sealed,
otherwise under results/studies/<run_id>/).

Per design and condition (Slow corner):
  * WNS at the condition's period, achieved period P - WNS;
  * f_path (median of the 50 worst paths with a report) as booked by Vivado and after the
    pin correction of run 5 (pin table measured by this study's own LUT6 chains, part by part);
  * rho = (1 - f_path(1-r)) / (1 - f_RO(1-r)), f_RO of this study's dual (Coutet packing)
    chain at the same part, r = 0.57 (range 0.47-0.67 in the table);
  * aged WNS over all exported paths (up to 1000 per condition), each path aged by
    g*K_i*d_i with K_i = kappa*rho_i from its own logic/route split (Vivado proxy, no pin
    correction because only 50 paths have reports), and the equivalent margin
    (WNS - aged WNS)/P; whether the worst endpoint changes after ageing;
  * for guard_flat / guard_aware: the true (guard removed) WNS and aged WNS, i.e. which
    strategy leaves the design timed after 20 years, and the period it needs.
Then the spread of each quantity over conditions relative to base, per design.
"""
from __future__ import annotations

import csv
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyze_resources as R  # noqa: E402
import provenance as PV  # noqa: E402
from analyze_aged import G, KAPPA, R_MID, family  # noqa: E402

R_RANGE = (0.47, 0.67)


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def rho(fpath, fro, r):
    return (1 - fpath * (1 - r)) / (1 - fro * (1 - r))


def load(study: Path):
    conds = list(csv.DictReader(open(study / "conditions.csv", encoding="utf-8")))
    paths = defaultdict(list)
    for r in csv.DictReader(open(study / "design_paths.csv", encoding="utf-8")):
        if r["corner"] == "Slow":
            paths[r["design"]].append(r)
    return conds, paths


def aged(rows, fam, fro):
    out = []
    for r in rows:
        s, dd, l, rt = _f(r["slack_ns"]), _f(r["datapath_delay_ns"]), _f(r["logic_ns"]), _f(r["route_ns"])
        if None in (s, dd) or l is None or rt is None or l + rt <= 0:
            continue
        k = KAPPA * rho(rt / (l + rt), fro, R_MID)
        out.append((r["endpoint"], s, s - G[fam] * k * dd))
    return out


def analyse(study: Path):
    conds, paths = load(study)
    pins = R.load_pins(study)
    recs = R.chain_records(study, pins)
    tab = R.pin_table(recs)
    ch = R.chain_shares(recs, tab)
    des = R.design_shares(R.design_records(study, pins, tab))
    fro = {}
    for (part, corner, style, pin, mode), d in ch.items():
        if corner == "Slow" and style == "dual" and mode == "column":
            fro[part] = (d["f"], d["f_corr"])
    info = (study / "run_info.txt").read_text(encoding="utf-8") if (study / "run_info.txt").exists() else ""
    errs = [l.strip() for l in info.splitlines() if "ERROR" in l]
    L = [f"# Implementation settings: effect on f_path, rho and aged slack ({study.name})", ""]
    if errs:
        L += ["**Errors in run_info.txt:**", *[f"- `{e}`" for e in errs[:60]], ""]
    L += ["f_RO (dual chain, column, Slow) per part: " +
          "; ".join(f"{p} {a:.3f} (pin-corrected {b:.3f})" for p, (a, b) in sorted(fro.items())), ""]
    hdr = ["design", "condition", "part", "period_ns", "wns_ns", "achieved_period_ns", "slices", "runtime_s",
           "f_path", "f_path_corr", "rho_proxy", "rho_corr", "rho_corr_lo", "rho_corr_hi",
           "aged_wns_ns", "aged_margin", "worst_changes", "guard", "guard_value_ns", "requirement_ok"]
    rows = [hdr]
    for c in conds:
        tag = f"{c['design']}@{c['condition']}"
        part = c["part"]
        fam = family(part)
        P = _f(c["period_ns"])
        wns = _f(c["wns_ns"])
        d = des.get((tag, part, "Slow"), {})
        fr, frc = fro.get(part, (None, None))
        fp, fpc = d.get("f"), d.get("f_corr")
        rp = rho(fp, fr, R_MID) if None not in (fp, fr) else None
        rc = rho(fpc, frc, R_MID) if None not in (fpc, frc) else None
        rcs = [rho(fpc, frc, r) for r in R_RANGE] if None not in (fpc, frc) else [None, None]
        pr = paths.get(tag, [])
        req_ok = all(abs((_f(r["requirement_ns"]) or P) - P) < 1e-3 for r in pr) if pr else None
        ag = aged(pr, fam, fr if fr is not None else 0.78)
        aw = min(a[2] for a in ag) if ag else None
        w0 = min(a[1] for a in ag) if ag else None
        ch_ = (min(ag, key=lambda a: a[1])[0] != min(ag, key=lambda a: a[2])[0]) if ag else None
        margin = (w0 - aw) / P if ag and P else None
        rows.append([c["design"], c["condition"], part, P, wns, (P - wns) if None not in (P, wns) else None,
                     c["slices"], c["runtime_s"], fp, fpc, rp, rc, rcs[0], rcs[1], aw, margin,
                     None if ch_ is None else int(ch_), c["guard"], c["guard_value_ns"], req_ok])

    def fmt(x, nd=3):
        return "–" if x is None or x == "" else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))

    by_design = defaultdict(list)
    for r in rows[1:]:
        by_design[r[0]].append(r)
    L += ["## Per design and condition (Slow corner)", "",
          "| design | condition | part | period | WNS | achieved period | slices | f_path | f_path corr. | ρ corr. (r 0.47–0.67) | aged WNS | aged margin | worst changes | requirement = period |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for dname in sorted(by_design):
        for r in by_design[dname]:
            L.append(f"| {r[0]} | {r[1]} | {r[2]} | {fmt(r[3])} | {fmt(r[4])} | {fmt(r[5])} | {r[6]} | {fmt(r[8])} | {fmt(r[9])} | "
                     f"{fmt(r[11])} ({fmt(r[12])}–{fmt(r[13])}) | {fmt(r[14])} | {fmt(None if r[15] is None else 100 * r[15], 2)} % | "
                     f"{fmt(r[16])} | {fmt(r[19])} |")
    L += ["", "## Spread over conditions, relative to base (median and range over designs)", "",
          "| condition | Δ achieved period | Δ ρ corr. | Δ aged margin (points) | designs |", "|---|---|---|---|---|"]
    base = {r[0]: r for r in rows[1:] if r[1] == "base"}
    acc = defaultdict(lambda: defaultdict(list))
    for r in rows[1:]:
        b = base.get(r[0])
        if not b or r[1] == "base":
            continue
        if None not in (r[5], b[5]) and b[5]:
            acc[r[1]]["dp"].append(r[5] / b[5] - 1)
        if None not in (r[11], b[11]):
            acc[r[1]]["dr"].append(r[11] - b[11])
        if None not in (r[15], b[15]):
            acc[r[1]]["dm"].append(100 * (r[15] - b[15]))
        acc[r[1]]["n"].append(1)

    def rng(v, pct=False):
        if not v:
            return "–"
        k = 100 if pct else 1
        return f"{k*st.median(v):+.3f} ({k*min(v):+.3f} … {k*max(v):+.3f})"
    for cn in sorted(acc):
        a = acc[cn]
        L.append(f"| {cn} | {rng(a['dp'], True)} % | {rng(a['dr'])} | {rng(a['dm'])} | {len(a['n'])} |")
    L += ["", "## Guard-band strategies (true slack after the guard is removed)", "",
          "A strategy works if the aged WNS is >= 0: the design still meets the clock after 20 years.", "",
          "| design | base WNS / aged WNS | guard_flat WNS / aged WNS | guard_aware WNS / aged WNS | aware guard mean ns |",
          "|---|---|---|---|---|"]
    for dname in sorted(by_design):
        g = {r[1]: r for r in by_design[dname]}
        cell = lambda k: f"{fmt(g[k][4])} / {fmt(g[k][14])}" if k in g else "–"  # noqa: E731
        L.append(f"| {dname} | {cell('base')} | {cell('guard_flat')} | {cell('guard_aware')} | "
                 f"{fmt(_f(g['guard_aware'][18]) if 'guard_aware' in g else None, 4)} |")
    L.append("")
    return "\n".join(L), rows


def main(argv=None) -> int:
    argv = argv or sys.argv
    sd = Path(argv[1])
    text, rows = analyse(sd)
    target = PV.analysis_target(sd, "SUMMARY_impl.md")
    target.write_text(PV.stamp(sd) + "\n" + text, encoding="utf-8")
    with open(target.with_name("impl_table.csv"), "w", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerows(rows)
    print("wrote", target)
    print(text[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
