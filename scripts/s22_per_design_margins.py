"""Study S22: end-of-life margins per design (not per re-run), normalised to the fresh critical delay, and the
spread between implementations of the same design.

    python3 scripts/s22_per_design_margins.py

Input: studies/S15_element_model_v2/margins.csv (160 design-conditions of 22 activity studies). The reviews of
2026-10-28 (docs/review_2026-10-28/SYNTHESIS.md, items R-1 to R-3) found that
  R-1  the S15 medians count every re-run (simulation length, seed, timing simulation, mixed profiles ...) as a
       condition, so AES, SHA-256 and picorv32 carry 26-29 / 13-14 of the 79-81 rows;
  R-2  the margin (WNS - WNS_aged) / P is normalised to the clock period P, but the two-pass flow leaves WNS at
       up to a quarter of P on the 16 nm part, so P is not the critical delay of the design;
  R-3  the same design re-implemented (clock tier of run_activity.tcl: HD.CLK_SRC on the clock port) gives a
       different margin.
This study answers all three from the S15 numbers alone (no new ageing computation):
  * an implementation is the tuple (part, design, period, fresh WNS); conditions that share it share the netlist;
  * an activity profile is a distinct v2-activity margin within one implementation;
  * per design: one value per (implementation, workload) for the workloads random, constant and idle;
  * margin relative to the critical delay: m_crit = (WNS - WNS_aged) / (P - WNS), i.e. the clock-period increase
    relative to the shortest period the fresh design meets (P - WNS); the numerator is unchanged.
"""
from __future__ import annotations

import csv
import statistics as stt
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
from fpga_aging.studyrec import Study  # noqa: E402

S15 = ROOT / "studies" / "S15_element_model_v2" / "margins.csv"
CASES = ("v2_bound", "v2_activity")
# workload label of a design-condition: '<design>.<workload>'; runs without a suffix used the random workload
RANDOM_ALIASES = {"", "random", "func", "len200", "seed0"}


def load():
    rows = list(csv.DictReader(open(S15, encoding="utf-8")))
    for r in rows:
        base, _, wl = r["design"].partition(".")
        r["base"], r["wl"] = base, wl
        r["P"], r["wns"] = float(r["period_ns"]), float(r["wns_ns"])
        r["impl"] = (r["part"], base, r["period_ns"], r["wns_ns"])
        for c in CASES:
            m = float(r[f"margin_{c}"])
            r[f"P_{c}"] = 100 * m
            r[f"C_{c}"] = 100 * m * r["P"] / (r["P"] - r["wns"])
    return rows


def workload_class(wl: str) -> str:
    if wl in RANDOM_ALIASES:
        return "random"
    return wl


def main(argv=None) -> int:
    st = Study("S22", "per_design_margins",
               "End-of-life margins per design, normalised to the critical delay, and the spread between implementations",
               "Counted once per design rather than per re-run, and normalised to the fresh critical delay P - WNS "
               "instead of the period P, how large are the bound and activity-aware margins of S15, and how much do "
               "they move when the same design is implemented again?")
    st.use(S15, Path(__file__))
    st.cite("Study S15 margins.csv (model v2, 20 y, 100 degC; 28 nm 1.05 V, 16 nm 0.876 V)")
    st.cite("docs/review_2026-10-28/SYNTHESIS.md items R-1, R-2, R-3; R8 (period normalisation), R9 F2, R10 items 1-2")
    rows = load()

    # ---- implementations
    impls = defaultdict(list)
    for r in rows:
        impls[r["impl"]].append(r)
    imp_rows = []
    for k, rs in sorted(impls.items()):
        part, base, P, wns = k
        runs = sorted({r["run"] for r in rs})
        imp_rows.append([part, base, P, wns, round(100 * float(wns) / float(P), 2), len(rs),
                         len({round(r["P_v2_activity"], 6) for r in rs}), round(rs[0]["P_v2_bound"], 3),
                         round(rs[0]["C_v2_bound"], 3), " ".join(x.split("_", 2)[-1] for x in runs)])
    st.write_csv("implementations.csv", ["part", "design", "period_ns", "wns_ns", "wns_pct_of_period", "conditions",
                                         "distinct_activity_margins", "bound_pct_of_P", "bound_pct_of_critical_delay",
                                         "runs"], imp_rows)

    # reference implementation of a design = the one with the most conditions (the activity-study netlist)
    ref = {}
    for k, rs in impls.items():
        key = (k[0], k[1])
        if key not in ref or len(rs) > len(impls[ref[key]]):
            ref[key] = k

    # ---- per design and workload (reference implementation)
    per = []
    for (part, base), k in sorted(ref.items()):
        rs = impls[k]
        for wl in ("random", "constant", "idle"):
            sel = [r for r in rs if workload_class(r["wl"]) == wl]
            if not sel:
                continue
            vals = {c: sorted({round(r[f"P_{c}"], 4) for r in sel}) for c in CASES}
            valc = {c: sorted({round(r[f"C_{c}"], 4) for r in sel}) for c in CASES}
            # several random-workload re-runs (length, seed, functional) of one netlist: report the median and range
            per.append([part, base, wl, len(sel), k[2], k[3],
                        round(stt.median(vals["v2_bound"]), 3), round(stt.median(vals["v2_activity"]), 3),
                        f"{min(vals['v2_activity']):.3f}-{max(vals['v2_activity']):.3f}",
                        round(stt.median(valc["v2_bound"]), 3), round(stt.median(valc["v2_activity"]), 3)])
    st.write_csv("per_design.csv", ["part", "design", "workload", "conditions", "period_ns", "wns_ns",
                                    "bound_pct_of_P", "activity_pct_of_P", "activity_range_pct_of_P",
                                    "bound_pct_of_critical_delay", "activity_pct_of_critical_delay"], per)

    # ---- medians over designs (random workload; and all three workloads)
    summ = []
    for part in sorted({p[0] for p in per}):
        for wl in ("random", "constant", "idle"):
            sel = [p for p in per if p[0] == part and p[2] == wl]
            if not sel:
                continue
            col = lambda i: [p[i] for p in sel]
            red = [100 * (1 - p[7] / p[6]) for p in sel]
            summ.append([part, wl, len(sel), round(stt.median(col(6)), 3), f"{min(col(6)):.2f}-{max(col(6)):.2f}",
                         round(stt.median(col(7)), 3), f"{min(col(7)):.2f}-{max(col(7)):.2f}",
                         round(stt.median(col(9)), 3), f"{min(col(9)):.2f}-{max(col(9)):.2f}",
                         round(stt.median(col(10)), 3), f"{min(col(10)):.2f}-{max(col(10)):.2f}",
                         round(stt.median(red), 1), f"{min(red):.1f}-{max(red):.1f}"])
    st.write_csv("medians_over_designs.csv",
                 ["part", "workload", "designs", "bound_P_median", "bound_P_range", "activity_P_median", "activity_P_range",
                  "bound_crit_median", "bound_crit_range", "activity_crit_median", "activity_crit_range",
                  "removed_by_activity_median_pct", "removed_by_activity_range_pct"], summ)

    # ---- S15-style medians over all conditions, for comparison (as in the paper)
    old = []
    for fam, part in (("7s", "xc7a35tcpg236-1"), ("usp", "xczu3eg-sbva484-1-i")):
        rs = [r for r in rows if r["family"] == fam]
        old.append([part, len(rs), round(stt.median([r["P_v2_bound"] for r in rs]), 3),
                    round(stt.median([r["P_v2_activity"] for r in rs]), 3),
                    round(stt.median([r["C_v2_bound"] for r in rs]), 3), round(stt.median([r["C_v2_activity"] for r in rs]), 3)])
    st.write_csv("medians_over_conditions.csv", ["part", "conditions", "bound_P", "activity_P", "bound_crit", "activity_crit"], old)

    # ---- implementation spread: designs with more than one implementation, same workload class
    spread = []
    for (part, base), k0 in sorted(ref.items()):
        others = [k for k in impls if k[0] == part and k[1] == base and k != k0]
        for k in others:
            for wl in ("random",):
                a = [r for r in impls[k0] if workload_class(r["wl"]) == wl]
                b = [r for r in impls[k] if workload_class(r["wl"]) == wl]
                if not a or not b:
                    continue
                ma = stt.median([r["P_v2_activity"] for r in a])
                mb = stt.median([r["P_v2_activity"] for r in b])
                ba, bb = a[0]["P_v2_bound"], b[0]["P_v2_bound"]
                ca, cb = stt.median([r["C_v2_activity"] for r in a]), stt.median([r["C_v2_activity"] for r in b])
                spread.append([part, base, wl, k0[2], k0[3], k[2], k[3], " ".join(sorted({r['run'].split('_', 2)[-1] for r in b})),
                               round(ba, 3), round(bb, 3), round(100 * (bb / ba - 1), 1),
                               round(ma, 3), round(mb, 3), round(100 * (mb / ma - 1), 1),
                               round(ca, 3), round(cb, 3), round(100 * (cb / ca - 1), 1)])
    st.write_csv("implementation_spread.csv",
                 ["part", "design", "workload", "ref_period_ns", "ref_wns_ns", "other_period_ns", "other_wns_ns", "other_runs",
                  "bound_ref_P", "bound_other_P", "bound_change_pct", "activity_ref_P", "activity_other_P", "activity_change_pct",
                  "activity_ref_crit", "activity_other_crit", "activity_crit_change_pct"], spread)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rr)

    def fs(part, wl, i):
        return next(s[i] for s in summ if s[0] == part and s[1] == wl)
    a7, u16 = "xc7a35tcpg236-1", "xczu3eg-sbva484-1-i"
    wnsr = {p: [x[4] for x in imp_rows if x[0] == p] for p in (a7, u16)}
    chg = [abs(s[13]) for s in spread]
    rep = f"""
## Method
See the module docstring. {len(rows)} design-conditions of S15 fall into {len(impls)} implementations
(implementations.csv). The reference implementation of a design is the one used by the activity studies (most
conditions); the clock tier of run_activity.tcl (HD.CLK_SRC on the clock port, study S10) re-implemented
AES, picorv32 and SHA-256 on both parts, which gives the only second implementation of a design with the same
workloads. Random-workload re-runs of one netlist (simulation length 50-800 us, five LFSR seeds, functional and
timing simulation) are reduced to their median; their range is listed (per_design.csv, activity_range).

## Results
Implementations (WNS in % of the period: 28 nm {min(wnsr[a7]):.1f} to {max(wnsr[a7]):.1f} %, 16 nm
{min(wnsr[u16]):.1f} to {max(wnsr[u16]):.1f} %):

{md(["part", "design", "P ns", "WNS ns", "WNS % P", "conditions", "distinct activity margins", "bound % P", "bound % crit", "runs"], imp_rows)}

Medians over designs (one value per design, reference implementation):

{md(["part", "workload", "designs", "bound % P", "range", "activity % P", "range", "bound % crit", "range", "activity % crit", "range", "removed %", "range"], summ)}

For comparison, medians over all S15 conditions (as in the paper of 2026-10-27):

{md(["part", "conditions", "bound % P", "activity % P", "bound % crit", "activity % crit"], old)}

Per design and workload (per_design.csv):

{md(["part", "design", "workload", "n", "P", "WNS", "bound % P", "activity % P", "activity range", "bound % crit", "activity % crit"], per)}

Second implementation of the same design (implementation_spread.csv; random workload):

{md(["part", "design", "wl", "ref P", "ref WNS", "other P", "other WNS", "runs", "bound ref", "bound other", "change %", "act ref", "act other", "change %", "act crit ref", "act crit other", "change %"], spread)}

## Findings
1. Per design (random workload), the medians over the six designs are: 28 nm bound {fs(a7, 'random', 3):.2f} % of P,
   activity {fs(a7, 'random', 5):.2f} %; 16 nm bound {fs(u16, 'random', 3):.2f} %, activity {fs(u16, 'random', 5):.2f} %
   (paper of 2026-10-27, medians over conditions: 4.23 / 3.53 / 2.14 / 1.00 %).
2. Normalised to the fresh critical delay P - WNS: 28 nm bound {fs(a7, 'random', 7):.2f} %, activity
   {fs(a7, 'random', 9):.2f} %; 16 nm bound {fs(u16, 'random', 7):.2f} %, activity {fs(u16, 'random', 9):.2f} %. On 28 nm
   the normalisation matters little (WNS within {min(wnsr[a7]):.1f} to {max(wnsr[a7]):.1f} % of P); on 16 nm the fresh
   designs keep {min(wnsr[u16]):.1f}-{max(wnsr[u16]):.1f} % of P unused, so the margin relative to the critical delay is
   the one a tightly timed design needs.
3. Activity removes a median {fs(a7, 'random', 11):.0f} % ({fs(a7, 'random', 12)} %) of the bound on 28 nm and
   {fs(u16, 'random', 11):.0f} % ({fs(u16, 'random', 12)} %) on 16 nm, per design, random workload.
4. A second implementation of the same design (clock tier) changes the activity-aware margin by
   {min(chg):.0f}-{max(chg):.0f} % in relative terms ({len(spread)} design-part pairs); on 16 nm by up to
   {max([abs(s[13]) for s in spread if s[0] == u16] or [0]):.0f} %. This is the only implementation spread the existing
   runs contain; one extra implementation per design is not enough to give it a distribution (needs new runs with
   SAIF per implementation).

## Limitations
- The clock-tier implementation differs from the reference by a constraint (HD.CLK_SRC), not by a placer seed or
  directive; it is one sample of implementation variability, not a distribution.
- Margins relative to P - WNS assume that the fresh period could be shortened to P - WNS without changing the
  implementation; a re-implementation at that period would differ (R-2 alternative: iterate the period in Vivado).
"""
    st.finish(rep, command="s22_per_design_margins.py")
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
