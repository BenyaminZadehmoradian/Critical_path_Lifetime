"""Study S29: implementation spread with the idle workload, reproduction of the S28 implementations, and the
shortest-period ('tightb') implementations.

    python3 scripts/s29_idle_spread_tightb.py <spreadwl a35t> <spreadwl zu3eg> <tightb a35t> <tightb zu3eg>

Input: four Vivado 2025.2.1 runs of run_activity.tcl activity-14 on the user's machine (review 2026-10-31,
items V2 and V3; vivado/local_run/RUNS_2026-11-01.md):
  20261102T093407Z_activity_spreadwl_a35t, 20261103T165536Z_activity_spreadwl_zu3eg  tier spreadwl: the 36
      implementations per part of the spread runs of 2026-10-28 rebuilt with the same flow, each simulated
      with the random and the idle workload (50 us);
  20261104T115256Z_activity_tightb_a35t, 20261104T133544Z_activity_tightb_zu3eg      tier tightb: one Default
      implementation per design at the shortest period that meets timing (P <- P - WNS, then bisection),
      random and idle workload.
The timing reports of the random and idle labels of one implementation are the same netlist; only the reports
of the random labels were copied from the user's machine and are used for both (file copy in the staging area).

Method: element model v2 of S15 (analyse_run, build_cfg; constants unchanged), margin relative to the fresh
critical delay, m = (WNS - WNS_aged) / (P - WNS) (S22), exactly as S28.
  Part 1  reproduction: random-workload margins of the spreadwl runs against S28 implementations.csv.
  Part 2  idle workload: spread over the implementations of a design (duplicates counted once, as S28).
  Part 3  tightb: achieved |WNS|/P, critical delay against the two-pass Default, margins against Default.
"""
from __future__ import annotations

import csv
import statistics as stt
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))
import s15_element_model_v2 as S15  # noqa: E402
import s28_implementation_spread as S28  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

IMPLS = S28.IMPLS + ["tightb"]
S28I = ROOT / "studies" / "S28_implementation_spread" / "implementations.csv"


def analyse(run: Path, cfg):
    ss = S28.static_share(run, cfg)
    out = []
    for r in S15.analyse_run(run, cfg):
        base, impl, wl, part = r["design"].split(".")
        crit = r["period_ns"] - r["wns_ns"]
        r.update(base=base, impl=impl, wl=wl, crit_ns=crit, static_share=ss.get(r["design"], ("", float("nan")))[1])
        for c in ("v2_bound", "v2_activity"):
            r[f"C_{c}"] = 100 * r[f"margin_{c}"] * r["period_ns"] / crit
        out.append(r)
    return out


def md(h, rr):
    return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)


def main(argv=None) -> int:
    argv = argv or sys.argv
    sw = [Path(a) for a in argv[1:3]]
    tb = [Path(a) for a in argv[3:5]]
    st = Study("S29", "idle_spread_tightb",
               "Implementation spread with the idle workload, reproduction of S28, and shortest-period implementations",
               "Do the S28 implementations reproduce when rebuilt; how much does the margin of an idle design change "
               "between implementations (S27 assumed a factor 1); and does the margin relative to the critical delay "
               "change when the period is pushed to the shortest one that meets timing?")
    st.use(Path(__file__), HERE / "s15_element_model_v2.py", HERE / "s28_implementation_spread.py",
           ROOT / "params" / "element_model_v2.yaml", S28I)
    st.cite("Vivado runs 20261102T093407Z_activity_spreadwl_a35t, 20261103T165536Z_activity_spreadwl_zu3eg, "
            "20261104T115256Z_activity_tightb_a35t, 20261104T133544Z_activity_tightb_zu3eg (run_activity.tcl activity-14)")
    st.cite("Studies S15, S22, S28; docs/review_2026-10-31/REVIEW.md items B3, B7 and V2, V3")
    cfg, _ = S15.build_cfg()
    recs = []
    for run in sw + tb:
        st.use(run / "net_activity.csv", run / "design_paths.csv", run / "arcs.csv", run / "periods.csv")
        rr = analyse(run, cfg)
        recs += rr
        print(run.name, len(rr), flush=True)
    key = lambda r: (r["part"], r["base"], IMPLS.index(r["impl"]), r["wl"])
    recs.sort(key=key)
    st.write_csv("implementations.csv",
                 ["part", "design", "impl", "workload", "period_ns", "wns_ns", "wns_pct_of_period", "critical_delay_ns",
                  "saif_matched_share", "bound_pct_crit", "activity_pct_crit", "worst_aged_path_quasi_static_share"],
                 [[r["part"], r["base"], r["impl"], r["wl"], r["period_ns"], r["wns_ns"],
                   round(100 * r["wns_ns"] / r["period_ns"], 2), round(r["crit_ns"], 3), round(r["saif_matched_share"], 4),
                   round(r["C_v2_bound"], 3), round(r["C_v2_activity"], 3), round(r["static_share"], 3)] for r in recs])

    # ---- part 1: reproduction of S28 (random workload)
    s28 = {(r["part"], r["design"], r["impl"]): r for r in csv.DictReader(open(S28I, encoding="utf-8"))}
    rep = []
    for r in recs:
        if r["wl"] != "random" or r["impl"] == "tightb":
            continue
        o = s28[(r["part"], r["base"], r["impl"])]
        oa = o["activity_pct_of_critical_delay"]
        rep.append([r["part"], r["base"], r["impl"], o["period_ns"], r["period_ns"], o["wns_ns"], r["wns_ns"],
                    o["bound_pct_of_critical_delay"], round(r["C_v2_bound"], 3), oa, round(r["C_v2_activity"], 3),
                    "" if oa == "" else round(r["C_v2_activity"] - float(oa), 4)])
    st.write_csv("reproduction.csv", ["part", "design", "impl", "s28_period", "period", "s28_wns", "wns", "s28_bound",
                                      "bound", "s28_activity", "activity", "activity_difference_pp"], rep)
    same_pw = sum(1 for x in rep if float(x[3]) == float(x[4]) and float(x[5]) == float(x[6]))
    dmax = max(abs(x[11]) for x in rep if x[11] != "")
    bmax = max(abs(float(x[7]) - x[8]) for x in rep)

    # ---- part 2: spread per design and workload (duplicates once)
    by, dup = defaultdict(list), 0
    for r in recs:
        if r["impl"] == "tightb":
            continue
        k = (r["part"], r["base"], r["wl"])
        sig = (r["period_ns"], r["wns_ns"], round(r["C_v2_bound"], 6))
        if any((x["period_ns"], x["wns_ns"], round(x["C_v2_bound"], 6)) == sig for x in by[k]):
            dup += 1
            continue
        by[k].append(r)
    spread, factors = [], []
    for (part, base, wl), rs in sorted(by.items()):
        v = {r["impl"]: r["C_v2_activity"] for r in rs}
        xs = sorted(v.values())
        med = stt.median(xs)
        spread.append([part, base, wl, len(xs), round(xs[0], 3), round(med, 3), round(xs[-1], 3), round(xs[-1] / xs[0], 3),
                       round(stt.pstdev(xs) / stt.mean(xs), 4), round(v["Default"], 3), round(v["Default"] / med, 3),
                       min(v, key=v.get), max(v, key=v.get),
                       round(min(r["static_share"] for r in rs), 3), round(max(r["static_share"] for r in rs), 3)])
        for i, x in v.items():
            factors.append([part, base, wl, i, round(x / med, 4), round(x / v["Default"], 4)])
    st.write_csv("spread.csv", ["part", "design", "workload", "implementations", "min_pct_crit", "median_pct_crit",
                                "max_pct_crit", "max_over_min", "cv", "default_pct_crit", "default_over_median",
                                "lowest_impl", "highest_impl", "static_share_min", "static_share_max"], spread)
    st.write_csv("impl_factors.csv", ["part", "design", "workload", "impl", "margin_over_design_median",
                                      "margin_over_default"], factors)
    summ = []
    for part in sorted({s[0] for s in spread}):
        for wl in ("random", "idle"):
            sp = [s for s in spread if s[0] == part and s[2] == wl]
            fs = sorted(f[4] for f in factors if f[0] == part and f[2] == wl)
            q = lambda p: fs[min(len(fs) - 1, max(0, round(p * (len(fs) - 1))))]
            summ.append([part, wl, len(sp), len(fs), round(stt.median(s[5] for s in sp), 3),
                         round(stt.median(s[9] for s in sp), 3), round(stt.median(s[7] for s in sp), 3),
                         round(max(s[7] for s in sp), 3), round(fs[0], 3), round(q(0.05), 3), round(q(0.95), 3), round(fs[-1], 3)])
    st.write_csv("summary.csv", ["part", "workload", "designs", "implementations", "median_of_design_medians_pct_crit",
                                 "median_of_default_pct_crit", "median_max_over_min", "largest_max_over_min",
                                 "factor_min", "factor_p5", "factor_p95", "factor_max"], summ)

    # ---- part 3: tightb against the two-pass Default and the old 'tight'
    idx = {(r["part"], r["base"], r["impl"], r["wl"]): r for r in recs}
    trow = []
    for r in recs:
        if r["impl"] != "tightb":
            continue
        d = idx[(r["part"], r["base"], "Default", r["wl"])]
        t = idx[(r["part"], r["base"], "tight", r["wl"])]
        v = [x[4:8] for x in spread if x[:3] == [r["part"], r["base"], r["wl"]]][0]
        trow.append([r["part"], r["base"], r["wl"], r["period_ns"], r["wns_ns"], round(100 * r["wns_ns"] / r["period_ns"], 2),
                     round(100 * t["wns_ns"] / t["period_ns"], 2), round(r["crit_ns"], 3), round(d["crit_ns"], 3),
                     round(r["crit_ns"] / d["crit_ns"], 3), round(r["C_v2_bound"], 3), round(d["C_v2_bound"], 3),
                     round(r["C_v2_bound"] / d["C_v2_bound"], 3), round(r["C_v2_activity"], 3), round(d["C_v2_activity"], 3),
                     round(r["C_v2_activity"] / d["C_v2_activity"], 3), round(r["C_v2_activity"] / v[1], 3),
                     "yes" if v[0] - 1e-9 <= r["C_v2_activity"] <= v[2] + 1e-9 else "no", round(r["static_share"], 3)])
    st.write_csv("tightb.csv", ["part", "design", "workload", "period_ns", "wns_ns", "wns_pct_of_period",
                                "old_tight_wns_pct_of_period", "critical_delay_ns", "default_critical_delay_ns",
                                "critical_delay_over_default", "bound_pct_crit", "default_bound_pct_crit", "bound_over_default",
                                "activity_pct_crit", "default_activity_pct_crit", "activity_over_default",
                                "activity_over_spread_median", "inside_spread", "quasi_static_share"], trow)
    tsum = []
    for part in sorted({t[0] for t in trow}):
        for wl in ("random", "idle"):
            ts = [t for t in trow if t[0] == part and t[2] == wl]
            tsum.append([part, wl, len(ts), round(max(abs(t[5]) for t in ts), 2), round(stt.median(t[9] for t in ts), 3),
                         round(min(t[9] for t in ts), 3), round(stt.median(t[12] for t in ts), 3),
                         round(min(t[12] for t in ts), 3), round(max(t[12] for t in ts), 3),
                         round(stt.median(t[15] for t in ts), 3), round(min(t[15] for t in ts), 3),
                         round(max(t[15] for t in ts), 3), round(stt.median(t[13] for t in ts), 3),
                         round(stt.median(t[14] for t in ts), 3)])
    st.write_csv("tightb_summary.csv", ["part", "workload", "designs", "largest_wns_pct_of_period",
                                        "median_critical_delay_over_default", "smallest_critical_delay_over_default",
                                        "median_bound_over_default", "min_bound_over_default", "max_bound_over_default",
                                        "median_activity_over_default", "min_activity_over_default",
                                        "max_activity_over_default", "median_tightb_activity_pct_crit",
                                        "median_default_activity_pct_crit"], tsum)

    body = f"""## Part 1: the S28 implementations reproduce (reproduction.csv)

All {len(rep)} rebuilt implementations: {same_pw} have the same final period and WNS as in S28; the bound margin
differs by at most {bmax:.4f} percentage points and the random-workload activity margin by at most {dmax:.4f}
(aes 'tight' on xc7a35t had no valid SAIF in S28 and is simulated here for the first time: the snapshot check
of activity-13 rejected simulations at P = 10 ns).

## Part 2: spread between implementations, random and idle workload (spread.csv, summary.csv)

Margin in % of the fresh critical delay; {dup} identical implementations counted once.

{md(["part", "design", "workload", "n", "min", "median", "max", "max/min", "CV", "Default", "Default/median", "lowest", "highest", "static share min", "max"], spread)}

{md(["part", "workload", "designs", "implementations", "median of design medians", "median of Default", "median max/min", "largest max/min", "factor min", "P5", "P95", "max"], summ)}

The factor is the margin of an implementation over the median of its design and workload.

## Part 3: shortest-period implementations (tightb.csv, tightb_summary.csv)

{md(["part", "design", "workload", "P ns", "WNS ns", "WNS % of P", "old tight WNS %", "crit ns", "Default crit ns", "crit / Default", "bound %", "Default bound %", "bound / Default", "activity %", "Default activity %", "activity / Default", "activity / spread median", "inside spread", "static share"], trow)}

{md(["part", "workload", "designs", "largest WNS % of P", "median crit / Default", "smallest crit / Default", "median bound / Default", "min", "max", "median activity / Default", "min", "max", "median tightb activity %", "median Default activity %"], tsum)}

## Per implementation (implementations.csv)

{md(["part", "design", "impl", "workload", "P ns", "WNS ns", "WNS % of P", "crit ns", "SAIF share", "bound %", "activity %", "static share"], [[r["part"], r["base"], r["impl"], r["wl"], r["period_ns"], r["wns_ns"], round(100 * r["wns_ns"] / r["period_ns"], 2), round(r["crit_ns"], 3), round(r["saif_matched_share"], 4), round(r["C_v2_bound"], 3), round(r["C_v2_activity"], 3), round(r["static_share"], 3)] for r in recs])}
"""
    (ROOT / "studies").mkdir(exist_ok=True)
    findings = (HERE / "s29_findings.md")
    st.finish((findings.read_text(encoding="utf-8") + "\n" if findings.exists() else "") + body,
              command="python3 scripts/s29_idle_spread_tightb.py <spreadwl a35t> <spreadwl zu3eg> <tightb a35t> <tightb zu3eg>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
