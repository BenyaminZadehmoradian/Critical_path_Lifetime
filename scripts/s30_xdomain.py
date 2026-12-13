"""Study S30: a free-running and a long-disabled gated clock domain on one clock input, with crossing paths.

    python3 scripts/s30_xdomain.py <run directory of start_run.py xdomain>

Input: Vivado 2025.2.1 run 20261102T091759Z_xdomain (run_xdomain.tcl xdomain-2; an identical run exists as
20261101T062339Z_xdomain): design ic_xdomain (IBUF -> BUFG -> registers fa*, IBUF -> BUFGCE -> registers gb*),
in context on xc7a35tcpg236-1 and xczu3eg-sbva484-1-i, two passes; full_clock_expanded reports of the worst
setup (slow corner) and hold (fast corner) paths of the four groups fa->fa, fa->gb, gb->gb, gb->fa.
Review 2026-10-28 item R-11 (reviewer R6: analytic bound of 18-64 ps hold loss against 25-58 ps fresh slack),
Arasu et al. ISQED 2014 and Ramadan et al. IEEE Access 2024 (asymmetric clock-tree ageing under gating).

Method (as S21/S26, element model v2 of S15): each report is split into launch clock path (A), data path (B)
and capture clock path (C); ageing of an element = a_L (logic) or r a_L (routing) x D x F x delay.
  aged setup slack = slack - dA - dB + dC          aged hold slack = slack + dA + dB - dC
Common clock elements are removed from A and C. For same-domain paths they are matched by name as in S21. For
crossing paths the two clock paths share only the input buffer (Vivado's clock pessimism of these paths equals
the INBUF launch/capture difference): the net clk_IBUF (fan-out 2) has a different branch to each buffer and is
kept in both.
Clock elements:
  free tree (u_bufg, fclk) and the input (clk_IBUF): toggling, duty 0.5, D(0.5) and the stress-frequency factor;
  gated tree (u_bufgce, gclk): scenario 'enabled' as the free tree; scenario 'disabled' static (BUFGCE output
  held low) with the largest D of the node (worst edge, static);  16 nm also with kappa at its 20-year
  extrapolation 3.93 (S24) instead of the model's largest D.
Data path B:
  setup: the activity-independent bound (largest D, F) - the registers of a disabled domain hold their values;
  hold: three cases as S26 - no data ageing; best edge (28 nm smallest single-edge drift of Fig. 105; 16 nm
  the improving edge, negative); bound.
Extreme case for hold ('disabled, free tree fresh'): gated tree static, free tree and input not aged at all.
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))
import s15_element_model_v2 as M  # noqa: E402
import s26_checks_v2 as S26  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

AG, A, R, C = M.AG, M.A, M.R, S26.C
GROUPS = ("fa_fa", "fa_gb", "gb_gb", "gb_fa")
K20 = ROOT / "studies" / "S24_usp_sensitivity" / "kappa_growth.csv"


def is_gated(e):
    return (e["kind"] == "cell" and e["out_pin"].startswith("u_bufgce/")) or (e["kind"] == "net" and e["net"] == "gclk")


def age(els, fam, c, dfac):
    """Sum over elements of a x dfac(e) x delay; routing nets with r (no LUT pin split in clock/data here as S21)."""
    aL = c["aL"]
    return sum((aL if e["kind"] == "cell" else c["r"] * aL) * dfac(e) * e["delay"] for e in els)


def main(argv=None) -> int:
    argv = argv or sys.argv
    run = Path(argv[1])
    st = Study("S30", "xdomain_gated_clock", "Free-running and long-disabled gated clock domains with crossing paths",
               "When a gated clock tree is held disabled (static stress) next to a free-running tree from the same "
               "input, how much setup and hold slack do the paths that cross between the two domains lose, and can "
               "the asymmetric clock ageing create a hold violation?")
    st.use(Path(__file__), HERE / "s15_element_model_v2.py", HERE / "s26_checks_v2.py", run / "timing_summary.csv",
           run / "path_props.csv", K20)
    st.cite("Vivado run 20261102T091759Z_xdomain (run_xdomain.tcl xdomain-2, Vivado 2025.2.1); designs_incontext/ic_xdomain.v")
    st.cite("Arasu et al., ISQED 2014; Ramadan et al., IEEE Access 2024; review 2026-10-28 item R-11")
    cfg = S26.cfg_v2()
    dbest = S26.best_edge_factors()
    k20 = max(float(r["kappa_fixed_b"]) for r in csv.DictReader(open(K20, encoding="utf-8")) if abs(float(r["t_h"]) - 175320.0) < 1)
    rows, detail, cpr_rows = [], [], []
    props = defaultdict(dict)
    for r in csv.DictReader(open(run / "path_props.csv", encoding="utf-8")):
        props[(r["part"], r["check"], r["group"])][int(r["path_index"])] = r
    for s in csv.DictReader(open(run / "timing_summary.csv", encoding="utf-8")):
        part, fam = s["part"], AG.family(s["part"])
        c = cfg[fam]
        fclk = 2.0 * 1000.0 / float(s["period_ns"])
        d_tog = c["act"][0](0.5) * (c["act"][1](fclk, 0.5) if fam == "7s" else 1.0)
        d_stat = c["dmax"]
        d_k20 = k20 if fam == "usp" else None
        for check in ("setup", "hold"):
            for g in GROUPS:
                f = run / "reports" / f"xd_{check}_{g}.{part}.txt"
                st.use(f)
                cross = g in ("fa_gb", "gb_fa")
                res = []
                for idx, txt in R.split_reports(f.read_text(encoding="utf-8")):
                    m = C.SLACK.search(txt)
                    seg = C.segments(txt)
                    if not m or not seg:
                        continue
                    slack = float(m.group(1))
                    ea, eb, ec = (C.seg_elements(x) for x in seg)
                    common = {C._key(e) for e in ea} & {C._key(e) for e in ec}
                    if cross:
                        common.discard(("net", "clk_IBUF"))
                    # clock pessimism: Vivado's value against the launch/capture difference of the removed elements
                    pm = S26.PESS.search(txt)
                    da_ = defaultdict(float)
                    dc_ = defaultdict(float)
                    for e in ea:
                        da_[C._key(e)] += e["delay"]
                    for e in ec:
                        dc_[C._key(e)] += e["delay"]
                    matched = sum(abs(da_[k] - dc_[k]) for k in common)
                    ea = [e for e in ea if C._key(e) not in common]
                    ec = [e for e in ec if C._key(e) not in common]
                    if pm:
                        cpr_rows.append((part, check, g, abs(float(pm.group(1))), matched))
                    tog = lambda e: d_tog
                    dis = lambda e: d_stat if is_gated(e) else d_tog
                    disk = (lambda e: d_k20 if is_gated(e) else d_tog) if d_k20 else None
                    ext = lambda e: d_stat if is_gated(e) else 0.0
                    extk = (lambda e: d_k20 if is_gated(e) else 0.0) if d_k20 else None
                    db_bound = age(eb, fam, c, lambda e: c["dmax"])
                    db_best = age(eb, fam, c, lambda e: dbest[fam])
                    sc = {}
                    for name, fn in (("enabled", tog), ("disabled", dis), ("disabled_k20", disk),
                                     ("disabled_free_fresh", ext), ("disabled_free_fresh_k20", extk)):
                        if fn is None:
                            continue
                        dA, dC = age(ea, fam, c, fn), age(ec, fam, c, fn)
                        if check == "setup":
                            sc[name] = {"bound": slack - dA - db_bound + dC, "skew": dC - dA}
                        else:
                            sc[name] = {"no_data": slack + dA - dC, "best_edge": slack + dA + db_best - dC,
                                        "bound": slack + dA + db_bound - dC, "skew": dC - dA}
                    res.append((idx, slack, sc, sum(e["delay"] for e in ea if is_gated(e)) + sum(e["delay"] for e in ec if is_gated(e)),
                                sum(e["delay"] for e in ea), sum(e["delay"] for e in ec), sum(e["delay"] for e in eb)))
                if not res:
                    continue
                fresh = min(x[1] for x in res)
                for name in res[0][2]:
                    cases = [k for k in res[0][2][name] if k != "skew"]
                    for case in cases:
                        w = min(res, key=lambda x: x[2][name][case])
                        skews = [x[2][name]["skew"] for x in res]
                        worst_skew = min(skews) if check == "setup" else max(skews)
                        rows.append([part, g, check, len(res), round(1000 * fresh, 1), name, case,
                                     round(1000 * w[2][name][case], 1), round(1000 * (w[2][name][case] - w[1]), 1),
                                     round(1000 * (min(x[2][name][case] for x in res) - fresh), 1),
                                     round(1000 * worst_skew, 1), "VIOLATED" if w[2][name][case] < 0 else "met"])
                w0 = min(res, key=lambda x: x[1])
                detail.append([part, g, check, len(res), round(w0[1], 4), round(w0[4], 4), round(w0[5], 4), round(w0[3], 4),
                               round(w0[6], 4), round(d_tog, 4), round(d_stat, 4), "" if d_k20 is None else round(d_k20, 3),
                               round(dbest[fam], 4), s["period_ns"], s["clock_buffers"], s["clock_pin"]])
    st.write_csv("aged_slack.csv", ["part", "group", "check", "paths", "fresh_worst_slack_ps", "clock_scenario", "data_case",
                                    "aged_worst_slack_ps", "change_on_that_path_ps", "change_of_worst_slack_ps",
                                    "worst_skew_change_ps", "status"], rows)
    st.write_csv("paths.csv", ["part", "group", "check", "paths", "fresh_worst_slack_ns", "launch_clock_noncommon_ns",
                               "capture_clock_noncommon_ns", "gated_clock_delay_ns", "data_delay_ns", "D_toggling",
                               "D_static", "kappa_20y", "D_best_edge", "period_ns", "clock_buffers", "clock_pin"], detail)
    agg = defaultdict(list)
    for p, ch, g, v, mt in cpr_rows:
        agg[(p, ch, g)].append((v, mt))
    cp = [[p, g, ch, len(v), round(max(x[0] for x in v), 4), round(max(abs(x[0] - x[1]) for x in v), 4),
           round(1000 * cfg[AG.family(p)]["aL"] * cfg[AG.family(p)]["dmax"] * max(abs(x[0] - x[1]) for x in v), 2)]
          for (p, ch, g), v in sorted(agg.items())]
    st.write_csv("clock_pessimism.csv", ["part", "group", "check", "paths", "vivado_cpr_max_ns",
                                         "largest_difference_to_removed_elements_ns", "ageing_error_bound_ps"], cp)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)

    hold = [r for r in rows if r[2] == "hold"]
    setup = [r for r in rows if r[2] == "setup"]
    nviol = sum(1 for r in rows if r[11] == "VIOLATED")
    findings = HERE / "s30_findings.md"
    body = f"""## Data

{md(["part", "group", "check", "paths", "fresh worst slack ns", "launch clock (non-common) ns", "capture clock (non-common) ns", "of which gated ns", "data ns", "D toggling", "D static", "kappa 20 y", "D best edge", "P ns", "buffers", "clock pin"], detail)}

Delays are those of the worst fresh path of each group. Setup at the slow corner, hold at the fast corner.

## Hold (aged_slack.csv): {len(hold)} scenario rows, violations: {sum(1 for r in hold if r[11] == 'VIOLATED')}

{md(["part", "group", "check", "paths", "fresh worst ps", "clock scenario", "data case", "aged worst ps", "change on that path ps", "change of worst slack ps", "worst skew change ps", "status"], hold)}

## Setup: {len(setup)} scenario rows, violations: {sum(1 for r in setup if r[11] == 'VIOLATED')}

{md(["part", "group", "check", "paths", "fresh worst ps", "clock scenario", "data case", "aged worst ps", "change on that path ps", "change of worst slack ps", "worst skew change ps", "status"], setup)}

## Clock pessimism (clock_pessimism.csv)

Vivado's clock pessimism against the launch/capture delay difference of the elements removed as common here;
the last column is the largest ageing error this difference can cause (static D, logic coefficient).

{md(["part", "group", "check", "paths", "Vivado CPR max ns", "largest difference ns", "ageing error bound ps"], cp)}

Total violations over all scenarios: {nviol}.
"""
    st.finish((findings.read_text(encoding="utf-8") + "\n" if findings.exists() else "") + body,
              command="python3 scripts/s30_xdomain.py <xdomain run>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
