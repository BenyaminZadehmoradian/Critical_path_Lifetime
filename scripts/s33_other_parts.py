"""Study S33: margin on further parts and speed grades (review 2026-11-18 item V14).

    python3 scripts/s33_other_parts.py <run> [<run> ...]

Input: eight Vivado 2025.2.1 runs of run_activity.tcl (activity-15, tier tightb:<8 designs>), one per part, made
on the user's machine on 2026-12-10 (vivado/local_run/run_2026-11-18.sh stage parts):
  xc7a35tcpg236-2, xc7a35tcpg236-3      same Artix-7 die, faster speed grades
  xc7a100tcsg324-1                       larger Artix-7
  xc7k70tfbg484-1                        Kintex-7 (28 nm HPL, other family)
  xczu3eg-sbva484-2-e                    same Zynq UltraScale+ die, faster grade
  xczu7ev-ffvc1156-2-e                   larger Zynq UltraScale+
  xcku3p-ffva676-1-e, xcau10p-sbvb484-1-e  Kintex/Artix UltraScale+ (16 nm FinFET)
Each run: the shortest-period implementation (tightb) of eight designs, random and idle workload (50 us).

Method: element model v2 of S15 with its constants unchanged (analyse_run, build_cfg), margin in % of the fresh
critical delay P - WNS (S22), exactly as S29 part 3. The ageing constants are those of the node: 28 nm (Coutet,
Artix-7 XC7A15T) for every 7-series part, 16 nm (Sobas, Zynq UltraScale+) for every UltraScale+ part; analyze_aged
family() assigns them by part name. What changes between parts is therefore only the implementation: the delay
split of the critical paths and their activity. The reference values of the two main parts (xc7a35tcpg236-1,
xczu3eg-sbva484-1-i) are S29 tightb.csv (six designs; serv and xgmii_tx have no S29 reference).
"""
from __future__ import annotations

import csv
import statistics as stt
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))
import s15_element_model_v2 as S15  # noqa: E402
import s29_idle_spread_tightb as S29  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

S29T = ROOT / "studies" / "S29_idle_spread_tightb" / "implementations.csv"
REF = {"7s": "xc7a35tcpg236-1", "usp": "xczu3eg-sbva484-1-i"}
WHAT = {
    "xc7a35tcpg236-2": "Artix-7, same die, grade -2", "xc7a35tcpg236-3": "Artix-7, same die, grade -3",
    "xc7a100tcsg324-1": "Artix-7, larger die", "xc7k70tfbg484-1": "Kintex-7",
    "xczu3eg-sbva484-2-e": "Zynq US+, same die, grade -2", "xczu7ev-ffvc1156-2-e": "Zynq US+, larger die, grade -2",
    "xcku3p-ffva676-1-e": "Kintex UltraScale+", "xcau10p-sbvb484-1-e": "Artix UltraScale+",
    "xc7a35tcpg236-1": "reference (S29)", "xczu3eg-sbva484-1-i": "reference (S29)",
}


def fam(part: str) -> str:
    return "usp" if part.startswith(("xczu", "xcku", "xcau", "xcvu")) else "7s"


def md(h, rr):
    return S29.md(h, rr)


def main(argv=None) -> int:
    argv = argv or sys.argv
    runs = [Path(a) for a in argv[1:]]
    st = Study("S33", "other_parts", "Margin on further parts and speed grades",
               "Does the end-of-life margin in % of the critical delay of the shortest-period implementation change "
               "with the speed grade, the die size or the family within each node, when the ageing constants of the "
               "node are kept?")
    st.use(Path(__file__), HERE / "s15_element_model_v2.py", HERE / "s29_idle_spread_tightb.py",
           ROOT / "params" / "element_model_v2.yaml", S29T)
    st.cite("Vivado runs " + ", ".join(r.name for r in runs) + " (run_activity.tcl activity-15, tier tightb)")
    st.cite("Studies S15, S22, S29; docs/review_2026-11-18/SIMULATION_PLAN.md item V14")
    cfg, _ = S15.build_cfg()
    recs = []
    for run in runs:
        st.use(run / "net_activity.csv", run / "design_paths.csv", run / "arcs.csv", run / "periods.csv")
        rr = S29.analyse(run, cfg)
        recs += rr
        print(run.name, len(rr), flush=True)
    for r in csv.DictReader(open(S29T, encoding="utf-8")):
        if r["impl"] != "tightb":
            continue
        recs.append(dict(part=r["part"], base=r["design"], wl=r["workload"], period_ns=float(r["period_ns"]),
                         wns_ns=float(r["wns_ns"]), crit_ns=float(r["critical_delay_ns"]),
                         saif_matched_share=float(r["saif_matched_share"]), C_v2_bound=float(r["bound_pct_crit"]),
                         C_v2_activity=float(r["activity_pct_crit"]), ref=True))

    parts = sorted({r["part"] for r in recs}, key=lambda p: (fam(p), p not in REF.values(), p))
    designs = ["aes", "sha256", "sha512", "chacha", "blake2s", "picorv32", "serv", "xgmii_tx"]
    get = {(r["part"], r["base"], r["wl"]): r for r in recs}
    rows = []
    for p in parts:
        for d in designs:
            for w in ("random", "idle"):
                r = get.get((p, d, w))
                if not r:
                    continue
                ref = get.get((REF[fam(p)], d, w))
                rows.append([p, WHAT.get(p, ""), fam(p), d, w, round(r["period_ns"], 3), round(r["wns_ns"], 3),
                             round(100 * r["wns_ns"] / r["period_ns"], 2), round(r["crit_ns"], 3),
                             round(r["saif_matched_share"], 4), round(r["C_v2_bound"], 3), round(r["C_v2_activity"], 3),
                             "" if not ref or p == REF[fam(p)] else round(r["C_v2_bound"] / ref["C_v2_bound"], 3),
                             "" if not ref or p == REF[fam(p)] else round(r["C_v2_activity"] / ref["C_v2_activity"], 3),
                             "" if not ref or p == REF[fam(p)] else round(r["crit_ns"] / ref["crit_ns"], 3)])
    H = ["part", "what", "node", "design", "workload", "period_ns", "wns_ns", "wns_pct_of_period", "critical_delay_ns",
         "saif_matched_share", "bound_pct_crit", "activity_pct_crit", "bound_over_reference", "activity_over_reference",
         "critical_delay_over_reference"]
    st.write_csv("parts.csv", H, rows)

    # summary per part
    summ = []
    for p in parts:
        sel = [x for x in rows if x[0] == p]
        b = [x[10] for x in sel if x[4] == "random"]
        ar = [x[11] for x in sel if x[4] == "random"]
        ai = [x[11] for x in sel if x[4] == "idle"]
        rb = [x[12] for x in sel if x[4] == "random" and x[12] != ""]
        ra = [x[13] for x in sel if x[4] == "random" and x[13] != ""]
        ri = [x[13] for x in sel if x[4] == "idle" and x[13] != ""]
        rc = [x[14] for x in sel if x[4] == "random" and x[14] != ""]
        summ.append([p, WHAT.get(p, ""), len(b), round(stt.median(b), 2), round(min(b), 2), round(max(b), 2),
                     round(stt.median(ar), 2), round(min(ar), 2), round(max(ar), 2),
                     round(stt.median(ai), 2) if ai else "",
                     round(stt.median(rb), 3) if rb else "", f"{min(rb):.3f}-{max(rb):.3f}" if rb else "",
                     round(stt.median(ra), 3) if ra else "", f"{min(ra):.3f}-{max(ra):.3f}" if ra else "",
                     round(stt.median(ri), 3) if ri else "", round(stt.median(rc), 3) if rc else ""])
    SH = ["part", "what", "designs", "bound_median", "bound_min", "bound_max", "random_median", "random_min",
          "random_max", "idle_median", "bound_ratio_median", "bound_ratio_range", "random_ratio_median",
          "random_ratio_range", "idle_ratio_median", "critical_delay_ratio_median"]
    st.write_csv("summary.csv", SH, summ)

    # node pools: all parts of a node, per design spread of the bound and of the random margin
    pool = []
    for f_ in ("7s", "usp"):
        for d in designs:
            for w, col in (("random", 10), ("random", 11), ("idle", 11)):
                v = [x[col] for x in rows if x[2] == f_ and x[3] == d and x[4] == w]
                if len(v) < 2:
                    continue
                pool.append([f_, d, "bound" if col == 10 else w, len(v), round(min(v), 3), round(stt.median(v), 3),
                             round(max(v), 3), round(max(v) / min(v), 3)])
    st.write_csv("node_spread.csv", ["node", "design", "quantity", "parts", "min_pct_crit", "median_pct_crit",
                                     "max_pct_crit", "max_over_min"], pool)

    body = ["## Results", "", "### Per part (random workload unless noted; % of the critical delay)", "",
            md(["part", "what", "n", "bound median (min-max)", "random median (min-max)", "idle median",
                "bound / reference", "random / reference", "idle / reference", "crit. delay / reference"],
               [[s[0], s[1], s[2], f"{s[3]} ({s[4]}-{s[5]})", f"{s[6]} ({s[7]}-{s[8]})", s[9],
                 f"{s[10]} ({s[11]})" if s[10] != "" else "-", f"{s[12]} ({s[13]})" if s[12] != "" else "-",
                 s[14] if s[14] != "" else "-", s[15] if s[15] != "" else "-"] for s in summ]),
            "", "Ratios are per design against the shortest-period implementation of the same design on the reference "
            "part of the node (S29, six designs), median and range over the designs.", "",
            "### Spread over the parts of a node, per design", "",
            md(["node", "design", "quantity", "parts", "min", "median", "max", "max/min"], pool), ""]
    findings = HERE / "s33_findings.md"
    st.finish((findings.read_text(encoding="utf-8") + "\n" if findings.exists() else "") + "\n".join(body),
              command="python3 scripts/s33_other_parts.py " + " ".join(f"<{r.name}>" for r in runs))
    print("\n".join(body))
    return 0


if __name__ == "__main__":
    sys.exit(main())
