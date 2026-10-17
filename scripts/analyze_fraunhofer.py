"""Statistics of fresh (unaged) ring oscillators on our exact part, XC7A35T-1CPG236C, from the
public data of Hesselbarth et al., HOST 2018 (github.com/Fraunhofer-AISEC/fpga-ro-data @ f7ce26a,
directory 2018_fpga_ro_frequency/ro_frequency_temperature): 50 devices, 4 bitstreams
(placements LEFT-LOWER ... RIGHT-UPPER), 1600 ROs each, ambient 5-55 degC, 101 repetitions,
gate time 50 000 cycles of 100 MHz (README of the repository).

Only relative quantities are reported (the RO structure and the counter scaling are those
of the paper, not ours, so the absolute counts are not a delay we can compare with Vivado):
  * within-die spread: SD over the ROs of one device / mean, at 25 degC
  * die-to-die spread: SD of the device means / mean, at 25 degC
  * ratio of the 5 % and 95 % quantiles of the device means (population factor)
  * temperature coefficient d ln(f) / dT per RO (least squares over 5-55 degC, ambient)
  * SLICEM / SLICEL frequency ratio within a device
  * repeatability: SD of the 101 repetitions / median

Usage: python3 scripts/analyze_fraunhofer.py [directory with the four HDF5 files]  (needs h5py)
"""
import sys
from pathlib import Path

import h5py
import numpy as np

FILES = ("LEFT-LOWER", "LEFT-UPPER", "RIGHT-LOWER", "RIGHT-UPPER")


def load(path):
    with h5py.File(path, "r") as f:
        counts = f["data/ro_counts"][0].astype(float)          # (devices, temps, ros, reps)
        temps = f["axis/temperatures"][:]
        ids = [int.from_bytes(b, "big") for b in f["axis/ro_ids"][:]]
        stype = f["placement/slice_types"][:][ids]
    return counts, temps, np.array([s.decode() for s in stype])


def stats(path):
    counts, temps, stype = load(path)
    med = np.median(counts, axis=3)                             # (devices, temps, ros)
    rep = np.median(np.std(counts, axis=3) / med) * 100
    i25 = int(np.argmin(abs(temps - 25.0)))
    f25 = med[:, i25, :]
    within = np.median(np.std(f25, axis=1) / np.mean(f25, axis=1)) * 100
    dev = np.mean(f25, axis=1)
    between = np.std(dev) / np.mean(dev) * 100
    q05, q95 = np.quantile(dev, [0.05, 0.95])
    # temperature coefficient per RO: slope of ln f against T
    lf = np.log(med)                                            # (devices, temps, ros)
    t = temps - temps.mean()
    slope = np.tensordot(t, lf - lf.mean(axis=1, keepdims=True), axes=([0], [1])) / (t @ t)  # (devices, ros)
    tc = slope * 100                                            # %/degC
    m = stype == "SLICEM"
    ratio = np.median(np.mean(f25[:, m], axis=1) / np.mean(f25[:, ~m], axis=1)) if m.any() and (~m).any() else float("nan")
    return dict(devices=f25.shape[0], ros=f25.shape[1], n_slicem=int(m.sum()), repeat_sd_pct=rep,
                within_die_sd_pct=within, die_to_die_sd_pct=between, q95_over_q05=q95 / q05,
                tc_median_pct_per_C=float(np.median(tc)), tc_p5=float(np.quantile(tc, 0.05)),
                tc_p95=float(np.quantile(tc, 0.95)), slicem_over_slicel=float(ratio),
                f_55_over_5=float(np.median(med[:, -1, :] / med[:, 0, :])))


def main(argv):
    d = Path(argv[1]) if len(argv) > 1 else (Path(__file__).resolve().parents[1] / "external" / "repos" /
                                            "fpga-ro-data" / "2018_fpga_ro_frequency" / "ro_frequency_temperature")
    rows = []
    for name in FILES:
        s = stats(d / f"{name}.hdf5")
        rows.append((name, s))
    keys = list(rows[0][1])
    print("| quantity | " + " | ".join(n for n, _ in rows) + " |")
    print("|---|" + "---|" * len(rows))
    for k in keys:
        vals = [s[k] for _, s in rows]
        print(f"| {k} | " + " | ".join(f"{v:.4g}" if isinstance(v, float) else str(v) for v in vals) + " |")


if __name__ == "__main__":
    main(sys.argv)
