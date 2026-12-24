"""Study S41: element model with the transition edge followed through every path (plan item V5).

    python3 scripts/s41_edge_resolved.py <runs folder>

Model v2 ages every element with the worse of its two edges. Along a real path one transition travels: at every net it is
either rising or falling, and the edge that a static level degrades is not the edge that the opposite level degrades. S34 showed
that Vivado's rise and fall lists have the same delays, so the difference lies in the ageing only.
Per-edge drift (same sources, same normaliser as D in S15): 28 nm Coutet Fig. 105 at 1.10 V, 12,000 h (S13 fig105_edges.csv,
interpolated in the duty); 16 nm Sobas & Marc MR 2023 Eqs. (7)-(10) (edges16 of S15; the improving edge is negative). The edge is that at the
output net of the element, as in the ring oscillators of the sources, where all stages hold the same level.
Edges through a cell: a LUT arc is positive, negative or both according to its INIT string (deep_luts.csv; every value of the other
inputs is allowed); MUXF I -> O positive; every other arc and the launching clock edge -> Q both. Carry arcs are also taken as both: CI -> CO is
positive in logic, but Vivado's reports show either edge there. For every path the
largest ageing over all allowed edge sequences is taken (two-state dynamic programme), so nothing is assumed about which edge occurs.
Quasi-static rule, frequency factor, unmatched nets (largest value per edge) and LUT pin split as in S15.
"""
from __future__ import annotations

import csv
import re
import statistics as S
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))
import s26_checks_v2 as S26  # noqa: E402
import s35_nworst_ageing as S35  # noqa: E402
import s39_workloads as S39  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

M, AG, A, R = S26.M, S26.AG, S26.A, S26.R
S13F, S35M, S39M = S26.S13F, S35.ROOT / "studies" / "S35_nworst_ageing" / "margins.csv", ROOT / "studies" / "S39_workloads" / "margins.csv"
POS, NEG, BOTH = ((0, 0), (1, 1)), ((0, 1), (1, 0)), ((0, 0), (1, 1), (0, 1), (1, 0))      # (edge in, edge out); 0 rise, 1 fall
EDGE_LINE = re.compile(r"\)\s+(-?[0-9.]+)\s+(-?[0-9.]+)\s+([rf])\s+(\S+)")


def edge_tables():
    """{family: (duty grid, rise / norm, fall / norm)}"""
    e = defaultdict(dict)
    for r in csv.DictReader(open(S13F, encoding="utf-8")):
        if r["VCCINT_V"] == "1.10" and r["t_h"] == "12000" and r["drift_ps"]:
            e[r["edge"]][float(r["duty"])] = float(r["drift_ps"])
    x = sorted(set(e["rise"]) & set(e["fall"]))
    norm = max((e["rise"][d] + e["fall"][d]) / 2 for d in (0.0, 1.0))
    t28 = (np.array(x), np.array([e["rise"][d] / norm for d in x]), np.array([e["fall"][d] / norm for d in x]))
    ev = M.P["f16"]["evaluate"]
    fr = [M.edges16(a, ev["Tj_C"] + 273.15, ev["V"], ev["years"] * 8766.0) for a in M.GRID]
    n16 = max(sum(fr[0]) / 2, sum(fr[-1]) / 2)
    return {"7s": t28, "usp": (M.GRID, np.array([r / n16 for _, r in fr]), np.array([f / n16 for f, _ in fr]))}


@lru_cache(maxsize=None)
def lut_arc(init: str, pin: int):
    """Edge pairs of LUT input `pin` (0-based) from the INIT string ("64'hEA..."; bit index = sum of I_k << k)."""
    n, v = init.split("'h")
    bits, v = int(n), int(v, 16)
    up = down = False
    for i in range(bits):
        if not i >> pin & 1:
            a, b = v >> i & 1, v >> (i | 1 << pin) & 1
            up |= b > a
            down |= a > b
    return POS if up and not down else NEG if down and not up else BOTH


def arc(e, inits):
    p = e.get("in_pin")
    if not p:
        return BOTH
    cell, i = p.rsplit("/", 1)
    if e["ref"].startswith("LUT"):
        return lut_arc(inits[cell], int(i[1:])) if cell in inits and re.fullmatch(r"I\d", i) else BOTH
    if e["ref"].startswith("MUXF") and re.fullmatch(r"I\d", i):
        return POS
    return BOTH


def path_ageing(els, w, coef, fam, pins, inits):
    """Largest ageing over the allowed edge sequences. w(net name, edge) -> D_edge x F."""
    aL, aR = coef
    cost = None                                                        # [cost ending in a rise, in a fall] at the current net
    for i, e in enumerate(els):
        if e["kind"] == "net":
            nxt = els[i + 1] if i + 1 < len(els) else None
            pin = 0.0
            if fam == "7s" and nxt and nxt["kind"] == "cell" and nxt["ref"].startswith("LUT"):
                pin = min(AG.PIN_7S_SLOW.get(pins.get(nxt.get("in_pin") or "", "?"), 0.0), e["delay"])
            k = A._norm(e["net"])
            cost = cost or [0.0, 0.0]
            cost = [cost[p] + w(k, p) * (aR * (e["delay"] - pin) + aL * pin) for p in (0, 1)]
        else:
            nx = next((x for x in els[i + 1:] if x["kind"] == "net"), None)
            k = A._norm(nx["net"]) if nx else None
            own = [aL * w(k, p) * e["delay"] for p in (0, 1)]
            if cost is None:
                cost = own
            else:
                cost = [max((cost[a] for a, b in arc(e, inits) if b == p), default=float("-inf")) + own[p] for p in (0, 1)]
    return max(cost)


def check_edges(txt, inits):
    """Edges printed by Vivado against the allowed pairs: (arcs with one allowed pair per input edge, disagreements)."""
    n = bad = 0
    prev, pin = None, None
    for line in R.unwrap(txt).splitlines():
        m, c = EDGE_LINE.search(line), R.CELL.search(line)
        if c and m:
            e = dict(ref=c.group(1), in_pin=pin, out_pin=m.group(4))
            q = 0 if m.group(3) == "r" else 1
            if pin and prev is not None:
                a = arc(e, inits)
                if len(a) == 2:
                    n += 1
                    bad += (prev, q) not in a
            pin = None
            continue
        t = line.split()
        if 2 <= len(t) <= 3 and t[-2] in ("r", "f") and "(" not in line:
            pin, prev = t[-1], 0 if t[-2] == "r" else 1
    return n, bad


def job(a):
    run, label, paths, pins, inits, alias, saifs = a
    base, impl, part = label.split(".")
    fam = AG.family(part)
    c = S26.cfg_v2()[fam]
    x, rise, fall = edge_tables()[fam]
    tab = (rise, fall)
    top = [float(max(t)) for t in tab]
    fmax = float(np.max(M.FREQ28_R[M.FREQ28_F <= 50e6])) if fam == "7s" else 1.0
    coef = (c["aL"], c["r"] * c["aL"])
    reps, n, bad = [], 0, 0
    for idx, txt in R.split_reports((run / "reports" / f"deep_nworst_{label}.txt").read_text(encoding="utf-8")):
        els = AG.elements(txt)
        if els and idx in paths:
            reps.append((paths[idx][0], paths[idx][1], els))
            if idx < 200:
                n_, b_ = check_edges(txt, inits)
                n, bad = n + n_, bad + b_
    wns, req = min(r[0] for r in reps), max(r[1] for r in reps)
    out = []
    for wl, f in saifs:
        if wl == "bound":
            w = lambda k, p: top[p] * fmax                              # noqa: B023
            worst = lambda els: M.ageing_v2(els, {}, {}, pins, fam, *c["bound"], c["g"], c["f_ro"], c["r"])[0]
        else:
            sp, rt = S39.read_saif(f, base)
            S39.add_aliases(sp, rt, alias)

            def w(k, p, sp=sp, rt=rt, memo={}):                         # noqa: B006
                if (id(sp), k, p) not in memo:
                    v = sp.get(k)
                    ff = c["act"][1](rt.get(k), v)
                    if v is None:
                        d = top[p]
                    else:
                        v = 0.0 if v <= A.SP_STATIC else 1.0 if v >= 1 - A.SP_STATIC else v
                        d = float(np.interp(v, x, tab[p]))
                    memo[(id(sp), k, p)] = d * ff
                return memo[(id(sp), k, p)]
            worst = lambda els, sp=sp, rt=rt: M.ageing_v2(els, sp, rt, pins, fam, *c["act"], c["g"], c["f_ro"], c["r"])[0]
        e_ = min(s - path_ageing(els, w, coef, fam, pins, inits) for s, _, els in reps)
        w_ = min(s - worst(els) for s, _, els in reps)
        pc = lambda v: round(100 * (wns - v) / (req - wns), 3)
        out.append([part, base, impl, wl, pc(w_), pc(e_), round(pc(e_) - pc(w_), 3)])
    return out, n, bad


def main(argv=None) -> int:
    argv = argv or sys.argv
    base = Path(argv[1])
    st = Study("S41", "edge_resolved", "Element model with the transition edge followed through the path",
               "How much of the margin of model v2 comes from ageing every element with its worse edge, instead of the edge that the "
               "transition actually has there?")
    st.use(Path(__file__), HERE / "s39_workloads.py", HERE / "s35_nworst_ageing.py", HERE / "s26_checks_v2.py", HERE / "s15_element_model_v2.py",
           S13F, S35M, ROOT / "params" / "element_model_v2.yaml")
    st.cite("Coutet thesis 2020 Fig. 105 (via S13); Sobas & Marc, Microelectron. Reliab. 150 (2023) 115065, Eqs. (7)-(10); "
            "studies S15, S34 (equal rise and fall delays), S35, S39; plan item V5")
    jobs = {}
    for part in (S39.P7, S39.PU):
        for name in (S39.DEEP[part], S39.DEEP_PICO[part]):
            run = base / name
            paths, pins = S35.load(run)
            st.use(run / "deep_paths.csv", run / "deep_luts.csv")
            inits = defaultdict(dict)
            for r in csv.DictReader(open(run / "deep_luts.csv", encoding="utf-8")):
                inits[r["impl"]][r["cell"]] = r["init"]
            alias = defaultdict(dict)
            if name == S39.DEEP_PICO[part]:
                st.use(run / "deep_nets.csv")
                for r in csv.DictReader(open(run / "deep_nets.csv", encoding="utf-8")):
                    if r["impl"].startswith("picorv32"):
                        alias[r["impl"]][A._norm(r["net"])] = [A._norm(v) for v in [*r["segments"].split("|"), r["parent"]] if v]
            for k in paths:
                b, i, p = k.split(".")
                wls = [("bound", None), ("random", run / f"sim_{b}.{i}.random.{p}" / "activity.saif")]
                if b in ("serv", "xgmii_tx"):
                    wls.append(("idle", run / f"sim_{b}.{i}.idle.{p}" / "activity.saif"))
                jobs[k] = (run, k, paths[k], pins[k], inits[k], alias[k], wls)
    for run, k, *_, wls in jobs.values():
        st.use(run / "reports" / f"deep_nworst_{k}.txt", *[f for _, f in wls if f])
    with ProcessPoolExecutor(2) as ex:
        outs = list(ex.map(job, [jobs[k] for k in sorted(jobs)]))
    rows = [r for o, _, _ in outs for r in o]
    n, bad = sum(o[1] for o in outs), sum(o[2] for o in outs)
    ref = {(r["part"], r["design"], r["impl"], "random" if r["case"] == "activity" else "bound"): float(r["margin_all_paths_pct"])
           for r in csv.DictReader(open(S35M, encoding="utf-8"))}
    dev = max(abs(r[4] - ref[tuple(r[:4])]) for r in rows if tuple(r[:4]) in ref and not (r[1] == "picorv32" and r[3] == "random"))
    H = ["part", "design", "impl", "case", "margin_worst_edge_pct", "margin_edge_resolved_pct", "difference_pp"]
    st.write_csv("margins.csv", H, rows)
    summ, per = [], []
    for part in (S39.P7, S39.PU):
        for wl in ("bound", "random", "idle"):
            rr = [r for r in rows if r[0] == part and r[3] == wl]
            summ.append([part, wl, len(rr), round(S.median(r[4] for r in rr), 3), round(S.median(r[5] for r in rr), 3), min(r[5] for r in rr),
                         max(r[5] for r in rr), round(S.median(r[6] for r in rr), 3), min(r[6] for r in rr), max(r[6] for r in rr),
                         round(S.median(100 * r[6] / r[4] for r in rr), 1)])
        for d in sorted({r[1] for r in rows}):
            for wl in ("bound", "random", "idle"):
                rr = [r for r in rows if r[0] == part and r[1] == d and r[3] == wl]
                if rr:
                    per.append([part, d, wl, len(rr), round(S.median(r[4] for r in rr), 3), round(S.median(r[5] for r in rr), 3)])
    HS = ["part", "case", "implementations", "median_worst_edge_pct", "median_edge_resolved_pct", "min_edge_resolved_pct", "max_edge_resolved_pct",
          "median_difference_pp", "min_difference_pp", "max_difference_pp", "median_relative_difference_pct"]
    HP = ["part", "design", "case", "implementations", "median_worst_edge_pct", "median_edge_resolved_pct"]
    st.write_csv("summary.csv", HS, summ)
    st.write_csv("per_design.csv", HP, per)
    T = edge_tables()
    st.write_csv("edge_factors.csv", ["family", "duty", "D_rise", "D_fall"], [[f, round(float(a), 3), round(float(b), 4), round(float(d), 4)] for f in T for a, b, d in zip(*T[f], strict=True)])

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)

    rep = f"""## Result

{md(HS, summ)}

Margins: (WNS - aged WNS) / critical delay in %, all listed paths. idle: serv and xgmii_tx only. bound: every element at the duty that is worst
for its edge.

## Per design (medians)

{md(HP, per)}

## Checks

- worst_edge reproduces S35 within {dev:.4f} pp (picorv32 random uses the net aliases of S39).
- Edges printed by Vivado against the edge rule of this study: {n} arcs of the 200 worst paths per implementation with a fixed polarity,
  {bad} disagreements.

## Limits

- One RO type per node; at 28 nm the per-edge data are at 1.10 V and 115 degC, at 16 nm they are the published model, whose improving edge
  (negative drift) rests on 2,000-4,000 h data.
- The edge of an element is taken at its output net; the stress level is that of the same net.
- Edge data exist for LUT stages with their routing, not for carry, RAM or flip-flop arcs.
"""
    st.finish(rep, command="python3 scripts/s41_edge_resolved.py <runs>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
