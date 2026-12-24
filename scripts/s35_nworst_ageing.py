"""Study S35: element model v2 applied to every path of the deep nworst lists (closes the open cases of S34).

    python3 scripts/s35_nworst_ageing.py <activity_deep run> [<activity_deep run> ...]

S29 ages one path per endpoint for the 100 worst endpoints. The deep runs report the 2000 worst setup paths with
up to 10 paths per endpoint (get_timing_paths -max_paths 2000 -nworst 10) in full. Here every reported path is
aged with the same element model and rules (S15 v2, functions of scripts/s15_element_model_v2.py): net activity
from the post-route SAIF of the 'random' workload of the same run, LUT input pin from deep_luts.csv. No bound and
no estimate enters the margin; the Lorenz bound is used only to state what the list itself cannot contain:
  tail       an endpoint absent from the list has fresh slack >= the last entry;
  saturated  an endpoint with 10 listed paths may have further paths with slack >= its 10th.
Paths of saturated endpoints that recombine reported arcs are covered by a block-based longest-path pass over the
graph of all reported arcs (graph_wns).
If the bound of the tail and of every saturated endpoint is not below the new aged WNS, the margin is complete.
Runs given later replace the (design, part) pairs of earlier runs.
"""
from __future__ import annotations

import csv
import statistics as S
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))
import s26_checks_v2 as S26  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

M, AG, A, R = S26.M, S26.AG, S26.A, S26.R
S29 = ROOT / "studies" / "S29_idle_spread_tightb" / "implementations.csv"
WL, NW, NREP = "random", 10, 100


def graph_wns(paths_els, sps, rts, pins, fam, c, case):
    """Aged and fresh WNS over ALL paths of the graph spanned by the reported paths (block-based longest path).

    Node = driver pin (cell output); edge = net + cell between two driver pins, or the last net into an endpoint.
    The ageing of an element depends only on the element itself and its next net / cell, so it is a property of the
    edge. The part of the slack outside the data path (requirement, skew, setup, uncertainty) is slack + data
    delay of a reported path; for an endpoint with several sources the smallest value is used (pessimistic)."""
    preds, start, ends, k_ep = defaultdict(dict), {}, defaultdict(dict), {}
    for els, s, ep in paths_els:
        total = sum(e["delay"] for e in els)
        k_ep[ep] = min(k_ep.get(ep, float("inf")), s + total)
        prev, seg = None, []
        for i, e in enumerate(els):
            seg.append(i)
            if e["kind"] == "cell":
                key = (prev, e.get("in_pin"))
                node = e["out_pin"]
                store = start if prev is None else preds[node]
                kk = node if prev is None else key
                if kk not in store:
                    d = sum(els[j]["delay"] for j in seg)
                    a = M.ageing_v2(els[seg[0]:], sps, rts, pins, fam, *c[case], c["g"], c["f_ro"], c["r"])[0] \
                        - M.ageing_v2(els[i + 1:], sps, rts, pins, fam, *c[case], c["g"], c["f_ro"], c["r"])[0]
                    store[kk] = (d, a)
                prev, seg = node, []
        if prev not in ends[ep]:
            tail = els[seg[0]:] if seg else []
            ends[ep][prev] = (sum(e["delay"] for e in tail),
                              M.ageing_v2(tail, sps, rts, pins, fam, *c[case], c["g"], c["f_ro"], c["r"])[0] if tail else 0.0)
    out = []
    for aged in (0, 1):
        memo = {}

        def arr(n):
            if n not in memo:
                v = [d + aged * a for d, a in [start[n]]] if n in start else []
                v += [arr(p) + d + aged * a for (p, _), (d, a) in preds[n].items()]
                memo[n] = max(v)
            return memo[n]
        out.append(min(k_ep[ep] - max(arr(n) + d + aged * a for n, (d, a) in q.items()) for ep, q in ends.items()))
    return out


def one_impl(job):
    run, label, paths, pins = job
    base, impl, part = label.split(".")
    c = S26.cfg_v2()[AG.family(part)]
    fam = AG.family(part)
    rep = run / "reports" / f"deep_nworst_{label}.txt"
    saif = run / f"sim_{base}.{impl}.{WL}.{part}" / "activity.saif"
    if not rep.exists() or not saif.exists():
        return dict(label=label, missing=str(rep if not rep.exists() else saif))
    nets, dur = A.parse_saif(saif, strip=f"{A._tb_module(base)}/dut")
    sps, rts = {}, {}
    for n, (t0, t1, tc) in nets.items():
        if t0 + t1 > 0:
            sps[n] = t1 / (t0 + t1)
            rts[n] = tc / dur / 1e6
    res, nm, na, pe = [], 0, 0, []
    for idx, txt in R.split_reports(rep.read_text(encoding="utf-8")):
        els = AG.elements(txt)
        if not els or idx not in paths:
            continue
        s, req, sk, ep = paths[idx]
        t, m_, a_ = M.ageing_v2(els, sps, rts, pins, fam, *c["act"], c["g"], c["f_ro"], c["r"])
        b, _, _ = M.ageing_v2(els, sps, rts, pins, fam, *c["bound"], c["g"], c["f_ro"], c["r"])
        nm, na = nm + m_, na + a_
        res.append((idx, s, req, sk, ep, t, b))
        pe.append((els, s, ep))
    graph = {"activity": graph_wns(pe, sps, rts, pins, fam, c, "act"), "bound": graph_wns(pe, sps, rts, pins, fam, c, "bound")}
    return dict(label=label, res=res, graph=graph, matched=nm / na if na else float("nan"), amax=c["amax"], listed=len(paths))


def load(run: Path):
    paths, pins = defaultdict(dict), defaultdict(dict)
    for r in csv.DictReader(open(run / "deep_paths.csv", encoding="utf-8")):
        if r["set"] == "nworst":
            paths[r["impl"]][int(r["path_index"])] = (float(r["slack_ns"]), float(r["requirement_ns"]), float(r["skew_ns"]), r["endpoint"])
    for r in csv.DictReader(open(run / "deep_luts.csv", encoding="utf-8")):
        for x in r["inputs"].split("|"):
            pin, _, rest = x.partition("=")
            pins[r["impl"]][f"{r['cell']}/{pin}"] = rest.rsplit("/", 1)[-1]
    return paths, pins


def evaluate(o, case):
    """Aged WNS over all listed paths and over the S29 selection (first path of the 100 worst endpoints)."""
    k = 5 if case == "activity" else 6
    res = sorted(o["res"])
    first, n = {}, defaultdict(int)
    last = {}
    for x in res:
        n[x[4]] += 1
        last[x[4]] = x
        if x[4] not in first:
            first[x[4]] = x
    top = sorted(first.values(), key=lambda x: x[1])[:NREP]
    wns = min(x[1] for x in res)
    w_all = min(res, key=lambda x: x[1] - x[k])
    W = w_all[1] - w_all[k]
    W100 = min(x[1] - x[k] for x in top)
    a, req = o["amax"], max(x[2] for x in res)
    sk = max(max(x[3] for x in res), 0.0)
    lim = lambda s: s - a * (req + sk - s)
    full = o["listed"] >= 2000
    low = min([lim(last[e][1]) for e in n if n[e] >= NW] + ([lim(res[-1][1])] if full else []), default=float("inf"))
    return dict(wns=wns, W=W, W100=W100, idx=w_all[0], second=int(first[w_all[4]] is not w_all), outside=int(w_all[4] not in {x[4] for x in top}),
                endpoints=len(first), saturated=sum(v >= NW for v in n.values()), low=low, req=req)


def main(argv=None) -> int:
    argv = argv or sys.argv
    runs = [Path(a) for a in argv[1:]]
    st = Study("S35", "nworst_ageing", "Element-model ageing of all deep nworst paths",
               "Does the end-of-life margin of S29 change when up to 10 paths per endpoint (2000 paths per "
               "implementation) are aged with the element model instead of one path for each of 100 endpoints?")
    st.use(Path(__file__), HERE / "s15_element_model_v2.py", HERE / "s26_checks_v2.py", S29)
    st.cite("Studies S15 (element model v2), S29 (margins), S34 (open cases); Lorenz et al., ICCAD 2010 (bound)")
    m29 = {(r["part"], r["design"], r["impl"]): r for r in csv.DictReader(open(S29, encoding="utf-8")) if r["workload"] == WL}
    jobs = {}
    for run in runs:
        st.use(run / "deep_paths.csv", run / "deep_luts.csv")
        paths, pins = load(run)
        new = {(k.split(".")[0], k.split(".")[2]) for k in paths}
        for k in [k for k in jobs if (k.split(".")[0], k.split(".")[2]) in new]:
            del jobs[k]
        for k in paths:
            jobs[k] = (run, k, paths[k], pins[k])
    for run, k, _, _ in jobs.values():
        b, i, p = k.split(".")
        st.use(run / "reports" / f"deep_nworst_{k}.txt", run / f"sim_{b}.{i}.{WL}.{p}" / "activity.saif")
    with ProcessPoolExecutor(2) as ex:
        outs = list(ex.map(one_impl, [jobs[k] for k in sorted(jobs)]))
    rows, missing = [], [[o["label"], o["missing"]] for o in outs if "missing" in o]
    for o in outs:
        if "missing" in o:
            continue
        base, impl, part = o["label"].split(".")
        m = m29.get((part, base, impl))
        for case in ("bound", "activity"):
            e = evaluate(o, case)
            crit = e["req"] - e["wns"]
            same = m is not None and abs(float(m["period_ns"]) - e["req"]) < 1e-3 and abs(float(m["wns_ns"]) - e["wns"]) < 2e-3
            m0 = float(m[f"{case}_pct_crit"]) if same else ""
            m100, mall = 100 * (e["wns"] - e["W100"]) / crit, 100 * (e["wns"] - e["W"]) / crit
            g0, g1 = o["graph"][case]
            mg = 100 * (e["wns"] - min(g1, e["W"])) / crit
            rows.append([part, base, impl, case, e["req"], round(e["wns"], 4), len(o["res"]), e["endpoints"], e["saturated"],
                         round(o["matched"], 4), m0, round(m100, 3), round(mall, 3), round(mall - m100, 3),
                         round(mall - m0, 3) if same else "", e["idx"], e["second"], e["outside"],
                         round(max(0.0, 100 * (e["W"] - e["low"]) / crit), 3), "complete" if e["low"] >= e["W"] else "open",
                         round(1000 * (g0 - e["wns"]), 2), round(mg, 3), round(mg - mall, 3),
                         round(max(0.0, 100 * (g0 - g1) / crit - mall), 3)])
    H = ["part", "design", "impl", "case", "period_ns", "wns_ns", "paths_aged", "endpoints", "saturated_endpoints",
         "saif_matched_share", "s29_margin_pct", "margin_100_endpoints_pct", "margin_all_paths_pct", "increase_vs_100_pp",
         "difference_to_s29_pp", "worst_aged_path_index", "worst_is_not_first_path_of_endpoint",
         "worst_endpoint_outside_100", "remaining_bound_pp", "status", "graph_fresh_wns_error_ps", "margin_graph_pct", "graph_minus_all_pp", "graph_minus_all_net_of_fresh_error_pp"]
    st.write_csv("margins.csv", H, rows)
    st.write_csv("missing.csv", ["impl", "file"], missing)
    summ = []
    for part in sorted({r[0] for r in rows}):
        for case in ("bound", "activity"):
            rr = [r for r in rows if r[0] == part and r[3] == case]
            d = [r[14] for r in rr if r[14] != ""]
            summ.append([part, case, len(rr), round(S.median(r[11] for r in rr), 3), round(S.median(r[12] for r in rr), 3),
                         sum(r[13] > 0 for r in rr), max(r[13] for r in rr), len(d), round(min(d), 3) if d else "", round(max(d), 3) if d else "",
                         sum(r[19] == "complete" for r in rr), sum(r[19] == "open" for r in rr), max(r[18] for r in rr),
                         max(abs(r[20]) for r in rr), round(S.median(r[21] for r in rr), 3), sum(r[22] > 0.0005 for r in rr), max(r[22] for r in rr),
                         max(r[23] for r in rr)])
    HS = ["part", "case", "implementations", "median_margin_100_pct", "median_margin_all_pct", "implementations_increased",
          "largest_increase_pp", "compared_with_s29", "min_difference_to_s29_pp", "max_difference_to_s29_pp", "complete", "open",
          "largest_remaining_bound_pp", "largest_graph_fresh_wns_error_ps", "median_margin_graph_pct",
          "implementations_increased_by_graph", "largest_graph_increase_pp",
          "largest_graph_increase_net_of_fresh_error_pp"]
    st.write_csv("summary.csv", HS, summ)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)

    ch = sorted([r for r in rows if r[13] > 0 or r[22] > 0.0005], key=lambda r: -(r[13] + r[22]))
    rep = f"""## Result

{md(HS, summ)}

Margins are (WNS - aged WNS) / critical delay in %. 'margin_100' ages the worst path of each of the 100 worst
endpoints in the list (the S29 selection, recomputed here from the same reports); 'margin_all' ages every listed
path. 'complete' = neither the tail of the list nor an 11th path of a saturated endpoint can lie below the aged
WNS (Lorenz bound, largest duty); 'open' = cannot be excluded by that bound, with the largest amount given.

'margin_graph' is the largest margin over every path that can be formed from the reported arcs (block-based longest
path with aged arc delays), i.e. also over combinations that are not in the list. Check of the graph: with fresh
delays it must return the reported WNS; the largest deviation is given in ps (report_timing prints 1 ps steps). The last column takes the ageing of the graph relative to its own fresh WNS, which removes that
deviation from the margin.
Not covered by it: a path through an arc that occurs in none of the 2000 paths.

Missing implementations: {len(missing)} (missing.csv).

## Implementations whose margin increases

{md(H, ch) if ch else "None."}
"""
    st.finish(rep, command="python3 scripts/s35_nworst_ageing.py " + " ".join(f"<{r.name}>" for r in runs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
