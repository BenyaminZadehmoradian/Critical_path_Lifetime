"""Analysis of run 5 (run_resources.tcl): input-pin delay separated from routing.

    python vivado/local_run/analyze_resources.py <study_dir>

Writes SUMMARY_resources.md and resources_table.csv (inside the study while it is not
sealed, otherwise under results/studies/<run_id>/).

Steps
1. Every timing report is parsed into stages: (net into the cell, input pin, cell, cell
   delay). The physical BEL pin of every input comes from pins.csv (get_bel_pins).
2. Pin table: LUT6 chains locked to A1..A6 at identical fixed placements (column,
   one_per_slice) give, per part and corner, the extra delay of pin k over A6 and where
   Vivado books it: in the net into the LUT (dnet_k) or in the LUT cell (dlut_k).
3. Correction (A6-referenced): for every LUT input on pin k, dnet_k is moved from the net
   to the LUT. This removes the part of the pin delay that Vivado books as routing; what
   remains in the net is routing plus the (unknown, small) pin delay of A6 itself, so the
   corrected routing share is still an upper bound, but no longer pin-dependent.
4. f_RO and f_path before and after the correction, per part and corner; f_path from
   the 50 worst paths of every design (LUT-only and carry paths reported apart, DSP/BRAM
   paths excluded); rho over the sourced r range.
5. Comparison with Sobas 2023 Table 3.3 (p.118), the pin delays he extracted on the same
   16 nm device (ZU3EG): A1..A6 = 104, 91, 69, 62, 31, 14 ps.
6. LUT arc delay by the slice output each LUT drives (direct / xMUX / intra-site), for the
   ~0.30 ns arc class of run 6 (docs/IDEA_AUDIT_2026-10.md A5).
7. Routing-node categories of fan-out-1 nets, with a non-negative least-squares fit of
   net delay on node counts and pin (Sobas Eq. 3.12), for reference.
"""

from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import provenance as PV  # noqa: E402
from fpga_aging import resource_factor  # noqa: E402
from fpga_aging.params import load_yaml  # noqa: E402

PINS = ("A1", "A2", "A3", "A4", "A5", "A6")
FIXED_MODES = ("column", "one_per_slice")
N_CRIT = 50
SOBAS_T33_PS = load_yaml("sobas2023_zynqusp_16nm.yaml")["lut_input_delays"]["delay_ps"]   # Table 3.3, p.118

CELL = re.compile(r"(\S+) \((Prop_[^)]*)\)\s+(-?[0-9.]+)\s+-?[0-9.]+\s+[rf]\s+(\S+)")
NET = re.compile(r"net \(fo=(\d+), routed\)\s+(-?[0-9.]+)\s+-?[0-9.]+\s+(\S+)")
RO_FILE = re.compile(r"^ro_(?P<part>[^_]+)_(?P<style>lut1|lut6|dual)_(?P<pin>A\d|-)_"
                     r"(?P<mode>column|one_per_slice|free)_(?P<corner>Slow|Fast|SlowMin)\.txt$")
DES_FILE = re.compile(r"^des_(?P<design>.+)_(?P<part>[^_]+)_(?P<corner>Slow|Fast)\.txt$")


# ---------------------------------------------------------------- parsing
_WRAPPED = re.compile(r"\(Prop_[^)]*\)\s*$")


def unwrap(text: str) -> str:
    """UltraScale+ reports put the delays of a cell on the line after the cell name
    ("LUT6 (Prop_A6LUT_SLICEM_I0_O)" / "   0.179  3.656 r  .../O"); join such pairs so that
    every cell arc is one line, as on 7 series (run 5: no xczu row was parsed before this)."""
    lines = text.splitlines()
    out = []
    i = 0
    while i < len(lines):
        l = lines[i]
        if _WRAPPED.search(l) and i + 1 < len(lines) and re.match(r"^\s+-?[0-9.]+\s+-?[0-9.]+\s+[rf]\s", lines[i + 1]):
            out.append(l.rstrip() + "  " + lines[i + 1].strip())
            i += 2
            continue
        out.append(l)
        i += 1
    return "\n".join(out)


def parse_stages(text: str) -> list[dict]:
    """Data path of one report as stages. Stage 0 is the launch cell (no input net); the
    last stage has cell None (net into the endpoint pin)."""
    stages: list[dict] = []
    net = None
    pin = None
    started = False
    for line in unwrap(text).splitlines():
        if started and "arrival time" in line:
            break
        m = CELL.search(line)
        if m:
            started = True
            stages.append(dict(net_ns=net, net_fo=None if net is None else fo, in_pin=pin,
                               ref=m.group(1), prop=m.group(2), cell_ns=float(m.group(3)),
                               out_pin=m.group(4)))
            net = pin = None
            continue
        if not started:
            continue
        m = NET.search(line)
        if m:
            fo, net = int(m.group(1)), float(m.group(2))
            continue
        tok = line.split()
        if 2 <= len(tok) <= 3 and tok[-2] in ("r", "f") and "(" not in line:
            pin = tok[-1]
    if started and net is not None:
        stages.append(dict(net_ns=net, net_fo=fo, in_pin=pin, ref=None, prop=None, cell_ns=0.0, out_pin=None))
    return stages


def split_reports(text: str) -> list[tuple[int, str]]:
    parts = re.split(r"^#### path (\d+)\s*$", text, flags=re.M)
    return [(int(parts[i]), parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


def load_pins(study: Path) -> dict[tuple[str, int, str], dict]:
    out = {}
    with open(study / "pins.csv", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            bel = r["bel_pin"].rsplit("/", 1)[-1] if r["bel_pin"] not in ("", "?") else "?"
            out[(r["tag"], int(r["path_index"]), r["pin"])] = dict(
                bel=bel, ref=r["ref"], fanout=r["fanout"], nodes=[n for n in r["nodes"].split(";") if n],
                out_site_pin=r.get("out_site_pin") or "", out_route_head=r.get("out_route_head") or "")
    return out


def is_lut(ref: str | None) -> bool:
    return bool(ref) and ref.startswith("LUT")


# ---------------------------------------------------------------- chains
def chain_records(study: Path, pins: dict) -> list[dict]:
    """One record per chain stage input (nets strictly between chain LUTs)."""
    recs = []
    for f in sorted((study / "reports").glob("ro_*.txt")):
        m = RO_FILE.match(f.name)
        if not m:
            continue
        tag = f.name[:-4]
        st = parse_stages(f.read_text(encoding="utf-8"))
        idx = [i for i, s in enumerate(st) if s["ref"] and "g_stage[" in (s["out_pin"] or "")]
        if len(idx) < 2:
            continue
        for i in range(idx[0] + 1, idx[-1] + 1):
            s = st[i]
            if s["ref"] is None or "g_stage[" not in (s["out_pin"] or "") or s["net_ns"] is None:
                continue
            pinfo = pins.get((tag, 0, s["in_pin"]), {})
            recs.append(dict(m.groupdict(), net=s["net_ns"], lut=s["cell_ns"], bel=pinfo.get("bel", "?"),
                             nodes=pinfo.get("nodes", []), fanout=s["net_fo"]))
    return recs


def pin_table(recs: list[dict]) -> dict[tuple[str, str], dict]:
    """(part, corner) -> {pin: dict(net, lut, dnet, dlut)} from LUT6 chains at fixed placement,
    differences taken per placement against A6 and then averaged over placements."""
    acc: dict = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for r in recs:
        if r["style"] == "lut6" and r["mode"] in FIXED_MODES:
            acc[(r["part"], r["corner"])][r["mode"]][r["pin"]].append((r["net"], r["lut"]))
    out = {}
    for key, modes in acc.items():
        per_pin: dict = defaultdict(lambda: defaultdict(list))
        for mode, pins in modes.items():
            if "A6" not in pins:
                continue
            n6 = np.mean([x[0] for x in pins["A6"]])
            l6 = np.mean([x[1] for x in pins["A6"]])
            for p, xs in pins.items():
                n, l = np.mean([x[0] for x in xs]), np.mean([x[1] for x in xs])
                per_pin[p]["net"].append(n)
                per_pin[p]["lut"].append(l)
                per_pin[p]["dnet"].append(n - n6)
                per_pin[p]["dlut"].append(l - l6)
        out[key] = {p: {k: float(np.mean(v)) for k, v in d.items()} for p, d in per_pin.items()}
    return out


def pin_offset(tab: dict, part: str, corner: str, bel: str) -> float:
    """Net-booked pin delay of `bel` relative to A6 (0 if unknown or not a LUT pin)."""
    t = tab.get((part, "Slow" if corner == "SlowMin" and (part, corner) not in tab else corner), {})
    return t.get(bel, {}).get("dnet", 0.0)


def chain_shares(recs: list[dict], tab: dict) -> dict[tuple, dict]:
    acc: dict = defaultdict(lambda: {"net": 0.0, "lut": 0.0, "corr": 0.0, "n": 0, "pins": defaultdict(int)})
    for r in recs:
        key = (r["part"], r["corner"], r["style"], r["pin"], r["mode"])
        d = acc[key]
        off = pin_offset(tab, r["part"], r["corner"], r["bel"])
        d["net"] += r["net"]
        d["lut"] += r["lut"]
        d["corr"] += off
        d["n"] += 1
        d["pins"][r["bel"]] += 1
    out = {}
    for k, d in acc.items():
        tot = d["net"] + d["lut"]
        out[k] = dict(f=d["net"] / tot, f_corr=(d["net"] - d["corr"]) / tot, n=d["n"],
                      net=d["net"] / d["n"], lut=d["lut"] / d["n"], pins=dict(d["pins"]))
    return out


# ---------------------------------------------------------------- designs
def design_records(study: Path, pins: dict, tab: dict) -> dict[tuple, list[dict]]:
    out: dict = defaultdict(list)
    for f in sorted((study / "reports").glob("des_*.txt")):
        m = DES_FILE.match(f.name)
        if not m:
            continue
        tag = f.name[:-4]
        part, corner = m.group("part"), m.group("corner")
        for idx, txt in split_reports(f.read_text(encoding="utf-8")):
            st = parse_stages(txt)
            if not st:
                continue
            refs = [s["ref"] for s in st if s["ref"]]
            if any(r.startswith(("RAMB", "DSP", "FIFO", "BUFG")) for r in refs):
                continue
            net = sum(s["net_ns"] or 0.0 for s in st)
            cell = sum(s["cell_ns"] for s in st)
            corr = 0.0
            pin_counts: dict = defaultdict(int)
            for s in st:
                if is_lut(s["ref"]) and s["in_pin"]:
                    bel = pins.get((tag, idx, s["in_pin"]), {}).get("bel", "?")
                    pin_counts[bel] += 1
                    corr += pin_offset(tab, part, corner, bel)
            tot = net + cell
            if tot <= 0:
                continue
            out[(m.group("design"), part, corner)].append(dict(
                index=idx, f=net / tot, f_corr=(net - corr) / tot, carry=any(r.startswith("CARRY") for r in refs),
                n_lut=sum(is_lut(r) for r in refs), pins=dict(pin_counts)))
    for v in out.values():
        v.sort(key=lambda r: r["index"])
    return out


def design_shares(recs: dict) -> dict[tuple, dict]:
    out = {}
    for key, rows in recs.items():
        top = rows[:N_CRIT]
        lut_only = [r for r in top if not r["carry"]]
        pins: dict = defaultdict(int)
        for r in top:
            for p, c in r["pins"].items():
                pins[p] += c
        out[key] = dict(n=len(top), f=float(np.median([r["f"] for r in top])),
                        f_corr=float(np.median([r["f_corr"] for r in top])),
                        n_carry=sum(r["carry"] for r in top),
                        f_corr_lut_only=float(np.median([r["f_corr"] for r in lut_only])) if lut_only else float("nan"),
                        pins=dict(pins))
    return out


# ---------------------------------------------------------------- LUT output pin vs arc delay (A5)
SLOW_FACTOR = 2.0        # "slow" LUT arc: > 2x the smallest LUT arc of the same part/corner
                         # (run 6, xc7a35t Slow: 0.124 vs 0.295-0.332 ns; quick run 5 Fast:
                         # 0.056 vs 0.137-0.147 ns)


def out_category(site_pin: str) -> str:
    """Slice output a LUT drives: 'direct' (A..H, A_O..H_O), 'xMUX' (AMUX..HMUX),
    'intrasite' (net does not leave the site, e.g. to CARRY4/FF/F7 mux), '?' unknown."""
    if site_pin in ("", "?"):
        return "?"
    if site_pin == "intrasite":
        return "intrasite"
    suf = site_pin.rsplit("/", 1)[-1]
    if suf.endswith("MUX"):
        return "xMUX"
    if re.fullmatch(r"[A-H](_O)?", suf):
        return "direct"
    return "other:" + suf


def route_category(head: str) -> str:
    """Fallback when the site pin is unknown: first node of the net ROUTE, e.g. CLBLM_L_AMUX
    (xMUX) or CLBLM_L_A (direct) on 7 series."""
    if head in ("", "?", "-"):
        return "?"
    suf = head.rsplit("/", 1)[-1]
    if suf.endswith("MUX"):
        return "xMUX"
    if re.search(r"_[A-H](_O)?$", suf):
        return "direct"
    return "other:" + suf


def lut_output_table(study: Path, pins: dict) -> dict[tuple[str, str, str], dict]:
    """Per (part, corner, output category): LUT arcs on the reported design paths, their
    delay median/min/max and the share above SLOW_ARC_NS."""
    acc: dict = defaultdict(list)
    for f in sorted((study / "reports").glob("des_*.txt")):
        m = DES_FILE.match(f.name)
        if not m:
            continue
        tag = f.name[:-4]
        for idx, txt in split_reports(f.read_text(encoding="utf-8")):
            for st in parse_stages(txt):
                if not (is_lut(st["ref"]) and st["in_pin"]):
                    continue
                info = pins.get((tag, idx, st["in_pin"]))
                if info is None:
                    continue
                cat = out_category(info["out_site_pin"])
                if cat == "?":
                    cat = route_category(info["out_route_head"])
                acc[(m.group("part"), m.group("corner"), cat)].append(st["cell_ns"])
    base = defaultdict(lambda: float("inf"))
    for (part, corner, _), v in acc.items():
        base[(part, corner)] = min(base[(part, corner)], min(v))
    out = {}
    for k, v in acc.items():
        a = np.array(v)
        out[k] = dict(n=len(v), median=float(np.median(a)), min=float(a.min()), max=float(a.max()),
                      slow_share=float((a > SLOW_FACTOR * base[k[:2]]).mean()))
    return out


LUT_ARC = re.compile(r"LUT\d \(Prop_[^)]*_I\d_O\)\s+(-?[0-9.]+)\s+-?[0-9.]+\s+([rf])\s")
IN_PIN = re.compile(r"^\s*\S*\s+([rf])\s+\S+/I\d\s*$")


def lut_edge_table(study: Path) -> dict[tuple[str, str, str], dict]:
    """Per (part, corner, input edge -> output edge): LUT arcs on the reported design paths
    and the share of slow arcs (same threshold as lut_output_table). The edge of the LUT
    input is the edge printed on the input-pin line just before the arc."""
    acc: dict = defaultdict(list)
    for f in sorted((study / "reports").glob("des_*.txt")):
        m = DES_FILE.match(f.name)
        if not m:
            continue
        lines = unwrap(f.read_text(encoding="utf-8")).splitlines()
        for i, l in enumerate(lines):
            a = LUT_ARC.search(l)
            if not a or i == 0:
                continue
            pi = IN_PIN.match(lines[i - 1])
            ein = pi.group(1) if pi else "?"
            acc[(m.group("part"), m.group("corner"), f"{ein}->{a.group(2)}")].append(float(a.group(1)))
    base = defaultdict(lambda: float("inf"))
    for (part, corner, _), v in acc.items():
        base[(part, corner)] = min(base[(part, corner)], min(v))
    return {k: dict(n=len(v), median=float(np.median(v)),
                    slow_share=float((np.array(v) > SLOW_FACTOR * base[k[:2]]).mean()))
            for k, v in acc.items()}


# ---------------------------------------------------------------- node regression (Sobas Eq. 3.12)
def node_category(node: str) -> str:
    w = node.split("/", 1)[-1]
    w = re.sub(r"_(L|R|E|W|N|S)\d*$", "", w)
    w = re.sub(r"\d+$", "", w)
    w = re.sub(r"(BEG|END|MID)\d*$", "", w)
    return w or "?"


def node_fit(recs: list[dict], part: str, corner: str) -> tuple[dict, float, int] | None:
    rows = [r for r in recs if r["part"] == part and r["corner"] == corner and r["nodes"] and r["bel"] in PINS]
    if len(rows) < 10:
        return None
    cats = sorted({node_category(n) for r in rows for n in r["nodes"]})
    cols = cats + [f"pin_{p}" for p in PINS]
    X = np.zeros((len(rows), len(cols)))
    y = np.array([r["net"] for r in rows])
    for i, r in enumerate(rows):
        for n in r["nodes"]:
            X[i, cols.index(node_category(n))] += 1
        X[i, cols.index(f"pin_{r['bel']}")] = 1
    from scipy.optimize import nnls
    coef, _ = nnls(X, y)
    resid = float(np.sqrt(np.mean((X @ coef - y) ** 2)))
    return dict(zip(cols, coef.tolist())), resid, len(rows)


# ---------------------------------------------------------------- summary
def rho_range(fro, fpath, r_lo, r_hi):
    v = [resource_factor(a, b, c) for a in (min(fpath), max(fpath)) for b in (min(fro), max(fro)) for c in (r_lo, r_hi)]
    return min(v), max(v)


def analyse(study: Path) -> tuple[str, list[list]]:
    pins = load_pins(study)
    recs = chain_records(study, pins)
    tab = pin_table(recs)
    ch = chain_shares(recs, tab)
    des = design_shares(design_records(study, pins, tab))
    info = (study / "run_info.txt").read_text(encoding="utf-8") if (study / "run_info.txt").exists() else ""
    r_lo, r_hi = load_yaml("path_mapping_factors.yaml")["routing_to_lut_ratio"]["range_used"]

    L = ["# Run 5: input-pin delay separated from routing", ""]
    errs = [l.strip() for l in info.splitlines() if "ERROR" in l]
    if errs:
        L += ["**Errors in run_info.txt:**", *[f"- `{e}`" for e in errs[:40]], ""]

    L += ["## Pin delay relative to A6 (LUT6 chains, identical fixed placements)",
          "dnet: extra delay booked in the net into the LUT; dlut: extra delay booked in the LUT cell.", "",
          "| part | corner | pin | net ns | LUT ns | dnet ns | dlut ns | total ns | booked as net |",
          "|---|---|---|---|---|---|---|---|---|"]
    for (part, corner), t in sorted(tab.items()):
        for p in PINS:
            if p not in t:
                continue
            d = t[p]
            tot = d["dnet"] + d["dlut"]
            frac = f"{d['dnet'] / tot:.2f}" if abs(tot) > 1e-6 else "–"
            L.append(f"| {part} | {corner} | {p} | {d['net']:.3f} | {d['lut']:.3f} | {d['dnet']:+.3f} | {d['dlut']:+.3f} | {tot:+.3f} | {frac} |")
    L += ["", "Sobas 2023, Table 3.3 (p.118), ZU3EG, relative to A6: "
          + ", ".join(f"{p} {SOBAS_T33_PS[p] - SOBAS_T33_PS['A6']} ps" for p in PINS[:-1]) + "."]
    for (part, corner), t in sorted(tab.items()):
        if part.startswith("xczu") and all(p in t for p in PINS):
            ours = {p: 1000 * (t[p]["dnet"] + t[p]["dlut"]) for p in PINS}
            sob = {p: SOBAS_T33_PS[p] - SOBAS_T33_PS["A6"] for p in PINS}
            c = np.corrcoef([ours[p] for p in PINS], [sob[p] for p in PINS])[0, 1]
            L.append(f"- {part} {corner}: this run " + ", ".join(f"{p} {ours[p]:.0f}" for p in PINS[:-1])
                     + f" ps; correlation with Table 3.3 {c:.2f}.")
    L.append("")

    L += ["## Oscillator chains: net share before and after the pin correction",
          "| part | corner | style | locked pin | placement | pins used | LUT ns | net ns | f_RO | f_RO corrected |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for k in sorted(ch):
        d = ch[k]
        pins_used = " ".join(f"{p}×{c}" for p, c in sorted(d["pins"].items()))
        L.append(f"| {' | '.join(k)} | {pins_used} | {d['lut']:.3f} | {d['net']:.3f} | {d['f']:.3f} | {d['f_corr']:.3f} |")
    L.append("")

    L += ["## Designs: median of the 50 worst paths (DSP/BRAM paths excluded)",
          "| design | part | corner | paths | with CARRY | f_path | f_path corrected | corrected, LUT-only paths | LUT input pins on these paths |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k in sorted(des):
        d = des[k]
        pins_used = " ".join(f"{p}×{c}" for p, c in sorted(d["pins"].items()))
        L.append(f"| {' | '.join(k)} | {d['n']} | {d['n_carry']} | {d['f']:.3f} | {d['f_corr']:.3f} | {d['f_corr_lut_only']:.3f} | {pins_used} |")
    L.append("")

    rows = []
    L += ["## Composition factor, before and after the pin correction",
          f"r ∈ [{r_lo}, {r_hi}]; dense placements (column, one_per_slice, free); f_path over the design medians.", "",
          "| part | corner | oscillator chain | f_RO | f_path | ρ | f_RO corrected | f_path corrected | ρ corrected |",
          "|---|---|---|---|---|---|---|---|---|"]
    parts = sorted({k[0] for k in ch} | {k[1] for k in des})
    for part in parts:
        for corner in ("Slow", "Fast"):
            fp = [d["f"] for k, d in des.items() if k[1] == part and k[2] == corner]
            fpc = [d["f_corr"] for k, d in des.items() if k[1] == part and k[2] == corner]
            if not fp:
                continue
            for name, flt in (("all styles", lambda k: True), ("dual (Coutet packing)", lambda k: k[2] == "dual"),
                              ("lut1", lambda k: k[2] == "lut1")):
                sel = [d for k, d in ch.items() if k[0] == part and k[1] == corner and flt(k)]
                if not sel:
                    continue
                fr = [d["f"] for d in sel]
                frc = [d["f_corr"] for d in sel]
                a = rho_range(fr, fp, r_lo, r_hi)
                b = rho_range(frc, fpc, r_lo, r_hi)
                L.append(f"| {part} | {corner} | {name} | {min(fr):.3f}–{max(fr):.3f} | {min(fp):.3f}–{max(fp):.3f} | "
                         f"{a[0]:.3f}–{a[1]:.3f} | {min(frc):.3f}–{max(frc):.3f} | {min(fpc):.3f}–{max(fpc):.3f} | {b[0]:.3f}–{b[1]:.3f} |")
                rows.append([part, corner, name, min(fr), max(fr), min(fp), max(fp), a[0], a[1],
                             min(frc), max(frc), min(fpc), max(fpc), b[0], b[1]])
    L.append("")

    lot = lut_output_table(study, pins)
    L += ["## LUT arc delay by slice output (finding A5)",
          f"All LUT arcs on the reported design paths; 'slow' = booked above {SLOW_FACTOR:g} x the smallest LUT arc of the part/corner.",
          "If the slow class is the output mux, xMUX rows have slow share near 1 and direct rows near 0.", "",
          "| part | corner | LUT output | arcs | median ns | min ns | max ns | slow share |",
          "|---|---|---|---|---|---|---|---|"]
    for k in sorted(lot):
        d = lot[k]
        L.append(f"| {' | '.join(k)} | {d['n']} | {d['median']:.3f} | {d['min']:.3f} | {d['max']:.3f} | {d['slow_share']:.3f} |")
    L.append("")
    let = lut_edge_table(study)
    L += ["## LUT arc delay by input -> output edge (finding A5, edge dependence of the booking)",
          "If the slow class is an edge-dependent arc, its share differs strongly between the four edge pairs.", "",
          "| part | corner | input -> output edge | arcs | median ns | slow share |",
          "|---|---|---|---|---|---|"]
    for k in sorted(let):
        d = let[k]
        L.append(f"| {' | '.join(k)} | {d['n']} | {d['median']:.3f} | {d['slow_share']:.3f} |")
    L.append("")

    L += ["## Routing-node fit of fan-out-1 nets (Sobas Eq. 3.12, non-negative least squares)", ""]
    for part in parts:
        for corner in ("SlowMin", "Slow"):
            res = node_fit(recs, part, corner)
            if not res:
                continue
            coef, resid, n = res
            items = sorted(((k, v) for k, v in coef.items() if v > 0), key=lambda kv: -kv[1])
            L.append(f"- {part} {corner}: {n} nets, RMS residual {1000 * resid:.1f} ps; "
                     + ", ".join(f"{k} {1000 * v:.0f} ps" for k, v in items[:16]))
    L.append("")
    return "\n".join(L), rows


HEADER = ["part", "corner", "chain", "f_ro_min", "f_ro_max", "f_path_min", "f_path_max", "rho_min", "rho_max",
          "f_ro_corr_min", "f_ro_corr_max", "f_path_corr_min", "f_path_corr_max", "rho_corr_min", "rho_corr_max"]

if __name__ == "__main__":
    sd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "resources"
    text, rows = analyse(sd)
    target = PV.analysis_target(sd, "SUMMARY_resources.md")
    target.write_text(PV.stamp(sd) + "\n" + text, encoding="utf-8")
    with open(target.with_name("resources_table.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        w.writerows(rows)
    print("wrote", target)
    print(text)
