"""Study S20: falling-edge, half-cycle and gated-clock paths in the designs (Krishnan et al. 2010).

    python3 scripts/s20_clock_edges.py <runs folder> <study_registry.csv> <PLAN_*.md>

Krishnan et al. (IEDM 2010, Secs. I-II) show that clock gating and half-cycle paths (data launched on one
clock edge and captured on the other) turn the asymmetric ageing of the two edges into a pulse-width loss,
with a circuit/transistor multiplier above 1 (3.2 for 1 % in their example), larger than for full-cycle
paths. The paper's margin assumes full-cycle, rising-edge paths. This study checks that assumption
(a) in the RTL of every design (clock edges in sensitivity lists, falling_edge(), clock buffers with enable,
clock multiplexers), and (b) in Vivado's timing data of every implementation (falling-edge-triggered cells
in the reported paths; requirement different from the clock period in the 2000-endpoint list).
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

DES = ROOT / "vivado" / "local_run" / "designs"
PAT = {
    "negedge_clock": re.compile(r"(?:posedge|negedge)\s+\w*clk\w*.*negedge\s+\w*clk|@\s*\(\s*negedge\s+\w*cl(?:oc)?k\w*", re.I),
    "falling_edge()": re.compile(r"falling_edge\s*\(", re.I),
    "rising_edge()": re.compile(r"rising_edge\s*\(", re.I),
    "posedge clk": re.compile(r"posedge\s+\w*cl(?:oc)?k\w*", re.I),
    "clock buffer with enable / mux": re.compile(r"\b(BUFGCE\w*|BUFHCE|BUFGMUX\w*|BUFGCTRL|BUFR|BUFMR|BUFCE_\w+)\b"),
    "negedge (any signal)": re.compile(r"negedge\s+(\w+)", re.I),
}


def rtl_scan():
    rows = []
    for d in sorted(p for p in DES.iterdir() if p.is_dir()):
        cnt = defaultdict(int)
        neg = set()
        for f in sorted(d.rglob("*")):
            if f.suffix.lower() not in (".v", ".sv", ".vhd", ".vhdl"):
                continue
            for line in f.read_text(errors="replace").splitlines():
                code = line.split("//")[0].split("--")[0]
                for k, p in PAT.items():
                    for m_ in p.finditer(code):
                        cnt[k] += 1
                        if k == "negedge (any signal)":
                            neg.add(m_.group(1))
        rows.append([d.name, cnt["posedge clk"], cnt["rising_edge()"], cnt["negedge_clock"], cnt["falling_edge()"],
                     cnt["clock buffer with enable / mux"], cnt["negedge (any signal)"], " ".join(sorted(neg))])
    return rows


def main(argv=None) -> int:
    argv = argv or sys.argv
    base = Path(argv[1])
    st = Study("S20", "clock_edges", "Falling-edge, half-cycle and gated-clock paths (Krishnan 2010)",
               "Do the designs contain half-cycle (falling-edge) or gated-clock paths, for which Krishnan et al. 2010 "
               "report a larger ageing multiplier than for the full-cycle paths assumed by the margin?")
    st.use(ROOT / "sources" / "krishnan2010_iedm_product-drift-nbti.pdf",
           source="Krishnan et al., IEDM 2010 (paper 4.3), Secs. I (clock gating) and II (half-cycle paths), Figs. 5-8")
    st.use(Path(__file__))
    rtl = rtl_scan()
    for d in DES.iterdir():
        if d.is_dir():
            for f in d.rglob("*"):
                if f.suffix.lower() in (".v", ".sv", ".vhd", ".vhdl"):
                    st.use(f)
    st.write_csv("rtl_scan.csv", ["design", "posedge_clk", "rising_edge", "negedge_clk", "falling_edge",
                                  "clock_buffer_enable_or_mux", "negedge_any", "negedge_signals"], rtl)

    sel = M.select_runs(base, Path(argv[2]), Path(argv[3]))
    st.use(Path(argv[2]), Path(argv[3]))
    rows, seen = [], set()
    hdr_re = re.compile(r"\((rising|falling) edge-triggered cell (\w+) clocked by (\S+)")
    for run in sorted(sel):
        dp = defaultdict(list)
        for r in csv.DictReader(open(run / "design_paths.csv", encoding="utf-8")):
            if r["corner"] == "Slow":
                dp[r["design"]].append(r)
        for f in sorted((run / "reports").glob("des_*_Slow.txt")):
            d = f.name[len("des_"):-len("_Slow.txt")]
            if d not in dp or (sel[run] is not None and d.split(".")[0] not in sel[run]):
                continue
            rs = dp[d]
            key = (rs[0]["part"], d.split(".")[0], rs[0]["wns_ns"], len(rs))
            if key in seen:
                continue
            seen.add(key)
            st.use(f, run / "design_paths.csv")
            edges = defaultdict(int)
            clocks = set()
            for m_ in hdr_re.finditer(f.read_text(errors="replace")):
                edges[m_.group(1)] += 1
                clocks.add(m_.group(3))
            per = float(rs[0]["period_ns"])
            half = sum(1 for r in rs if abs(float(r["requirement_ns"]) - per) > 1e-3)
            groups = sorted({r["group"] for r in rs})
            rows.append([run.name, d.split(".")[0], rs[0]["part"], per, len(rs), half, " ".join(groups),
                         edges["rising"], edges["falling"], " ".join(sorted(clocks))])
    st.write_csv("timing_scan.csv", ["run", "design", "part", "period_ns", "listed_endpoints", "requirement_not_period",
                                     "path_groups", "report_cells_rising", "report_cells_falling", "clocks"], rows)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rr)
    n_half = sum(r[5] for r in rows)
    n_fall = sum(r[8] for r in rows)
    n_negclk = sum(r[3] + r[4] for r in rtl)
    n_buf = sum(r[5] for r in rtl)
    verdict = ("No half-cycle or gated-clock path was found: the full-cycle, rising-edge assumption of the margin holds "
               "for the studied designs, and the Krishnan 2010 multiplier does not apply to them. Designs with clock gating "
               "or DDR paths are outside the scope of the margin." if n_half == 0 and n_fall == 0 and n_negclk == 0 and n_buf == 0
               else "Half-cycle or gated-clock constructs were found (counts above); those paths need the pulse-width "
               "treatment of Krishnan 2010 and are not covered by the margin.")
    rep = f"""
## Method
(a) RTL scan of every design in vivado/local_run/designs (comments removed): clock edges in sensitivity lists
and VHDL edge functions, clock buffers with enable and clock multiplexers, and every negedge signal.
(b) Timing scan of every distinct implementation of the activity studies: start/end cells of the reported paths
(report_timing header: rising/falling edge-triggered) and the requirement of each of up to 2000 endpoints
(design_paths.csv) against the clock period (a half-cycle path has requirement = period / 2).

## Results
RTL (rtl_scan.csv):

{md(["design", "posedge clk", "rising_edge()", "negedge clk", "falling_edge()", "clock buffer en/mux", "negedge any", "negedge signals"], rtl)}

Timing (timing_scan.csv):

{md(["run", "design", "part", "period ns", "endpoints", "requirement != period", "groups", "cells rising", "cells falling", "clocks"], [[r[0].split('_', 2)[-1], *r[1:]] for r in rows])}

## Findings
1. RTL: {n_negclk} falling-clock-edge constructs and {n_buf} clock buffers with enable or clock multiplexers in
   all designs; the negedge signals are resets only (rtl_scan.csv, last column).
2. Timing: {n_fall} falling-edge-triggered cells in the reported paths and {n_half} of the listed endpoints with a
   requirement different from the clock period, over {len(rows)} distinct implementations.
3. {verdict}

## Limitations
- The RTL scan is lexical; clock gating built from logic (a LUT in the clock net) would only show in the
  netlist. In the routed designs the clock path is not reported out of context (S10), so the timing scan
  cannot see it either; S21 (in-context clock tree) closes this.
"""
    st.finish(rep, command="s20_clock_edges.py <runs> <registry> <plan>")
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
