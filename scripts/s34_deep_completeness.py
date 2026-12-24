"""Study S34: path completeness with the deep endpoint lists of V4/V5 (rise, fall and nworst sets).

    python3 scripts/s34_deep_completeness.py <activity_deep a35t> <activity_deep zu3eg> [<rerun> ...]

The deep runs export, per implementation, up to 2000 setup endpoints three times: worst rising-edge endpoints
(-rise_to), worst falling-edge endpoints (-fall_to) and the nworst list. S32 tested the design_paths.csv list
(one path per endpoint). Here the same Lorenz bound (S19/S26) is applied to every deep set: a path with fresh
slack s, requirement R and skew bound sk cannot age by more than a_max (R + sk - s), so only endpoints with
s - a_max (R + sk - s) below the aged WNS can host the aged worst path. The aged WNS uses the S29 margins of
the same part, design and implementation (bound and activity, random workload) when the deep run has the
same period; other implementations are listed as unmatched. Later runs given after the two deep runs replace
the designs they contain (picorv32 / blake2s reruns). Also reported: whether rise and fall slacks agree.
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
    runs = [Path(a) for a in argv[1:]]
    st = Study("S34", "deep_completeness", "Path completeness over the deep rise/fall/nworst endpoint lists",
               "Does any endpoint in the 2000-endpoint rise, fall or nworst lists of the deep runs, beyond the 100 "
               "reported paths, have a Lorenz bound below the aged WNS of S29?")
    st.use(Path(__file__), HERE / "s26_checks_v2.py", S29)
    st.cite("Lorenz et al., ICCAD 2010; studies S19, S26 (method), S29 (margins), S32 (design_paths list)")
    cfg = S26.cfg_v2()
    m29 = {(r["part"], r["design"], r["impl"]): r for r in csv.DictReader(open(S29, encoding="utf-8"))
           if r["workload"] == "random"}
    sets = {}
    for run in runs:
        st.use(run / "deep_paths.csv")
        here = defaultdict(list)
        for r in csv.DictReader(open(run / "deep_paths.csv", encoding="utf-8")):
            here[(r["impl"], r["set"])].append(r)
        designs = {(k[0].split(".")[0], k[0].split(".")[-1]) for k in here}
        for k in [k for k in sets if (k[0].split(".")[0], k[0].split(".")[-1]) in designs]:
            del sets[k]
        for k, v in here.items():
            sets[k] = (run.name, v)
    rows, unmatched, rf = [], [], []
    for (label, sname), (rname, rs) in sorted(sets.items()):
        base, impl, part = label.split(".")
        rs.sort(key=lambda r: int(r["path_index"]))
        m = m29.get((part, base, impl))
        P = float(rs[0]["requirement_ns"])
        if m is None or abs(float(m["period_ns"]) - P) > 1e-3 or abs(min(float(r["slack_ns"]) for r in rs) - float(m["wns_ns"])) > 2e-3:
            if sname == "nworst":
                unmatched.append([part, base, impl, rname, P, "no S29 row" if m is None else f"S29 period {m['period_ns']} wns {m['wns_ns']}"])
            continue
        a = cfg[S26.AG.family(part)]["amax"]
        wns, crit = float(m["wns_ns"]), float(m["critical_delay_ns"])
        for case, col in (("bound", "bound_pct_crit"), ("activity", "activity_pct_crit")):
            W = wns - float(m[col]) / 100 * crit
            cand, tail = S26.bound_check(rs, W, a)
            beyond = [i for i in cand if i >= NREP]
            sk = max(max(float(r["skew_ns"]) for r in rs), 0.0)
            low = min((float(rs[i]["slack_ns"]) - a * (float(rs[i]["requirement_ns"]) + sk - float(rs[i]["slack_ns"]))
                       for i in beyond), default=W)
            closed = tail >= W or len(rs) < 2000
            first = {rs[i]["endpoint"] for i in range(min(NREP, len(rs)))}
            new_ep = {rs[i]["endpoint"] for i in beyond} - first
            rows.append([part, base, impl, sname, case, len(rs), round(W, 4), len(cand), len(beyond), len(new_ep),
                         "yes" if closed else "no", round(100 * (W - min(low, W)) / crit, 4),
                         "complete" if not beyond and closed else "open"])
    for (label, sname), (rname, rs) in sorted(sets.items()):
        if sname != "rise" or (label, "fall") not in sets:
            continue
        fa = sets[(label, "fall")][1]
        r1 = {r["endpoint"]: float(r["slack_ns"]) for r in rs}
        f1 = {r["endpoint"]: float(r["slack_ns"]) for r in fa}
        common = set(r1) & set(f1)
        dmax = max((abs(r1[e] - f1[e]) for e in common), default=float("nan"))
        rf.append([label.split(".")[2], label.split(".")[0], label.split(".")[1], len(rs), len(fa), len(common), round(dmax, 4)])
    H = ["part", "design", "impl", "set", "case", "exported_endpoints", "aged_wns_ns", "candidate_endpoints",
         "candidates_beyond_100",
         "new_endpoints_among_them", "list_closed", "largest_possible_margin_increase_pp", "status"]
    st.write_csv("completeness.csv", H, rows)
    st.write_csv("unmatched.csv", ["part", "design", "impl", "run", "deep_period_ns", "reason"], unmatched)
    st.write_csv("rise_fall.csv", ["part", "design", "impl", "rise_endpoints", "fall_endpoints", "common_endpoints",
                                   "largest_slack_difference_ns"], rf)
    summ = []
    for part in sorted({r[0] for r in rows}):
        for sname in ("rise", "fall", "nworst"):
            for case in ("bound", "activity"):
                rr = [r for r in rows if r[0] == part and r[3] == sname and r[4] == case]
                if not rr:
                    continue
                op = [r for r in rr if r[12] == "open"]
                summ.append([part, sname, case, len(rr), len(rr) - len(op), len(op), max(r[8] for r in rr), max(r[9] for r in rr),
                             max(r[11] for r in rr), " ".join(sorted({f"{r[1]}.{r[2]}" for r in op}))])
    st.write_csv("summary.csv", ["part", "set", "case", "implementations", "complete", "open",
                                 "largest_candidates_beyond_100",
                                 "largest_new_endpoints", "largest_possible_margin_increase_pp", "open_cases"], summ)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)

    op = [r for r in rows if r[12] == "open"]
    rfd = max((r[6] for r in rf if r[6] == r[6]), default=float("nan"))
    rep = f"""## Result

{md(["part", "set", "case", "implementations", "complete", "open", "largest candidates beyond 100", "largest new endpoints among them", "largest possible margin increase (pp of critical delay)", "open cases"], summ)}

a_max: 28 nm {cfg['7s']['amax']:.5f}, 16 nm {cfg['usp']['amax']:.5f}. Aged WNS from the S29 margins (random
workload) of the same implementation; the deep run must have the same period and WNS (within 2 ps), otherwise
the implementation is in unmatched.csv ({len(unmatched)} implementations). The bound gives every element the
largest duty and frequency factor, so 'open' means 'cannot be excluded', not 'is worse'.

'New endpoints' counts candidates beyond index 100 whose endpoint is not among the endpoints of the first 100
entries of the same list. In the nworst list several paths end at one endpoint, so a candidate there can be a
second path to an endpoint already reported (a different route to the same flip-flop), which the S29 model,
ageing one path per endpoint, did not age.

## Rise and fall lists (rise_fall.csv)

Largest slack difference between the rising-edge and the falling-edge path to the same endpoint over all
implementations: {rfd} ns ({len(rf)} implementations). Vivado reports the same slack for both edges, so an
edge-resolved ageing model cannot take a different fresh path per edge from these runs.

## Open cases (completeness.csv)

{md(H, op) if op else "None."}
"""
    st.finish(rep, command="python3 scripts/s34_deep_completeness.py " + " ".join(f"<{r.name}>" for r in runs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
