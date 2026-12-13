"""Fresh ring-oscillator data of Herkle et al., HOST 2019 (Ulm University), 20+1 Digilent Zybo
boards, XC7Z010-1CLG400C (28 nm 7-series fabric), 3800 ROs per board (every SLICE of the
programmable logic), dataset OPARU 10.18725/OPARU-14107 (CC BY 4.0), file new_ro_csv.zip
(sha256 91e47e17...1d23), subfolder parallel/100 us, 1000 readouts per RO.
RO structure (github.com/IFM-Ulm/ro-pr-fw @ b091f03, src/hdl/ro4.v, tcl/impl_place_route_ro4.tcl):
four LUT6 of one slice, loop D.I0(A1) -> C.I4(A5) -> B.I5(A6) -> A.I3(A4) -> D, one
LOGIC_OUTS->IMUX hop per net with fixed routes; counter = DSP48 P+1 clocked by the RO, so
f = count / gate. Board id08 is excluded, as in the paper (README of the dataset).

Reports: die-to-die spread, within-die spread split into a part common to all boards
(systematic, layout-determined) and a board-specific remainder, the share of the systematic
part explained by the slice column, the odd/even slice-column ratio, and the spread of the
RO/reference-RO ratio.

Usage: python3 scripts/analyze_oparu.py [folder 'parallel/100 us'] [--csv out.csv]
"""
import csv
import glob
import os
import sys
from pathlib import Path

import numpy as np

DEFAULT = Path(__file__).resolve().parents[1] / "external" / "data" / "oparu14107" / "parallel" / "100 us"
GATE_S = 100e-6
EXCLUDE = {"id08"}


def load(folder):
    ids = sorted({os.path.basename(f)[:4] for f in glob.glob(str(folder / "id*_ro_data.csv"))})
    F, R, X, Y, used = [], [], None, None, []
    for i in ids:
        if i in EXCLUDE:
            continue
        ro = np.loadtxt(folder / f"{i}_ro_data.csv", delimiter=",", usecols=range(1000))
        ref = np.loadtxt(folder / f"{i}_ref_data.csv", delimiter=",", usecols=range(1000))
        x = np.loadtxt(folder / f"{i}_ro_x.csv").astype(int)
        y = np.loadtxt(folder / f"{i}_ro_y.csv").astype(int)
        if X is None:
            X, Y = x, y
        assert (x == X).all() and (y == Y).all(), i
        F.append(np.median(ro, axis=1) / GATE_S)
        R.append(np.median(ref, axis=1) / GATE_S)
        used.append((i, float(np.median(ro.std(axis=1) / np.median(ro, axis=1)))))
    return np.array(F), np.array(R), X, Y, used


def stats(F, R, X, Y, used):
    dev = F.mean(axis=1)
    Fn = F / dev[:, None]
    sys_ = Fn.mean(axis=0)
    col = {c: sys_[X == c].mean() for c in sorted(set(X))}
    pred = np.array([col[c] for c in X])
    half = np.corrcoef(Fn[0::2].mean(0), Fn[1::2].mean(0))[0, 1]
    ratio = (F / R).mean(axis=1)
    stats.f_mean = F.mean(axis=0) / 1e6
    return dict(boards=len(F), ros=F.shape[1], median_f_MHz=float(np.median(F) / 1e6),
                repeat_sd_pct=float(np.median([u[1] for u in used]) * 100),
                d2d_sd_pct=float(dev.std() / dev.mean() * 100),
                q95_q05=float(np.quantile(dev, 0.95) / np.quantile(dev, 0.05)),
                within_sd_pct=float(np.median(Fn.std(axis=1)) * 100),
                systematic_sd_pct=float(sys_.std() * 100),
                board_specific_sd_pct=float((Fn - sys_).std() * 100),
                split_half_r=float(half),
                column_share_of_systematic=float(1 - np.var(sys_ - pred) / np.var(sys_)),
                odd_over_even_x=float(sys_[X % 2 == 1].mean() / sys_[X % 2 == 0].mean()),
                corr_with_y=float(np.corrcoef(sys_, Y)[0, 1]),
                ro_over_ref_d2d_sd_pct=float(ratio.std() / ratio.mean() * 100)), sys_


def main(argv):
    out = None
    if "--csv" in argv:
        i = argv.index("--csv")
        out = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    folder = Path(argv[1]) if len(argv) > 1 else DEFAULT
    F, R, X, Y, used = load(folder)
    s, sys_ = stats(F, R, X, Y, used)
    for k, v in s.items():
        print(f"| {k} | {v:.4g} |" if isinstance(v, float) else f"| {k} | {v} |")
    if out is not None:
        with open(out, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["slice_x", "slice_y", "f_rel_systematic", "f_mean_MHz"])
            for x, y, v, fm in zip(X, Y, sys_, stats.f_mean):
                w.writerow([int(x), int(y), f"{v:.6f}", f"{fm:.4f}"])
        print("per-site systematic pattern written to", out)


if __name__ == "__main__":
    main(sys.argv)
