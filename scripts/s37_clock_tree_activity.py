"""Study S37: setup margin and hold slack of eight designs with a routed clock tree and simulated activity (plan item V8).

    python3 scripts/s37_clock_tree_activity.py <activity_clktree run> [<activity_clktree run> ...]

Tier clktree: every design at its shortest period with the clock through an instantiated BUFG (wrappers ck_*.v), the
100 worst setup (slow corner) and hold (fast corner) paths as report_timing -path_type full_clock_expanded, SAIF of the
workloads random and idle. Runs given later replace the (design, part) pairs of earlier runs.

Ageing with model v2 (S15). Data path B: net activity from the SAIF (activity), or the largest factors (bound).
Clock paths A (launch) and C (capture): duty 0.5, toggle rate 2 / period.
    aged setup slack = slack - dB + dS        aged hold slack = slack + dB - dS        dS = dC - dA (skew change)
Two forms of dS:
  skew     (used here) dS = age(C) - age(A) + a_R w CPR, with Vivado's CPR = skew - (DCD - SCD). The shared part of the
           clock path ages equally on both sides, but its launch and capture delays differ by the on-chip-variation
           derate; the CPR removes exactly that difference (UG906). The CPR is booked on routing. What remains is
           the ageing of the real skew.
  by_name  S21 / S26: an element with the same name on both sides is dropped from both. A clock net has one name for
           all its branches, so this also drops the branches that are not shared and can hide the skew change.
Hold data-path cases: activity; bound; none (dB = 0); best_edge (smallest measured edge factor, S26).
"""
# ruff: noqa: B023  (the lambdas are used inside their iteration)
from __future__ import annotations

import csv
import re
import statistics as S
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))
import s26_checks_v2 as S26  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

M, AG, A, R, C = S26.M, S26.AG, S26.A, S26.R, S26.C
WLS = ("random", "idle")


PORT = re.compile(r"\bnet \(fo=0\)\s+([0-9.]+)")


def clock_elements(lines):
    """Clock path elements including the net of the clock port, which report_timing prints as 'net (fo=0)' and
    analyze_clock.seg_elements does not read (it is neither routed nor unset)."""
    port = [dict(kind="net", net="<clock port>", delay=float(m.group(1))) for x in lines for m in [PORT.search(x)] if m]
    return port + C.seg_elements(lines)


def saif(run, design, part, wl):
    f = run / f"sim_{design}.ck.{wl}.{part}" / "activity.saif"
    nets, dur = A.parse_saif(f, strip=f"{A._tb_module(design)}/dut")
    sp = {n: t1 / (t0 + t1) for n, (t0, t1, _) in nets.items() if t0 + t1 > 0}
    return f, sp, {n: nets[n][2] / dur / 1e6 for n in sp}


def skew_change(ea, ec, cpr, age_clk, aR_w):
    """(dS from the real skew, dS with same-named elements dropped from both sides)."""
    common = {C._key(e) for e in ea} & {C._key(e) for e in ec}          # includes the clock port net
    by_name = age_clk([e for e in ec if C._key(e) not in common]) - age_clk([e for e in ea if C._key(e) not in common])
    return age_clk(ec) - age_clk(ea) + aR_w * cpr, by_name


def analyse(run, design, part, props, pins, period, cfg, dbest, st):
    fam = AG.family(part)
    c = cfg[fam]
    coef = (c["g"], c["f_ro"], c["r"])
    acts = {}
    for wl in WLS:
        f, sp, rt = saif(run, design, part, wl)
        st.use(f)
        acts[wl] = (sp, rt)
    fclk = 2000.0 / period
    w_clk = c["act"][0](0.5) * c["act"][1](fclk, 0.5)
    age_clk = lambda els: M.ageing_v2(els, {}, {}, {}, fam, lambda v: w_clk, lambda f_, v: 1.0, *coef)[0] if els else 0.0
    out = {}
    for kind in ("setup", "hold"):
        f = run / "reports" / f"clk_{kind}_{design}.ck.random.{part}.txt"
        st.use(f)
        res, nm, na, dev = [], 0, 0, 0.0
        for idx, txt in R.split_reports(f.read_text(encoding="utf-8")):
            m, seg = C.SLACK.search(txt), C.segments(txt)
            if not m or not seg:
                continue
            ea, eb, ec = clock_elements(seg[0]), C.seg_elements(seg[1]), clock_elements(seg[2])
            p = props[(kind, idx)]
            dev = max(dev, abs(sum(e["delay"] for e in ea) - p["scd"]), abs(sum(e["delay"] for e in ec) - p["dcd"]))
            cpr = p["skew"] - (p["dcd"] - p["scd"])
            ds, ds_name = skew_change(ea, ec, cpr, age_clk, c["r"] * c["aL"] * w_clk)
            db = {}
            for wl, (sp, rt) in acts.items():
                db[wl], a_, b_ = M.ageing_v2(eb, sp, rt, pins, fam, *c["act"], *coef)
                nm, na = nm + a_, na + b_
            db["bound"] = M.ageing_v2(eb, {}, {}, pins, fam, *c["bound"], *coef)[0]
            db["none"] = 0.0
            db["best_edge"] = M.ageing_v2(eb, {}, {}, pins, fam, lambda v: dbest[fam], lambda f_, v: 1.0, *coef)[0]
            res.append(dict(idx=idx, s=float(m.group(1)), skew=p["skew"], ds=ds, ds_name=ds_name, db=db))
        out[kind] = (res, nm / na if na else float("nan"), dev)
    return out, c["r"] * c["aL"] * w_clk


def main(argv=None) -> int:
    argv = argv or sys.argv
    runs = [Path(a) for a in argv[1:]]
    st = Study("S37", "clock_tree_activity", "Setup margin and hold slack with a routed clock tree and simulated activity",
               "With the clock through a global buffer and routed clock branches, how much does clock-tree ageing change the setup "
               "margin of the eight designs, and can ageing violate hold?")
    st.use(Path(__file__), HERE / "s15_element_model_v2.py", HERE / "s26_checks_v2.py", HERE / "s21_incontext_clock.py",
           ROOT / "vivado" / "local_run" / "analyze_clock.py", ROOT / "params" / "element_model_v2.yaml")
    st.cite("AMD UG906, Clock Pessimism Removal; studies S15 (model v2), S21, S26 (earlier in-context checks), S13 / S14 (edge factors)")
    cfg, dbest = S26.cfg_v2(), S26.best_edge_factors()
    units = {}
    for run in runs:
        st.use(run / "clk_props.csv", run / "arcs.csv", run / "periods.csv")
        props = defaultdict(dict)
        for r in csv.DictReader(open(run / "clk_props.csv", encoding="utf-8")):
            d, _, _, part = r["design"].split(".")
            props[(d, part)][(r["check"], int(r["path_index"]))] = dict(skew=float(r["skew"]), scd=float(r["startpoint_clock_delay"]),
                                                                        dcd=float(r["endpoint_clock_delay"]))
        pins = defaultdict(dict)
        for r in csv.DictReader(open(run / "arcs.csv", encoding="utf-8")):
            d, _, _, part = r["design"].split(".")
            pins[(d, part)][r["in_pin"]] = r["bel_pin"].rsplit("/", 1)[-1]
        per = {(r["design"], r["part"]): float(r["period_ns"]) for r in csv.DictReader(open(run / "periods.csv", encoding="utf-8"))}
        for k in props:
            units[k] = (run, props[k], pins[k], per[k])
    srows, hrows, dev = [], [], 0.0
    for (d, part), (run, props, pins, P) in sorted(units.items(), key=lambda x: (x[0][1], x[0][0])):
        o, a_skew = analyse(run, d, part, props, pins, P, cfg, dbest, st)
        res, cov, e = o["setup"]
        dev = max(dev, e)
        wns = min(x["s"] for x in res)
        crit = P - wns
        for case in ("random", "idle", "bound"):
            mar = lambda f: 100 * (wns - min(f(x) for x in res)) / crit
            m0 = mar(lambda x: x["s"] - x["db"][case])
            m1 = mar(lambda x: x["s"] - x["db"][case] + x["ds"])
            m2 = mar(lambda x: x["s"] - x["db"][case] + x["ds_name"])
            wp = min(res, key=lambda x: x["s"] - x["db"][case] + x["ds"])
            srows.append([part, d, case, P, round(wns, 3), len(res), round(cov, 4), round(m0, 3), round(m1, 3), round(m1 - m0, 3),
                          round(m2 - m0, 3), round(wp["skew"], 3), round(1000 * wp["ds"], 2), round(1000 * max(abs(x["ds"]) for x in res), 2)])
        res, cov, e = o["hold"]
        dev = max(dev, e)
        whs = min(x["s"] for x in res)
        v = {k: min(x["s"] + x["db"][k] - x["ds"] for x in res) for k in ("random", "idle", "bound", "none", "best_edge")}
        vn = min(x["s"] - x["ds_name"] for x in res)
        # a hold path beyond the 100 reported ones has slack >= the last reported one; with no data-path ageing its loss is a_skew * skew
        tail = max(x["s"] for x in res)
        need = (tail - min(v["none"], v["best_edge"])) / a_skew
        hrows.append([part, d, P, len(res), round(cov, 4), round(whs, 4), *[round(v[k], 4) for k in v], round(1000 * (min(v.values()) - whs), 2),
                      round(vn, 4), round(max(x["skew"] for x in res), 3), round(1000 * max(x["ds"] for x in res), 2), round(tail, 4), round(need, 2),
                      "yes" if min(v.values()) >= 0 else "NO"])
    HS = ["part", "design", "case", "period_ns", "wns_ns", "paths", "saif_matched_share", "margin_data_only_pct", "margin_with_clock_pct",
          "clock_effect_pp", "clock_effect_by_name_pp", "skew_of_worst_aged_path_ns", "skew_change_of_it_ps", "largest_skew_change_ps"]
    HH = ["part", "design", "period_ns", "paths", "saif_matched_share", "fresh_worst_hold_ns", "aged_random_ns", "aged_idle_ns", "aged_bound_ns",
          "aged_no_data_ageing_ns", "aged_best_edge_ns", "worst_change_ps", "aged_no_data_by_name_ns", "largest_skew_ns", "largest_skew_change_ps",
          "slack_of_last_reported_path_ns", "skew_a_further_path_would_need_ns", "hold_met_in_all_cases"]
    st.write_csv("setup.csv", HS, srows)
    st.write_csv("hold.csv", HH, hrows)
    summ = []
    for part in sorted({r[0] for r in srows}):
        for case in ("random", "idle", "bound"):
            rr = [r for r in srows if r[0] == part and r[2] == case]
            summ.append([part, case, len(rr), round(S.median(r[7] for r in rr), 3), round(S.median(r[8] for r in rr), 3), round(S.median(r[9] for r in rr), 3),
                         min(r[9] for r in rr), max(r[9] for r in rr), max(abs(r[10]) for r in rr)])
    HM = ["part", "case", "designs", "median_margin_data_only_pct", "median_margin_with_clock_pct", "median_clock_effect_pp", "min_clock_effect_pp",
          "max_clock_effect_pp", "largest_effect_by_name_pp"]
    st.write_csv("summary.csv", HM, summ)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)

    bad = [r for r in hrows if r[-1] == "NO"]
    rep = f"""## Setup

{md(HM, summ)}

Margins: (WNS - aged WNS) / critical delay in % at the shortest period of each design with the routed clock. clock_effect: margin with minus
without clock-tree ageing (positive: the clock tree makes it larger). by_name: the same with the element removal of S21 / S26.
Check: the clock delays summed from the reports equal Vivado's SCD and DCD within {1000 * dev:.0f} ps.

{md(HS, srows)}

## Hold

{md(HH, hrows)}

Hold violated by ageing: {len(bad)} of {len(hrows)} design-part pairs. Every column takes the worst of the 100 reported paths (fast corner). 'aged_no_data_ageing'
keeps the data path fresh, 'aged_best_edge' ages it by the smallest measured edge factor (28 nm {dbest['7s']:.3f}, 16 nm {dbest['usp']:.3f}; negative: faster).
'skew_a_further_path_would_need': a path that is not reported has at least the slack of the last reported one; it could only fall below
the smaller of these two columns with at least this skew (data path fresh).

## Limits

- The ageing coefficients were measured at one supply and are relative to nominal delays; they are applied unchanged to the fast corner.
- Clock buffers and clock routing age by no published 28/16 nm model of their own; they take the logic and routing coefficients at duty 0.5.
- One BUFG, no gated clock (S30 covers gated and disabled clocks).
"""
    st.finish(rep, command="python3 scripts/s37_clock_tree_activity.py " + " ".join(f"<{r.name}>" for r in runs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
