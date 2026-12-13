"""Figure of the Vivado static-timing estimate of the routing shares (run 3).

    python scripts/make_vivado_figure.py  ->  paper/figures/vivado_routing_shares.png
                                              results/vivado_routing_shares.csv
"""

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "vivado" / "local_run"))
sys.path.insert(0, str(ROOT / "scripts"))

import _plotstyle as S  # noqa: E402
from analyze_local import design_shares, ro_shares  # noqa: E402

RUN = ROOT / "vivado" / "local_run" / "results_run3"
MODES = [("free", "free\n(timing-driven)"), ("column", "column\n(4 LUT/slice)"),
         ("one_per_slice", "one LUT\nper slice"), ("spread", "spread\n(distant)")]


def main():
    S.apply()
    ro = ro_shares(RUN)
    des = design_shares(RUN / "design_paths.csv")

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.0, 3.6), gridspec_kw={"width_ratios": [1.1, 1]})
    a1.set_axisbelow(True)
    a2.set_axisbelow(True)
    x = np.arange(len(MODES))
    fro = [ro[m]["f_ro"] for m, _ in MODES]
    a1.bar(x, fro, color=S.BLUE, width=0.6)
    for xi, v in zip(x, fro):
        a1.text(xi, v + 0.02, f"{v:.2f}", ha="center", fontsize=8, color=S.INK2)
    a1.set_xticks(x, [lab for _, lab in MODES], fontsize=8)
    a1.set_ylim(0, 1.05)
    a1.set_ylabel("Vivado net share of stage delay")
    a1.set_title("Ring-oscillator chain, $f_{RO}$", loc="left")

    names = list(des)
    for i, n in enumerate(names):
        c = des[n]["crit"]
        jitter = (np.random.default_rng(i).random(c.size) - 0.5) * 0.25
        a2.scatter(np.full(c.size, i) + jitter, c, s=9, color=S.ORANGE, alpha=0.7, linewidths=0)
        a2.plot([i - 0.25, i + 0.25], [np.median(c)] * 2, color=S.INK, lw=1.4)
    lo, hi = ro["column"]["f_ro"], ro["one_per_slice"]["f_ro"]
    a2.axhspan(min(lo, hi), max(lo, hi), color=S.BLUE, alpha=0.15, lw=0)
    a2.text(len(names) - 0.5, max(lo, hi) + 0.01, "compact $f_{RO}$", ha="right", fontsize=8, color=S.BLUE)
    a2.set_xticks(range(len(names)), names, fontsize=8)
    a2.set_xlim(-0.6, len(names) - 0.4)
    a2.set_ylim(0, 1.05)
    a2.set_ylabel("Vivado net share of path delay")
    a2.set_title("50 most critical paths, $f_{path}$", loc="left")
    fig.tight_layout()
    out = ROOT / "paper" / "figures" / "vivado_routing_shares.png"
    fig.savefig(out, dpi=200)
    fig.savefig(ROOT / "results" / "vivado_routing_shares.png", dpi=200)

    with open(ROOT / "results" / "vivado_routing_shares.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["kind", "name", "lut_ns", "net_mean_ns", "share_median", "share_p10", "share_p90", "n_nets_or_paths"])
        for m, _ in MODES:
            d = ro[m]
            w.writerow(["ro_chain", m, f"{d['lut_ns']:.3f}", f"{d['net_ns']:.4f}", f"{d['f_ro']:.4f}", "", "", len(d["net"])])
        for n in names:
            c = des[n]["crit"]
            w.writerow(["design_crit50", n, "", "", f"{np.median(c):.4f}", f"{np.quantile(c, .1):.4f}",
                        f"{np.quantile(c, .9):.4f}", c.size])
    print("wrote", out)


if __name__ == "__main__":
    main()
