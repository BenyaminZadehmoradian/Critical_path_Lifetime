"""Turn the outputs of run_vivado.tcl into routing shares and a narrowed K envelope.

    python vivado/local_run/analyze_local.py [out_dir]     (default vivado/local_run/out)

f_RO per placement mode, from the full timing reports (reports/ro_<mode>_<n>.txt): mean
delay of the chain LUTs (g_stage[i].u_lut) and of the nets between them (n[1]..n[N-1]),
pooled over all chain lengths; f_RO = net / (net + LUT). The flip-flops, the extra LUT1
Vivado inserts after the launch flip-flop, and the first/last nets are excluded. A linear
fit of the CSV route/logic totals against N is printed as a cross-check.

f_path per design: route_ns / (logic_ns + route_ns) of the worst setup path per endpoint,
for the 50 most critical paths and for all exported paths, with and without CARRY cells.

Caveat printed with the results: on 7 series Vivado books the variable (pin-dependent)
part of the LUT delay as net delay (AMD UG906 v2022.2 p.236), so both shares are "Vivado
net shares", not physical routing shares, while the ratio r (Sobas, Stott) is physical.
The narrowed envelope is therefore conditional and is reported next to the unconditional
one, never instead of it.
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import provenance as PV  # noqa: E402
from fpga_aging import celsius_to_kelvin, factor_bounds, load_device, required_delay_margin_percent  # noqa: E402

DENSE_MODES = ("free", "column", "one_per_slice")   # all within one slice column; "spread" is the extreme
LUT_LINE = re.compile(r"\b(LUT\d\w*) \(Prop_\w+\)\s+([0-9.]+)\s+[0-9.]+\s+[rf]\s+(\S+)")
NET_LINE = re.compile(r"net \(fo=\d+, routed\)\s+([0-9.]+)\s+[0-9.]+\s+(\S+)")
N_CRIT = 50


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def parse_chain_report(text: str) -> tuple[list[float], list[float]]:
    """(LUT delays of the chain stages, delays of the nets between consecutive stages).

    Position-based, so it works for every chain style: in the data path (from the launch
    flip-flop's clock-to-Q to the capture flip-flop), chain LUTs are the cells whose name
    contains "g_stage[" (LUT1/LUT6 cells, or the LUT5/LUT6 halves of a LUT6_2); the nets
    kept are those strictly between the first and the last chain LUT. The extra LUT1 after
    the launch register, the net into the first stage and the net to the capture register
    are excluded. Run 4 showed that LUT6_2 nets are named by pin (u_lut/I1), not n[k].
    """
    lines = text.splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if "Prop_fdre_C_Q" in l)
    except StopIteration:
        start = 0
    seq = []
    for l in lines[start:]:
        if "capture_ff_reg/D" in l and "net" not in l:
            break
        m = LUT_LINE.search(l)
        if m:
            seq.append(("lut", float(m.group(2)), m.group(3)))
            continue
        m = NET_LINE.search(l)
        if m:
            seq.append(("net", float(m.group(1)), m.group(2)))
    idx = [i for i, (k, _, name) in enumerate(seq) if k == "lut" and "g_stage[" in name]
    if not idx:
        return [], []
    luts = [seq[i][1] for i in idx]
    nets = [d for k, d, _ in seq[idx[0] + 1: idx[-1]] if k == "net"]
    return luts, nets


def ro_shares(out_dir: Path) -> dict[str, dict]:
    rep = out_dir / "reports"
    out: dict[str, dict] = {}
    for f in sorted(rep.glob("ro_*_*.txt")):
        m = re.match(r"ro_(.+)_(\d+)\.txt$", f.name)
        if not m:
            continue
        luts, nets = parse_chain_report(f.read_text(encoding="utf-8"))
        if not nets:
            continue
        d = out.setdefault(m.group(1), {"lut": [], "net": [], "n_values": []})
        d["lut"] += luts
        d["net"] += nets
        d["n_values"].append(int(m.group(2)))
    for d in out.values():
        lut, net = float(np.mean(d["lut"])), float(np.mean(d["net"]))
        d.update(lut_ns=lut, net_ns=net, net_min=float(np.min(d["net"])),
                 net_max=float(np.max(d["net"])), f_ro=net / (net + lut))
        d["n_values"].sort()
    return out


def ro_regression(path: Path) -> dict[str, float]:
    pts: dict[str, list] = {}
    with open(path, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            lg, rt = _f(row["logic_ns"]), _f(row["route_ns"])
            if lg is not None and rt is not None:
                pts.setdefault(row["mode"], []).append((int(row["n_stages"]), lg, rt))
    out = {}
    for mode, p in pts.items():
        if len({x[0] for x in p}) >= 2:
            n = [x[0] for x in p]
            sl = np.polyfit(n, [x[1] for x in p], 1)[0]
            sr = np.polyfit(n, [x[2] for x in p], 1)[0]
            out[mode] = float(sr / (sl + sr))
    return out


def design_shares(path: Path) -> dict[str, dict]:
    rows: dict[str, list] = {}
    with open(path, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            lg, rt, sl = _f(row["logic_ns"]), _f(row["route_ns"]), _f(row["slack_ns"])
            if lg is None or rt is None or lg + rt <= 0 or sl is None:
                continue
            special = any(int(row[k] or 0) for k in ("n_dsp", "n_bram", "n_clock"))
            if special:
                continue
            rows.setdefault(row["design"], []).append(
                (sl, rt / (lg + rt), int(row["n_carry"] or 0) == 0, _f(row["period_ns"])))
    out = {}
    for name, r in rows.items():
        r.sort(key=lambda x: x[0])
        crit = r[:N_CRIT]
        lut_only = [x for x in r if x[2]]
        out[name] = {
            "period_ns": r[0][3],
            "n_paths": len(r),
            "crit": np.array([x[1] for x in crit]),
            "all": np.array([x[1] for x in r]),
            "lut_only": np.array([x[1] for x in lut_only]),
        }
    return out


def _env(f_path_range, f_ro_range):
    lo, hi = [], []
    for fp in ([None] if f_path_range is None else f_path_range):
        b = factor_bounds(f_path=fp, f_ro_range=f_ro_range)
        lo.append(b.k_min)
        hi.append(b.k_max)
    return min(lo), max(hi)


def analyse(out_dir: Path) -> str:
    ro = ro_shares(out_dir)
    if not ro:
        raise SystemExit("no ring-oscillator reports found in out_dir/reports")
    reg = ro_regression(out_dir / "ro_chain_paths.csv") if (out_dir / "ro_chain_paths.csv").exists() else {}
    des = design_shares(out_dir / "design_paths.csv") if (out_dir / "design_paths.csv").exists() else {}
    info = (out_dir / "run_info.txt").read_text(encoding="utf-8") if (out_dir / "run_info.txt").exists() else ""
    m1 = required_delay_margin_percent(load_device("artix7").bti_models("exp"), 20,
                                       celsius_to_kelvin(100), 1.05)
    q = lambda a, p: float(np.quantile(a, p))  # noqa: E731

    lines = [
        "# Vivado-derived routing shares (local run)",
        "",
        "Caveat: 7-series Vivado reports the variable part of the LUT delay as net delay",
        "(UG906 v2022.2 p.236). The shares below are Vivado net shares; the narrowed envelope",
        "assumes they approximate physical routing shares. The unconditional envelope stays",
        "the reference.",
        "",
    ]
    errs = [l for l in info.splitlines() if "ERROR" in l]
    if errs:
        lines += ["**Errors in run_info.txt:**", *[f"- `{e.strip()}`" for e in errs[:20]], ""]

    lines += [
        "## Ring-oscillator chain, per stage (from the full timing reports)",
        "| mode | chain lengths | LUT (ns) | net mean (ns) | net min–max (ns) | f_RO | f_RO (fit of totals) |",
        "|---|---|---|---|---|---|---|",
    ]
    for mode, d in ro.items():
        lines.append(f"| {mode} | {d['n_values']} | {d['lut_ns']:.3f} | {d['net_ns']:.3f} | "
                     f"{d['net_min']:.3f}–{d['net_max']:.3f} | {d['f_ro']:.3f} | "
                     f"{reg.get(mode, float('nan')):.3f} |")
    lines.append("")

    fp_range = None
    if des:
        lines += [
            f"## Real designs (out of context, at their own timing limit; {N_CRIT} most critical paths)",
            "| design | period (ns) | paths | f_path crit p10 / median / p90 | all paths median | LUT-only median |",
            "|---|---|---|---|---|---|",
        ]
        crit_all = []
        for name, d in des.items():
            c = d["crit"]
            crit_all.append(c)
            lut_med = f"{q(d['lut_only'], 0.5):.3f}" if d["lut_only"].size else "—"
            lines.append(f"| {name} | {d['period_ns']:.3f} | {d['n_paths']} | "
                         f"{q(c, .1):.3f} / {q(c, .5):.3f} / {q(c, .9):.3f} | {q(d['all'], .5):.3f} | {lut_med} |")
        meds = sorted(q(d["crit"], 0.5) for d in des.values())
        fp_range = (meds[0], meds[-1])
        lines += ["", f"Range of the design medians: f_path = {fp_range[0]:.3f}–{fp_range[1]:.3f} "
                  "(the 50 paths of a design mostly belong to one cone, so the medians are the sample)", ""]

    base = factor_bounds()
    all_fro = sorted(d["f_ro"] for d in ro.values())
    dense = sorted(ro[m]["f_ro"] for m in DENSE_MODES if m in ro)
    cases = [("f_RO all placements, f_path free", None, (all_fro[0], all_fro[-1]))]
    if dense:
        cases.append(("f_RO dense placements, f_path free", None, (dense[0], dense[-1])))
    if fp_range:
        cases.append(("f_RO all placements, f_path = design medians", fp_range, (all_fro[0], all_fro[-1])))
        if dense:
            cases.append(("f_RO dense, f_path = design medians", fp_range, (dense[0], dense[-1])))
    lines += [
        "## K envelope and 20-year margin (Artix-7, 100 °C, 1.05 V, static-stress BTI)",
        "| case | K min | K max | margin range |",
        "|---|---|---|---|",
        f"| unconditional (report) | {base.k_min:.3f} | {base.k_max:.3f} | "
        f"{base.k_min * m1:.1f}–{base.k_max * m1:.1f} % |",
    ]
    for label, fpr, fro in cases:
        lo, hi = _env(fpr, fro)
        lines.append(f"| {label} | {lo:.3f} | {hi:.3f} | {lo * m1:.1f}–{hi * m1:.1f} % |")
    lines += ["", f"(K = 1 margin: {m1:.2f} %; κ range [1, 2] unchanged, from Coutet Fig. 105)", ""]

    # Direction of the Vivado-proxy bias: move delta ns per LUT from net to logic.
    if des and "column" in ro:
        lines += ["## Sensitivity to LUT delay booked as net (δ per LUT moved from net to logic)",
                  "| δ (ns) | f_RO column | f_path picorv32 | ρ at r = 0.5 |", "|---|---|---|---|"]
        for delta in (0.0, 0.03, 0.05, 0.08):
            fro = (ro["column"]["net_ns"] - delta) / (ro["column"]["net_ns"] + ro["column"]["lut_ns"])
            fpa = design_shares_shifted(out_dir / "design_paths.csv", "picorv32", delta)
            rho = (1 - fpa * 0.5) / (1 - fro * 0.5)
            lines.append(f"| {delta:.2f} | {fro:.3f} | {fpa:.3f} | {rho:.3f} |")
        lines.append("")
    return "\n".join(lines)


def design_shares_shifted(path: Path, design: str, delta: float) -> float:
    """Median net share of the 50 most critical LUT-only-or-carry paths of one design after
    moving delta ns per LUT from net to logic (total delay unchanged)."""
    rows = []
    with open(path, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["design"] != design:
                continue
            lg, rt, sl = _f(row["logic_ns"]), _f(row["route_ns"]), _f(row["slack_ns"])
            if lg is None or rt is None or sl is None or lg + rt <= 0:
                continue
            n_lut = int(row["n_lut"] or 0)
            rows.append((sl, max(rt - delta * n_lut, 0.0) / (lg + rt)))
    rows.sort()
    return float(np.median([x[1] for x in rows[:N_CRIT]]))


if __name__ == "__main__":
    od = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "out"
    text = PV.stamp(od) + "\n" + analyse(od)
    target = PV.analysis_target(od, "SUMMARY_local.md")
    target.write_text(text, encoding="utf-8")
    print("wrote", target)
    print(text)
