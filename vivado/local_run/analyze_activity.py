#!/usr/bin/env python3
"""Analysis of a run-6 study (run_activity.tcl): switching activity and LUT arc classes of
the critical paths.

    python3 vivado/local_run/analyze_activity.py <study_dir>

Writes SUMMARY_activity.md and activity_table.csv next to the study (or to
results/studies/<run_id>/ when the study is sealed, see provenance.analysis_target).

Questions answered, each with the quantity the paper needs:
  Q1  Are the nets of the critical paths static?  Share of path nets with static
      probability <= SP_STATIC or >= 1 - SP_STATIC (the DC0/DC1 regime of the drift model)
      versus nets near 0.5 (toggling regime, for which Sobas 2023 p.156 reports ~3x less
      degradation at 16 nm; no 28 nm number exists).
  Q2  How fast do they toggle?  Median and maximum signal rate of the path nets, as the
      effective frequency f of the Coutet HCI drift (Eq. 115) instead of the assumed
      continuous 100 MHz.
  Q3  Whole-design static-probability histogram (context for Q1).
  Q4  LUT arc classes: share of LUT arcs on the paths booked at ~0.30 ns, and whether that
      class coincides with a fractured LUT6 site (both 5LUT and 6LUT BELs used) rather than
      with the input pin.
"""

from __future__ import annotations

import csv
import statistics
import re
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance as P  # noqa: E402

SP_STATIC = 0.05          # |SP - 0 or 1| below this: treated as static
ARC_RE = re.compile(r"(LUT[1-6](?:_2)?) \(Prop_lut[1-6](?:_2)?_(I\d)_O[56]?\)\s+([0-9.]+)\s+[0-9.]+\s+([rf])\s+(\S+)/O[56]?")
# UltraScale+ (report_timing names the arc by BEL and site type; the delay is on the next line,
# because the longer site/arc text wraps): "LUT5 (Prop_D5LUT_SLICEL_I1_O)\n   0.193   0.694 r  cell/O"
ARC_RE_USP = re.compile(r"(LUT[1-6](?:_2)?) \(Prop_([A-H])([56])LUT_(SLICE[LM])_(I\d)_O\)\s+([0-9.]+)\s+[0-9.]+\s+([rf])\s+(\S+)/O\b")


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


_TIME_UNITS = {"s": 1.0, "ms": 1e-3, "us": 1e-6, "ns": 1e-9, "ps": 1e-12, "fs": 1e-15}


def _norm(name: str) -> str:
    """Normalise a net name from Vivado or from a SAIF file: drop escapes and spaces."""
    return name.replace("\\", "").replace(" ", "")


def parse_saif(path: Path, strip: str = "") -> tuple[dict[str, tuple[float, float, float]], float]:
    """Minimal SAIF 2.0 reader. Returns ({hierarchical net name: (T0, T1, TC)}, duration in s).
    Hierarchy is joined with '/'; the leading instances in `strip` (e.g. "tb_aes/dut") are
    removed so that names compare with Vivado's net names of the design."""
    text = path.read_text(encoding="utf-8", errors="replace")
    # identifiers may contain escaped characters (\[ \] \/ ...), so an identifier is a run of
    # escaped or ordinary characters; parentheses are separate tokens.
    toks = re.findall(r"\(|\)|(?:\\.|[^\s()\\])+", text)
    unit = 1e-9
    duration = 0.0
    nets: dict[str, tuple[float, float, float]] = {}
    stack: list[str] = []          # keyword stack
    inst: list[str] = []           # instance names
    i = 0
    n = len(toks)
    while i < n:
        t = toks[i]
        if t == "(":
            kw = toks[i + 1] if i + 1 < n else ""
            stack.append(kw)
            if kw == "INSTANCE":
                # xsim names a top elaborated with -generic_top "tb_aes(CLK_HALF_PERIOD=4.948)"
                # (escaped); drop escapes and the parameter suffix (run-6 smoke test 4)
                inst.append(re.sub(r"\(.*\)$", "", _norm(toks[i + 2])))
                i += 3
                continue
            if kw == "TIMESCALE":
                v, u = toks[i + 2], toks[i + 3] if toks[i + 3] != ")" else "ns"
                m = re.match(r"([0-9.]+)\s*([a-z]*)", v + (u if not re.search(r"[a-z]", v) else ""))
                if m:
                    unit = float(m.group(1)) * _TIME_UNITS.get(m.group(2) or "ns", 1e-9)
                i += 2
                continue
            if kw == "DURATION":
                duration = float(toks[i + 2])
                i += 3
                continue
            if kw == "NET":
                i += 2
                continue
            if stack[-2:-1] == ["NET"] or (len(stack) >= 2 and stack[-2] == "NET"):
                # a net entry: ( name (T0 x) (T1 y) ... )
                name = kw
                vals = {}
                j = i + 2
                depth = 1
                while j < n and depth > 0:
                    if toks[j] == "(":
                        if j + 2 < n and toks[j + 1] in ("T0", "T1", "TX", "TC", "IG", "TZ"):
                            try:
                                vals[toks[j + 1]] = float(toks[j + 2])
                            except ValueError:
                                pass
                        depth += 1
                    elif toks[j] == ")":
                        depth -= 1
                    j += 1
                stack.pop()
                full = "/".join(inst + [name])
                if strip:
                    if not full.startswith(strip + "/"):
                        i = j                  # testbench net, not part of the design
                        continue
                    full = full[len(strip) + 1:]
                nets[_norm(full)] = (vals.get("T0", 0.0), vals.get("T1", 0.0), vals.get("TC", 0.0))
                i = j
                continue
            i += 2
            continue
        if t == ")":
            if stack:
                kw = stack.pop()
                if kw == "INSTANCE" and inst:
                    inst.pop()
        i += 1
    return nets, duration * unit


def _tb_module(design: str) -> str:
    design = design.split(".")[0]                 # "<design>.<workload>" (tier workload, activity-9)
    return {"picorv32": "tb_picorv32_activity", "aes": "tb_aes", "sha256": "tb_sha256",
            "serv": "tb_serv_activity", "xgmii_tx": "tb_xgmii_tx"}.get(design, "tb_" + design)


def apply_saif(study: Path, paths: list[dict]) -> dict[str, dict]:
    """Fill static_probability / signal_rate of the path-net rows from sim_<design>/activity.saif
    (in place). Returns per design {"nets_all", "matched", "duration_s", "sp_all"}."""
    info = {}
    by = defaultdict(list)
    for r in paths:
        by[r["design"]].append(r)
    for d, rs in by.items():
        f = study / f"sim_{d}" / "activity.saif"
        if not f.exists() or f.stat().st_size < 64:
            continue
        nets, dur = parse_saif(f, strip=f"{_tb_module(d)}/dut")
        if not nets or dur <= 0:
            continue
        matched = 0
        for r in rs:
            v = nets.get(_norm(r["net"]))
            if v is None:
                continue
            t0, t1, tc = v
            if t0 + t1 <= 0:
                continue
            matched += 1
            r["static_probability"] = f"{t1 / (t0 + t1):.6f}"
            r["signal_rate"] = f"{tc / dur / 1e6:.6f}"           # Mt/s
            r["saif"] = "1"
        sp_all = [t1 / (t0 + t1) for (t0, t1, tc) in nets.values() if t0 + t1 > 0]
        info[d] = {"nets_all": len(sp_all), "matched": matched, "rows": len(rs), "duration_s": dur, "sp_all": sp_all}
    return info


def load_activity(study: Path):
    rows = list(csv.DictReader(open(study / "net_activity.csv", encoding="utf-8")))
    paths = [r for r in rows if r["path_index"] != "ALL"]
    hist = [r for r in rows if r["path_index"] == "ALL"]
    return paths, hist


def path_net_stats(paths: list[dict]) -> dict[str, dict]:
    out = {}
    by = defaultdict(list)
    for r in paths:
        if r["type"].upper().startswith("GLOBAL_CLOCK") or r["net"].split("/")[-1] == "clk":
            continue
        by[r["design"]].append(r)
    for d, rs in by.items():
        sps = [_f(r["static_probability"]) for r in rs]
        sps = [s for s in sps if s is not None]
        saif = any(r["saif"] == "1" for r in rs)
        period = _f(rs[0]["sim_period_ns"])
        fclk_mhz = 1000.0 / period if period else None
        rates = []
        for r in rs:
            sr = _f(r["signal_rate"])
            if sr is None and fclk_mhz and _f(r["toggle_rate"]) is not None:
                sr = _f(r["toggle_rate"]) / 100.0 * fclk_mhz      # TOGGLE_RATE: % of clock cycles
            if sr is not None:
                rates.append(sr)
        n = len(sps)
        static = sum(1 for s in sps if s <= SP_STATIC or s >= 1 - SP_STATIC)
        mid = sum(1 for s in sps if 0.25 <= s <= 0.75)
        default = sum(1 for s in sps if abs(s - 0.5) < 1e-9)
        # signal rate in Mt/s (Vivado SIGNAL_RATE unit) -> toggles per clock cycle
        tpc = [x / fclk_mhz for x in rates] if fclk_mhz else []
        out[d] = {
            "nets": n,
            "saif": saif,
            "sp_static_share": static / n if n else None,
            "sp_mid_share": mid / n if n else None,
            "sp_default_share": default / n if n else None,
            "rate_median_mts": st.median(rates) if rates else None,
            "rate_max_mts": max(rates) if rates else None,
            "tpc_median": st.median(tpc) if tpc else None,
            "tpc_max": max(tpc) if tpc else None,
            "period_ns": period,
        }
    return out


def hist_stats(hist: list[dict]) -> dict[str, dict]:
    out = {}
    by = defaultdict(list)
    for r in hist:
        by[r["design"]].append(r)
    for d, rs in by.items():
        # the ALL rows: net=bin<k>, fanout=count, type=n_all, static_probability=bin lower edge
        counts = {int(r["net"][3:]): int(r["fanout"]) for r in rs}
        nall = int(rs[0]["type"]) if rs[0]["type"] else sum(counts.values())
        static = counts.get(0, 0) + counts.get(19, 0)
        out[d] = {"n_all": nall, "static_share_all": static / nall if nall else None, "bins": counts}
    return out


def arc_classes(study: Path) -> dict[str, dict]:
    """Join the arc delays parsed from the reports with the BEL/sibling info of arcs.csv."""
    arcs = defaultdict(dict)
    if (study / "arcs.csv").exists():
        for r in csv.DictReader(open(study / "arcs.csv", encoding="utf-8")):
            arcs[(r["design"], int(r["path_index"]))][r["cell"]] = r
    out = {}
    for rpt in sorted((study / "reports").glob("des_*_Slow.txt")):
        design = rpt.name[4:-9]
        rows = []
        for i, chunk in enumerate(rpt.read_text(encoding="utf-8").split("#### path ")[1:]):
            idx = int(chunk.split("\n", 1)[0])
            for m in ARC_RE.finditer(chunk):
                ref, pin, delay, edge, cell = m.groups()
                info = arcs.get((design, idx), {}).get(cell, {})
                rows.append({"delay": float(delay), "edge": edge, "pin": pin, "ref": ref,
                             "sibling": info.get("sibling_lut_used", "?"), "bel_pin": info.get("bel_pin", "?")})
        if not rows:
            continue
        slow = [r for r in rows if r["delay"] >= 0.25]
        fast = [r for r in rows if r["delay"] < 0.14]
        mid = [r for r in rows if 0.14 <= r["delay"] < 0.25]

        def share_sibling(rs):
            k = [r for r in rs if r["sibling"] in ("0", "1")]
            return (sum(1 for r in k if r["sibling"] == "1") / len(k)) if k else None

        edges = defaultdict(set)
        for r in rows:
            edges[(r["ref"], r["pin"], r["sibling"])].add((r["edge"], r["delay"]))
        edge_dep = sum(1 for k, v in edges.items() if len({d for _, d in v}) > 1 and len({e for e, _ in v}) > 1)
        out[design] = {
            "arcs": len(rows),
            "share_slow": len(slow) / len(rows),
            "share_mid": len(mid) / len(rows),
            "share_fast": len(fast) / len(rows),
            "slow_on_fractured": share_sibling(slow),
            "fast_on_fractured": share_sibling(fast),
            "slow_pins": sorted({r["pin"] for r in slow}),
            "fast_pins": sorted({r["pin"] for r in fast}),
            "edge_dependent_groups": edge_dep,
            "groups": len(edges),
        }
    return out


def arc_pins(study: Path) -> tuple[dict[str, dict], list[list]]:
    """LUT arcs of the K worst paths (UltraScale+ and 7 series) grouped by the physical LUT input (A1..A6, from
    arcs.csv bel_pin) and the LUT BEL (5LUT/6LUT). The 7-series classes of Q4 (0.124/0.30 ns) do not
    exist on UltraScale+; there Vivado's arc delay is expected to follow the physical pin (paper,
    pin-delay extraction on xczu3eg). Returns per design {(bel, pin): [delays]} and CSV rows."""
    belpin, belof = {}, {}
    if (study / "arcs.csv").exists():
        for r in csv.DictReader(open(study / "arcs.csv", encoding="utf-8")):
            belpin[(r["design"], int(r["path_index"]), r["in_pin"])] = r["bel_pin"].rsplit("/", 1)[-1]
            belof[(r["design"], int(r["path_index"]), r["cell"])] = r["bel"]
    out, rows = {}, [["design", "lut_bel", "physical_pin", "arcs", "delay_min_ns", "delay_median_ns", "delay_max_ns",
                      "distinct_delays", "logical_pins"]]
    for rpt in sorted((study / "reports").glob("des_*_Slow.txt")):
        design = rpt.name[4:-9]
        groups = defaultdict(list)
        logical = defaultdict(set)
        for chunk in rpt.read_text(encoding="utf-8").split("#### path ")[1:]:
            idx = int(chunk.split("\n", 1)[0])
            hits = [(m.group(3), m.group(5), m.group(6), m.group(8)) for m in ARC_RE_USP.finditer(chunk)]
            if not hits:      # 7 series: the BEL comes from arcs.csv
                for m in ARC_RE.finditer(chunk):
                    ref, pin, delay, edge, cell = m.groups()
                    bel = belof.get((design, idx, cell), "")
                    hits.append((bel[1:2] if re.match(r"^[A-H][56]LUT$", bel) else "?", pin, delay, cell))
            for k, pin, delay, cell in hits:
                phys = belpin.get((design, idx, f"{cell}/{pin}"), "?")
                groups[(f"{k}LUT", phys)].append(float(delay))
                logical[(f"{k}LUT", phys)].add(pin)
        if not groups:
            continue
        out[design] = groups
        for (bel, phys), ds in sorted(groups.items()):
            rows.append([design, bel, phys, len(ds), f"{min(ds):.3f}", f"{statistics.median(ds):.3f}", f"{max(ds):.3f}",
                         len(set(ds)), " ".join(sorted(logical[(bel, phys)]))])
    return out, rows


def fmt(x, nd=3):
    if x is None:
        return "n/a"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def analyse(study: Path) -> tuple[str, list[list]]:
    info = (study / "run_info.txt").read_text(encoding="utf-8") if (study / "run_info.txt").exists() else ""
    errs = [l.strip() for l in info.splitlines() if "ERROR" in l or "failed" in l]
    paths, hist = load_activity(study)
    saif_info = apply_saif(study, paths)
    ps = path_net_stats(paths)
    hs = hist_stats(hist)
    for d, si in saif_info.items():           # whole-design histogram from the SAIF
        sp = si["sp_all"]
        hs[d] = {"n_all": len(sp), "static_share_all": (sum(1 for x in sp if x <= SP_STATIC or x >= 1 - SP_STATIC) / len(sp)) if sp else None,
                 "bins": {}}
    ac = arc_classes(study)
    lines = [f"# Run 6: switching activity and LUT arc classes ({study.name})", ""]
    if errs:
        lines += ["Errors / failures logged:", *[f"- {e}" for e in errs], ""]
    for d, si in sorted(saif_info.items()):
        lines.append(f"SAIF {d}: {si['nets_all']} nets, simulated {si['duration_s']*1e6:.1f} us, "
                     f"path-net rows matched {si['matched']}/{si['rows']}")
    if saif_info:
        lines.append("")
    lines += ["## Q1-Q2 Nets of the K worst paths (clock nets excluded)", "",
              "| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | "
              "median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    table = [["design", "nets", "saif", "static_share", "mid_share", "default_share", "rate_median_mts",
              "rate_max_mts", "tpc_median", "tpc_max", "arcs", "share_slow_arcs", "slow_on_fractured", "fast_on_fractured"]]
    for d, s in sorted(ps.items()):
        a = ac.get(d, {})
        lines.append(f"| {d} | {s['nets']} | {s['saif']} | {fmt(s['sp_static_share'])} | {fmt(s['sp_mid_share'])} | "
                     f"{fmt(s['sp_default_share'])} | {fmt(s['rate_median_mts'], 2)} | {fmt(s['rate_max_mts'], 2)} | "
                     f"{fmt(s['tpc_median'])} | {fmt(s['tpc_max'])} |")
        table.append([d, s["nets"], int(s["saif"]), fmt(s["sp_static_share"]), fmt(s["sp_mid_share"]),
                      fmt(s["sp_default_share"]), fmt(s["rate_median_mts"], 2), fmt(s["rate_max_mts"], 2),
                      fmt(s["tpc_median"]), fmt(s["tpc_max"]), a.get("arcs", ""), fmt(a.get("share_slow")),
                      fmt(a.get("slow_on_fractured")), fmt(a.get("fast_on_fractured"))])
        if s["sp_default_share"] is not None and s["sp_default_share"] > 0.9:
            lines.append(f"  WARNING {d}: >90 % of the path nets sit at the default 0.5 -> the SAIF did not match the netlist")
    lines += ["", "## Q3 Static probability of every net of the design", "",
              "| design | nets | share static (first/last 5 % bins) |", "|---|---|---|"]
    for d, h in sorted(hs.items()):
        lines.append(f"| {d} | {h['n_all']} | {fmt(h['static_share_all'])} |")
    lines += ["", "## Q4 LUT arc classes on the K worst paths", "",
              "| design | arcs | ~0.30 ns share | 0.14-0.25 share | ~0.124 share | slow arcs on fractured site | "
              "fast arcs on fractured site | pins (slow) | pins (fast) | edge-dependent groups / groups |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for d, a in sorted(ac.items()):
        lines.append(f"| {d} | {a['arcs']} | {fmt(a['share_slow'])} | {fmt(a['share_mid'])} | {fmt(a['share_fast'])} | "
                     f"{fmt(a['slow_on_fractured'])} | {fmt(a['fast_on_fractured'])} | {' '.join(a['slow_pins'])} | "
                     f"{' '.join(a['fast_pins'])} | {a['edge_dependent_groups']}/{a['groups']} |")
    lines += ["", "Reading: if 'slow arcs on fractured site' is near 1 and 'fast arcs on fractured site' near 0, the",
              "~0.30 ns class is the fractured-LUT6 booking of Vivado, not a pin effect; 'edge-dependent groups' = 0",
              "means the LUT arc delay does not depend on the transition edge (equal-edge assumption of kappa).", ""]
    usp, usp_rows = arc_pins(study)
    if usp:
        lines += ["## Q4b LUT arcs by physical input (K worst paths)", "",
                  "Median arc delay in ns (arcs) per physical LUT input; '?' = physical pin not recorded.", "",
                  "| design | BEL | A1 | A2 | A3 | A4 | A5 | A6 | ? |", "|---|---|---|---|---|---|---|---|---|"]
        for d, g in sorted(usp.items()):
            for bel in ("6LUT", "5LUT", "?LUT"):
                cells = []
                for phys in ("A1", "A2", "A3", "A4", "A5", "A6", "?"):
                    ds = g.get((bel, phys), [])
                    cells.append(f"{statistics.median(ds):.3f} ({len(ds)})" if ds else "-")
                if any(c != "-" for c in cells):
                    lines.append(f"| {d} | {bel} | " + " | ".join(cells) + " |")
        lines.append("")
    return "\n".join(lines) + "\n", table, usp_rows


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    study = Path(argv[0]).resolve()
    md, table, usp_rows = analyse(study)
    out_md = P.analysis_target(study, "SUMMARY_activity.md")
    out_csv = P.analysis_target(study, "activity_table.csv")
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(md, encoding="utf-8")
    with open(out_csv, "w", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerows(table)
    print(md)
    print(f"written: {out_md}\n         {out_csv}")
    if len(usp_rows) > 1:
        out_usp = P.analysis_target(study, "lut_arcs_by_pin.csv")
        with open(out_usp, "w", encoding="utf-8", newline="") as fh:
            csv.writer(fh).writerows(usp_rows)
        print(f"         {out_usp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
