"""Figures of the rewritten paper (paper/main.tex, October 2026), read from the study records.

    python scripts/make_paper_v2_figures.py

1. duty_factor.png       D(SP), worst-edge drift / RO-mean drift (S15 duty_factor.csv; 28 nm from Coutet
                         Fig. 105 via S13, 16 nm from the Sobas MR 2023 duty model via S15).
2. margins_v1_v2.png     end-of-life margin per design, models v1 and v2 (S15 summary.csv).
3. interdataset.png      measured / model drift of the 28 nm datasets (S16 ratios.csv).
4. budget.png            P5-P95 band per design (S18 margin_bands.csv) and total Sobol indices
                         (S18 sobol_summary.csv).
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import _plotstyle as S  # noqa: E402

plt = S.plt
OUT = ROOT / "paper" / "figures"
ST = ROOT / "studies"
YELLOW = "#eda100"


def rows(p):
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def duty_factor():
    d = defaultdict(list)
    for r in rows(ST / "S15_element_model_v2" / "duty_factor.csv"):
        d[r["table"]].append((float(r["duty_SP"]), float(r["D_worst_edge_over_RO_mean"])))
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    spec = [("28nm_1.10V_115C", "28 nm, Coutet Fig. 105, 1.10 V (used)", S.BLUE, "o"),
            ("28nm_1.50V_115C", "28 nm, Coutet Fig. 105, 1.50 V (alternative)", S.ORANGE, "s")]
    for k, lab, c, m in spec:
        x, y = zip(*sorted(d[k]))
        ax.plot(x, y, color=c, marker=m, markersize=6, label=lab)
    k16 = next(k for k in d if k.startswith("16nm_model"))
    x, y = zip(*sorted(d[k16]))
    ax.plot(x, y, color=S.AQUA, label="16 nm, Sobas MR 2023 duty model, 20 y")
    ax.axhline(1.0, color=S.MUTED, lw=1, ls="--")
    ax.text(0.47, 0.93, "RO mean (kappa = 1)", color=S.INK2, ha="center", fontsize=8)
    ax.set_xlabel("signal probability SP of the stressed node (duty)")
    ax.set_ylabel("D = worst-edge drift / RO-mean drift")
    ax.set_xlim(0, 1)
    ax.set_ylim(0.5, 2.8)
    ax.legend(loc="upper center", ncol=1)
    fig.tight_layout()
    fig.savefig(OUT / "duty_factor.png")
    plt.close(fig)


def margins():
    base = {"activity", "act_zu3eg", "act6_a35t", "act6_zu3eg"}
    data = {"7s": [], "usp": []}
    for r in rows(ST / "S15_element_model_v2" / "summary.csv"):
        if r["study"] not in base:
            continue
        d = r["design"].split(".")
        if len(d) > 1 and d[1] != "random":
            continue
        fam = "usp" if "zu3eg" in r["study"] else "7s"
        data[fam].append((d[0], [float(r[k]) for k in ("v1_static_pct", "v1_wp224_pct", "v2_bound_pct", "v2_activity_pct")]))
    labels = ["v1 static", "v1 activity (WP224 weight 0.1)", "v2 bound (no activity)", "v2 activity (this work)"]
    cols = [S.MUTED, S.ORANGE, S.BLUE, S.AQUA]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.7), sharey=False)
    for ax, (fam, title) in zip(axs, [("7s", "28 nm xc7a35t, 1.05 V"), ("usp", "16 nm xczu3eg, 0.876 V")]):
        dd = sorted(data[fam])
        x = np.arange(len(dd))
        w = 0.2
        for i in range(4):
            ax.bar(x + (i - 1.5) * w, [v[i] for _, v in dd], w * 0.9, color=cols[i], label=labels[i])
        ax.set_xticks(x)
        ax.set_xticklabels([n for n, _ in dd], rotation=30, ha="right")
        ax.set_title(title)
        ax.set_ylabel("end-of-life margin, % of period")
        ax.grid(axis="x", visible=False)
    h, l_ = axs[0].get_legend_handles_labels()
    fig.legend(h, l_, loc="lower center", ncol=4, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / "margins_v1_v2.png")
    plt.close(fig)


def interdataset():
    rr = rows(ST / "S16_interdataset_28nm" / "ratios.csv")
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ext = [r for r in rr if not r["dataset"].startswith("Coutet")]
    own = [r for r in rr if r["dataset"].startswith("Coutet")]
    lab = []
    for i, r in enumerate(ext):
        y = len(ext) - i
        inr = r["in_model_range"] == "yes"
        ax.plot(float(r["ratio_measured_over_model"]), y, "o", ms=8, color=S.BLUE if inr else S.ORANGE,
                mfc=S.BLUE if inr else "none", mew=2)
        lab.append((y, f"{r['dataset']}, {float(r['Tj_C']):g} C, {float(r['V']):g} V"))
    own_r = [float(r["ratio_measured_over_model"]) for r in own]
    ax.plot(own_r, [0] * len(own_r), "o", ms=7, color=S.AQUA, alpha=0.8)
    lab.append((0, "Coutet own data, Fig. 99 (fit check)"))
    ax.set_yticks([a for a, _ in lab])
    ax.set_yticklabels([b for _, b in lab], fontsize=8)
    ax.axvline(1.0, color=S.MUTED, lw=1, ls="--")
    ax.set_xscale("log")
    ax.set_xticks([0.5, 1, 2, 4])
    ax.set_xticklabels(["0.5", "1", "2", "4"])
    ax.xaxis.set_minor_formatter(plt.NullFormatter())
    ax.set_xlabel("measured drift / Coutet DC0 model at the same conditions")
    ax.plot([], [], "o", color=S.BLUE, label="inside the fitted range")
    ax.plot([], [], "o", color=S.ORANGE, mfc="none", mew=2, label="outside the fitted range")
    ax.legend(loc="lower right", fontsize=7.5)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(OUT / "interdataset.png")
    plt.close(fig)


def budget():
    base = {"20261017T125327Z_activity", "20261020T015618Z_activity_act_zu3eg"}
    mb = [r for r in rows(ST / "S18_uncertainty_budget" / "margin_bands.csv")
          if r["run"] in base or ("act6" in r["run"] and r["design"].endswith(".random"))]
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.5), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axs[0]
    lab = []
    for i, r in enumerate(sorted(mb, key=lambda r: (r["family"], r["design"]))):
        c = S.BLUE if r["family"] == "7s" else S.AQUA
        p5, p50, p95 = (float(r[k]) for k in ("p5_pct", "p50_pct", "p95_pct"))
        ax.plot([p5, p95], [i, i], color=c, lw=4, solid_capstyle="round")
        ax.plot(p50, i, "o", color=S.SURFACE, mec=c, mew=2, ms=7)
        lab.append(f"{r['design'].split('.')[0]} ({'28' if r['family'] == '7s' else '16'} nm)")
    ax.set_yticks(range(len(lab)))
    ax.set_yticklabels(lab, fontsize=8)
    ax.set_xlabel("margin, % of period (P5-P95, dot: P50)")
    ax.grid(axis="y", visible=False)
    ax.set_title("Monte Carlo band")
    ax = axs[1]
    ss = rows(ST / "S18_uncertainty_budget" / "sobol_summary.csv")
    names = ["s_data", "kappa", "years", "V", "w_duty", "r", "f_RO", "w_freq"]
    pretty = {"s_data": "amplitude (datasets)", "kappa": "kappa (16 nm)", "years": "horizon 10-20 y",
              "V": "VCCINT", "w_duty": "duty table", "r": "routing ratio r", "f_RO": "f_RO", "w_freq": "freq. factor"}
    y = np.arange(len(names))
    for j, (fam, c, off) in enumerate([("7s", S.BLUE, -0.18), ("usp", S.AQUA, 0.18)]):
        v = {r["input"]: float(r["median_ST"]) for r in ss if r["family"] == fam}
        ax.barh(y + off, [v.get(n, 0) for n in names], 0.34, color=c,
                label="28 nm" if fam == "7s" else "16 nm")
    ax.set_yticks(y)
    ax.set_yticklabels([pretty[n] for n in names], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("total Sobol index (median)")
    ax.set_xlim(0, 1)
    ax.legend(loc="lower right", fontsize=7.5)
    ax.grid(axis="y", visible=False)
    ax.set_title("Variance share")
    fig.tight_layout()
    fig.savefig(OUT / "budget.png")
    plt.close(fig)


def main():
    S.apply()
    OUT.mkdir(parents=True, exist_ok=True)
    duty_factor()
    margins()
    interdataset()
    budget()
    print("written:", ", ".join(p.name for p in sorted(OUT.glob("*.png")) if p.stat().st_mtime > 0))


if __name__ == "__main__":
    main()
