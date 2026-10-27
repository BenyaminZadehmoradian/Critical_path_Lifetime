"""Study S19b: second and further paths to the candidate endpoints of S19 (report_timing -nworst N).

    python3 scripts/s19b_nworst.py <run directory of start_run.py nworst>

S19 (Lorenz et al. 2010 bound) showed that every endpoint whose worst path could become the aged worst path
is inside the reported set, but the activity drivers list only the worst path per endpoint (-nworst 1).
vivado/local_run/run_nworst.tcl re-implements the designs with the same flow and lists up to NW paths to
each of the NE worst endpoints. For every implementation of this run:
  1. it is matched to the S19 rows with the same design, family, period and WNS (same netlist; Vivado
     implementation is repeatable, S21), which give the aged WNS W of the S15 v2 bound and v1 static models;
  2. candidate endpoints: the worst path's bound s - a_max (R + skew_max - s) < W (as S19);
  3. every further path (rank >= 1) to a candidate endpoint: if its bound is below W, its aged slack is
     computed element by element (S15 model at the activity-independent bound: largest duty and frequency
     factor; no SAIF for this run) and compared with W;
  4. if NW paths were listed for an endpoint, the last one's bound must be >= W (the paths beyond it have
     no less slack, so they are excluded); otherwise the endpoint holds fewer than NW paths and is complete.
"""
from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import s15_element_model_v2 as M  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

AG = M.AG
NW_DEFAULT = 10


def split(text: str) -> dict[tuple[int, int], str]:
    parts = re.split(r"^#### path (\d+)\.(\d+)\s*$", text, flags=re.M)
    return {(int(parts[i]), int(parts[i + 1])): parts[i + 2] for i in range(1, len(parts) - 2, 3)}


def amax_and_cfg():
    x28, y28 = M.duty28(M.P["f28"]["duty_table"]["condition"])
    _, y16, _ = M.duty16()
    d28, f28 = float(max(y28)), float(max(M.FREQ28_R))
    d16 = float(max(y16))
    f = M.P

    def a(fam, d, fr):
        q = f["f28"] if fam == "7s" else f["f16"]
        return q["g_delay"] / (1 - q["f_RO"] * (1 - q["r"])) * d * fr
    amax = {"7s": {"v2_bound": a("7s", d28, f28), "v1_static": AG.a_logic("7s")},
            "usp": {"v2_bound": a("usp", d16, 1.0), "v1_static": AG.a_logic("usp")}}
    cfg = {"7s": (lambda v: d28, lambda fr, v: f28, f["f28"]["g_delay"], f["f28"]["f_RO"], f["f28"]["r"]),
           "usp": (lambda v: d16, lambda fr, v: 1.0, f["f16"]["g_delay"], f["f16"]["f_RO"], f["f16"]["r"])}
    return amax, cfg


def analyse(run: Path, s19_rows: list[dict], nw: int = NW_DEFAULT):
    amax, cfg = amax_and_cfg()
    by = defaultdict(list)
    for r in csv.DictReader(open(run / "nworst_paths.csv")):
        by[(r["design"], r["part"])].append(r)
    out, detail = [], []
    for (d, part), rs in sorted(by.items()):
        fam = AG.family(part)
        P, wns = float(rs[0]["period_ns"]), float(rs[0]["wns_ns"])
        match = [x for x in s19_rows if x["design"] == d and x["family"] == fam and abs(float(x["wns_ns"]) - wns) < 5e-4]
        f = run / "reports" / f"nworst_{d}.{part}.txt"
        reps = split(f.read_text(errors="replace")) if f.exists() else {}
        ep = defaultdict(list)
        for r in rs:
            ep[int(r["endpoint_index"])].append(r)
        sk = max(max(float(r["skew_ns"] or 0) for r in rs), 0.0)
        for model in ("v2_bound", "v1_static"):
            m = next((x for x in match if x["model"] == model), None)
            if m is None:
                out.append([d, part, model, P, wns, "", len(ep), len(rs), "", "", "", "", "", "not matched to S19"])
                continue
            a = amax[fam][model]
            W = float(m["aged_wns_ns"])

            def bound(r):
                s = float(r["slack_ns"])
                return s - a * (float(r["requirement_ns"]) + sk - s)
            cands = [e for e, xs in ep.items() if bound(min(xs, key=lambda r: int(r["rank"]))) < W]
            n_sec = n_sec_cand = n_sec_worse = n_open = 0
            for e in cands:
                xs = sorted(ep[e], key=lambda r: int(r["rank"]))
                for r in xs[1:]:
                    n_sec += 1
                    b = bound(r)
                    aged = ""
                    if b < W:
                        n_sec_cand += 1
                        els = AG.elements(reps.get((e, int(r["rank"])), ""))
                        if model == "v2_bound" and els:
                            dfun, ffun, g, fro, rr = cfg[fam]
                            aged = float(r["slack_ns"]) - M.ageing_v2(els, {}, {}, {}, fam, dfun, ffun, g, fro, rr)[0]
                        elif els:
                            aged = float(r["slack_ns"]) - AG.path_ageing(els, {}, {}, fam, 1.0)[0]
                        if aged == "" or aged < W:
                            n_sec_worse += 1
                    detail.append([d, part, model, e, int(r["rank"]), r["slack_ns"], round(b, 4),
                                   round(aged, 4) if aged != "" else "", round(W, 4)])
                if len(xs) >= nw and bound(xs[-1]) < W:
                    n_open += 1
            ok = n_sec_worse == 0 and n_open == 0
            out.append([d, part, model, P, wns, round(W, 4), len(ep), len(rs), len(cands), n_sec, n_sec_cand, n_sec_worse,
                        n_open, "complete" if ok else "gap"])
    return out, detail


def main(argv=None) -> int:
    argv = argv or sys.argv
    run = Path(argv[1])
    st = Study("S19b", "nworst", "Further paths to the candidate endpoints (report_timing -nworst 10)",
               "Can a path that is not the worst path of its endpoint become the aged worst path (the gap left by S19)?")
    s19 = ROOT / "studies" / "S19_path_completeness" / "completeness.csv"
    st.use(s19, Path(__file__), HERE / "s15_element_model_v2.py", ROOT / "params" / "element_model_v2.yaml",
           ROOT / "vivado" / "local_run" / "run_nworst.tcl", run / "nworst_paths.csv", run / "run_info.txt")
    for f in sorted((run / "reports").glob("nworst_*.txt")):
        st.use(f)
    if (run / "MANIFEST.json").exists():
        st.use(run / "MANIFEST.json")
    st.use(ROOT / "sources" / "lorenz2010_iccad_gate-macro-cell-aging.pdf",
           source="Lorenz, Barke, Schlichtmann, ICCAD 2010, 77-84, Sec. C 'Path-based reduction step'")
    rows, detail = analyse(run, list(csv.DictReader(open(s19))))
    hdr = ["design", "part", "model", "period_ns", "wns_ns", "aged_wns_ns", "endpoints", "paths", "candidate_endpoints",
           "further_paths_to_candidates", "further_paths_below_bound", "further_paths_aged_below_W",
           "endpoints_not_exhausted", "verdict"]
    st.write_csv("nworst.csv", hdr, rows)
    st.write_csv("further_paths.csv", ["design", "part", "model", "endpoint_index", "rank", "slack_ns", "bound_ns",
                                       "aged_slack_ns", "aged_wns_ns"], detail)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rr)
    v2 = [r for r in rows if r[2] == "v2_bound"]
    nm = sum(1 for r in rows if r[-1] == "not matched to S19")
    rep = f"""
## Method
See the module docstring. Run directory: `{run.name}`. skew_max: largest skew of all listed paths of the
implementation. Aged slack of a further path: S15 element model at the activity-independent bound (v2) or
v1 static, without the LUT-pin split (no pin data in this run; the routing coefficient is applied to the whole
net delay).

## Results
{md(["design", "part", "model", "period", "WNS", "aged WNS", "endpoints", "paths", "candidates", "further paths", "below bound", "aged below W", "not exhausted", "verdict"], rows)}

## Findings
1. Implementations matched to S19 (same period and WNS): {len(rows) - nm} of {len(rows)} model rows.
2. Model v2 bound: {sum(1 for r in v2 if r[-1] == "complete")} of {len(v2)} implementations complete with the further
   paths; further paths below the Lorenz bound in total: {sum(r[10] or 0 for r in v2 if r[10] != "")}, of which
   aged below the aged WNS: {sum(r[11] or 0 for r in v2 if r[11] != "")}.

## Limitations
- NE = 50 worst endpoints and NW = 10 paths per endpoint (run_nworst.tcl); S19 found at most 45 candidate
  endpoints, and an endpoint whose 10th path is still below the bound is counted in 'not exhausted'.
- The further paths are aged at the activity-independent bound, not with SAIF activity.
"""
    st.finish(rep, command=f"s19b_nworst.py {run.name}")
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
