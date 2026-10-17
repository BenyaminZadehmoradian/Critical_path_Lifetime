#!/usr/bin/env python3
"""Analysis of a run-6 study (run_activity.tcl): switching activity and LUT arc classes of
the critical paths.

    python3 vivado/local_run/analyze_activity.py <study_dir>

Writes SUMMARY_activity.md and activity_table.csv next to the study (or to
results/studies/<run_id>/ when the study is sealed, see provenance.analysis_target).

Questions answered, each with the quantity the paper needs:
  Q1  Are the nets of the critical paths static?  Share of path nets with static
      probability <= SP_STATIC or >= 1 - SP_STATIC (the DC0/DC1 regime of the drift model)
      versus nets near 0.5 (toggling regime, for which Sobas 2023 p.156 reports ~3x less
      degradation at 16 nm; no 28 nm number exists).
  Q2  How fast do they toggle?  Median and maximum signal rate of the path nets, as the
      effective frequency f of the Coutet HCI drift (Eq. 115) instead of the assumed
      continuous 100 MHz.
  Q3  Whole-design static-probability histogram (context for Q1).
  Q4  LUT arc classes: share of LUT arcs on the paths booked at ~0.30 ns, and whether that
      class coincides with a fractured LUT6 site (both 5LUT and 6LUT BELs used) rather than
      with the input pin.
"""

from __future__ import annotations

import csv
import re
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance as P  # noqa: E402

SP_STATIC = 0.05          # |SP - 0 or 1| below this: treated as static
ARC_RE = re.compile(r"(LUT[1-6](?:_2)?) \(Prop_lut[1-6](?:_2)?_(I\d)_O[56]?\)\s+([0-9.]+)\s+[0-9.]+\s+([rf])\s+(\S+)/O[56]?")


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def load_activity(study: Path):
    rows = list(csv.DictReader(open(study / "net_activity.csv")))
    paths = [r for r in rows if r["path_index"] != "ALL"]
    hist = [r for r in rows if r["path_index"] == "ALL"]
    return paths, hist


def path_net_stats(paths: list[dict]) -> dict[str, dict]:
    out = {}
    by = defaultdict(list)
    for r in paths:
        if r["type"].upper().startswith("GLOBAL_CLOCK") or r["net"].split("/")[-1] == "clk":
            continue
        by[r["design"]].append(r)
    for d, rs in by.items():
        sps = [_f(r["static_probability"]) for r in rs]
        sps = [s for s in sps if s is not None]
        saif = any(r["saif"] == "1" for r in rs)
        period = _f(rs[0]["sim_period_ns"])
        fclk_mhz = 1000.0 / period if period else None
        rates = []
        for r in rs:
            sr = _f(r["signal_rate"])
            if sr is None and fclk_mhz and _f(r["toggle_rate"]) is not None:
                sr = _f(r["toggle_rate"]) / 100.0 * fclk_mhz      # TOGGLE_RATE: % of clock cycles
            if sr is not None:
                rates.append(sr)
        n = len(sps)
        static = sum(1 for s in sps if s <= SP_STATIC or s >= 1 - SP_STATIC)
        mid = sum(1 for s in sps if 0.25 <= s <= 0.75)
        default = sum(1 for s in sps if abs(s - 0.5) < 1e-9)
        # signal rate in Mt/s (Vivado SIGNAL_RATE unit) -> toggles per clock cycle
        tpc = [x / fclk_mhz for x in rates] if fclk_mhz else []
        out[d] = {
            "nets": n,
            "saif": saif,
            "sp_static_share": static / n if n else None,
            "sp_mid_share": mid / n if n else None,
            "sp_default_share": default / n if n else None,
            "rate_median_mts": st.median(rates) if rates else None,
            "rate_max_mts": max(rates) if rates else None,
            "tpc_median": st.median(tpc) if tpc else None,
            "tpc_max": max(tpc) if tpc else None,
            "period_ns": period,
        }
    return out


def hist_stats(hist: list[dict]) -> dict[str, dict]:
    out = {}
    by = defaultdict(list)
    for r in hist:
        by[r["design"]].append(r)
    for d, rs in by.items():
        # the ALL rows: net=bin<k>, fanout=count, type=n_all, static_probability=bin lower edge
        counts = {int(r["net"][3:]): int(r["fanout"]) for r in rs}
        nall = int(rs[0]["type"]) if rs[0]["type"] else sum(counts.values())
        static = counts.get(0, 0) + counts.get(19, 0)
        out[d] = {"n_all": nall, "static_share_all": static / nall if nall else None, "bins": counts}
    return out


def arc_classes(study: Path) -> dict[str, dict]:
    """Join the arc delays parsed from the reports with the BEL/sibling info of arcs.csv."""
    arcs = defaultdict(dict)
    if (study / "arcs.csv").exists():
        for r in csv.DictReader(open(study / "arcs.csv")):
            arcs[(r["design"], int(r["path_index"]))][r["cell"]] = r
    out = {}
    for rpt in sorted((study / "reports").glob("des_*_Slow.txt")):
        design = rpt.name[4:-9]
        rows = []
        for i, chunk in enumerate(rpt.read_text().split("#### path ")[1:]):
            idx = int(chunk.split("\n", 1)[0])
            for m in ARC_RE.finditer(chunk):
                ref, pin, delay, edge, cell = m.groups()
                info = arcs.get((design, idx), {}).get(cell, {})
                rows.append({"delay": float(delay), "edge": edge, "pin": pin, "ref": ref,
                             "sibling": info.get("sibling_lut_used", "?"), "bel_pin": info.get("bel_pin", "?")})
        if not rows:
            continue
        slow = [r for r in rows if r["delay"] >= 0.25]
        fast = [r for r in rows if r["delay"] < 0.14]
        mid = [r for r in rows if 0.14 <= r["delay"] < 0.25]

        def share_sibling(rs):
            k = [r for r in rs if r["sibling"] in ("0", "1")]
            return (sum(1 for r in k if r["sibling"] == "1") / len(k)) if k else None

        edges = defaultdict(set)
        for r in rows:
            edges[(r["ref"], r["pin"], r["sibling"])].add((r["edge"], r["delay"]))
        edge_dep = sum(1 for k, v in edges.items() if len({d for _, d in v}) > 1 and len({e for e, _ in v}) > 1)
        out[design] = {
            "arcs": len(rows),
            "share_slow": len(slow) / len(rows),
            "share_mid": len(mid) / len(rows),
            "share_fast": len(fast) / len(rows),
            "slow_on_fractured": share_sibling(slow),
            "fast_on_fractured": share_sibling(fast),
            "slow_pins": sorted({r["pin"] for r in slow}),
            "fast_pins": sorted({r["pin"] for r in fast}),
            "edge_dependent_groups": edge_dep,
            "groups": len(edges),
        }
    return out


def fmt(x, nd=3):
    if x is None:
        return "n/a"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def analyse(study: Path) -> tuple[str, list[list]]:
    info = (study / "run_info.txt").read_text() if (study / "run_info.txt").exists() else ""
    errs = [l.strip() for l in info.splitlines() if "ERROR" in l or "failed" in l]
    paths, hist = load_activity(study)
    ps = path_net_stats(paths)
    hs = hist_stats(hist)
    ac = arc_classes(study)
    lines = [f"# Run 6: switching activity and LUT arc classes ({study.name})", ""]
    if errs:
        lines += ["Errors / failures logged:", *[f"- {e}" for e in errs], ""]
    lines += ["## Q1-Q2 Nets of the K worst paths (clock nets excluded)", "",
              "| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | "
              "median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    table = [["design", "nets", "saif", "static_share", "mid_share", "default_share", "rate_median_mts",
              "rate_max_mts", "tpc_median", "tpc_max", "arcs", "share_slow_arcs", "slow_on_fractured", "fast_on_fractured"]]
    for d, s in sorted(ps.items()):
        a = ac.get(d, {})
        lines.append(f"| {d} | {s['nets']} | {s['saif']} | {fmt(s['sp_static_share'])} | {fmt(s['sp_mid_share'])} | "
                     f"{fmt(s['sp_default_share'])} | {fmt(s['rate_median_mts'], 2)} | {fmt(s['rate_max_mts'], 2)} | "
                     f"{fmt(s['tpc_median'])} | {fmt(s['tpc_max'])} |")
        table.append([d, s["nets"], int(s["saif"]), fmt(s["sp_static_share"]), fmt(s["sp_mid_share"]),
                      fmt(s["sp_default_share"]), fmt(s["rate_median_mts"], 2), fmt(s["rate_max_mts"], 2),
                      fmt(s["tpc_median"]), fmt(s["tpc_max"]), a.get("arcs", ""), fmt(a.get("share_slow")),
                      fmt(a.get("slow_on_fractured")), fmt(a.get("fast_on_fractured"))])
        if s["sp_default_share"] is not None and s["sp_default_share"] > 0.9:
            lines.append(f"  WARNING {d}: >90 % of the path nets sit at the default 0.5 -> the SAIF did not match the netlist")
    lines += ["", "## Q3 Static probability of every net of the design", "",
              "| design | nets | share static (first/last 5 % bins) |", "|---|---|---|"]
    for d, h in sorted(hs.items()):
        lines.append(f"| {d} | {h['n_all']} | {fmt(h['static_share_all'])} |")
    lines += ["", "## Q4 LUT arc classes on the K worst paths", "",
              "| design | arcs | ~0.30 ns share | 0.14-0.25 share | ~0.124 share | slow arcs on fractured site | "
              "fast arcs on fractured site | pins (slow) | pins (fast) | edge-dependent groups / groups |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for d, a in sorted(ac.items()):
        lines.append(f"| {d} | {a['arcs']} | {fmt(a['share_slow'])} | {fmt(a['share_mid'])} | {fmt(a['share_fast'])} | "
                     f"{fmt(a['slow_on_fractured'])} | {fmt(a['fast_on_fractured'])} | {' '.join(a['slow_pins'])} | "
                     f"{' '.join(a['fast_pins'])} | {a['edge_dependent_groups']}/{a['groups']} |")
    lines += ["", "Reading: if 'slow arcs on fractured site' is near 1 and 'fast arcs on fractured site' near 0, the",
              "~0.30 ns class is the fractured-LUT6 booking of Vivado, not a pin effect; 'edge-dependent groups' = 0",
              "means the LUT arc delay does not depend on the transition edge (equal-edge assumption of kappa).", ""]
    return "\n".join(lines) + "\n", table


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    study = Path(argv[0]).resolve()
    md, table = analyse(study)
    out_md = P.analysis_target(study, "SUMMARY_activity.md")
    out_csv = P.analysis_target(study, "activity_table.csv")
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(md)
    with open(out_csv, "w", newline="") as fh:
        csv.writer(fh).writerows(table)
    print(md)
    print(f"written: {out_md}\n         {out_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
