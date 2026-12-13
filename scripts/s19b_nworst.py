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
    """Every listed path is aged with the same model; W_c is the aged worst slack of the worst path per endpoint
    (what an -nworst 1 list sees), W_all the aged worst slack of all listed paths. The S19 aged WNS (from S15,
    with SAIF-independent bound but LUT-pin split and rounded to 1 ps) is kept only to match the implementation."""
    amax, cfg = amax_and_cfg()
    by = defaultdict(list)
    for r in csv.DictReader(open(run / "nworst_paths.csv", encoding="utf-8")):
        by[(r["design"], r["part"])].append(r)
    out, detail = [], []
    for (d, part), rs in sorted(by.items()):
        fam = AG.family(part)
        P, wns = float(rs[0]["period_ns"]), float(rs[0]["wns_ns"])
        match = [x for x in s19_rows if x["design"] == d and x["family"] == fam and abs(float(x["wns_ns"]) - wns) < 5e-4]
        f = run / "reports" / f"nworst_{d}.{part}.txt"
        reps = split(f.read_text(errors="replace")) if f.exists() else {}
        sk = max(max(float(r["skew_ns"] or 0) for r in rs), 0.0)
        ep = defaultdict(list)
        for r in rs:
            ep[int(r["endpoint_index"])].append(r)
        for model in ("v2_bound", "v1_static"):
            a = amax[fam][model]
            aged = {}
            for r in rs:
                els = AG.elements(reps.get((int(r["endpoint_index"]), int(r["rank"])), ""))
                if not els:
                    continue
                if model == "v2_bound":
                    dfun, ffun, g, fro, rr = cfg[fam]
                    da = M.ageing_v2(els, {}, {}, {}, fam, dfun, ffun, g, fro, rr)[0]
                else:
                    da = AG.path_ageing(els, {}, {}, fam, 1.0)[0]
                aged[(int(r["endpoint_index"]), int(r["rank"]))] = float(r["slack_ns"]) - da
            if not aged:
                continue
            w1 = min(v for (e, k), v in aged.items() if k == 0)
            wall = min(aged.values())
            worse = [(e, k, v) for (e, k), v in aged.items() if k > 0 and v < w1 - 1e-6]
            closest = min((v - w1 for (e, k), v in aged.items() if k > 0), default=float("nan"))

            def bound(r):
                s_ = float(r["slack_ns"])
                return s_ - a * (float(r["requirement_ns"]) + sk - s_)
            n_open = sum(1 for e, xs in ep.items() if len(xs) >= nw and bound(max(xs, key=lambda r: int(r["rank"]))) < w1)
            for e, k, v in worse:
                detail.append([d, part, model, e, k, round(v, 5), round(w1, 5)])
            out.append([d, part, model, P, wns, int(bool(match)), len(ep), len(rs), round(w1, 5), round(wall, 5),
                        round((w1 - wall) * 1000, 2), round((w1 - wall) / P * 100, 3), len(worse), round(closest * 1000, 2),
                        n_open])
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
    rows, detail = analyse(run, list(csv.DictReader(open(s19, encoding="utf-8"))))
    hdr = ["design", "part", "model", "period_ns", "wns_ns", "same_implementation_as_S19", "endpoints", "paths",
           "aged_worst_nworst1_ns", "aged_worst_all_ns", "shift_ps", "shift_pct_of_period",
           "further_paths_worse_than_nworst1", "closest_further_path_ps", "endpoints_not_exhausted"]
    st.write_csv("nworst.csv", hdr, rows)
    st.write_csv("further_paths_worse.csv", ["design", "part", "model", "endpoint_index", "rank", "aged_slack_ns",
                                             "aged_worst_nworst1_ns"], detail)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rr)
    v2 = [r for r in rows if r[2] == "v2_bound"]
    nm = sum(1 for r in rows if not r[5])
    mx = max(rows, key=lambda r: r[10])
    rep = f"""
## Method
See the analyse() docstring. Run directory: `{run.name}`. All {sum(r[7] for r in v2)} listed paths (up to 10 to
each of the 50 worst endpoints of each implementation) are aged with one model: the S15 element model at the
activity-independent bound (v2: largest duty and frequency factor) or v1 static, without the LUT-pin split
(no pin data in this run). The aged worst slack of the worst path per endpoint (what the -nworst 1 lists of
the activity studies see) is compared with that of all listed paths. 'Not exhausted': endpoints with 10
listed paths whose 10th path still has a Lorenz bound s - a_max (R + skew_max - s) below that aged worst
slack, so further paths to them are not excluded by the bound.

## Results
{md(["design", "part", "model", "period", "WNS", "same impl. as S19", "endpoints", "paths", "aged worst nworst 1", "aged worst all", "shift ps", "shift % P", "further paths worse", "closest further ps", "not exhausted"], rows)}

## Findings
1. Same implementation as the activity studies (period and WNS identical to S19): {len(rows) - nm} of {len(rows)} rows.
2. Including the further paths moves the aged worst slack by at most {mx[10]} ps ({mx[11]} % of the period;
   {mx[0]}, {mx[1]}, {mx[2]}); in {sum(1 for r in rows if r[12] == 0)} of {len(rows)} rows no further path is worse than the
   worst path per endpoint. The -nworst 1 lists therefore give the aged worst path to within that amount.
3. The Lorenz bound alone does not exclude the paths beyond the 10th of {sum(r[14] for r in v2)} endpoints (v2, summed over
   implementations): the bound is loose (a_max times the whole data-path delay). Those paths are not
   listed; the measured shifts of ranks 2-10 are the evidence for them, not a proof.

## Limitations
- NE = 50 worst endpoints, NW = 10 paths per endpoint (run_nworst.tcl).
- Activity-independent ageing; with SAIF activity the per-path ageing differs, the comparison between ranks of
  the same endpoint (which share the endpoint register and most of the logic) is expected to move less.
"""
    st.finish(rep, command=f"s19b_nworst.py {run.name}")
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
