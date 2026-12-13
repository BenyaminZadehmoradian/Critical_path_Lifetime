"""Study S32: path completeness of the implementations of S29 (Lorenz bound, as S19 / S26 part 1).

    python3 scripts/s32_completeness_v3.py <spreadwl a35t> <spreadwl zu3eg> <tightb a35t> <tightb zu3eg>

S29 ages the 100 worst reported setup paths of each implementation. A path with fresh slack s, requirement R
and skew bound sk cannot age by more than a_max (R + sk - s) (a_max = a_L x largest duty and frequency factor),
so only exported endpoints with s - a_max (R + sk - s) below the aged WNS can host the aged worst path
(Lorenz et al., ICCAD 2010). design_paths.csv lists up to 2000 endpoints per implementation (nworst 1). For
every implementation and workload: the number of candidate endpoints beyond the 100 reported paths, whether the
last exported endpoint closes the list (tail bound above the aged WNS), and the largest possible increase of the
margin if a candidate did host the worst aged path.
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
import s26_checks_v2 as S26  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

S29 = ROOT / "studies" / "S29_idle_spread_tightb" / "implementations.csv"
NREP = 100


def main(argv=None) -> int:
    argv = argv or sys.argv
    runs = [Path(a) for a in argv[1:5]]
    st = Study("S32", "completeness_v3", "Path completeness of the S29 implementations",
               "Can an endpoint outside the 100 reported paths host the aged worst path of any implementation of S29 "
               "(spread, tight and shortest-period implementations; random and idle workload; bound)?")
    st.use(Path(__file__), HERE / "s26_checks_v2.py", S29)
    st.cite("Lorenz et al., ICCAD 2010; studies S19, S26 (method), S29 (margins)")
    cfg = S26.cfg_v2()
    m29 = {(r["part"], r["design"], r["impl"], r["workload"]): r for r in csv.DictReader(open(S29, encoding="utf-8"))}
    paths = defaultdict(list)
    for run in runs:
        st.use(run / "design_paths.csv")
        for r in csv.DictReader(open(run / "design_paths.csv", encoding="utf-8")):
            if r["corner"] == "Slow":
                paths[r["design"]].append(r)
    rows = []
    for label, rs in sorted(paths.items()):
        base, impl, wl, part = label.split(".")
        rs.sort(key=lambda r: int(r["path_index"]))
        m = m29[(part, base, impl, wl)]
        fam = S26.AG.family(part)
        a = cfg[fam]["amax"]
        P, wns, crit = float(m["period_ns"]), float(m["wns_ns"]), float(m["critical_delay_ns"])
        for case, col in (("bound", "bound_pct_crit"), ("activity", "activity_pct_crit")):
            W = wns - float(m[col]) / 100 * crit
            cand, tail = S26.bound_check(rs, W, a)
            beyond = [i for i in cand if i >= NREP]
            s = [float(r["slack_ns"]) for r in rs]
            Rq = [float(r["requirement_ns"]) for r in rs]
            sk = max(max(float(r["skew_ns"]) for r in rs), 0.0)
            lowest = min((s[i] - a * (Rq[i] + sk - s[i]) for i in beyond), default=W)
            closed = tail >= W or len(rs) < 2000
            rows.append([part, base, impl, wl, case, len(rs), round(W, 4), len(cand), len(beyond),
                         "yes" if closed else "no", round(100 * (W - min(lowest, W)) / crit, 4),
                         "complete" if not beyond and closed else "open"])
    st.write_csv("completeness.csv", ["part", "design", "impl", "workload", "case", "exported_endpoints", "aged_wns_ns",
                                      "candidate_endpoints", "candidates_beyond_100", "list_closed",
                                      "largest_possible_margin_increase_pp", "status"], rows)
    summ = []
    for part in sorted({r[0] for r in rows}):
        for case in ("bound", "activity"):
            rr = [r for r in rows if r[0] == part and r[4] == case]
            op = [r for r in rr if r[11] == "open"]
            summ.append([part, case, len(rr), len(rr) - len(op), len(op), max(r[8] for r in rr),
                         max(r[10] for r in rr), " ".join(sorted({f"{r[1]}.{r[2]}.{r[3]}" for r in op}))])
    st.write_csv("summary.csv", ["part", "case", "implementation_workloads", "complete", "open", "largest_candidates_beyond_100",
                                 "largest_possible_margin_increase_pp", "open_cases"], summ)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)

    op = [r for r in rows if r[11] == "open"]
    rep = f"""## Result

{md(["part", "case", "implementation-workloads", "complete", "open", "largest number of candidates beyond 100", "largest possible margin increase (pp of critical delay)", "open cases"], summ)}

a_max: 28 nm {cfg['7s']['amax']:.5f}, 16 nm {cfg['usp']['amax']:.5f} (a_L x largest D x F). 'Open' means that at least one
exported endpoint beyond the 100 reported paths has a bound below the aged WNS, or that the 2000-endpoint list
does not close; the last column bounds what such an endpoint could add to the margin. The bound is not a
prediction: it gives every element of the candidate path the largest duty factor.

## Open cases (completeness.csv)

{md(["part", "design", "impl", "workload", "case", "endpoints", "aged WNS ns", "candidates", "beyond 100", "closed", "possible increase pp", "status"], op) if op else "None."}
"""
    st.finish(rep, command="python3 scripts/s32_completeness_v3.py <spreadwl a35t> <spreadwl zu3eg> <tightb a35t> <tightb zu3eg>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
