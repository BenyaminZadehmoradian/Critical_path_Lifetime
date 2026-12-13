"""Power, junction temperature and vectorless activity of an activity study of tier power
(run_activity.tcl, studies S7 and S8 of docs/STUDY_PLAN_2026-10-24.md).

    python3 vivado/local_run/analyze_power.py <activity study dir of tier power>

S8  power.csv: Vivado's total / dynamic / static power and junction temperature (UG907) per design,
    activity source (vectorless, SAIF) and ambient temperature. The 20-year BTI envelope g scales
    with temperature as the Coutet (28 nm) / Sobas (16 nm) model (params/*.yaml, both voltage
    forms, DC0/DC1 envelope at 1.05 V / 0.90 V); the margin at Tj is the 100 degC margin times
    g(Tj) / g(100 degC).
S7  reports/swact_<design>_<mode>.txt: the static probability Vivado assigns to the nets of the K
    worst paths. Compared with the SAIF values parsed by analyze_activity.py (saif mode: Vivado
    must reproduce them; vectorless mode: the error a designer without a testbench would make),
    and the aged margin of analyze_aged.py recomputed with the vectorless probabilities.

Writes SUMMARY_power.md, power_table.csv, vectorless_table.csv.
"""
from __future__ import annotations

import csv
import re
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))
import analyze_activity as A  # noqa: E402
import analyze_aged as G  # noqa: E402
import provenance as PV  # noqa: E402

V_ENV = {"7s": ("artix7", 1.05), "usp": ("zynq_usp", 0.90)}


def g_envelope(fam: str, T_C: float) -> float:
    from fpga_aging.params import load_device
    key, V = V_ENV[fam]
    d = load_device(key)
    ms = d.bti_models("exp") + d.bti_models("pow")
    return max(abs(float(m.drift_percent(20 * 8760.0, T_C + 273.15, V))) for m in ms)


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


SWACT_LINE = re.compile(r"^\s*(\S+):\s+static probability\s*=\s*(-?[0-9.eE+-]+)\s*\((\w)\)")


def swact_sources(path: Path) -> dict[str, int]:
    """How Vivado obtained each value: S simulated (SAIF), P propagated, D default (UG907)."""
    n = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            m = SWACT_LINE.match(line)
            if m:
                n[m.group(3)] = n.get(m.group(3), 0) + 1
    return n


def parse_swact(path: Path) -> dict[str, float]:
    """{normalised net: static probability} from a report_switching_activity table."""
    out = {}
    if not path.exists():
        return out
    col = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        # Vivado 2025.2 form: "<net>:  static probability = 0.85 (S)  signal rate = 22.9 (S)"
        m = SWACT_LINE.match(line)
        if m:
            out[A._norm(m.group(1))] = float(m.group(2))
            continue
        if "|" not in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if col is None:
            for i, c in enumerate(cells):
                if re.search(r"static\s*prob", c, re.I):
                    col = i
            continue
        if len(cells) > col and cells[0]:
            v = _f(cells[col])
            if v is not None:
                out[A._norm(cells[0])] = v
    return out


def analyse(study: Path):
    lines = [f"# Power, junction temperature and vectorless activity ({study.name})", ""]
    prow = list(csv.DictReader(open(study / "power.csv", encoding="utf-8"))) if (study / "power.csv").exists() else []
    _, _, _, part, _ = G.load(study)
    ptable = [["design", "part", "mode", "ambient_C", "total_W", "dynamic_W", "static_W", "tj_C", "tj_minus_ambient_C",
               "g_ratio_tj_to_100C"]]
    lines += ["## S8 Power and junction temperature (Vivado, default board / heat sink)", "",
              "| design | mode | ambient | total W | dynamic W | Tj | Tj - ambient | g(Tj)/g(100 degC) |", "|---|---|---|---|---|---|---|---|"]
    for r in prow:
        tj, amb = _f(r["tj_C"]), _f(r["ambient_C"])
        fam = G.family(part.get(r["design"], "xc7"))
        gr = g_envelope(fam, tj) / g_envelope(fam, 100.0) if tj is not None else None
        ptable.append([r["design"], part.get(r["design"], ""), r["mode"], amb, r["total_W"], r["dynamic_W"], r["static_W"],
                       tj, None if tj is None or amb is None else round(tj - amb, 2), None if gr is None else round(gr, 4)])
        lines.append(f"| {r['design']} | {r['mode']} | {r['ambient_C']} | {r['total_W']} | {r['dynamic_W']} | {r['tj_C']} | "
                     f"{'' if tj is None else f'{tj - amb:.1f}'} | {'' if gr is None else f'{gr:.3f}'} |")
    # S7: Vivado's static probability vs the SAIF parse
    paths, _ = A.load_activity(study)
    A.apply_saif(study, paths)
    saif_sp = defaultdict(dict)
    for r in paths:
        v = A._f(r.get("static_probability"))
        if v is not None and r.get("saif") == "1":
            saif_sp[r["design"]][A._norm(r["net"])] = v
    vtable = [["design", "mode", "path_nets_matched", "median_abs_diff_to_saif", "share_static_vivado", "share_static_saif"]]
    lines += ["", "## S7 Static probability of the path nets: Vivado (vectorless / from the SAIF) vs the SAIF parse", "",
              "| design | mode | nets matched | median abs difference | quasi-static share, Vivado | quasi-static share, SAIF | Vivado source of the values (S sim / P propagated / D default) |",
              "|---|---|---|---|---|---|---|"]
    vec_override = {}
    for d in sorted(saif_sp):
        for mode in ("vectorless", "saif"):
            swf = study / "reports" / f"swact_{d}_{mode}.txt"
            v = parse_swact(swf)
            src = " ".join(f"{k}:{n}" for k, n in sorted(swact_sources(swf).items())) or "-"
            common = [n for n in saif_sp[d] if n in v]
            if not common:
                lines.append(f"| {d} | {mode} | 0 | - | - | - | {src} |")
                vtable.append([d, mode, 0, "", "", ""])
                continue
            diff = st.median(abs(v[n] - saif_sp[d][n]) for n in common)
            stat = lambda x: x <= A.SP_STATIC or x >= 1 - A.SP_STATIC  # noqa: E731
            sv = sum(stat(v[n]) for n in common) / len(common)
            ss = sum(stat(saif_sp[d][n]) for n in common) / len(common)
            lines.append(f"| {d} | {mode} | {len(common)} | {diff:.3f} | {sv:.3f} | {ss:.3f} | {src} |")
            vtable.append([d, mode, len(common), round(diff, 4), round(sv, 4), round(ss, 4)])
            if mode == "vectorless":
                for r in paths:
                    if r["design"] == d and A._norm(r["net"]) in v:
                        vec_override.setdefault((d, int(r["path_index"])), {})[A._norm(r["net"])] = v[A._norm(r["net"])]
    if vec_override:
        _, _, w_saif = G.analyse(study)
        _, _, w_vec = G.analyse(study, sp_override=vec_override)
        hdr = w_saif[0]
        lines += ["", "Aged margin with the SAIF vs with Vivado's vectorless static probabilities:", "",
                  "| design | " + " | ".join(f"{h[7:]} SAIF / vectorless" for h in hdr[3:]) + " |", "|---|" + "---|" * (len(hdr) - 3)]
        vs = {r[0]: r for r in w_vec[1:]}
        for r in w_saif[1:]:
            q = vs.get(r[0])
            if q:
                lines.append(f"| {r[0]} | " + " | ".join(f"{100 * a:.2f} / {100 * b:.2f} %" for a, b in zip(r[3:], q[3:])) + " |")
                vtable.append([r[0], "margin_saif_vs_vectorless"] + [f"{a:.5f}/{b:.5f}" for a, b in zip(r[3:], q[3:])])
    lines.append("")
    return "\n".join(lines), ptable, vtable


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    study = Path(argv[0]).resolve()
    md, pt, vt = analyse(study)
    out = PV.analysis_target(study, "SUMMARY_power.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md, encoding="utf-8")
    for name, t in (("power_table.csv", pt), ("vectorless_table.csv", vt)):
        with open(out.with_name(name), "w", encoding="utf-8", newline="") as fh:
            csv.writer(fh).writerows(t)
    print(md)
    print(f"written: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
