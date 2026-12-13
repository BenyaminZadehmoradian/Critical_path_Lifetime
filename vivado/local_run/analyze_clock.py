"""Aged setup and hold slack with the clock tree (tier clock of run_activity.tcl, study S10).

    python3 vivado/local_run/analyze_clock.py <activity study dir of tier clock>

The tier routes the clock from a global buffer (HD.CLK_SRC, UG905) and keeps, for the K worst setup
and hold paths, report_timing -path_type full_clock_expanded. Each report is split at its separator
lines into source clock path (A), data path (B) and destination clock path (C). Every element is
aged with the coefficients of analyze_aged.py (a_L, a_R = r a_L, 7-series pin move) and a weight
model of study S2; data nets take their static probability from the SAIF of the same study, clock
elements the clock's (0.5: the clock toggles every cycle). Elements present in both clock paths
(same net or cell name: the common clock path) age identically in reality and are left out of both,
which is what Vivado's clock-pessimism removal expresses.
    aged setup slack = slack - dA - dB + dC
    aged hold slack  = slack + dA + dB - dC
Reported per design: worst fresh and aged setup and hold slack, per weight model, and the aged
skew change (dC - dA) on the worst paths.

Writes SUMMARY_clock.md and clock_table.csv.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyze_activity as A  # noqa: E402
import analyze_aged as G  # noqa: E402
import analyze_resources as R  # noqa: E402
import provenance as PV  # noqa: E402

SEP = re.compile(r"^\s*-{20,}")
SLACK = re.compile(r"^\s*slack(?:\s*\([A-Z]+\))?\s+(-?[0-9.]+)", re.M)


def segments(text: str) -> tuple[list[str], list[str], list[str]] | None:
    """(source clock, data, destination clock) lines of one full_clock_expanded report."""
    lines = R.unwrap(text).splitlines()
    # the report header has its own dashed lines; the path table starts at the "Delay type" header
    head = next((i for i, l in enumerate(lines) if "Delay type" in l and "Incr" in l), None)
    if head is None:
        return None
    seps = [i for i, l in enumerate(lines) if i > head and SEP.match(l)]
    if len(seps) < 4:
        return None
    a = lines[seps[0] + 1:seps[1]]
    b = lines[seps[1] + 1:seps[2]]
    c = lines[seps[2] + 1:seps[3]]
    return a, b, c


def seg_elements(lines: list[str]) -> list[dict]:
    out = []
    pending = None
    for line in lines:
        m = R.CELL.search(line)
        if m:
            out.append(dict(kind="cell", ref=m.group(1), delay=float(m.group(3)), out_pin=m.group(4), in_pin=pending))
            pending = None
            continue
        m = G.NET_NAMED.search(line)
        if m:
            out.append(dict(kind="net", delay=float(m.group(2)), net=m.group(3)))
            continue
        tok = line.split()
        if 2 <= len(tok) <= 3 and tok[-2] in ("r", "f") and "(" not in line:
            pending = tok[-1]
    return out


def _key(e):
    return ("net", e["net"]) if e["kind"] == "net" else ("cell", e["out_pin"])


def saif_map(study: Path, design: str) -> dict[str, float]:
    f = study / f"sim_{design}" / "activity.saif"
    if not f.exists():
        return {}
    nets, _ = A.parse_saif(f, strip=f"{A._tb_module(design)}/dut")
    return {k: t1 / (t0 + t1) for k, (t0, t1, tc) in nets.items() if t0 + t1 > 0}


def report_slacks(study: Path, design: str, kind: str, sp: dict, fam: str, bp: dict | None = None):
    f = study / "reports" / f"clk_{kind}_{design}.txt"
    if not f.exists():
        return []
    res = []
    for idx, txt in R.split_reports(f.read_text(encoding="utf-8")):
        m = SLACK.search(txt)
        seg = segments(txt)
        if not m or not seg:
            continue
        slack = float(m.group(1))
        ea, eb, ec = (seg_elements(s) for s in seg)
        common = {_key(e) for e in ea} & {_key(e) for e in ec}
        ea = [e for e in ea if _key(e) not in common]
        ec = [e for e in ec if _key(e) not in common]
        clk_sp = {A._norm(e["net"]): 0.5 for e in ea + ec if e["kind"] == "net"}
        aged = {}
        for model, fn in G.WEIGHT_MODELS.items():
            da = G.path_ageing(ea, clk_sp, {}, fam, fn)[0] if ea else 0.0
            db = G.path_ageing(eb, sp, bp or {}, fam, fn)[0] if eb else 0.0
            dc = G.path_ageing(ec, clk_sp, {}, fam, fn)[0] if ec else 0.0
            aged[model] = (slack - da - db + dc) if kind == "setup" else (slack + da + db - dc)
            aged[model + "_skew"] = dc - da
        res.append((idx, slack, aged, len(common), len(ea) + len(ec)))
    return res


def analyse(study: Path):
    _, belpin, _, part, period = G.load(study)
    models = list(G.WEIGHT_MODELS)
    lines = [f"# Aged setup and hold with the clock tree ({study.name})", "",
             "Weight models as in analyze_aged.py (S2); clock elements at static probability 0.5; common clock path removed.", "",
             "| design | check | paths | fresh worst slack | " + " | ".join(f"aged, {m}" for m in models) +
             " | skew change on the aged worst path, wp224 | routed clock elements (median per path) |", "|---|---|---|---|" + "---|" * len(models) + "---|---|"]
    table = [["design", "part", "check", "paths", "fresh_worst_ns", *[f"aged_{m}_ns" for m in models], "skew_change_wp224_ns",
              "common_elements_median", "routed_clock_elements_median"]]
    for d in sorted(part):
        fam = G.family(part[d])
        sp = saif_map(study, d)
        # physical LUT pin per input pin of this design (7-series pin move), from the setup-path arcs
        bp = {k[2]: v for k, v in belpin.items() if k[0] == d}
        for kind in ("setup", "hold"):
            res = report_slacks(study, d, kind, sp, fam, bp)
            if not res:
                continue
            fresh = min(r[1] for r in res)
            aged = {m: min(r[2][m] for r in res) for m in models}
            worst = min(res, key=lambda r: r[2]["wp224"])
            commons = sorted(r[3] for r in res)
            clk_el = sorted(r[4] for r in res)[len(res) // 2]
            lines.append(f"| {d} | {kind} | {len(res)} | {fresh:.3f} | " + " | ".join(f"{aged[m]:.3f}" for m in models) +
                         f" | {worst[2]['wp224_skew']:+.4f} | {clk_el} |")
            table.append([d, part[d], kind, len(res), fresh, *[aged[m] for m in models], worst[2]["wp224_skew"],
                          commons[len(commons) // 2], clk_el])
    lines += ["", "A negative aged hold slack would be an ageing-induced hold violation. Only routed clock elements are",
              "aged: out of context Vivado books the clock path as one estimated 'net (unset)' (HD.CLK_SRC gives an",
              "estimate, not a routed clock tree), which is not aged; with 0 routed clock elements the skew change is 0",
              "by construction and the result is data-path ageing only. Hold paths are at the fast corner; the",
              "slow-corner coefficients are applied to them unchanged.", ""]
    return "\n".join(lines), table


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    study = Path(argv[0]).resolve()
    md, table = analyse(study)
    out = PV.analysis_target(study, "SUMMARY_clock.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md, encoding="utf-8")
    with open(out.with_name("clock_table.csv"), "w", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerows(table)
    print(md)
    print(f"written: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
