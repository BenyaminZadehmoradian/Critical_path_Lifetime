"""Study S28: spread of the end-of-life margin between implementations of the same design.

    python3 scripts/s28_implementation_spread.py <run dir a35t> <run dir zu3eg>

Input: the two Vivado runs of run_activity.tcl tier 'spread' (activity-13) on the user's machine,
20261028T073551Z_activity_spread_a35t and 20261028T203546Z_activity_spread_zu3eg: six designs, each implemented
six times (place_design -directive Default, Explore, ExtraTimingOpt, ExtraNetDelay_high, WLDrivenBlockPlacement,
each with the two-pass period P0 -> P0 - WNS; and 'tight': Default, period iterated until |WNS| < 2 % of P,
at most four passes), every implementation simulated with the random workload (SAIF). Review item R-3
(docs/review_2026-10-28/SYNTHESIS.md): S22 found that one re-implementation moved the 16 nm activity margin of
aes by -43 % and of picorv32 by +59 %, from two implementations only.

Method: the element model v2 of S15 (analyse_run, build_cfg; unchanged constants: 20 y, 100 degC, 28 nm 1.05 V,
16 nm 0.876 V) on every implementation; margin normalised to the fresh critical delay (S22):
m = (WNS - WNS_aged) / (P - WNS). Per design: the spread over the implementations (min, median, max,
max/min, coefficient of variation) and the ratio of each implementation to the design median, which is the
implementation factor that study S27 can sample.
Exclusion: aes.tight on xc7a35t, whose simulation ended with 'ERROR simulated snapshot is not this one'
(run_info.txt); its SAIF is not used (the bound case, which needs no SAIF, is kept).
"""
from __future__ import annotations

import csv
import statistics as stt
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))
import s15_element_model_v2 as S15  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

IMPLS = ["Default", "Explore", "ExtraTimingOpt", "ExtraNetDelay_high", "WLDrivenBlockPlacement", "tight"]
EXCLUDE_ACTIVITY = {("xc7a35tcpg236-1", "aes", "tight")}
S22 = ROOT / "studies" / "S22_per_design_margins" / "per_design.csv"


def periods(run: Path):
    out = defaultdict(list)
    for r in csv.DictReader(open(run / "periods.csv", encoding="utf-8")):
        out[(r["part"], r["design"], r["impl"])].append(r)
    return out


def static_share(run: Path, cfg) -> dict:
    """Per design-condition: the quasi-static share (SP <= 0.05 or >= 0.95, or no SAIF value) of the net delay
    on the path that is worst after ageing (model v2, activity case), and the D-weighted mean factor of that
    path's elements (ageing / (a_L or a_R) / delay). Same element walk as S15.ageing_v2."""
    A, AG, R = S15.A, S15.AG, S15.R
    sp, rate, belpin, slack, part, period, _ = S15.load_run(run)
    out = {}
    for f in sorted((run / "reports").glob("des_*_Slow.txt")):
        d = f.name[len("des_"):-len("_Slow.txt")]
        if d not in part:
            continue
        fam = AG.family(part[d])
        c = cfg[fam]
        dfun, ffun = c["cases"]["v2_activity"]
        best = None
        for idx, txt in R.split_reports(f.read_text(encoding="utf-8")):
            if (d, idx) not in slack:
                continue
            els = AG.elements(txt)
            if not els:
                continue
            sps = sp.get((d, idx), {})
            bp = {k[2]: v for k, v in belpin.items() if k[0] == d and k[1] == idx}
            t = S15.ageing_v2(els, sps, rate.get((d, idx), {}), bp, fam, dfun, ffun, c["g"], c["f_ro"], c["r"])[0]
            net = sum(e["delay"] for e in els if e["kind"] == "net")
            stat = sum(e["delay"] for e in els if e["kind"] == "net" and (
                (v := sps.get(A._norm(e["net"]))) is None or v <= A.SP_STATIC or v >= 1 - A.SP_STATIC))
            aged = slack[(d, idx)] - t
            if best is None or aged < best[0]:
                best = (aged, idx, stat / net if net else float("nan"))
        if best:
            out[d] = (best[1], best[2])
    return out


def main(argv=None) -> int:
    argv = argv or sys.argv
    runs = [Path(a) for a in argv[1:3]]
    st = Study("S28", "implementation_spread", "Spread of the end-of-life margin between implementations",
               "When the same design is placed and routed six times (five placer directives and a tight period), "
               "how much does the end-of-life margin of the element model v2 change, and is the reference "
               "implementation of the activity studies typical?")
    st.use(Path(__file__), HERE / "s15_element_model_v2.py", ROOT / "params" / "element_model_v2.yaml", S22)
    st.cite("Vivado runs 20261028T073551Z_activity_spread_a35t and 20261028T203546Z_activity_spread_zu3eg "
            "(run_activity.tcl activity-13, tier spread, Vivado 2025.2.1)")
    st.cite("Study S15 (element model v2), S22 (normalisation to the critical delay)")
    st.cite("docs/review_2026-10-28/SYNTHESIS.md item R-3")
    cfg, _ = S15.build_cfg()
    recs, per = [], {}
    for run in runs:
        st.use(run / "net_activity.csv", run / "design_paths.csv", run / "arcs.csv", run / "periods.csv")
        per.update(periods(run))
        ss = static_share(run, cfg)
        for r in S15.analyse_run(run, cfg):
            r["worst_aged_idx"], r["static_share"] = ss.get(r["design"], ("", float("nan")))
            base, impl, wl, part = r["design"].split(".")
            r.update(base=base, impl=impl, wl=wl)
            crit = r["period_ns"] - r["wns_ns"]
            r["crit_ns"] = crit
            for c in ("v2_bound", "v2_activity"):
                r[f"C_{c}"] = 100 * r[f"margin_{c}"] * r["period_ns"] / crit
            if (part, base, impl) in EXCLUDE_ACTIVITY:
                r["C_v2_activity"] = None
            recs.append(r)
        print(run.name, "implementations", sum(1 for r in recs if r["run"] == run.name), flush=True)

    rows = []
    for r in sorted(recs, key=lambda r: (r["part"], r["base"], IMPLS.index(r["impl"]))):
        ps = per.get((r["part"], r["base"], r["impl"]), [])
        rows.append([r["part"], r["base"], r["impl"], len(ps), r["period_ns"], r["wns_ns"], round(r["crit_ns"], 3),
                     r["paths"], round(r["saif_matched_share"], 4), round(r["C_v2_bound"], 3),
                     "" if r["C_v2_activity"] is None else round(r["C_v2_activity"], 3),
                     r["worst_aged_idx"], round(r["static_share"], 3)])
    st.write_csv("implementations.csv", ["part", "design", "impl", "passes", "period_ns", "wns_ns", "critical_delay_ns",
                                         "paths", "saif_matched_share", "bound_pct_of_critical_delay",
                                         "activity_pct_of_critical_delay", "worst_aged_path_index",
                                         "worst_aged_path_quasi_static_net_delay_share"], rows)

    # identical implementations (same period, WNS and margins: the placer returned the same result, or 'tight'
    # stopped at the Default netlist) count once in the spread; the first in IMPLS order is kept
    by, dup = defaultdict(list), []
    for r in sorted(recs, key=lambda r: IMPLS.index(r["impl"])):
        sig = (r["period_ns"], r["wns_ns"], round(r["C_v2_bound"], 6))
        same = [x for x in by[(r["part"], r["base"])] if (x["period_ns"], x["wns_ns"], round(x["C_v2_bound"], 6)) == sig]
        if same:
            dup.append([r["part"], r["base"], r["impl"], same[0]["impl"]])
            continue
        by[(r["part"], r["base"])].append(r)
    st.write_csv("duplicates.csv", ["part", "design", "impl", "identical_to"], dup)
    spread, factors = [], []
    for (part, base), rs in sorted(by.items()):
        for c in ("v2_bound", "v2_activity"):
            v = {r["impl"]: r[f"C_{c}"] for r in rs if r[f"C_{c}"] is not None}
            xs = sorted(v.values())
            med = stt.median(xs)
            cv = stt.pstdev(xs) / stt.mean(xs)
            spread.append([part, base, c.replace("v2_", ""), len(xs), round(xs[0], 3), round(med, 3), round(xs[-1], 3),
                           round(xs[-1] / xs[0], 3), round(cv, 4), round(v.get("Default", float("nan")), 3),
                           min(v, key=v.get), max(v, key=v.get)])
            for i, x in v.items():
                factors.append([part, base, c.replace("v2_", ""), i, round(x / med, 4)])
    st.write_csv("spread.csv", ["part", "design", "case", "implementations", "min_pct_crit", "median_pct_crit",
                                "max_pct_crit", "max_over_min", "cv", "default_pct_crit", "lowest_impl",
                                "highest_impl"], spread)
    st.write_csv("impl_factors.csv", ["part", "design", "case", "impl", "margin_over_design_median"], factors)

    # medians over designs, per implementation (is one directive systematically different?)
    dir_rows = []
    for part in sorted({r["part"] for r in recs}):
        for c in ("v2_bound", "v2_activity"):
            for i in IMPLS:
                fs = [f[4] for f in factors if f[0] == part and f[2] == c.replace("v2_", "") and f[3] == i]
                if fs:
                    dir_rows.append([part, c.replace("v2_", ""), i, len(fs), round(min(fs), 3), round(stt.median(fs), 3),
                                     round(max(fs), 3)])
    st.write_csv("per_directive.csv", ["part", "case", "impl", "designs", "min_factor", "median_factor", "max_factor"],
                 dir_rows)

    # pooled distribution of the implementation factor (activity), per part
    pool = []
    for part in sorted({r["part"] for r in recs}):
        for c in ("bound", "activity"):
            fs = sorted(f[4] for f in factors if f[0] == part and f[2] == c)
            q = lambda p: fs[min(len(fs) - 1, max(0, round(p * (len(fs) - 1))))]
            pool.append([part, c, len(fs), round(fs[0], 3), round(q(0.05), 3), round(q(0.5), 3), round(q(0.95), 3),
                         round(fs[-1], 3)])
    st.write_csv("factor_distribution.csv", ["part", "case", "n", "min", "p5", "p50", "p95", "max"], pool)

    # medians over designs of the Default implementation, of the median implementation, and S22 reference
    s22 = {(r["part"], r["design"]): r for r in csv.DictReader(open(S22, encoding="utf-8")) if r["workload"] == "random"}
    cmp_rows = []
    for (part, base), rs in sorted(by.items()):
        act = sorted(r["C_v2_activity"] for r in rs if r["C_v2_activity"] is not None)
        ref = s22.get((part, base))
        rv = float(ref["activity_pct_of_critical_delay"]) if ref else float("nan")
        cmp_rows.append([part, base, round(rv, 3), round(act[0], 3), round(stt.median(act), 3), round(act[-1], 3),
                         "yes" if ref and act[0] <= rv <= act[-1] else "no", round(rv / stt.median(act), 3)])
    st.write_csv("reference_vs_spread.csv", ["part", "design", "s22_reference_activity_pct_crit", "spread_min",
                                             "spread_median", "spread_max", "reference_inside", "reference_over_median"],
                 cmp_rows)

    summ = []
    for part in sorted({r["part"] for r in recs}):
        for c in ("bound", "activity"):
            sp = [s for s in spread if s[0] == part and s[2] == c]
            summ.append([part, c, len(sp), round(stt.median(s[5] for s in sp), 3),
                         round(stt.median(s[7] for s in sp), 3), round(max(s[7] for s in sp), 3),
                         round(stt.median(s[8] for s in sp), 4), round(max(s[8] for s in sp), 4)])
    st.write_csv("summary.csv", ["part", "case", "designs", "median_of_design_medians_pct_crit",
                                 "median_max_over_min", "largest_max_over_min", "median_cv", "largest_cv"], summ)

    # within a design: rank correlation of the activity margin with the static share, for designs whose static
    # share varies between implementations (range > 0.05); elsewhere every worst aged path is fully toggling
    corr = []
    for (part, base), rs in sorted(by.items()):
        rs = [r for r in rs if r["C_v2_activity"] is not None]
        x = np.array([r["static_share"] for r in rs])
        y = np.array([r["C_v2_activity"] for r in rs])
        if len(rs) < 3 or x.max() - x.min() <= 0.05:
            continue
        rk = lambda a: np.argsort(np.argsort(a))
        corr.append([part, base, len(rs), round(float(x.min()), 3), round(float(x.max()), 3),
                     round(float(np.corrcoef(rk(x), rk(y))[0, 1]), 3)])
    st.write_csv("correlation.csv", ["part", "design", "implementations", "static_share_min", "static_share_max",
                                     "spearman_rho_activity_margin_vs_static_share"], corr)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)

    rep = f"""## Findings

1. **Bound margin (no activity): implementation-insensitive.** Per design the six implementations differ by a
   median factor max/min of 1.05 on both parts (CV about 2 %). The one exception is picorv32 on xc7a35t with
   ExtraNetDelay_high (0.80 of the design median).
2. **Activity margin at 28 nm: almost as stable.** Median max/min 1.045; the implementation factor (margin over
   the design median) has P5 0.97 and P95 1.03 over 32 distinct implementations; largest spread picorv32,
   max/min 1.44.
3. **Activity margin at 16 nm: implementation-sensitive in two of six designs.** Median max/min 1.09, but
   picorv32 2.17 (1.12 to 2.42 % of the critical delay) and aes 1.90 (0.81 to 1.53 %). The implementation factor
   over 30 distinct implementations has P5 0.59, median 1.00, P95 1.13.
4. **Mechanism.** The 16 nm duty factor is about 3 for a quasi-static net and close to 1 for a toggling net
   (S15), so the activity margin follows how much of the worst aged path the router builds from quasi-static
   nets. Within the designs where that share varies, the rank correlation of margin and share is 0.90
   (aes, picorv32 at 16 nm) and 0.94 (picorv32 at 28 nm) (correlation.csv). At 28 nm the duty factor spans only
   1.06 to 1.53, so the same mechanism moves the margin much less.
5. **No directive is systematically better or worse.** The median implementation factor of each directive and
   of 'tight' lies between 0.98 and 1.02 on both parts (per_directive.csv); a tighter period changes the
   critical delay but not the margin in % of it.
6. **The reference implementation of the activity studies is typical except picorv32 at 16 nm.** For eleven of
   twelve design-parts the S22 value lies within 0.92-1.01 of the spread median; picorv32 on xczu3eg is at the
   bottom of its spread (0.59 of the median), so S22's 16 nm random-workload activity margin of picorv32 is a low
   implementation, not a typical one. The median over designs of the design medians is 3.82 % (28 nm) and 1.22 %
   (16 nm) of the critical delay, against 3.63 % and 1.08 % for the reference implementations in S22.

## Data

Two Vivado 2025.2.1 runs on the user's machine (run_activity.tcl activity-13, tier spread): six designs (aes,
blake2s, chacha, picorv32, sha256, sha512) on xc7a35tcpg236-1 and xczu3eg-sbva484-1-i, each implemented six
times, {len(recs)} implementations in all. Five implementations differ in `place_design -directive` (Default,
Explore, ExtraTimingOpt, ExtraNetDelay_high, WLDrivenBlockPlacement) with the two-pass period of the activity
studies; 'tight' is the Default directive with the period iterated until |WNS| < 2 % of P (at most four passes;
periods.csv). Where the first or second pass already meets that, 'tight' stops early and can equal Default; on
xczu3eg the Explore directive returned the Default result for every design. Implementations with the same
period, WNS and bound margin count once in the spread (duplicates.csv: {len(dup)} of {len(recs)}). Each implementation was
simulated with the random workload; the 100 worst setup paths of the timing report (des_*_Slow.txt) were aged with the element model v2
of S15 (unchanged constants). aes.tight on xc7a35t: the simulation reported 'ERROR simulated snapshot is not this
one' and its activity margin is excluded; the bound (no SAIF) is kept.

Margin m = (WNS - WNS_aged) / (P - WNS), % of the fresh critical delay (S22).

## Per implementation (implementations.csv, all {len(recs)} including duplicates)

{md(["part", "design", "impl", "passes", "P ns", "WNS ns", "crit ns", "paths", "SAIF share", "bound %", "activity %", "worst aged path", "static share"], rows)}

'static share': share of the net delay of the path that is worst after ageing (activity case) carried by
quasi-static nets (SP <= 0.05 or >= 0.95 in the SAIF, or no SAIF value), which take the static factor D(0) or
D(1) (16 nm: up to about 3; 28 nm: 1.36-1.53) instead of D near 1 for toggling nets (S15 duty_factor.csv).

## Correlation of the activity margin with the static share (correlation.csv)

Designs whose static share varies by more than 0.05 between implementations; in the others the worst aged
path has only toggling nets in every implementation.

{md(["part", "design", "n", "static share min", "max", "Spearman rho"], corr)}

## Spread per design (spread.csv)

{md(["part", "design", "case", "n", "min", "median", "max", "max/min", "CV", "Default", "lowest", "highest"], spread)}

## Summary (summary.csv)

{md(["part", "case", "designs", "median of medians", "median max/min", "largest max/min", "median CV", "largest CV"], summ)}

## Implementation factor m / design median (factor_distribution.csv, per_directive.csv)

{md(["part", "case", "n", "min", "P5", "P50", "P95", "max"], pool)}

{md(["part", "case", "impl", "designs", "min", "median", "max"], dir_rows)}

## Reference implementation of S22 against the spread (reference_vs_spread.csv)

The S22 value is the activity margin of the implementation used by the activity studies (random workload).

{md(["part", "design", "S22 ref", "min", "median", "max", "inside", "ref / median"], cmp_rows)}
"""
    st.finish(rep, command="python3 scripts/s28_implementation_spread.py <a35t spread run> <zu3eg spread run>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
