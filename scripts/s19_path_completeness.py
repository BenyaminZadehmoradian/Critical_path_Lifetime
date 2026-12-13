"""Study S19: does the reported path set provably contain the aged worst path? (Lorenz et al. 2010 bound)

    python3 scripts/s19_path_completeness.py <runs folder> <study_registry.csv> <PLAN_*.md>

Lorenz, Barke, Schlichtmann (ICCAD 2010, Sec. C 'Path-based reduction'): a path can become the critical
path only if its worst-case aged delay exceeds the fresh critical delay. Here, in slack form: a path p with
fresh slack s_p and data-path delay D_p ages by at most a_max D_p, where a_max is the largest element
coefficient of the model (the logic coefficient with the largest duty and frequency factor). Its aged slack
is at least s_p - a_max D_p, with D_p <= R + skew_max - s_p (slack = R + skew - uncertainty - setup - D).
p is a candidate for the aged worst path if this bound is below the aged WNS W of the reported paths.

Vivado's list (run_activity.tcl: get_timing_paths -max_paths 2000 -nworst 1) has the worst path of each of
up to 2000 endpoints, of which the first K are reported element by element. The study counts, per design:
the candidate endpoints among the 2000, whether they are all inside the reported K, whether the endpoints
beyond the list are excluded (tail bound), and states the remaining gap: paths that are not the worst of
their endpoint (nworst 1) are not listed at all.
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import s15_element_model_v2 as M  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

AG = M.AG


def main(argv=None) -> int:
    argv = argv or sys.argv
    base = Path(argv[1])
    st = Study("S19", "path_completeness", "Path completeness of the reported path set (Lorenz 2010 bound)",
               "Is the aged worst path provably inside the set of paths whose ageing was computed, and if not, how many "
               "endpoints and which kind of paths remain unchecked?")
    sel = M.select_runs(base, Path(argv[2]), Path(argv[3]))
    s15 = list(csv.DictReader(open(ROOT / "studies" / "S15_element_model_v2" / "margins.csv", encoding="utf-8")))
    st.use(Path(argv[2]), Path(argv[3]), Path(__file__), ROOT / "studies" / "S15_element_model_v2" / "margins.csv",
           ROOT / "params" / "element_model_v2.yaml", ROOT / "vivado" / "local_run" / "run_activity.tcl")
    st.use(ROOT / "sources" / "lorenz2010_iccad_gate-macro-cell-aging.pdf",
           source="Lorenz, Barke, Schlichtmann, ICCAD 2010, 77-84, Sec. C 'Path-based reduction step' (pp. 5-6 of the PDF)")
    x28, y28 = M.duty28(M.P["f28"]["duty_table"]["condition"])
    _, y16, _ = M.duty16()
    amax = {"7s": {"v2_bound": M.P["f28"]["g_delay"] / (1 - M.P["f28"]["f_RO"] * (1 - M.P["f28"]["r"])) * float(max(y28)) * float(max(M.FREQ28_R)),
                   "v1_static": AG.a_logic("7s")},
            "usp": {"v2_bound": M.P["f16"]["g_delay"] / (1 - M.P["f16"]["f_RO"] * (1 - M.P["f16"]["r"])) * float(max(y16)),
                    "v1_static": AG.a_logic("usp")}}
    rows = []
    for run in sorted(sel):
        st.use(run / "design_paths.csv")
        by = defaultdict(list)
        for r in csv.DictReader(open(run / "design_paths.csv", encoding="utf-8")):
            if r["corner"] == "Slow":
                by[r["design"]].append(r)
        K = max(int(m["paths"]) for m in s15 if m["run"] == run.name) if any(m["run"] == run.name for m in s15) else 0
        seen = set()
        for d, rs in by.items():
            if sel[run] is not None and d.split(".")[0] not in sel[run]:
                continue
            m = next((x for x in s15 if x["run"] == run.name and x["design"] == d), None)
            if m is None:
                continue
            impl = (run.name, d.split(".")[0])
            if impl in seen:                       # workloads of one run share the implementation (same slacks)
                continue
            seen.add(impl)
            rs.sort(key=lambda r: int(r["path_index"]))
            fam = AG.family(rs[0]["part"])
            s = [float(r["slack_ns"]) for r in rs]
            R = [float(r["requirement_ns"]) for r in rs]
            sk = max(max(float(r["skew_ns"]) for r in rs), 0.0)
            P, wns = float(m["period_ns"]), float(m["wns_ns"])
            Kr = int(m["paths"])
            for model in ("v1_static", "v2_bound"):
                a = amax[fam][model]
                W = wns - float(m[f"margin_{model}"]) * P
                bound = [si - a * (Ri + sk - si) for si, Ri in zip(s, R)]
                cand = [i for i, b in enumerate(bound) if b < W]
                tail = s[-1] - a * (max(R) + sk - s[-1])
                rows.append([run.name, d.split(".")[0], fam, model, round(a, 5), round(wns, 3), round(W, 3), len(s), Kr,
                             len(cand), int(all(i < Kr for i in cand)), max(cand) if cand else -1,
                             round(s[-1], 3), round(tail, 3), int(tail >= W),
                             int(all(i < Kr for i in cand) and tail >= W)])
    hdr = ["run", "design", "family", "model", "a_max", "wns_ns", "aged_wns_ns", "listed_endpoints", "reported_paths",
           "candidate_endpoints", "candidates_all_reported", "last_candidate_index", "slack_last_listed_ns",
           "tail_bound_ns", "tail_excluded", "complete_for_worst_path_per_endpoint"]
    st.write_csv("completeness.csv", hdr, rows)
    summ = []
    for model in ("v1_static", "v2_bound"):
        rr = [r for r in rows if r[3] == model]
        dist = {(r[2], r[1], r[5], r[7]): r for r in rr}          # same part, design, WNS, list = same implementation
        dd = list(dist.values())
        summ.append([model, len(dd), sum(r[15] for r in dd), sum(r[14] for r in dd),
                     min(r[9] for r in dd), max(r[9] for r in dd)])
    st.write_csv("summary.csv", ["model", "distinct_implementations", "complete_per_endpoint", "tail_excluded",
                                 "min_candidates", "max_candidates"], summ)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rr)
    rep = f"""
## Method
Bound (module docstring): aged slack of any path >= s - a_max (R + skew_max - s). a_max: v1 static
kappa g / (1 - f_RO (1 - r)); v2 bound g / (1 - f_RO (1 - r)) x the largest duty factor x the largest frequency
factor (S15). The aged WNS W is the S15 margin of the same model. Each implementation counted once in the summary (the
workloads of a run share the implementation; runs with the same part, design, WNS and list are one implementation).

## Results
{md(["run", "design", "model", "a_max", "WNS", "aged WNS", "listed", "reported", "candidates", "all reported", "tail excluded", "complete"], [[r[0].split('_', 2)[-1], r[1], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[14], r[15]] for r in rows])}

{md(["model", "distinct implementations", "complete (per endpoint)", "tail excluded", "min candidates", "max candidates"], summ)}

## Findings
1. Model v2 bound: {summ[1][2]} of {summ[1][1]} implementations have all candidate endpoints inside the reported paths
   and the endpoints beyond the list excluded; model v1: {summ[0][2]} of {summ[0][1]}.
2. Candidate endpoints per implementation: {summ[1][4]}-{summ[1][5]} (v2 bound).
3. Gap that remains in every case: the list holds only the worst path of each endpoint (-nworst 1). A
   second path to a candidate endpoint is not listed; the guarantee needs `report_timing -nworst N` on the
   candidate endpoints (Vivado command for the user's machine, in commands.tcl).

## Limitations
- skew_max is the largest skew of the listed paths; an unlisted path with a larger skew is not covered.
- a_max applies the logic coefficient to the whole data path (routing ages r < 1 times less): conservative.
"""
    tcl = ["# S19: enumerate further paths to the candidate endpoints (run in the Vivado Tcl console on the routed design)",
           "# for each design: open the routed checkpoint of the activity study, then:"]
    for r in rows:
        if r[3] == "v2_bound" and r[9] > 0:
            tcl.append(f"# {r[0]} {r[1]}: {r[9]} candidate endpoints (indices 0..{r[11]} of design_paths.csv)")
    tcl.append("set eps [lrange [get_property ENDPOINT_PIN [get_timing_paths -setup -max_paths 2000 -nworst 1]] 0 <last_candidate_index>]")
    tcl.append("report_timing -setup -to [get_pins $eps] -max_paths 20000 -nworst 10 -file s19_nworst10.txt")
    (st.dir / "commands.tcl").write_text("\n".join(tcl) + "\n", encoding="utf-8")
    st.add_output(st.dir / "commands.tcl")
    st.finish(rep, command="s19_path_completeness.py <runs> <registry> <plan>")
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
