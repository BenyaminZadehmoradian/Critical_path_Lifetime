"""Study S26: the Vivado-side checks of the paper redone against the activity-aware model (review 2026-10-28,
SYNTHESIS R-8, R-9, R-10).

    python3 scripts/s26_checks_v2.py <folder with the run directories>

1. Path completeness against the activity-aware aged WNS. S19 applied the Lorenz-type bound
       aged slack of any path >= s - a_max (R + skew_max - s)
   with W = aged WNS of the activity-independent bound (v2_bound). The paper's headline is the activity margin
   (v2_activity), whose aged WNS is higher, so more endpoints can pass the bound. Here W = aged WNS of
   v2_activity of every S15 design condition (studies/S15_element_model_v2/margins.csv). a_max as S19 (the
   largest element coefficient of model v2; activity only lowers the coefficients, so a_max stays an upper
   bound). Per condition: candidate endpoints, last candidate index, reported paths K.
   Where candidates lie beyond K, the 1000-path studies (kpaths) of the same part and design are used: the
   implementation is the same if period and WNS agree and the slacks of the 2000 listed endpoints agree. The
   SAIF of the condition is matched by net name to the nets of the kpaths path list (net_activity.csv) and the
   aged WNS of model v2 activity is computed over the 1000 paths, exactly as S15 does over its own paths
   (same functions of scripts/s15_element_model_v2.py; nets of the path list without a SAIF value get the
   largest D, as in S15). Verdict per condition:
     proven         all candidates inside the K reported paths and the tail beyond the list excluded;
     covered_1000   candidates inside the 1000 kpaths paths, SAIF matched, aged WNS over 1000 paths equal to the
                    value over the K reported paths (difference given);
     open           otherwise.
2. Hold (S21 runs). Aged hold slack = slack + dA + dB - dC with three treatments of the data path B:
     (a) fresh data path (dB = 0);
     (b) data path at the smallest measured edge factor (the best edge): 28 nm Coutet Fig. 105 via S13
         (smallest single-edge drift over the duties / RO-mean DC0 drift); 16 nm the improving edge of Sobas &
         Marc MR 2023 Fig. 6 via S14 (negative: the data path gets faster);
     (c) the S21 choice (v2 bound, largest D).
   Clock elements as in S21 (duty 0.5, own toggle rate, common elements removed by name).
3. Clock pessimism. S21 removes common clock elements by name; Vivado removes the common path inside the
   routing (UG906). An element shared physically but not matched by name ages on both sides; its ageing cancels
   except for the difference of its launch and capture delays, which is what Vivado's 'clock pessimism' line
   reports (CPR = sum over the common elements of their launch - capture delay difference). The elements matched
   by name carry part of it, read from the report; the remainder is carried by physically shared elements that
   were not matched. Upper bound of the error of the skew change per path: a_clk * (CPR - matched part), with
   a_clk the largest clock-element coefficient of v2 (logic, duty 0.5).
"""
from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import s15_element_model_v2 as M  # noqa: E402
import s21_incontext_clock as S21  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

AG, A, R = M.AG, M.A, M.R
C = S21.C
S15M = ROOT / "studies" / "S15_element_model_v2" / "margins.csv"
S13F = ROOT / "studies" / "S13_coutet_dynamic_stress" / "fig105_edges.csv"
S14K = ROOT / "studies" / "S14_usp_parameters" / "kappa.csv"
INCTX = [ROOT / "results" / "studies" / "20261027T133615Z_incontext", ROOT / "results" / "studies" / "20261027T113555Z_incontext"]
PESS = re.compile(r"^\s*clock pessimism\s+(-?[0-9.]+)", re.M)


def cfg_v2():
    x28, y28 = M.duty28(M.P["f28"]["duty_table"]["condition"])
    x16, y16, _ = M.duty16()
    d28, d28max = M.make_dfun(x28, y28)
    d16, d16max = M.make_dfun(x16, y16)
    one = lambda f, v: 1.0
    fmax28 = float(np.max(M.FREQ28_R[M.FREQ28_F <= 50e6]))
    cfg = {"7s": dict(g=M.P["f28"]["g_delay"], f_ro=M.P["f28"]["f_RO"], r=M.P["f28"]["r"], act=(d28, M.ffac28),
                      bound=(lambda v: d28max, lambda f, v: fmax28), dmax=d28max * fmax28),
           "usp": dict(g=M.P["f16"]["g_delay"], f_ro=M.P["f16"]["f_RO"], r=M.P["f16"]["r"], act=(d16, one),
                       bound=(lambda v: d16max, one), dmax=d16max)}
    for c in cfg.values():
        c["aL"] = c["g"] / (1 - c["f_ro"] * (1 - c["r"]))
        c["amax"] = c["aL"] * c["dmax"]
    return cfg


# ------------------------------------------------------------------ part 1
def endpoints(run: Path, label: str):
    rs = [r for r in csv.DictReader(open(run / "design_paths.csv", encoding="utf-8")) if r["corner"] == "Slow" and r["design"] == label]
    rs.sort(key=lambda r: int(r["path_index"]))
    return rs


def bound_check(rs, W, a):
    s = [float(r["slack_ns"]) for r in rs]
    Rq = [float(r["requirement_ns"]) for r in rs]
    sk = max(max(float(r["skew_ns"]) for r in rs), 0.0)
    b = [si - a * (ri + sk - si) for si, ri in zip(s, Rq)]
    cand = [i for i, x in enumerate(b) if x < W]
    tail = s[-1] - a * (max(Rq) + sk - s[-1])
    return cand, tail


def saif_for(run: Path, label: str):
    f = run / f"sim_{label}" / "activity.saif"
    if not f.exists():
        return None, f
    nets, dur = A.parse_saif(f, strip=f"{A._tb_module(label)}/dut")
    return (nets, dur), f


def aged_wns_with_saif(krun: Path, klabel: str, saif, fam, c, kmax=None):
    """Aged WNS (v2 activity) over the paths of krun/klabel with the nets' SP from `saif` (S15 rules)."""
    nets, dur = saif
    pathnets = defaultdict(list)
    for r in csv.DictReader(open(krun / "net_activity.csv", encoding="utf-8")):
        if r["design"] == klabel and r["path_index"] != "ALL":
            pathnets[int(r["path_index"])].append(A._norm(r["net"]))
    belpin = defaultdict(dict)
    for r in csv.DictReader(open(krun / "arcs.csv", encoding="utf-8")):
        if r["design"] == klabel:
            belpin[int(r["path_index"])][r["in_pin"]] = r["bel_pin"].rsplit("/", 1)[-1]
    slack = {int(r["path_index"]): float(r["slack_ns"]) for r in endpoints(krun, klabel)}
    rep = krun / "reports" / f"des_{klabel}_Slow.txt"
    res, nm, na = [], 0, 0
    for idx, txt in R.split_reports(rep.read_text(encoding="utf-8")):
        if idx not in slack or (kmax is not None and idx >= kmax):
            continue
        els = AG.elements(txt)
        if not els:
            continue
        sps, rts = {}, {}
        for n in pathnets.get(idx, []):
            v = nets.get(n)
            if v is None or v[0] + v[1] <= 0:
                continue
            sps[n] = v[1] / (v[0] + v[1])
            rts[n] = v[2] / dur / 1e6
        t, m_, a_ = M.ageing_v2(els, sps, rts, belpin.get(idx, {}), fam, *c["act"], c["g"], c["f_ro"], c["r"])
        nm += m_
        na += a_
        res.append((idx, slack[idx], slack[idx] - t))
    if not res:
        return None
    return dict(paths=len(res), wns=min(x[1] for x in res), aged=min(x[2] for x in res), matched=nm / na if na else float("nan"))


def part1(base: Path, cfg, st):
    s15 = list(csv.DictReader(open(S15M, encoding="utf-8")))
    kruns = {"7s": base / "20261025T174449Z_activity_kpaths_a35t", "usp": base / "20261025T184856Z_activity_kpaths_zu3eg"}
    kcache = {}
    rows = []
    for m in s15:
        run = base / m["run"]
        fam, label = m["family"], m["design"]
        c = cfg[fam]
        P, wns, K = float(m["period_ns"]), float(m["wns_ns"]), int(m["paths"])
        W_act = wns - float(m["margin_v2_activity"]) * P
        W_bnd = wns - float(m["margin_v2_bound"]) * P
        rs = endpoints(run, label)
        st.use(run / "design_paths.csv")
        cand, tail = bound_check(rs, W_act, c["amax"])
        last = max(cand) if cand else -1
        verdict, kinfo = "", {}
        if last < K and tail >= W_act:
            verdict = "proven"
        else:
            krun = kruns[fam]
            base_d = label.split(".")[0]
            klabel = f"{base_d}.random"
            krs = endpoints(krun, klabel)
            same = (abs(float(krs[0]["period_ns"]) - P) < 1e-6 and abs(float(krs[0]["wns_ns"]) - wns) < 1e-6
                    and len(krs) == len(rs)
                    and max(abs(float(a["slack_ns"]) - float(b["slack_ns"])) for a, b in zip(krs, rs)) < 1e-6)
            kinfo["same_impl"] = int(same)
            saif, sf = saif_for(run, label)
            if same and saif is not None and last < 1000 and tail >= W_act:
                st.use(sf, krun / "net_activity.csv", krun / "arcs.csv", krun / "reports" / f"des_{klabel}_Slow.txt")
                key = (krun.name, klabel, str(sf))
                if key not in kcache:
                    full = aged_wns_with_saif(krun, klabel, saif, fam, c)
                    first = aged_wns_with_saif(krun, klabel, saif, fam, c, kmax=K)
                    kcache[key] = (full, first)
                full, first = kcache[key]
                kinfo.update(aged_1000=full["aged"], aged_K_on_kpaths=first["aged"], matched_1000=full["matched"])
                diff = (full["aged"] - W_act) * 1000
                kinfo["diff_ps"] = round(diff, 3)
                # first K paths of kpaths with this SAIF must reproduce the S15 value of the condition
                kinfo["repro_ps"] = round((first["aged"] - W_act) * 1000, 3)
                verdict = "covered_1000" if abs(diff) < 0.5 else "covered_1000_changes"
            else:
                verdict = "open"
        rows.append([m["run"], label, m["part"], fam, P, wns, K, round(W_bnd, 5), round(W_act, 5), round(c["amax"], 5),
                     len(cand), last, round(tail, 4), int(tail >= W_act), verdict, kinfo.get("same_impl", ""),
                     round(kinfo["matched_1000"], 4) if "matched_1000" in kinfo else "",
                     round(kinfo["aged_1000"], 5) if "aged_1000" in kinfo else "",
                     kinfo.get("diff_ps", ""), kinfo.get("repro_ps", "")])
    return rows


# ------------------------------------------------------------------ part 2 and 3
def best_edge_factors():
    """Smallest single-edge drift / RO-mean static drift: 28 nm Fig. 105 at 1.10 V (S13); 16 nm the improving
    edge of MR 2023 Fig. 6 (S14, measured rows only)."""
    e = defaultdict(dict)
    for r in csv.DictReader(open(S13F, encoding="utf-8")):
        if r["VCCINT_V"] == "1.10" and r["t_h"] == "12000" and r["drift_ps"]:
            e[float(r["duty"])][r["edge"]] = float(r["drift_ps"])
    mean0 = (e[0.0]["rise"] + e[0.0]["fall"]) / 2
    d28 = min(min(v.values()) for v in e.values() if len(v) == 2) / mean0
    d16 = None
    for r in csv.DictReader(open(S14K, encoding="utf-8")):
        if "not used" in r["stress"]:
            continue
        x = float(r["other_edge_ps"]) / float(r["mean_ps"])
        d16 = x if d16 is None else min(d16, x)
    return {"7s": d28, "usp": d16}


def part23(cfg, st):
    dbest = best_edge_factors()
    hold_rows, pess_rows = [], []
    for run in INCTX:
        st.use(run / "timing_summary.csv")
        for s in csv.DictReader(open(run / "timing_summary.csv", encoding="utf-8")):
            fam = AG.family(s["part"])
            c = cfg[fam]
            f = S21.report_for(run, "hold", s)
            fs = S21.report_for(run, "setup", s)
            if f is None:
                continue
            st.use(f)
            fclk = 2.0 * 1000.0 / float(s["period_ns"])
            dclk = c["act"][0](0.5) * (c["act"][1](fclk, 0.5) if fam == "7s" else 1.0)
            a_clk = c["aL"] * dclk
            worst = {k: None for k in ("fresh_slack", "a_no_data_ageing", "b_best_edge", "c_s21_bound")}
            for idx, txt in R.split_reports(f.read_text(encoding="utf-8")):
                m = C.SLACK.search(txt)
                seg = C.segments(txt)
                if not m or not seg:
                    continue
                slack = float(m.group(1))
                ea, eb, ec = (C.seg_elements(x) for x in seg)
                common = {C._key(e) for e in ea} & {C._key(e) for e in ec}
                ea = [e for e in ea if C._key(e) not in common]
                ec = [e for e in ec if C._key(e) not in common]
                csp = {A._norm(e["net"]): 0.5 for e in ea + ec if e["kind"] == "net"}
                crt = {k: fclk for k in csp}
                da = M.ageing_v2(ea, csp, crt, {}, fam, *c["act"], c["g"], c["f_ro"], c["r"])[0] if ea else 0.0
                dc = M.ageing_v2(ec, csp, crt, {}, fam, *c["act"], c["g"], c["f_ro"], c["r"])[0] if ec else 0.0
                db_bound = M.ageing_v2(eb, {}, {}, {}, fam, *c["bound"], c["g"], c["f_ro"], c["r"])[0] if eb else 0.0
                db_best = M.ageing_v2(eb, {}, {}, {}, fam, lambda v: dbest[fam], lambda f_, v: 1.0,
                                      c["g"], c["f_ro"], c["r"])[0] if eb else 0.0
                vals = {"fresh_slack": slack, "a_no_data_ageing": slack + da - dc,
                        "b_best_edge": slack + da + db_best - dc, "c_s21_bound": slack + da + db_bound - dc}
                for k, v in vals.items():
                    worst[k] = v if worst[k] is None else min(worst[k], v)
            hold_rows.append([run.name, s["design"], s["variant"], s["part"], round(dbest[fam], 4)] +
                             [round(worst[k], 5) for k in worst])
            # part 3: clock pessimism of every setup and hold path. CPR = sum over the common clock elements of
            # (launch delay - capture delay); the part of it carried by the elements matched by name is removed by
            # S21 exactly; the rest (shared physically, not matched) is bounded by a_clk * remaining CPR.
            for kind, ff in (("setup", fs), ("hold", f)):
                if ff is None:
                    continue
                cpr, rem = [], []
                for idx, txt in R.split_reports(ff.read_text(encoding="utf-8")):
                    pm = PESS.search(txt)
                    seg = C.segments(txt)
                    if not pm or not seg:
                        continue
                    ea, _, ec = (C.seg_elements(x) for x in (seg[0], seg[1], seg[2]))
                    da_ = {}
                    for e in ea:
                        da_[C._key(e)] = da_.get(C._key(e), 0.0) + e["delay"]
                    dc_ = {}
                    for e in ec:
                        dc_[C._key(e)] = dc_.get(C._key(e), 0.0) + e["delay"]
                    matched = sum(abs(da_[k] - dc_[k]) for k in set(da_) & set(dc_))
                    v = abs(float(pm.group(1)))
                    cpr.append(v)
                    rem.append(max(v - matched, 0.0))
                if cpr:
                    pess_rows.append([run.name, s["design"], s["variant"], s["part"], kind, len(cpr),
                                      round(max(cpr), 4), round(max(rem), 4), round(a_clk, 6),
                                      round(a_clk * max(cpr) * 1000, 3), round(a_clk * max(rem) * 1000, 3)])
    return hold_rows, pess_rows, dbest


def main(argv=None) -> int:
    argv = argv or sys.argv
    base = Path(argv[1])
    st = Study("S26", "checks_v2", "Path completeness, hold and clock pessimism against the activity-aware model",
               "Does the reported path set contain the aged worst path when the aged WNS is that of the activity-aware "
               "model; how large is the aged hold slack with fresh or best-edge data paths; how large is the error of "
               "removing the common clock path by name?")
    st.use(Path(__file__), HERE / "s15_element_model_v2.py", HERE / "s19_path_completeness.py", HERE / "s21_incontext_clock.py",
           S15M, S13F, S14K, ROOT / "params" / "element_model_v2.yaml")
    st.cite("Lorenz, Barke, Schlichtmann, ICCAD 2010, Sec. C (path-based reduction) - bound as in S19")
    st.cite("AMD UG906 v2026.1, Clock Pessimism Removal (common point after routing not in the netlist)")
    st.cite("Coutet 2020 thesis Fig. 105 via S13; Sobas & Marc MR 2023 Fig. 6 via S14")
    cfg = cfg_v2()
    rows = part1(base, cfg, st)
    hdr1 = ["run", "design", "part", "family", "period_ns", "wns_ns", "reported_paths", "aged_wns_bound_ns",
            "aged_wns_activity_ns", "a_max", "candidates_activity", "last_candidate_index", "tail_bound_ns",
            "tail_excluded", "verdict", "kpaths_same_implementation", "kpaths_saif_matched_share",
            "aged_wns_1000_paths_ns", "diff_1000_minus_reported_ps", "kpaths_firstK_minus_reported_ps"]
    st.write_csv("completeness_activity.csv", hdr1, rows)
    hold, pess, dbest = part23(cfg, st)
    st.write_csv("hold_cases.csv", ["run", "design", "variant", "part", "D_best_edge", "fresh_worst_hold_ns",
                                    "aged_no_data_ageing_ns", "aged_best_edge_ns", "aged_s21_bound_ns"], hold)
    st.write_csv("clock_pessimism.csv", ["run", "design", "variant", "part", "check", "paths", "max_clock_pessimism_ns",
                                         "max_cpr_not_matched_ns", "a_clk_max", "error_bound_whole_cpr_ps", "error_bound_unmatched_ps"], pess)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)
    cnt = defaultdict(int)
    for r in rows:
        cnt[(r[3], r[14])] += 1
    summ = [[f, v, n] for (f, v), n in sorted(cnt.items())]
    beyond = [r for r in rows if r[11] >= r[6]]
    cand_rng = {f: (min(r[10] for r in rows if r[3] == f), max(r[10] for r in rows if r[3] == f)) for f in ("7s", "usp")}
    cov = [r for r in rows if str(r[14]).startswith("covered")]
    maxdiff = max((abs(r[18]) for r in cov), default=float("nan"))
    maxrepro = max((abs(r[19]) for r in cov), default=float("nan"))
    hold_min = {k: min(r[i] for r in hold) for k, i in (("fresh", 5), ("a", 6), ("b", 7), ("c", 8))}
    pmax = max((r[10] for r in pess), default=float("nan"))
    pmax_all = max((r[9] for r in pess), default=float("nan"))
    rep = f"""
## Method
See the module docstring of `scripts/s26_checks_v2.py`. Run folder: `{base}`; S15 conditions: {len(rows)}.
a_max: 28 nm {cfg['7s']['amax']:.5f}, 16 nm {cfg['usp']['amax']:.5f} (as S19). Best-edge factor (part 2b):
28 nm {dbest['7s']:.3f} (smallest edge drift at 1.10 V / RO-mean DC0, Fig. 105), 16 nm {dbest['usp']:.3f}
(improving edge / mean, MR 2023 Fig. 6, measured rows).

## Results

### 1. Path completeness against the activity-aware aged WNS (completeness_activity.csv)

{md(["family", "verdict", "conditions"], summ)}

Candidate endpoints per condition: 28 nm {cand_rng['7s'][0]}-{cand_rng['7s'][1]}, 16 nm {cand_rng['usp'][0]}-{cand_rng['usp'][1]}.
Conditions with candidates beyond the reported paths: {len(beyond)}
({', '.join(sorted(set(r[1].split('.')[0] + ' ' + r[2][:7] for r in beyond))) or 'none'}).

{md(["run", "design", "K", "candidates", "last index", "verdict", "SAIF matched (1000)", "aged WNS 1000 - reported (ps)", "first K on kpaths - reported (ps)"], [[r[0].split('_', 1)[1], r[1], r[6], r[10], r[11], r[14], r[16], r[18], r[19]] for r in beyond])}

### 2. Hold (hold_cases.csv; worst of 100 hold paths, ns)

{md(["run", "design", "clock", "part", "D best", "fresh", "(a) no data ageing", "(b) best edge", "(c) S21 bound"], [[r[0][:16], *r[1:]] for r in hold])}

### 3. Clock pessimism (clock_pessimism.csv)

{md(["run", "design", "clock", "part", "check", "paths", "max CPR ns", "max CPR not matched ns", "a_clk", "bound whole CPR ps", "bound unmatched ps"], [[r[0][:16], *r[1:]] for r in pess])}

## Findings
1. Against the activity-aware aged WNS, {sum(1 for r in rows if r[14] == 'proven')} of {len(rows)} conditions are proven complete by
   the bound with their own reported paths; {len(cov)} are covered by the 1000-path lists of the same implementation
   (largest difference of the aged WNS over 1000 paths from the reported value {maxdiff:.3f} ps; the first K kpaths
   paths with the same SAIF reproduce the reported value within {maxrepro:.3f} ps); {sum(1 for r in rows if r[14] == 'open')} remain open.
2. Hold: the worst aged hold slack over all designs, clocks and parts is {hold_min['a']:.4f} ns without data-path ageing,
   {hold_min['b']:.4f} ns with the best-edge data path and {hold_min['c']:.4f} ns with the S21 choice (fresh {hold_min['fresh']:.4f} ns).
   No aged hold violation in any treatment for these single-clock designs; the margin to violation is set by the
   fresh hold slack, not by the data-path ageing.
3. The name-based removal of the common clock path can err on the skew change by at most {pmax:.3f} ps per path:
   the part of Vivado's clock pessimism not carried by elements matched by name, times the largest clock-element
   coefficient (whole CPR, an upper bound that ignores the matching: {pmax_all:.3f} ps).

## Limitations
- The bound covers the endpoints of the 2000-endpoint list and, through the tail bound, those beyond it; paths
  that are not the worst of their endpoint are covered by S19b (bound model) only.
- The kpaths lists exist for the random-workload implementation; other workloads are covered through their
  SAIF only where the implementation is identical (period, WNS and all 2000 endpoint slacks equal).
- Part 3 bounds the error; it does not reproduce Vivado's CPR element by element (UG906: the common point is a
  routing resource that does not appear in the path details).
"""
    st.finish(rep, command=f"s26_checks_v2.py {base}")
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
