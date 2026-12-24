# ruff: noqa: B023  (the lambdas are used inside their iteration)
"""Study S38: free-running and long-disabled gated clock domains over six implementations per part (plan item V9).

    python3 scripts/s38_xdomain_spread.py <xdomain spread run>

Design ic_xdomain (IBUF -> BUFG -> fa*, IBUF -> BUFGCE -> gb*) as in S30, implemented under five placer directives (two
passes) and at its shortest period (tightb). Replaces S30: there one implementation per part, and clock elements with the
same net name on both sides were dropped, which also drops unshared branches (S37).

Skew change dS = age(capture clock C) - age(launch clock A). The shared part of the two clock paths ages equally, but
Vivado reports it with different launch and capture delays (derating) and gives the difference back as clock pessimism
(CPR, UG906). The elements here do not all carry the same stress, so the CPR is taken out element by element: along the
shared prefix of the two paths, from the clock port on, each element's capture - launch difference is cancelled until the
CPR is used up. What remains of the prefix and all later elements age with their own factor:
  free tree and input   duty 0.5, clock frequency;
  gated tree            'enabled': the same; 'disabled': static, largest D of the node; 'disabled_k20' (16 nm): kappa at 20 years
                        (S24); '..._free_fresh': gated tree static and the rest of the clock not aged (extreme case).
    aged setup slack = slack - dB + dS     aged hold slack = slack + dB - dS
Data path: setup with the largest factors (bound); hold with no data ageing, best edge and bound (S26).
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))
import s26_checks_v2 as S26  # noqa: E402
import s30_xdomain as S30  # noqa: E402
import s37_clock_tree_activity as S37  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

AG, R, C = S26.AG, S26.R, S26.C
GROUPS = S30.GROUPS
S30A = ROOT / "studies" / "S30_xdomain_gated_clock" / "aged_slack.csv"


def split_cpr(ea, ec, remove):
    """[(element, signed delay)] whose ageing sum is dS, and the part of `remove` that found no element.

    remove = (DCD - SCD) - skew: the part of capture - launch that is derating of the shared path (> 0 for hold, < 0 for setup)."""
    out, left, i = [], remove, 0
    while i < min(len(ea), len(ec)) and C._key(ea[i]) == C._key(ec[i]):
        d = ec[i]["delay"] - ea[i]["delay"]
        take = 0.0
        if d * left > 0:
            take = d if abs(d) <= abs(left) else left
        left -= take
        out.append((ec[i], d - take))
        i += 1
    out += [(e, -e["delay"]) for e in ea[i:]] + [(e, e["delay"]) for e in ec[i:]]
    return out, left


def main(argv=None) -> int:
    argv = argv or sys.argv
    run = Path(argv[1])
    st = Study("S38", "xdomain_spread", "Gated clock domain held disabled: setup and hold over six implementations per part",
               "How much setup and hold slack do paths within and between a free-running and a long-disabled gated clock domain "
               "lose, over five placer directives and the shortest period, with the shared clock path taken out by Vivado's CPR?")
    st.use(Path(__file__), HERE / "s37_clock_tree_activity.py", HERE / "s30_xdomain.py", HERE / "s26_checks_v2.py", HERE / "s15_element_model_v2.py",
           run / "timing_summary.csv", run / "path_props.csv", S30.K20, S30A)
    st.cite("AMD UG906, Clock Pessimism Removal; Arasu et al., ISQED 2014; Ramadan et al., IEEE Access 2024; studies S24, S26, S30, S37")
    cfg, dbest = S26.cfg_v2(), S26.best_edge_factors()
    k20 = max(float(r["kappa_fixed_b"]) for r in csv.DictReader(open(S30.K20, encoding="utf-8")) if abs(float(r["t_h"]) - 175320.0) < 1)
    props = {(r["part"], r["impl"], r["check"], r["group"], int(r["path_index"])): r
             for r in csv.DictReader(open(run / "path_props.csv", encoding="utf-8"))}
    rows, worst_left, dev = [], 0.0, 0.0
    for s in csv.DictReader(open(run / "timing_summary.csv", encoding="utf-8")):
        part, impl, fam, P = s["part"], s["impl"], AG.family(s["part"]), float(s["period_ns"])
        c = cfg[fam]
        d_tog = c["act"][0](0.5) * c["act"][1](2000.0 / P, 0.5)
        scen = {"enabled": (d_tog, d_tog), "disabled": (c["dmax"], d_tog), "disabled_free_fresh": (c["dmax"], 0.0)}
        if fam == "usp":
            scen.update(disabled_k20=(k20, d_tog), disabled_free_fresh_k20=(k20, 0.0))
        coef = lambda e: c["aL"] if e["kind"] == "cell" else c["r"] * c["aL"]
        for check in ("setup", "hold"):
            for g in GROUPS:
                f = run / "reports" / f"xd_{check}_{g}.{impl}.{part}.txt"
                st.use(f)
                res = []
                for idx, txt in R.split_reports(f.read_text(encoding="utf-8")):
                    m, seg = C.SLACK.search(txt), C.segments(txt)
                    if not m or not seg:
                        continue
                    ea, eb, ec = S37.clock_elements(seg[0]), C.seg_elements(seg[1]), S37.clock_elements(seg[2])
                    p = props[(part, impl, check, g, idx)]
                    scd, dcd = float(p["startpoint_clock_delay"]), float(p["endpoint_clock_delay"])
                    dev = max(dev, abs(sum(e["delay"] for e in ea) - scd), abs(sum(e["delay"] for e in ec) - dcd))
                    parts, left = split_cpr(ea, ec, dcd - scd - float(p["skew"]))
                    worst_left = max(worst_left, abs(left))
                    ds = {k: sum(coef(e) * (gw if S30.is_gated(e) else fw) * d for e, d in parts) for k, (gw, fw) in scen.items()}
                    db = {k: S30.age(eb, fam, c, lambda e: v) for k, v in (("no_data", 0.0), ("best_edge", dbest[fam]), ("bound", c["dmax"]))}
                    res.append((float(m.group(1)), ds, db, sum(e["delay"] for e in (ec if g.endswith("gb") else ea) if S30.is_gated(e))))
                fresh = min(x[0] for x in res)
                sg = 1 if check == "setup" else -1
                for name in scen:
                    for case in (("bound",) if check == "setup" else ("no_data", "best_edge", "bound")):
                        aged = [x[0] - sg * x[2][case] + sg * x[1][name] for x in res]
                        rows.append([part, impl, P, g, check, len(res), round(1000 * fresh, 1), name, case, round(1000 * min(aged), 1),
                                     round(1000 * (min(aged) - fresh), 1), round(1000 * max(0.0, max(-sg * x[1][name] for x in res)), 1),
                                     round(1000 * max(0.0, max(x[0] - a for x, a in zip(res, aged, strict=True))), 1),
                                     round(max(x[3] for x in res), 3), "met" if min(aged) >= 0 else "VIOLATED"])
    H = ["part", "impl", "period_ns", "group", "check", "paths", "fresh_worst_slack_ps", "clock_scenario", "data_case", "aged_worst_slack_ps",
         "change_of_worst_slack_ps", "largest_skew_loss_ps", "largest_slack_loss_of_a_path_ps", "largest_gated_branch_ns", "status"]
    st.write_csv("aged_slack.csv", H, rows)
    order = ["enabled", "disabled", "disabled_k20", "disabled_free_fresh", "disabled_free_fresh_k20"]
    summ = []
    for part in sorted({r[0] for r in rows}):
        for check in ("hold", "setup"):
            for g in GROUPS:
                for name in order:
                    rr = [r for r in rows if (r[0], r[3], r[4], r[7]) == (part, g, check, name)]
                    if rr:
                        w = min(rr, key=lambda r: r[9])
                        summ.append([part, check, g, name, len({r[1] for r in rr}), min(r[9] for r in rr), f"{w[1]}/{w[8]}",
                                     min(max(r[11] for r in rr if r[1] == i) for i in {r[1] for r in rr}), max(r[11] for r in rr), max(r[12] for r in rr),
                                     len({r[1] for r in rr if r[14] == "VIOLATED"})])
    HS = ["part", "check", "group", "clock_scenario", "implementations", "smallest_aged_slack_ps", "where", "skew_loss_min_over_impl_ps",
          "skew_loss_max_over_impl_ps", "largest_slack_loss_of_a_path_ps", "implementations_violated"]
    st.write_csv("summary.csv", HS, summ)
    marg = []
    for part, impl in sorted({(r[0], r[1]) for r in rows}):
        rr = [r for r in rows if r[0] == part and r[1] == impl and r[4] == "setup"]
        wns, P = min(r[6] for r in rr), rr[0][2]
        m = {}
        for name in ("enabled", "disabled", "disabled_free_fresh"):
            w = min((r for r in rr if r[7] == name), key=lambda r: r[9])
            m[name] = (round(100 * (wns - w[9]) / (1000 * P - wns), 3), w[3])
        marg.append([part, impl, P, wns, *[x for v in m.values() for x in v], round(m["disabled"][0] - m["enabled"][0], 3),
                     round(m["disabled_free_fresh"][0] - m["enabled"][0], 3)])
    HG = ["part", "impl", "period_ns", "wns_ps", "margin_enabled_pct", "worst_group_enabled", "margin_disabled_pct", "worst_group_disabled",
          "margin_free_fresh_pct", "worst_group_free_fresh", "disabled_minus_enabled_pp", "free_fresh_minus_enabled_pp"]
    st.write_csv("setup_margin.csv", HG, marg)
    old = {(r["part"], r["group"], r["check"], r["clock_scenario"], r["data_case"]): r for r in csv.DictReader(open(S30A, encoding="utf-8"))}
    cmp_ = []
    for r in rows:
        o = old.get((r[0], r[3], r[4], r[7], r[8]))
        if r[1] == "Default" and o:
            cmp_.append([r[0], r[3], r[4], r[7], r[8], r[6], float(o["fresh_worst_slack_ps"]), r[9], float(o["aged_worst_slack_ps"]),
                         round(r[9] - float(o["aged_worst_slack_ps"]), 1)])
    HC = ["part", "group", "check", "clock_scenario", "data_case", "fresh_ps", "s30_fresh_ps", "aged_ps", "s30_aged_ps", "difference_ps"]
    st.write_csv("vs_s30.csv", HC, cmp_)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)

    vio = [r for r in rows if r[14] == "VIOLATED"]
    rep = f"""## Hold

{md(HS, [r for r in summ if r[1] == "hold"])}

skew_loss: slack a path loses through the clock paths alone, the largest over the reported paths of an implementation; min and max over
the implementations. largest_slack_loss_of_a_path: clock and data path together, worst data case. smallest_aged_slack: worst data case.

## Setup (data path at the bound)

{md(HS, [r for r in summ if r[1] == "setup"])}

## Setup margin of the whole design (bound, % of critical delay, worst of the four groups)

{md(HG, marg)}

## Violations

A setup violation of a design that is run at its shortest period without margin is expected; it is what the margin is for.

{len(vio)} of {len(rows)} rows.

{md(H, vio) if vio else "None."}

## Comparison with S30 (implementation Default, the same netlist: {sum(abs(r[5] - r[6]) > 0.05 for r in cmp_)} of {len(cmp_)} rows differ in fresh slack)

Largest difference in aged worst slack: {max(abs(r[9]) for r in cmp_)} ps (vs_s30.csv).

{md(HC, sorted(cmp_, key=lambda r: -abs(r[9]))[:12])}

## Checks

Clock delays summed from the reports equal Vivado's SCD and DCD within {1000 * dev:.0f} ps. Part of the CPR that found no shared element: at
most {1000 * worst_left:.0f} ps on any path.

## Limits

- One synthetic design; the gated tree is static for the whole mission. No BTI data for clock buffers or clock routing exist in the sources.
- Vivado's hold report takes the launch path at its shortest and the capture path at its longest delay (derating); that remains in dS.
- Coefficients from the slow-corner / nominal data are applied to fast-corner delays. Paths beyond the 100 reported per group are not aged.
"""
    st.finish(rep, command=f"python3 scripts/s38_xdomain_spread.py <{run.name}>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
