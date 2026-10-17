"""Second analysis of the Fraunhofer AISEC XC7A35T-1CPG236C ring-oscillator data
(Hesselbarth et al., HOST 2018; github.com/Fraunhofer-AISEC/fpga-ro-data @ f7ce26a; full archive
s3://aisecresearchdata/2018fpga-ro-data/2018_fpga_ro_frequency.zip, sha256 211efac4...0290,
fetched by scripts/fetch_external.sh).

The archive holds two campaigns on the same part:
  * temperature set      (file dates 2017-07-17): 50 boards, 5..55 degC ambient, gate 50 000 cycles
  * evaluation-time set  (file dates 2018-04-05): 217 boards, 30 degC, 15 gates 50 .. 1 000 000 cycles
49 boards appear in both (axis/board_serialnumbers). This script reports, per bitstream:
  1. die-to-die spread over all 217 boards (fresh-device population, longest gate);
  2. the same-board change between the two campaigns (~9 months apart; unpowered storage is
     assumed - the data do not say), compared at 30 degC: the temperature set is interpolated
     linearly between 25 and 35 degC. This is the reproducibility floor of a cross-campaign
     RO comparison on this part, NOT an ageing measurement (different set-up, ambient
     temperature only, no stress record);
  3. the gate offset: least-squares fit count = a*N + b over the 15 gates, per RO.
Only relative quantities are reported (RO structure and counter scaling are the paper's).

Usage: python3 scripts/analyze_fraunhofer_campaigns.py [dir with ro_frequency_* folders]  (needs h5py)
"""
import sys
from pathlib import Path

import h5py
import numpy as np

FILES = ("LEFT-LOWER", "LEFT-UPPER", "RIGHT-LOWER", "RIGHT-UPPER")
DEFAULT = Path(__file__).resolve().parents[1] / "external" / "data" / "fraunhofer_s3" / "2018_fpga_ro_frequency"


def analyse(root, name):
    E = h5py.File(root / "ro_frequency_evaluation_time" / f"{name}.hdf5", "r")
    T = h5py.File(root / "ro_frequency_temperature" / f"{name}.hdf5", "r")
    assert [bytes(b) for b in E["axis/ro_ids"][:]] == [bytes(b) for b in T["axis/ro_ids"][:]]
    se, st = E["axis/board_serialnumbers"][:], T["axis/board_serialnumbers"][:]
    et = E["axis/evaluation_times"][:].astype(float)
    k = int(np.argmax(et))
    fe = np.median(E["data/ro_counts"][k, :, 0, :, :, 0].astype(float), axis=2) / et[k]      # (217, ros)
    temps = list(T["axis/temperatures"][:])
    gt = float(T["axis/evaluation_times"][0])
    ct = T["data/ro_counts"][0]                                                              # (50, temps, ros, reps)
    ft = 0.5 * (np.median(ct[:, temps.index(25.0)], axis=2) + np.median(ct[:, temps.index(35.0)], axis=2)) / gt
    dev = fe.mean(axis=1)
    out = dict(boards=len(se), d2d_sd_pct=dev.std() / dev.mean() * 100,
               q95_q05=float(np.quantile(dev, 0.95) / np.quantile(dev, 0.05)),
               within_sd_pct=float(np.median(fe.std(axis=1) / fe.mean(axis=1)) * 100))
    ie = {s: i for i, s in enumerate(se)}
    it = {s: i for i, s in enumerate(st)}
    common = sorted(set(se) & set(st))
    ch = np.array([np.median(fe[ie[s]] / ft[it[s]]) - 1 for s in common]) * 100
    out.update(common=len(common), change_median_pct=float(np.median(ch)),
               change_p05=float(np.quantile(ch, 0.05)), change_p95=float(np.quantile(ch, 0.95)),
               share_slower=float(np.mean(ch < 0)))
    # gate offset on 20 boards x all ROs (memory)
    c = np.median(E["data/ro_counts"][:, :20, 0, :, :, 0].astype(float), axis=3).reshape(len(et), -1)
    A = np.vstack([et, np.ones_like(et)]).T
    coef = np.linalg.lstsq(A, c, rcond=None)[0]
    out.update(offset_counts_median=float(np.median(coef[1])),
               offset_rel_at_longest_gate=float(np.median(np.abs(coef[1]) / c[k])))
    return out


def main(argv):
    root = Path(argv[1]) if len(argv) > 1 else DEFAULT
    rows = [(n, analyse(root, n)) for n in FILES]
    keys = list(rows[0][1])
    print("| quantity | " + " | ".join(n for n, _ in rows) + " |")
    print("|---|" + "---|" * len(rows))
    for k in keys:
        print(f"| {k} | " + " | ".join(f"{s[k]:.4g}" if isinstance(s[k], float) else str(s[k]) for _, s in rows) + " |")


if __name__ == "__main__":
    main(sys.argv)
