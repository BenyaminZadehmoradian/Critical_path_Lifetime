"""Analysis of a "ulmro" study (run_ulmro.tcl): Vivado delay of the Ulm four-LUT RO at every
slice, and - for xc7z010 - comparison with the measured frequencies of the same RO on 19 Zybo
boards (results/oparu_xc7z010_site_pattern.csv, written by scripts/analyze_oparu.py).

    python3 vivado/local_run/analyze_ulmro.py <study dir> [pattern csv]

Vivado frequency of one RO at a corner c (min or max delays of that corner):
    period = sum over the 4 loop nets (2 x net delay, the net carries both edges)
           + sum over the 4 loop LUT arcs (rise + fall)
    f = 1 / period
Questions: Q1 measured / Vivado frequency per corner; Q2 does the per-site Vivado frequency
reproduce the measured systematic within-die pattern (correlation, odd/even column ratio);
Q3 net delay into each loop pin (A1, A5, A6, A4) per tile type.
Sites whose loop nets are not a single LOGIC_OUTS -> IMUX hop (router detour) are counted
and excluded from Q1/Q2.
"""
from __future__ import annotations

import csv
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import provenance as PV  # noqa: E402

LOOP_NETS = ("n0", "n3", "n2", "n1")
LUTS = ("lut_D", "lut_C", "lut_B", "lut_A")
CORNERS = {"slow_max": ("slow_max",), "slow_min": ("slow_min",), "fast_max": ("fast_max",), "fast_min": ("fast_min",)}
DEFAULT_PATTERN = ROOT / "results" / "oparu_xc7z010_site_pattern.csv"


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def route_hops(route: str) -> int:
    toks = [t for t in route.replace("{", " ").replace("}", " ").split() if t]
    return len(toks)


def site_period(r: dict, corner: str):
    tot = 0.0
    for n in LOOP_NETS:
        v = _f(r.get(f"{n}_{corner}_ps"))
        if v is None:
            return None
        tot += 2 * v / 1000.0
    for lut in LUTS:
        a, b = _f(r.get(f"{lut}_{corner}_rise_ns")), _f(r.get(f"{lut}_{corner}_fall_ns"))
        if a is None or b is None:
            return None
        tot += a + b
    return tot


def analyse(study: Path, pattern: Path | None):
    rows = list(csv.DictReader(open(study / "ulmro_sites.csv", encoding="utf-8")))
    L = [f"# Ulm ring oscillator: Vivado delay per slice ({study.name})", ""]
    info = (study / "run_info.txt").read_text(encoding="utf-8") if (study / "run_info.txt").exists() else ""
    errs = [l.strip() for l in info.splitlines() if "ERROR" in l]
    if errs:
        L += ["**Errors in run_info.txt:**", *[f"- `{e}`" for e in errs[:40]], ""]
    by_part = defaultdict(list)
    for r in rows:
        by_part[r["part"]].append(r)
    table = [["part", "group", "sites", "f_slow_max_MHz", "f_slow_min_MHz", "f_fast_max_MHz", "f_fast_min_MHz"]]
    for part, rs in sorted(by_part.items()):
        # a loop net is "direct" when its ROUTE has no more nodes than the most common
        # route of that net over all sites (one LOGIC_OUTS -> IMUX hop for n0/n2/n3, the
        # two-sink branch for n1)
        mode = {}
        for n in LOOP_NETS:
            h = [route_hops(r.get(f"{n}_route", "")) for r in rs]
            mode[n] = max(set(h), key=h.count) if h else 0
        direct = [r for r in rs if all(route_hops(r.get(f"{n}_route", "")) <= mode[n] for n in LOOP_NETS)]
        L += [f"## {part}: {len(rs)} sites, {len(direct)} with every loop net on its most common (shortest) route "
              f"(route nodes per net: " + ", ".join(f"{n} {mode[n]}" for n in LOOP_NETS) + ")", ""]
        for r in direct:
            for c in CORNERS:
                p = site_period(r, c)
                r[f"f_{c}"] = 1000.0 / p if p else None        # MHz
        groups = defaultdict(list)
        for r in direct:
            groups[(r["tile_type"], r["site_type"], "odd X" if int(r["x"]) % 2 else "even X")].append(r)
        groups[("all", "", "")] = direct
        L += ["| tile | slice | column parity | sites | f Slow max | f Slow min | f Fast max | f Fast min (MHz) |",
              "|---|---|---|---|---|---|---|---|"]
        for k in sorted(groups):
            g = groups[k]
            vals = []
            for c in CORNERS:
                v = [r[f"f_{c}"] for r in g if r.get(f"f_{c}")]
                vals.append(st.median(v) if v else None)
            L.append(f"| {' | '.join(k)} | {len(g)} | " + " | ".join("–" if v is None else f"{v:.1f}" for v in vals) + " |")
            table.append([part, "/".join(k), len(g), *vals])
        L += ["", "Net delay into each loop pin (Slow max, ps, median):", ""]
        for n, pin in (("n0", "A1 (D)"), ("n3", "A5 (C)"), ("n2", "A6 (B)"), ("n1", "A4 (A)"), ("fb", "A6 (D, feedback)")):
            v = [_f(r.get(f"{n}_slow_max_ps")) for r in direct]
            v = [x for x in v if x is not None]
            vi = [_f(r.get(f"{n}_slow_max_ic_ps")) for r in direct]
            vi = [x for x in vi if x is not None]
            if v:
                L.append(f"- {pin}: {st.median(v):.0f} ps (interconnect only {st.median(vi):.0f} ps)" if vi else f"- {pin}: {st.median(v):.0f} ps")
        L.append("")
        if part.startswith("xc7z010") and pattern and pattern.exists():
            meas = {(int(r["slice_x"]), int(r["slice_y"])): r for r in csv.DictReader(open(pattern, encoding="utf-8"))}
            pairs = [(r, meas[(int(r["x"]), int(r["y"]))]) for r in direct if (int(r["x"]), int(r["y"])) in meas]
            L += [f"### Comparison with the 19 measured Zybo boards ({len(pairs)} common sites)", ""]
            if pairs and "f_mean_MHz" in pairs[0][1]:
                fm = np.array([float(m["f_mean_MHz"]) for _, m in pairs])
                for c in CORNERS:
                    fv = np.array([r[f"f_{c}"] or np.nan for r, _ in pairs])
                    ok = ~np.isnan(fv)
                    if ok.sum() < 3:
                        continue
                    ratio = fm[ok] / fv[ok]
                    rel_m = fm[ok] / fm[ok].mean()
                    rel_v = fv[ok] / fv[ok].mean()
                    corr = np.corrcoef(rel_m, rel_v)[0, 1] if rel_v.std() > 0 else float("nan")
                    xs = np.array([int(r["x"]) for r, _ in pairs])[ok]
                    oe_m = rel_m[xs % 2 == 1].mean() / rel_m[xs % 2 == 0].mean()
                    oe_v = rel_v[xs % 2 == 1].mean() / rel_v[xs % 2 == 0].mean()
                    L.append(f"- {c}: measured / Vivado frequency median {np.median(ratio):.3f} (5-95 % {np.quantile(ratio, .05):.3f}–{np.quantile(ratio, .95):.3f}); "
                             f"per-site correlation of the relative patterns {corr:.3f}; odd/even column ratio measured {oe_m:.4f}, Vivado {oe_v:.4f}; "
                             f"Vivado relative SD {100 * rel_v.std():.2f} % vs measured {100 * rel_m.std():.2f} %")
            L.append("")
    return "\n".join(L), table


def main(argv=None) -> int:
    argv = argv or sys.argv
    sd = Path(argv[1])
    pat = Path(argv[2]) if len(argv) > 2 else DEFAULT_PATTERN
    text, table = analyse(sd, pat)
    target = PV.analysis_target(sd, "SUMMARY_ulmro.md")
    target.write_text(PV.stamp(sd) + "\n" + text, encoding="utf-8")
    with open(target.with_name("ulmro_table.csv"), "w", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerows(table)
    print("wrote", target)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
