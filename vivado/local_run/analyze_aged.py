"""Aged static timing of the reported critical paths of an activity study (run_activity.tcl),
element by element, with and without the measured switching activity.

    python3 vivado/local_run/analyze_aged.py <activity study dir>

Why: the paper's margin K = kappa*rho assumes every element of the path under static stress.
Run 6 measured that only 4-36 % of the path nets are quasi-static. Vivado has no
set_timing_derate (UG903, "Unsupported SDC commands"), so the per-element ageing is applied
here to Vivado's own per-element delays (the timing reports of the K worst paths).

Per element e of a path (delays from the report; on 7 series the net-booked LUT pin delay is
moved to the LUT with the run-5 table, A6-referenced):
    logic element (LUT, CARRY, FF clock-to-Q, MUXF):  a_L = kappa*g / (1 - f_RO*(1-r))
    routing (net):                                     a_R = r * a_L
so that a path entirely under static stress ages by kappa*g*rho_path (the paper's K).
Stress weight w_e: 1 if the element is quasi-static (static probability of the net, or of the
cell's output net, <= 0.05 or >= 0.95), otherwise w_dyn. Two values of w_dyn:
    1.0  every element static (the paper's assumption, upper bound)
    0.1  "static stress shifts the voltage threshold roughly ten times more than does dynamic
         stress" (Xilinx WP224 v1.1, 2005; 90 nm, the only vendor statement)
Elements without a SAIF value count as static (conservative).
Aged slack = slack - sum_e a_e * w_e * d_e. Reported per design: worst slack fresh, aged
static, aged activity-aware; the equivalent margin (WNS - aged WNS) / period; whether the
worst path changes; share of ageing removed by the activity.

Constants (sources in the docstring of each):
  g     20 y, 100 degC, DC0/DC1 envelope, K = 1: 28 nm 3.34 % at 1.05 V (Coutet); 16 nm 1.234 % at 0.90 V (Sobas)
  kappa 1.56 (Coutet Fig. 105, 1.10 V); r 0.57 (centre of [0.47, 0.67], Sobas)
  f_RO  pin-corrected Coutet packing, Slow, run 5: xc7a 0.26-0.35 -> 0.30; xczu 0.40-0.49 -> 0.45
  pin   run 5 Slow, xc7a35t, net-booked delay relative to A6 (ns)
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
import analyze_activity as A  # noqa: E402
import analyze_resources as R  # noqa: E402
import provenance as PV  # noqa: E402

KAPPA = 1.56
R_MID = 0.57
W_DYN = (1.0, 0.1)

# ---- weight models of the dynamic-stress sensitivity (study S2, docs/STUDY_PLAN_2026-10-24.md)
# w(v): ageing weight of an element whose net has static probability v (None = no SAIF: 1).
# Naouss, Alghoul, Saadi, Marc, MR 186 (2026) 116314, Eq. 14 + Table 3 (65 nm Cyclone III, 1.8 V,
# 316 K, 25 Hz, duty 0..1): rise/fall shift at T hours; evaluated at 3000 h (their data span).
# Normalised to the larger of its two static values (duty 0 or 1), as g is the DC0/DC1 envelope.
NAOUSS = dict(n=0.28874, A=-0.0996598, B=-0.0189055, C=-0.0976401, D=0.0629631,
              E=-0.0805948, F=0.0504944, G=-0.099185, H=-0.0184892, X=0.0286882, Y=0.0683652)


def naouss_shift(alpha: float, T: float = 3000.0) -> tuple[float, float]:
    """(rise, fall) delay shift in ps, Naouss 2026 Eq. 14."""
    c = NAOUSS
    n = c["n"]
    a, b = alpha * T, (1 - alpha) * T
    v = (a ** n, a ** (2 * n), T ** n, b ** n, b ** (2 * n))
    rise = c["E"] * v[0] + c["F"] * v[1] + c["X"] * v[2] + c["A"] * v[3] + c["B"] * v[4]
    fall = c["G"] * v[0] + c["H"] * v[1] + c["Y"] * v[2] + c["C"] * v[3] + c["D"] * v[4]
    return rise, fall


_NW = max(max(naouss_shift(0.0)), max(naouss_shift(1.0)))
_NM = max(sum(naouss_shift(0.0)), sum(naouss_shift(1.0)))


def _binary(wdyn):
    return lambda v: 1.0 if v is None or v <= A.SP_STATIC or v >= 1 - A.SP_STATIC else wdyn


WEIGHT_MODELS = {
    "static": lambda v: 1.0,
    # Xilinx WP224 v1.1 (2005, 90 nm): static stress shifts Vth ~10x more than dynamic stress
    "wp224": _binary(0.1),
    # Sobas 2023 thesis p.156 (16 nm UltraScale+): dynamic stress degrades about 3x less
    "sobas": _binary(1.0 / 3.0),
    # Naouss 2026 Eq. 14, worst of the two edges, continuous in the duty (static probability)
    "naouss_worst": lambda v: 1.0 if v is None else max(naouss_shift(min(max(v, 0.0), 1.0))) / _NW,
    # Naouss 2026 Eq. 14, mean of the two edges (a path alternates rise and fall)
    "naouss_mean": lambda v: 1.0 if v is None else sum(naouss_shift(min(max(v, 0.0), 1.0))) / _NM,
}
PIN_7S_SLOW = {"A1": 0.528, "A2": 0.533, "A3": 0.303, "A4": 0.282, "A5": 0.061, "A6": 0.0}


def family(part: str) -> str:
    return "usp" if re.match(r"^xc(zu|au|ku\d+p|vu\d+p)", part) else "7s"


G = {"7s": 0.0334, "usp": 0.01234}
F_RO = {"7s": 0.30, "usp": 0.45}


def a_logic(fam: str) -> float:
    return KAPPA * G[fam] / (1.0 - F_RO[fam] * (1.0 - R_MID))


NET_NAMED = re.compile(r"net \(fo=(\d+), routed\)\s+(-?[0-9.]+)\s+-?[0-9.]+\s+(\S+)")


def elements(text: str) -> list[dict]:
    """Data path of one report as a list of elements {kind, delay, net, in_pin, out_pin, ref}."""
    out = []
    started = False
    pending_pin = None
    for line in R.unwrap(text).splitlines():
        if started and "arrival time" in line:
            break
        m = R.CELL.search(line)
        if m:
            started = True
            out.append(dict(kind="cell", ref=m.group(1), delay=float(m.group(3)), out_pin=m.group(4),
                            in_pin=pending_pin))
            pending_pin = None
            continue
        if not started:
            continue
        m = NET_NAMED.search(line)
        if m:
            out.append(dict(kind="net", delay=float(m.group(2)), net=m.group(3)))
            continue
        tok = line.split()
        if 2 <= len(tok) <= 3 and tok[-2] in ("r", "f") and "(" not in line:
            pending_pin = tok[-1]
    return out


def load(study: Path):
    paths, _ = A.load_activity(study)
    A.apply_saif(study, paths)
    sp = defaultdict(dict)                       # (design, idx) -> net -> SP
    for r in paths:
        v = A._f(r.get("static_probability"))
        if v is not None and r.get("saif") == "1":
            sp[(r["design"], int(r["path_index"]))][A._norm(r["net"])] = v
    belpin = {}
    if (study / "arcs.csv").exists():
        for r in csv.DictReader(open(study / "arcs.csv", encoding="utf-8")):
            b = r["bel_pin"].rsplit("/", 1)[-1]
            belpin[(r["design"], int(r["path_index"]), r["in_pin"])] = b
    slack, part, period = {}, {}, {}
    for r in csv.DictReader(open(study / "design_paths.csv", encoding="utf-8")):
        if r["corner"] != "Slow":
            continue
        slack[(r["design"], int(r["path_index"]))] = float(r["slack_ns"])
        part[r["design"]] = r["part"]
        period[r["design"]] = float(r["period_ns"])
    return sp, belpin, slack, part, period


def static(v):
    return v is None or v <= A.SP_STATIC or v >= 1 - A.SP_STATIC


def path_ageing(els, sps, bp, fam, wdyn):
    aL = a_logic(fam)
    aR = R_MID * aL
    tot = 0.0
    n_static = n_all = 0
    for i, e in enumerate(els):
        d = e["delay"]
        if e["kind"] == "net":
            # pin delay booked in this net (7 series): moved to the following LUT
            nxt = els[i + 1] if i + 1 < len(els) else None
            pin = 0.0
            if fam == "7s" and nxt and nxt["kind"] == "cell" and nxt["ref"].startswith("LUT"):
                pin = min(PIN_7S_SLOW.get(bp.get(nxt.get("in_pin") or "", "?"), 0.0), d)
            v = sps.get(A._norm(e["net"]))
            w = wdyn(v) if callable(wdyn) else (1.0 if static(v) else wdyn)
            n_all += 1
            n_static += static(v)
            tot += aR * w * (d - pin) + aL * w * pin
        else:
            # a cell is stressed like its output net (the next net element)
            nxt = next((x for x in els[i + 1:] if x["kind"] == "net"), None)
            v = sps.get(A._norm(nxt["net"])) if nxt else None
            w = wdyn(v) if callable(wdyn) else (1.0 if static(v) else wdyn)
            tot += aL * w * d
    return tot, n_static, n_all


def analyse(study: Path, sp_override: dict | None = None):
    """sp_override: {(design, path_index): {net: SP}} replacing the SAIF values (analyze_power.py)."""
    sp, belpin, slack, part, period = load(study)
    if sp_override is not None:
        sp = defaultdict(dict, sp_override)
    lines = [f"# Aged static timing of the reported paths ({study.name})", "",
             f"kappa {KAPPA}, r {R_MID}, g 7s {G['7s']:.4f} / UltraScale+ {G['usp']:.4f}, f_RO 7s {F_RO['7s']} / UltraScale+ {F_RO['usp']}, "
             f"dynamic weight {W_DYN[1]} (Xilinx WP224).", "",
             "| design | part | period ns | paths | WNS fresh | aged WNS, all static | aged WNS, activity | margin static | margin activity | "
             "ageing removed by activity | worst path changes (static / activity) | static share of path nets |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    weights = [["design", "part", "period_ns", *[f"margin_{m}" for m in WEIGHT_MODELS]]]
    table = [["design", "part", "period_ns", "paths", "wns", "aged_wns_static", "aged_wns_activity", "margin_static",
              "margin_activity", "removed_share", "worst_changes_static", "worst_changes_activity", "static_share"]]
    for f in sorted((study / "reports").glob("des_*_Slow.txt")):
        d = f.name[len("des_"):-len("_Slow.txt")]
        if d not in part:
            continue
        fam = family(part[d])
        res = []
        ns = na = 0
        for idx, txt in R.split_reports(f.read_text(encoding="utf-8")):
            if (d, idx) not in slack:
                continue
            els = elements(txt)
            if not els:
                continue
            sps = sp.get((d, idx), {})
            bp = {k[2]: v for k, v in belpin.items() if k[0] == d and k[1] == idx}
            ag = []
            for w in W_DYN:
                t, s_, a_ = path_ageing(els, sps, bp, fam, w)
                ag.append(t)
            ns += s_
            na += a_
            mod = {m: path_ageing(els, sps, bp, fam, fn)[0] for m, fn in WEIGHT_MODELS.items()}
            res.append((idx, slack[(d, idx)], ag[0], ag[1], mod))
        if not res:
            continue
        wns = min(r[1] for r in res)
        aged_s = min(r[1] - r[2] for r in res)
        aged_a = min(r[1] - r[3] for r in res)
        P = period[d]
        worst0 = min(res, key=lambda r: r[1])[0]
        ws = min(res, key=lambda r: r[1] - r[2])[0]
        wa = min(res, key=lambda r: r[1] - r[3])[0]
        ms, ma = (wns - aged_s) / P, (wns - aged_a) / P
        rem = 1 - ma / ms if ms > 0 else float("nan")
        lines.append(f"| {d} | {part[d]} | {P:.3f} | {len(res)} | {wns:.3f} | {aged_s:.3f} | {aged_a:.3f} | {100*ms:.2f} % | "
                     f"{100*ma:.2f} % | {100*rem:.0f} % | {'yes' if ws != worst0 else 'no'} / {'yes' if wa != worst0 else 'no'} | "
                     f"{ns / na if na else float('nan'):.2f} |")
        table.append([d, part[d], P, len(res), wns, aged_s, aged_a, ms, ma, rem, int(ws != worst0), int(wa != worst0),
                      ns / na if na else ""])
        wrow = [d, part[d], P]
        for m in WEIGHT_MODELS:
            aged_m = min(r[1] - r[4][m] for r in res)
            wrow.append((wns - aged_m) / P)
        weights.append(wrow)
    lines += ["", "margin = (WNS - aged WNS) / period: the clock-period increase that keeps these paths timed after",
              "20 years at 100 degC and the maximum supply; compare with the flat kappa*g (7 series 5.21 %, UltraScale+ 1.93 %).", ""]
    lines += ["## Dynamic-stress weight models (study S2)", "",
              "static: every element 1; wp224: 0.1 for non-static nets (Xilinx WP224, 90 nm); sobas: 1/3 (Sobas 2023 p.156, 16 nm);",
              "naouss_worst / naouss_mean: Naouss et al. 2026 Eq. 14 (65 nm, 1.8 V, 3000 h) as a continuous function of the",
              "net's static probability, worst edge / mean of the edges, normalised to the larger static value. Out-of-node",
              "models are a sensitivity, not a calibration.", "",
              "| design | part | " + " | ".join(WEIGHT_MODELS) + " |", "|---|---|" + "---|" * len(WEIGHT_MODELS)]
    for w in weights[1:]:
        lines.append(f"| {w[0]} | {w[1]} | " + " | ".join(f"{100 * x:.2f} %" for x in w[3:]) + " |")
    lines.append("")
    return "\n".join(lines), table, weights


def main(argv=None) -> int:
    argv = argv or sys.argv
    sd = Path(argv[1])
    text, table, weights = analyse(sd)
    target = PV.analysis_target(sd, "SUMMARY_aged.md")
    target.write_text(PV.stamp(sd) + "\n" + text, encoding="utf-8")
    with open(target.with_name("aged_table.csv"), "w", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerows(table)
    with open(target.with_name("aged_weights.csv"), "w", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerows(weights)
    print("wrote", target)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
