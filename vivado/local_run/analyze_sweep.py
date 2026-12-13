"""Sensitivity analysis of the routing shares to the synthesis/implementation conditions.

    python vivado/local_run/analyze_sweep.py [sweep_dir]    (default vivado/local_run/sweep)

Reads the outputs of run_sweep.tcl and writes sweep_dir/SUMMARY_sweep.md and
sweep_dir/sweep_table.csv:

* f_RO for every (part, grade, corner, style, pin, placement), pooled over chain lengths,
  from the per-stage lines of the timing reports (same parser as analyze_local.py).
* f_path (median of the 50 most critical paths) for every (design, condition, corner).
* Main effects: each factor varied alone from the baseline (first part, commercial grade,
  Slow corner, LUT1 chain, column placement; design condition "base").
* The composition factor rho over the whole sweep (dense placements only, i.e. no
  "spread"), with the sourced r range, and the resulting K and 20-year margin ranges, next
  to the run-3 values and the unconditional envelope.

Caveat: all shares are Vivado net shares (UG906 v2022.2 p.236), so the result says how
stable the *proxy* is across tool conditions, not how accurate the proxy is.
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

from analyze_local import N_CRIT, parse_chain_report  # noqa: E402
import provenance as PV  # noqa: E402
from fpga_aging import celsius_to_kelvin, load_device, required_delay_margin_percent, resource_factor  # noqa: E402
from fpga_aging.params import load_yaml  # noqa: E402

RO_NAME = re.compile(r"^ro_(?P<part>[^_]+)_(?P<grade>[^_]+)_(?P<style>[^_]+)_(?P<pin>[^_]+)_(?P<mode>free|column|one_per_slice|spread)_(?P<n>\d+)_(?P<corner>Slow|Fast)\.txt$")
RO_FACTORS = ("part", "grade", "corner", "style", "pin", "mode")


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def ro_table(sweep: Path) -> dict[tuple, dict]:
    acc: dict[tuple, dict] = {}
    for f in sorted((sweep / "reports").glob("ro_*.txt")):
        m = RO_NAME.match(f.name)
        if not m:
            continue
        luts, nets = parse_chain_report(f.read_text(encoding="utf-8"))
        if not nets:
            continue
        key = tuple(m.group(k) for k in RO_FACTORS)
        d = acc.setdefault(key, {"lut": [], "net": [], "n": []})
        d["lut"] += luts
        d["net"] += nets
        d["n"].append(int(m.group("n")))
    for d in acc.values():
        lut, net = float(np.mean(d["lut"])), float(np.mean(d["net"]))
        d.update(lut_ns=lut, net_ns=net, f_ro=net / (net + lut), n=sorted(set(d["n"])))
    return acc


def design_table(sweep: Path) -> dict[tuple, dict]:
    rows: dict[tuple, list] = defaultdict(list)
    meta: dict[tuple, dict] = {}
    with open(sweep / "design_sweep.csv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            lg, rt, sl = _f(row["logic_ns"]), _f(row["route_ns"]), _f(row["slack_ns"])
            if lg is None or rt is None or sl is None or lg + rt <= 0:
                continue
            if any(int(row[k] or 0) for k in ("n_dsp", "n_bram", "n_clock")):
                continue
            key = (row["design"], row["condition"], row["sweep_corner"])
            rows[key].append((sl, rt / (lg + rt)))
            meta[key] = {"part": row["part"], "period_ns": _f(row["period_ns"]), "wns_ns": _f(row["wns_ns"])}
    out = {}
    for key, r in rows.items():
        r.sort()
        crit = np.array([x[1] for x in r[:N_CRIT]])
        out[key] = dict(meta[key], n_paths=len(r), f_path=float(np.median(crit)),
                        p10=float(np.quantile(crit, .1)), p90=float(np.quantile(crit, .9)))
    return out


def parts_order(ro: dict, info: str = "") -> list[str]:
    """Parts in the order run_sweep.tcl used them (run_info 'parts:' line), else sorted."""
    for line in info.splitlines():
        if line.startswith("parts:"):
            listed = [p for p in line.split(":", 1)[1].split() if any(k[0] == p for k in ro)]
            if listed:
                return listed
    return sorted({k[0] for k in ro})


def baseline_key(ro: dict, info: str = "") -> tuple:
    first = parts_order(ro, info)[0]
    cands = [k for k in ro if k[0] == first and k[1] == "commercial" and k[2] == "Slow"
             and k[3] == "lut1" and k[5] == "column"]
    if not cands:
        raise SystemExit("baseline (first part, commercial, Slow, lut1, column) missing")
    return cands[0]


def pin_separation(ro: dict) -> list[dict]:
    """LUT6 chains on pins A1/A3/A6 at the same part, grade, corner and placement.

    Vivado reports the same LUT cell delay for every pin and books the pin-dependent part
    as net delay (UG906 v2022.2 p.236), so net(A1) - net(A6) and net(A3) - net(A6) per
    stage are the extra input-pin delay of A1 and A3 over A6, as modelled by Vivado."""
    out = []
    for k, a1 in sorted(ro.items()):
        if k[3] != "lut6" or k[4] != "A1":
            continue
        a3 = ro.get(k[:4] + ("A3", k[5]))
        a6 = ro.get(k[:4] + ("A6", k[5]))
        l1 = ro.get(k[:3] + ("lut1", "-", k[5]))
        if not (a3 and a6):
            continue
        out.append(dict(part=k[0], grade=k[1], corner=k[2], mode=k[5],
                        lut_ns=a1["lut_ns"], lut_spread_ns=max(a1["lut_ns"], a3["lut_ns"], a6["lut_ns"])
                        - min(a1["lut_ns"], a3["lut_ns"], a6["lut_ns"]),
                        a1_minus_a6=a1["net_ns"] - a6["net_ns"], a3_minus_a6=a3["net_ns"] - a6["net_ns"],
                        net_a6=a6["net_ns"], net_lut1=l1["net_ns"] if l1 else float("nan")))
    return out


RO_SUBSETS = (
    ("all chain styles", lambda k: True),
    ("two stages per LUT6_2 (Coutet Fig. 111 packing)", lambda k: k[3] == "dual"),
    ("LUT1 (router picks the pin)", lambda k: k[3] == "lut1"),
    ("LUT6 on A6", lambda k: k[3] == "lut6" and k[4] == "A6"),
    ("LUT6 on A1", lambda k: k[3] == "lut6" and k[4] == "A1"),
)


def rho_range(fro: list[float], fpath: list[float], r_lo: float, r_hi: float) -> tuple[float, float]:
    v = [resource_factor(a, b, c) for a in (min(fpath), max(fpath))
         for b in (min(fro), max(fro)) for c in (r_lo, r_hi)]
    return min(v), max(v)


def identical_to_base(des: dict) -> list[tuple]:
    """Conditions whose result equals the base run exactly (same period and f_path)."""
    out = []
    for k, v in sorted(des.items()):
        b = des.get((k[0], "base", k[2]))
        if b and k[1] != "base" and v["period_ns"] == b["period_ns"] and v["f_path"] == b["f_path"] \
                and v["wns_ns"] == b["wns_ns"]:
            out.append(k)
    return out


def main_effects_ro(ro: dict, info: str = "") -> list[tuple[str, str, float, float]]:
    """(factor, level, f_ro, delta) for each single-factor change from the baseline; the
    input-pin factor is taken relative to the LUT6 chain on pin A1."""
    base = baseline_key(ro, info)
    fb = ro[base]["f_ro"]
    out = [("baseline", " / ".join(base), fb, 0.0)]

    def others_equal(key, i):
        return all(key[j] == base[j] for j in range(len(base)) if j != i)

    for i, name in enumerate(RO_FACTORS):
        if name in ("style", "pin"):
            continue
        for key in sorted(ro):
            if key[i] != base[i] and others_equal(key, i):
                out.append((name, key[i], ro[key]["f_ro"], ro[key]["f_ro"] - fb))
    for key in sorted(ro):
        if key[3] != base[3] and key[4] in ("-", "A1") and all(key[j] == base[j] for j in (0, 1, 2, 5)):
            out.append(("style", f"{key[3]} (pin {key[4]})", ro[key]["f_ro"], ro[key]["f_ro"] - fb))
    lut6_a1 = tuple(list(base[:3]) + ["lut6", "A1", base[5]])
    if lut6_a1 in ro:
        f6 = ro[lut6_a1]["f_ro"]
        for key in sorted(ro):
            if key[3] == "lut6" and key[4] != "A1" and all(key[j] == base[j] for j in (0, 1, 2, 5)):
                out.append(("pin (LUT6, vs A1)", key[4], ro[key]["f_ro"], ro[key]["f_ro"] - f6))
    return out


def main_effects_design(des: dict) -> list[tuple[str, str, str, float, float]]:
    out = []
    for design in sorted({k[0] for k in des}):
        b = des.get((design, "base", "Slow"))
        if not b:
            continue
        out.append((design, "base", "Slow", b["f_path"], 0.0))
        for (d, cond, corner), v in sorted(des.items()):
            if d != design or (cond == "base" and corner == "Slow"):
                continue
            out.append((design, cond, corner, v["f_path"], v["f_path"] - b["f_path"]))
    return out


def analyse(sweep: Path) -> tuple[str, list[list]]:
    ro = ro_table(sweep)
    des = design_table(sweep) if (sweep / "design_sweep.csv").exists() else {}
    if not ro:
        raise SystemExit("no ring-oscillator reports in sweep_dir/reports")
    info = (sweep / "run_info.txt").read_text(encoding="utf-8") if (sweep / "run_info.txt").exists() else ""
    p = load_yaml("path_mapping_factors.yaml")
    r_lo, r_hi = p["routing_to_lut_ratio"]["range_used"]
    run3 = p.get("vivado_sta_run3", {})
    m1 = required_delay_margin_percent(load_device("artix7").bti_models("exp"), 20, celsius_to_kelvin(100), 1.05)

    L = ["# Sensitivity of the Vivado routing shares to synthesis/implementation conditions", "",
         "All shares are Vivado net shares (UG906 v2022.2 p.236): this measures the stability of the",
         "proxy across tool conditions, not its accuracy.", ""]
    errs = [l.strip() for l in info.splitlines() if "ERROR" in l]
    if errs:
        L += ["**Errors in run_info.txt** (skipped runs):", *[f"- `{e}`" for e in errs[:30]], ""]

    # ---- RO main effects
    L += ["## Ring-oscillator chain: one factor at a time", "| factor | level | f_RO | Δ vs baseline |", "|---|---|---|---|"]
    for fac, lvl, f, d in main_effects_ro(ro, info):
        L.append(f"| {fac} | {lvl} | {f:.3f} | {d:+.3f} |")
    L.append("")

    # ---- input-pin delay separated from routing
    ps = pin_separation(ro)
    if ps:
        L += ["## Input-pin delay at identical placement (LUT6 on A1 / A3 / A6)",
              "Same part, grade, corner and placement; Vivado gives every pin the same LUT cell delay and books",
              "the pin-dependent part as net delay, so the differences below are input-pin delay, not routing.", "",
              "| part | grade | corner | placement | LUT ns (spread over pins) | net A6 ns | net LUT1 ns | A1 − A6 ns | A3 − A6 ns |",
              "|---|---|---|---|---|---|---|---|---|"]
        for r in ps:
            L.append(f"| {r['part']} | {r['grade']} | {r['corner']} | {r['mode']} | {r['lut_ns']:.3f} ({r['lut_spread_ns']:.3f}) | "
                     f"{r['net_a6']:.3f} | {r['net_lut1']:.3f} | {r['a1_minus_a6']:.3f} | {r['a3_minus_a6']:.3f} |")
        L.append("")

    # ---- RO full table
    L += ["## Ring-oscillator chain: every combination", "| part | grade | corner | style | pin | placement | LUT ns | net ns | f_RO |", "|---|---|---|---|---|---|---|---|---|"]
    for key in sorted(ro):
        d = ro[key]
        L.append(f"| {' | '.join(key)} | {d['lut_ns']:.3f} | {d['net_ns']:.3f} | {d['f_ro']:.3f} |")
    L.append("")

    # ---- design effects
    if des:
        L += ["## Designs: f_path (median of the 50 most critical paths) per condition", "| design | condition | corner | part | period ns | WNS ns | paths | f_path | Δ vs base |", "|---|---|---|---|---|---|---|---|---|"]
        for design, cond, corner, f, d in main_effects_design(des):
            v = des[(design, cond, corner)]
            L.append(f"| {design} | {cond} | {corner} | {v['part']} | {v['period_ns']:.3f} | {v['wns_ns']:+.3f} | {v['n_paths']} | {f:.3f} | {d:+.3f} |")
        L.append("")

    # ---- rho over the sweep
    dense = [d["f_ro"] for k, d in ro.items() if k[5] != "spread"]
    fro = (min(dense), max(dense))
    fpaths = [v["f_path"] for v in des.values()] if des else []
    L += ["## Composition factor over the whole sweep (dense placements, r in sourced range)",
          f"- f_RO over {len(dense)} dense combinations: {fro[0]:.3f}–{fro[1]:.3f}"]
    rows = []
    if fpaths:
        fpa = (min(fpaths), max(fpaths))
        rhos = [resource_factor(a, b, c) for a in fpa for b in fro for c in (r_lo, r_hi)]
        lo, hi = min(rhos), max(rhos)
        L += [f"- f_path over {len(fpaths)} design/condition/corner combinations: {fpa[0]:.3f}–{fpa[1]:.3f}",
              f"- ρ = {lo:.3f}–{hi:.3f}; K = 1.56·ρ = {1.56*lo:.2f}–{1.56*hi:.2f}; 20-year margin {1.56*lo*m1:.1f}–{1.56*hi*m1:.1f} % (κ = 1.56), {lo*m1:.1f}–{2*hi*m1:.1f} % (κ ∈ [1, 2])"]
        if run3:
            r3 = run3.get("rho_dense", [None, None])
            L.append(f"- run 3 (one condition): ρ = {r3[0]:.3f}–{r3[1]:.3f}; unconditional envelope: K 0.474–4.222, {0.474*m1:.1f}–{4.222*m1:.1f} %")
        # per-corner view, since corners are not mixed in practice
        for corner in ("Slow", "Fast"):
            dc = [d["f_ro"] for k, d in ro.items() if k[5] != "spread" and k[2] == corner]
            fc = [v["f_path"] for k, v in des.items() if k[2] == corner]
            if dc and fc:
                rr = [resource_factor(a, b, c) for a in (min(fc), max(fc)) for b in (min(dc), max(dc)) for c in (r_lo, r_hi)]
                L.append(f"- {corner} corner only: f_RO {min(dc):.3f}–{max(dc):.3f}, f_path {min(fc):.3f}–{max(fc):.3f}, ρ {min(rr):.3f}–{max(rr):.3f}")
        rows = []

        # by chain style, and with only the design runs that met timing
        met = [v["f_path"] for v in des.values() if v["wns_ns"] is not None and v["wns_ns"] >= 0]
        failed = sorted({(k[0], k[1]) for k, v in des.items() if v["wns_ns"] is not None and v["wns_ns"] < 0})
        L += ["", "### ρ by oscillator chain style (all corners, dense placements)",
              "| chain style | f_RO | ρ, all design runs | ρ, design runs that met timing | K = 1.56·ρ (all) | 20-year margin, κ = 1.56 (all) |",
              "|---|---|---|---|---|---|"]
        for name, flt in RO_SUBSETS:
            f = [d["f_ro"] for k, d in ro.items() if k[5] != "spread" and flt(k)]
            if not f:
                continue
            a = rho_range(f, fpaths, r_lo, r_hi)
            b = rho_range(f, met, r_lo, r_hi) if met else (float("nan"),) * 2
            L.append(f"| {name} | {min(f):.3f}–{max(f):.3f} | {a[0]:.3f}–{a[1]:.3f} | {b[0]:.3f}–{b[1]:.3f} | "
                     f"{1.56*a[0]:.2f}–{1.56*a[1]:.2f} | {1.56*a[0]*m1:.1f}–{1.56*a[1]*m1:.1f} % |")
            rows.append([name, "all", a[0], a[1], min(f), max(f), min(fpaths), max(fpaths)])
            if met:
                rows.append([name, "timing met", b[0], b[1], min(f), max(f), min(met), max(met)])
        if failed:
            L += ["", f"Design runs with negative WNS after pass 2 ({len(failed)} design/condition pairs; their paths are "
                  "still valid static timing, but of a design that did not close): "
                  + ", ".join(f"{d} {c}" for d, c in failed) + "."]
            if met:
                L.append(f"f_path over the {len(met)} runs that met timing: {min(met):.3f}–{max(met):.3f}.")
        same = identical_to_base(des)
        if same:
            L += ["", "Conditions that reproduce the base run exactly (same period, WNS and f_path), i.e. the "
                  "setting did not change the implementation of that design: "
                  + ", ".join(sorted({f"{d} {c}" for d, c, _ in same})) + "."]
        L += ["", "Per design (all conditions, both corners): "
              + "; ".join(f"{d} {min(v):.3f}–{max(v):.3f} (median {float(np.median(v)):.3f})"
                          for d in sorted({k[0] for k in des})
                          for v in [[x['f_path'] for k, x in des.items() if k[0] == d]]) + "."]
    L.append("")
    return "\n".join(L), rows


if __name__ == "__main__":
    sd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "sweep"
    text, rows = analyse(sd)
    text = PV.stamp(sd) + "\n" + text
    target = PV.analysis_target(sd, "SUMMARY_sweep.md")
    target.write_text(text, encoding="utf-8")
    print("wrote", target)
    with open(target.with_name("sweep_table.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["ro_subset", "design_subset", "rho_min", "rho_max", "f_ro_min", "f_ro_max", "f_path_min", "f_path_max"])
        w.writerows(rows)
    print(text)
