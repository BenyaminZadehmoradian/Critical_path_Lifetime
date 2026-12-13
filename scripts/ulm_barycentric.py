"""Where do the measured Ulm ring oscillators sit between Vivado's corners?

    python3 scripts/ulm_barycentric.py <ulm_z7010 study dir> [OPARU 'parallel/100 us' folder]

Method of Sobas 2023 (thesis, Sec. 3.2.3, Eqs. 3.1-3.3, pp. 93-95), applied unchanged to the
28 nm data:
    T_X,medium = (T_X,max + T_X,min) / 2          X = Fast, Slow          (Eq. 3.1)
    T_meas = alpha * T_Fast,medium + (1 - alpha) * T_Slow,medium         (Eq. 3.2)
    alpha  = (T_meas - T_Slow,medium) / (T_Fast,medium - T_Slow,medium)   (Eq. 3.3)
alpha = 1: the device performs as Vivado's best case; alpha = 0: as its worst case. Sobas found
alpha = 0.5-0.7 on nine ZU3EG (16 nm) boards. Here: T_meas per site and board from the OPARU
counts (median of 1000 readouts / 100 us gate, analyze_oparu.py), T_Vivado per site from the
ulm_z7010 study (analyze_ulmro.site_period: 2 x loop net delays + rise + fall of the four LUT
arcs, at each corner). Also checks that every measured period lies between Fast Min and Slow Max.

Writes results/cross/2026-10/C8_ulm_barycentric.csv (one row per board) and prints a summary.
"""
from __future__ import annotations

import csv
import statistics as st
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "vivado" / "local_run"))
sys.path.insert(0, str(ROOT / "scripts"))
import analyze_oparu as O  # noqa: E402
import analyze_ulmro as U  # noqa: E402

OUT = ROOT / "results" / "cross" / "2026-10" / "C8_ulm_barycentric.csv"


def main(argv) -> int:
    study = Path(argv[1])
    folder = Path(argv[2]) if len(argv) > 2 else O.DEFAULT
    viv = {}
    for r in csv.DictReader(open(study / "ulmro_sites.csv", encoding="utf-8")):
        t = {c: U.site_period(r, c) for c in ("slow_max", "slow_min", "fast_max", "fast_min")}
        if None not in t.values():
            viv[(int(r["x"]), int(r["y"]))] = t
    F, R, X, Y, used = O.load(folder)
    keys = [(int(x), int(y)) for x, y in zip(X, Y)]
    idx = [i for i, k in enumerate(keys) if k in viv]
    ts = np.array([[viv[keys[i]][c] for c in ("slow_max", "slow_min", "fast_max", "fast_min")] for i in idx])
    slow_med = (ts[:, 0] + ts[:, 1]) / 2
    fast_med = (ts[:, 2] + ts[:, 3]) / 2
    rows, all_alpha, outside = [], [], 0
    for b, (bid, _) in enumerate(used):
        tm = 1e9 / F[b, idx]                                   # ns
        alpha = (tm - slow_med) / (fast_med - slow_med)
        outside += int(((tm < ts[:, 3]) | (tm > ts[:, 0])).sum())
        all_alpha.append(alpha)
        q1, q2, q3 = np.quantile(alpha, [0.25, 0.5, 0.75])
        rows.append(dict(board=bid, sites=len(idx), alpha_q25=round(float(q1), 3), alpha_median=round(float(q2), 3),
                         alpha_q75=round(float(q3), 3), measured_period_median_ns=round(float(np.median(tm)), 4)))
    a = np.concatenate(all_alpha)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    med = [r["alpha_median"] for r in rows]
    print(f"study {study.name}; {len(used)} boards x {len(idx)} common sites")
    print(f"Vivado medians (ns): slow_max {np.median(ts[:,0]):.3f}  slow_min {np.median(ts[:,1]):.3f}  "
          f"fast_max {np.median(ts[:,2]):.3f}  fast_min {np.median(ts[:,3]):.3f}")
    print(f"measured periods outside [Fast Min, Slow Max]: {outside} of {a.size}")
    print(f"alpha over all boards and sites: median {np.median(a):.3f}, IQR {np.quantile(a,0.25):.3f}-{np.quantile(a,0.75):.3f}")
    print(f"alpha per board (median): {min(med):.3f}-{max(med):.3f}; median of boards {st.median(med):.3f}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
