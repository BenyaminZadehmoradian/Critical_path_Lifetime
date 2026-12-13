#!/usr/bin/env python3
"""Numbers quoted in docs/IDEA_AUDIT_2026-10.md (A1, A4, A6, A7, A8), recomputed from the
parameter files and the run-4 sweep. Run from the repository root:  python3 scripts/audit_numbers.py
"""
import csv
import math
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from fpga_aging.params import load_yaml  # noqa: E402

KB = 8.617333262e-5
P = load_yaml("coutet2020_artix7_28nm.yaml")



def _m(name):
    for sec in P.values():
        if isinstance(sec, dict) and "models" in sec and name in sec["models"]:
            return sec["models"][name]
    raise KeyError(name)


def drift(m, T_C, V, t_h):
    return m["A"] * math.exp(m["gamma_per_V"] * V) * math.exp(-m["Ea_eV"] / (KB * (T_C + 273.15))) * t_h ** m["n"]


def margin_pct(T_C, V, t_h, K=1.0, models=("DC0_exp", "DC1_exp")):
    nu = max(abs(drift(_m(n), T_C, V, t_h)) for n in models) / 100.0
    return 100.0 * K * nu / (1.0 - nu)


def main():
    H20 = 20 * 8760
    print("A1 headline 20 y / 100 C / 1.05 V: K=1 %.2f%%  K=1.56 %.2f%%  K=2 %.2f%%" % (
        margin_pct(100, 1.05, H20), margin_pct(100, 1.05, H20, 1.56), margin_pct(100, 1.05, H20, 2)))
    dc0 = _m("DC0_exp")
    for Va in (1.5, 1.3, 1.1):
        row = []
        for gp in (dc0["gamma_per_V"], 2.957, 4.804):
            nu = abs(drift(dc0, 100, Va, H20)) / 100.0 * math.exp(gp * (1.05 - Va))
            row.append("gamma'=%.2f: %.2f%%" % (gp, 100 * 1.56 * nu / (1 - nu)))
        print("A1 DC0 anchored at %.1f V, K=1.56 ->" % Va, "; ".join(row))
    print("A1 DC1 alone, K=1.56: %.2f%%" % margin_pct(100, 1.05, H20, 1.56, ("DC1_exp",)))
    for f in (0.55, 2.0, 2.6):
        print("A1 amplitude x%.2f -> margin %.2f%%, lifetime factor %.3f" % (
            f, margin_pct(100, 1.05, H20, 1.56) * f, (1 / f) ** (1 / dc0["n"])))
    sigma = P["bti_statistical"]["sigma"]["value"]
    for lab, z in (("90 %", 1.2816), ("99 %", 2.3263)):
        print("A8 %s of devices: amplitude factor %.2f" % (lab, math.exp(z * sigma * dc0["n"])))
    for n in (1 / 6, 0.21, 0.30):
        print("A4 n=%.3f: 20-y margin factor vs n=%.3f anchored at 11650 h: %.2f" % (n, dc0["n"], (H20 / 11650) ** (n - dc0["n"])))
    rows = [r for r in csv.DictReader(open(ROOT / "vivado/local_run/results_run4/design_sweep.csv", encoding="utf-8")) if r["corner"] == "Slow"]
    g = defaultdict(list)
    for r in rows:
        g[(r["design"], r["condition"], r["part"])].append(r)
    agree = {0.4737: 0, 0.6667: 0}
    for ps in g.values():
        for p in ps:
            d = float(p["datapath_delay_ns"]); lg = float(p["logic_ns"]); rt = float(p["route_ns"])
            p["_f"] = rt / (lg + rt); p["_s"] = float(p["slack_ns"]); p["_d"] = d
        worst = min(ps, key=lambda p: p["_s"])
        for r in agree:
            if min(ps, key=lambda p: p["_s"] / (p["_d"] * (1 - p["_f"] * (1 - r)))) is worst:
                agree[r] += 1
    print("A6 worst-slack path first to fail: " + ", ".join("r=%.2f %d/%d" % (r, a, len(g)) for r, a in agree.items()))
    ff = defaultdict(list)
    for r in rows:
        ff[r["design"]].append(0.478 / float(r["datapath_delay_ns"]))
    print("A7 FF Tcko share of d0 (median): " + ", ".join("%s %.3f" % (d, st.median(v)) for d, v in sorted(ff.items())))
    sk = max(abs(float(r["skew_ns"])) for r in rows)
    d0 = st.median(float(r["datapath_delay_ns"]) for r in rows)
    print("A7 max |skew| %.3f ns; 3%% drift x K=3 on the clock tree: %.4f ns = %.2f%% of median d0 %.2f ns" % (sk, 0.09 * sk, 100 * 0.09 * sk / d0, d0))


if __name__ == "__main__":
    main()
