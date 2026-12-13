"""Which readable context property selects Vivado's 0.30 ns LUT arc class? (run_lutctx.tcl)

    python3 vivado/local_run/analyze_lutctx.py <lutctx study dir>

Each distinct arc (cell, input pin) is counted once. A LUT arc is 'slow' if report_timing books it at >= 0.25 ns (7 series; the classes of run 6 are
~0.124, 0.14-0.25 and ~0.30 ns). For every recorded property (and for every pair of them) the arcs
are grouped by value; a property is a selector if every group is pure (all slow or none slow) and
holds at least 5 arcs (so that a property with one value per arc does not separate trivially).
Reported per part: purity = share of arcs that sit in pure groups (1.0 = the property separates
the class completely), and the groups with the most slow arcs. On UltraScale+ there is no slow
class and the table is a control.

Writes SUMMARY_lutctx.md and lutctx_selectors.csv (results/studies/<run id>/ once sealed).
"""
from __future__ import annotations

import csv
import itertools
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance as P  # noqa: E402

SLOW = 0.25
MIN_GROUP = 5     # a group counts as pure only with at least this many arcs (no trivial singletons)
FEATURES = ["design", "ref", "init", "bel", "site_type", "sibling_used", "out_bel_pin", "in_pin", "bel_pin",
            "prev_ref", "prev_pin", "prev_same_site", "in_net_fanout", "out_net_fanout", "out_site_pin",
            "out_route_head", "next_ref", "next_pin", "next_same_site", "sense", "report_edge", "x_bin", "y_bin"]


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def load(study: Path) -> list[dict]:
    """One row per distinct arc (part, design, cell, input pin): the same LUT lies on many of the
    worst paths and would otherwise be counted once per path."""
    rows = []
    seen = set()
    for r in csv.DictReader(open(study / "lutctx.csv", encoding="utf-8", newline="")):
        key = (r["part"], r["design"], r["cell"], r["in_pin"])
        if key in seen:
            continue
        seen.add(key)
        d = _f(r["report_delay_ns"])
        if d is None:
            v = [x for x in (_f(r["slow_max_rise_ns"]), _f(r["slow_max_fall_ns"])) if x is not None]
            d = max(v) if v else None
        if d is None:
            continue
        r["delay"] = d
        r["slow"] = d >= SLOW
        # LUT input position only, without the index of the next pin's bus (CARRY4/S[2] -> S)
        r["next_pin"] = r["next_pin"].split("[")[0]
        r["prev_pin"] = r["prev_pin"].split("[")[0]
        # slice output pin without the site coordinates (SLICE_X4Y5/CMUX -> CMUX)
        r["out_site_pin"] = re.sub(r"^SLICE_X\d+Y\d+/", "", r["out_site_pin"])
        m = re.match(r"SLICE_X(\d+)Y(\d+)", r["site"])
        r["x_bin"] = str(int(m.group(1)) // 10 * 10) if m else "?"
        r["y_bin"] = str(int(m.group(2)) // 50 * 50) if m else "?"
        arc = [x for x in (_f(r["slow_max_rise_ns"]), _f(r["slow_max_fall_ns"])) if x is not None]
        r["arc_eq_report"] = bool(arc) and abs(max(arc) - d) < 1e-6
        rows.append(r)
    return rows


def purity(rows: list[dict], keys: tuple[str, ...]) -> tuple[float, dict]:
    groups = defaultdict(lambda: [0, 0])
    for r in rows:
        g = groups[tuple(r[k] for k in keys)]
        g[0] += 1
        g[1] += r["slow"]
    pure = sum(n for n, s in groups.values() if s in (0, n) and n >= MIN_GROUP)
    return pure / len(rows), groups


def analyse(study: Path) -> tuple[str, list[list]]:
    rows = load(study)
    lines = [f"# Context of the LUT arcs of the worst paths ({study.name})", ""]
    table = [["part", "features", "purity", "groups", "arcs", "slow_arcs"]]
    for part in sorted({r["part"] for r in rows}):
        pr = [r for r in rows if r["part"] == part]
        n_slow = sum(r["slow"] for r in pr)
        bad = sum(1 for r in pr if r.get("order_ok") not in ("1", "True", "true"))
        same = sum(1 for r in pr if r["arc_eq_report"])
        # identical cell configuration, different class
        cfg = defaultdict(set)
        for r in pr:
            cfg[(r["ref"], r["init"], r["in_pin"], r["bel_pin"], r["sibling_used"], r["out_bel_pin"])].add(r["slow"])
        conflict = sum(1 for v in cfg.values() if len(v) == 2)
        lines += [f"## {part}", "",
                  f"Timing-arc property equal to the report_timing value in {same} of {len(pr)} distinct arcs; "
                  f"configurations (REF, INIT, logical pin, physical pin, sibling, O5/O6) that occur both slow and "
                  f"fast: {conflict} of {len(cfg)}.", "",
                  f"{len(pr)} distinct LUT arcs on the worst paths, {n_slow} at >= {SLOW} ns "
                  f"({100 * n_slow / len(pr):.1f} %); rows with unexpected path pin order: {bad}.", ""]
        by_delay = defaultdict(int)
        for r in pr:
            by_delay[round(r["delay"], 3)] += 1
        lines += ["Booked LUT arc delays (ns: arcs): " +
                  ", ".join(f"{d}: {n}" for d, n in sorted(by_delay.items(), key=lambda kv: -kv[1])[:12]), ""]
        if n_slow == 0:
            lines += ["No slow class on this part (control).", ""]
            continue
        res = []
        for k in FEATURES:
            pu, g = purity(pr, (k,))
            res.append(((k,), pu, g))
        for a, b in itertools.combinations(FEATURES, 2):
            if "design" in (a, b) or "init" in (a, b):
                continue
            pu, g = purity(pr, (a, b))
            res.append(((a, b), pu, g))
        res.sort(key=lambda x: (-x[1], len(x[2])))
        for keys, pu, g in res:
            table.append([part, "+".join(keys), f"{pu:.3f}", len(g), len(pr), n_slow])
        lines += ["Single properties (purity = share of arcs in groups of >= 5 arcs that are all slow or all fast):", "",
                  "| property | purity | groups |", "|---|---|---|"]
        for keys, pu, g in sorted([x for x in res if len(x[0]) == 1], key=lambda x: -x[1]):
            lines.append(f"| {keys[0]} | {pu:.3f} | {len(g)} |")
        lines += ["", "Best pairs of properties:", "", "| properties | purity | groups |", "|---|---|---|"]
        for keys, pu, g in [x for x in res if len(x[0]) == 2][:10]:
            lines.append(f"| {' + '.join(keys)} | {pu:.3f} | {len(g)} |")
        best = res[0]
        lines += ["", f"Groups of the best selector ({' + '.join(best[0])}), largest first:", "",
                  "| value | arcs | slow | share slow |", "|---|---|---|---|"]
        for v, (n, s) in sorted(best[2].items(), key=lambda kv: -kv[1][0])[:25]:
            lines.append(f"| {' / '.join(v)} | {n} | {s} | {s / n:.2f} |")
        lines.append("")
    return "\n".join(lines), table


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    study = Path(argv[0]).resolve()
    md, table = analyse(study)
    out_md = P.analysis_target(study, "SUMMARY_lutctx.md")
    out_csv = P.analysis_target(study, "lutctx_selectors.csv")
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(md, encoding="utf-8")
    with open(out_csv, "w", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerows(table)
    print(md)
    print(f"written: {out_md}\n         {out_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
