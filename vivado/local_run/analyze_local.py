"""Turn the Vivado CSVs of run_vivado.tcl into routing shares and a narrowed K envelope.

    python vivado/local_run/analyze_local.py [out_dir]     (default vivado/local_run/out)

f_RO per placement mode: the per-stage net and logic delays are the slopes of a linear
fit of route_ns and logic_ns against the number of chain stages; differencing removes the
flip-flops and the first/last nets. f_RO = slope_route / (slope_route + slope_logic).

f_path: route_ns / (logic_ns + route_ns) of the worst mesh paths that contain only LUTs
(no CARRY/DSP/BRAM/clock cells) and at least two logic levels.

Caveat printed with the results: on 7 series Vivado books the variable part of the LUT
delay as net delay (AMD UG906 v2022.2 p.236), so both shares are "Vivado net shares", not
physical routing shares. The sourced ratio r (Sobas, Stott) is a physical ratio from
ring-oscillator measurements. The narrowed envelope is therefore conditional on that
assumption and is reported next to the unconditional one, never instead of it.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from fpga_aging import celsius_to_kelvin, factor_bounds, load_device, required_delay_margin_percent  # noqa: E402

COMPACT_MODES = ("column", "one_per_slice")


def _f(x: str) -> float | None:
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def ro_shares(path: Path) -> dict[str, dict]:
    by_mode: dict[str, list[tuple[int, float, float]]] = {}
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            lg, rt = _f(row["logic_ns"]), _f(row["route_ns"])
            if lg is None or rt is None:
                continue
            by_mode.setdefault(row["mode"], []).append((int(row["n_stages"]), lg, rt))
    out = {}
    for mode, pts in by_mode.items():
        ns = sorted({p[0] for p in pts})
        if len(ns) < 2:
            continue
        n = np.array([p[0] for p in pts], float)
        sl = np.polyfit(n, [p[1] for p in pts], 1)[0]
        sr = np.polyfit(n, [p[2] for p in pts], 1)[0]
        out[mode] = {
            "n_values": ns,
            "logic_per_stage_ns": float(sl),
            "route_per_stage_ns": float(sr),
            "f_ro": float(sr / (sl + sr)),
        }
    return out


def path_shares(path: Path) -> np.ndarray:
    shares = []
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            lg, rt = _f(row["logic_ns"]), _f(row["route_ns"])
            if lg is None or rt is None or lg + rt <= 0:
                continue
            if any(int(row[k] or 0) for k in ("n_carry", "n_dsp", "n_bram", "n_clock")):
                continue
            if int(float(row["logic_levels"] or 0)) < 2:
                continue
            shares.append(rt / (lg + rt))
    return np.array(shares)


def analyse(out_dir: Path) -> str:
    ro = ro_shares(out_dir / "ro_chain_paths.csv")
    fp = path_shares(out_dir / "mesh_paths.csv") if (out_dir / "mesh_paths.csv").exists() else np.array([])
    if not ro:
        raise SystemExit("no usable ring-oscillator rows (need >= 2 chain lengths per mode)")

    m1 = required_delay_margin_percent(load_device("artix7").bti_models("exp"), 20,
                                       celsius_to_kelvin(100), 1.05)
    base = factor_bounds()
    lines = [
        "# Vivado-derived routing shares (local run)",
        "",
        "Caveat: 7-series Vivado reports part of the LUT delay as net delay (UG906 v2022.2",
        "p.236). The shares below are Vivado net shares; the narrowed envelope assumes they",
        "approximate physical routing shares. The unconditional envelope stays the reference.",
        "",
        "## Ring-oscillator chain, per stage",
        "| mode | chain lengths | logic/stage (ns) | net/stage (ns) | f_RO |",
        "|---|---|---|---|---|",
    ]
    for mode, d in ro.items():
        lines.append(f"| {mode} | {d['n_values']} | {d['logic_per_stage_ns']:.3f} | "
                     f"{d['route_per_stage_ns']:.3f} | {d['f_ro']:.3f} |")
    lines.append("")

    if fp.size:
        q10, q50, q90 = np.quantile(fp, [0.1, 0.5, 0.9])
        lines += [
            "## Logic-mesh paths (LUT + routing only, >= 2 levels)",
            f"- paths used: {fp.size}; f_path p10 / median / p90: {q10:.3f} / {q50:.3f} / {q90:.3f}",
            "",
        ]
    else:
        q10 = q50 = q90 = None
        lines += ["## Logic-mesh paths", "- no usable mesh paths (run gen_logic_mesh.py first)", ""]

    def row(label, f_path, f_ro_range):
        b = factor_bounds(f_path=f_path, f_ro_range=f_ro_range)
        return (f"| {label} | {b.k_min:.3f} | {b.k_max:.3f} | "
                f"{b.k_min * m1:.1f}–{b.k_max * m1:.1f} % |")

    lines += [
        "## K envelope and 20-year margin (Artix-7, 100 °C, 1.05 V, static-stress BTI)",
        "| case | K min | K max | margin range |",
        "|---|---|---|---|",
        f"| unconditional (report) | {base.k_min:.3f} | {base.k_max:.3f} | "
        f"{base.k_min * m1:.1f}–{base.k_max * m1:.1f} % |",
    ]
    all_fro = sorted(d["f_ro"] for d in ro.values())
    lines.append(row("f_RO over all modes, f_path free", None, (all_fro[0], all_fro[-1])))
    compact = sorted(ro[m]["f_ro"] for m in COMPACT_MODES if m in ro)
    if compact:
        lines.append(row("f_RO compact modes, f_path free", None, (compact[0], compact[-1])))
    if q50 is not None:
        for lab, f in (("p10", q10), ("median", q50), ("p90", q90)):
            lines.append(row(f"f_RO all modes, f_path {lab}", float(f), (all_fro[0], all_fro[-1])))
    lines += ["", f"(K = 1 margin: {m1:.2f} %)", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    od = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "out"
    text = analyse(od)
    (od / "SUMMARY_local.md").write_text(text, encoding="utf-8")
    print(text)
