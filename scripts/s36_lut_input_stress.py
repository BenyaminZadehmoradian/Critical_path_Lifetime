"""Study S36: which signal stresses a LUT? Input-pin duties of every LUT on the deep nworst paths (plan item V6).

    python3 scripts/s36_lut_input_stress.py <activity_deep run> [<activity_deep run> ...]

Model v2 (S15) gives a cell the duty of its output net. The transistors behind the LUT input pins see the input
nets. No published 28/16 nm FPGA data separate the two, so this study does not choose: it recomputes the margin
of every implementation with each possible assignment. Everything else is as in S35 (same paths, same SAIF).
  output      S15 / S35: duty of the output net
  path_input  duty of the net on the input pin through which the path enters
  best_pin    smallest w = D x F over the output net and all input nets of the LUT
  worst_pin   largest w over the output net and all input nets of the LUT (S25 variant e, there on 6 designs)
Only LUT cell delays change; nets, flip-flops, carry and RAM cells keep the S15 rule. deep_luts.csv gives the net
on every LUT input pin (Vivado get_nets -of_objects <pin>), the SAIF of the 'random' workload its duty and rate.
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
import s35_nworst_ageing as S35  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

M, AG, A, R = S26.M, S26.AG, S26.A, S26.R
S35M = ROOT / "studies" / "S35_nworst_ageing" / "margins.csv"
WL = S35.WL
VAR = ("output", "path_input", "best_pin", "worst_pin")


def load_luts(run: Path):
    out = defaultdict(dict)
    for r in csv.DictReader(open(run / "deep_luts.csv", encoding="utf-8")):
        out[r["impl"]][r["cell"]] = {x.partition("=")[0]: A._norm(x.partition("=")[2].rsplit("@", 1)[0])
                                     for x in r["inputs"].split("|")}
    return out


def lut_terms(els, sps, rts, luts, w, aL, cnt=None):
    """Change of the path ageing against the output rule, per variant, summed over the LUT cells of the path."""
    d = dict.fromkeys(VAR, 0.0)
    for i, e in enumerate(els):
        if e["kind"] != "cell" or not e["ref"].startswith("LUT") or not e.get("in_pin"):
            continue
        cell, pin = e["in_pin"].rsplit("/", 1)
        nxt = next((x for x in els[i + 1:] if x["kind"] == "net"), None)
        ko = A._norm(nxt["net"]) if nxt else None
        w0 = w(sps.get(ko), rts.get(ko))
        pins = luts.get(cell, {})
        ws = {p: w(sps[n], rts[n]) for p, n in pins.items() if n in sps}
        if cnt is not None:
            cnt["pins"] += len(pins)
            cnt["pins_saif"] += len(ws)
            cnt["cells"] += 1
            cnt["cells_found"] += bool(pins)
        val = dict(output=w0, path_input=ws.get(pin, w0), best_pin=min([w0, *ws.values()]), worst_pin=max([w0, *ws.values()]))
        for v in VAR:
            d[v] += aL * e["delay"] * (val[v] - w0)
    return d


def one_impl(job):
    run, label, paths, pins, luts = job
    base, impl, part = label.split(".")
    fam = AG.family(part)
    c = S26.cfg_v2()[fam]
    dfun, ffun = c["act"]
    w = lambda v, f: dfun(v) * ffun(f, v)
    nets, dur = A.parse_saif(run / f"sim_{base}.{impl}.{WL}.{part}" / "activity.saif", strip=f"{A._tb_module(base)}/dut")
    sps = {n: t1 / (t0 + t1) for n, (t0, t1, _) in nets.items() if t0 + t1 > 0}
    rts = {n: nets[n][2] / dur / 1e6 for n in sps}
    cnt = defaultdict(int)
    aged = {v: float("inf") for v in VAR}
    idx_w = {}
    wns = req = None
    lut_share = 0.0
    stat = defaultdict(int)
    for idx, txt in R.split_reports((run / "reports" / f"deep_nworst_{label}.txt").read_text(encoding="utf-8")):
        els = AG.elements(txt)
        if not els or idx not in paths:
            continue
        s = paths[idx][0]
        t = M.ageing_v2(els, sps, rts, pins, fam, dfun, ffun, c["g"], c["f_ro"], c["r"])[0]
        d = lut_terms(els, sps, rts, luts, w, c["aL"], cnt)
        wns = s if wns is None else min(wns, s)
        req = paths[idx][1] if req is None else max(req, paths[idx][1])
        for v in VAR:
            if s - t - d[v] < aged[v]:
                aged[v], idx_w[v] = s - t - d[v], idx
                if v == "output":
                    lut_share = sum(e["delay"] for e in els if e["kind"] == "cell" and e["ref"].startswith("LUT")) / sum(e["delay"] for e in els)
                    stat = defaultdict(int)
                    for i, e in enumerate(els):
                        if e["kind"] != "cell" or not e["ref"].startswith("LUT") or not e.get("in_pin"):
                            continue
                        nxt = next((x for x in els[i + 1:] if x["kind"] == "net"), None)
                        so = sps.get(A._norm(nxt["net"])) if nxt else None
                        st_ = lambda q: q is not None and (q <= A.SP_STATIC or q >= 1 - A.SP_STATIC)
                        stat["luts"] += 1
                        stat["out_static"] += st_(so)
                        stat["in_static"] += any(st_(sps.get(n)) for n in luts.get(e["in_pin"].rsplit("/", 1)[0], {}).values())
    return dict(label=label, wns=wns, req=req, aged=aged, idx=idx_w, cnt=dict(cnt), lut_share=lut_share, stat=dict(stat))


def main(argv=None) -> int:
    argv = argv or sys.argv
    runs = [Path(a) for a in argv[1:]]
    st = Study("S36", "lut_input_stress", "Margin with the LUT stressed by its input nets instead of its output net",
               "How much does the activity margin of the 112 deep implementations depend on which signal (output net, "
               "path input, any input pin) sets the duty of a LUT?")
    st.use(Path(__file__), HERE / "s35_nworst_ageing.py", HERE / "s15_element_model_v2.py", HERE / "s26_checks_v2.py", S35M)
    st.cite("Studies S15 (element model v2), S25 (variant e, worst pin), S35 (same paths, output rule); "
            "docs/review_2026-11-18/SIMULATION_PLAN.md item V6")
    jobs = {}
    for run in runs:
        st.use(run / "deep_paths.csv", run / "deep_luts.csv")
        paths, pins = S35.load(run)
        luts = load_luts(run)
        new = {(k.split(".")[0], k.split(".")[2]) for k in paths}
        for k in [k for k in jobs if (k.split(".")[0], k.split(".")[2]) in new]:
            del jobs[k]
        for k in paths:
            jobs[k] = (run, k, paths[k], pins[k], luts[k])
    for run, k, *_ in jobs.values():
        b, i, p = k.split(".")
        st.use(run / "reports" / f"deep_nworst_{k}.txt", run / f"sim_{b}.{i}.{WL}.{p}" / "activity.saif")
    with ProcessPoolExecutor(2) as ex:
        outs = list(ex.map(one_impl, [jobs[k] for k in sorted(jobs)]))
    ref = {(r["part"], r["design"], r["impl"]): float(r["margin_all_paths_pct"]) for r in csv.DictReader(open(S35M, encoding="utf-8"))
           if r["case"] == "activity"}
    rows, dev = [], 0.0
    for o in outs:
        base, impl, part = o["label"].split(".")
        crit = o["req"] - o["wns"]
        m = {v: 100 * (o["wns"] - o["aged"][v]) / crit for v in VAR}
        dev = max(dev, abs(m["output"] - ref[(part, base, impl)]))
        s, n = o["stat"], o["cnt"]
        rows.append([part, base, impl, *[round(m[v], 3) for v in VAR], *[round(m[v] - m["output"], 3) for v in VAR[1:]],
                     int(o["idx"]["worst_pin"] != o["idx"]["output"]), round(o["lut_share"], 3), s.get("luts", 0), s.get("out_static", 0),
                     s.get("in_static", 0), round(n["cells_found"] / n["cells"], 4), round(n["pins_saif"] / n["pins"], 4)])
    H = ["part", "design", "impl", *[f"margin_{v}_pct" for v in VAR], *[f"{v}_minus_output_pp" for v in VAR[1:]],
         "worst_path_changes_with_worst_pin", "lut_delay_share_of_worst_path", "luts_on_worst_path", "luts_with_quasi_static_output",
         "luts_with_a_quasi_static_input", "lut_cells_found", "input_pins_with_saif"]
    st.write_csv("margins.csv", H, rows)
    summ, per = [], []
    for part in sorted({r[0] for r in rows}):
        rp = [r for r in rows if r[0] == part]
        for j, v in enumerate(VAR):
            x = [r[3 + j] for r in rp]
            dd = [r[3 + j] - r[3] for r in rp]
            rel = [100 * (r[3 + j] / r[3] - 1) for r in rp]
            summ.append([part, v, len(x), round(S.median(x), 3), min(x), max(x), round(S.median(dd), 3), round(min(dd), 3), round(max(dd), 3),
                         round(S.median(rel), 1), round(min(rel), 1), round(max(rel), 1)])
        for d in sorted({r[1] for r in rp}):
            rr = [r for r in rp if r[1] == d]
            per.append([part, d, len(rr), *[round(S.median(r[3 + j] for r in rr), 3) for j in range(len(VAR))],
                        round(max(r[9] for r in rr), 3), round(S.median(r[11] for r in rr), 3)])
    HS = ["part", "lut_duty_from", "implementations", "median_margin_pct", "min_pct", "max_pct", "median_change_pp", "min_change_pp",
          "max_change_pp", "median_change_rel_pct", "min_change_rel_pct", "max_change_rel_pct"]
    HP = ["part", "design", "implementations", *[f"median_{v}_pct" for v in VAR], "largest_worst_pin_change_pp", "median_lut_delay_share"]
    st.write_csv("summary.csv", HS, summ)
    st.write_csv("per_design.csv", HP, per)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)

    rep = f"""## Result

{md(HS, summ)}

Margins are (WNS - aged WNS) / critical delay in %, activity case, workload random. best_pin and worst_pin bracket every
assignment of the LUT duty to one of the signals at its pins. They do not bracket a duty that occurs only on nodes
inside the LUT: the internal multiplexer is not documented at transistor level by the vendor, so the INIT strings of
deep_luts.csv are not used.
Check: the output rule returns the S35 margins, largest deviation {dev:.4f} pp.
LUT cells found in deep_luts.csv: at least {100 * min(r[15] for r in rows):.1f} %; input pins with SAIF data: at least {100 * min(r[16] for r in rows):.1f} %
(pins without data are left out of best_pin / worst_pin).

## Per design (medians over the implementations)

{md(HP, per)}
"""
    st.finish(rep, command="python3 scripts/s36_lut_input_stress.py " + " ".join(f"<{r.name}>" for r in runs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
