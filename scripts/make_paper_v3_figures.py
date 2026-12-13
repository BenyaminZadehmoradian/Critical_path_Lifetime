"""Figures of the journal version of the paper (paper/main.tex after the review of 2026-10-28), from the study records.

    python scripts/make_paper_v3_figures.py

1. fig_evidence.png  28 nm amplitude evidence: measured / Coutet model (S23 evidence.csv)
2. fig_duty.png      duty factor D(SP): 28 nm (S15), 16 nm RO-level model (S15) and per-resource fits (S24)
3. fig_margins.png   per design: naive (g), v2 activity (random), v2 activity (idle), v2 bound; % of P - WNS
                     (S25 variants.csv)
4. fig_budget.png    P5-P95 of the margin per amplitude distribution (S31 band_summary.csv) and total Sobol
                     indices with bootstrap 95 % intervals (S31 sobol.csv; S31 supersedes S27, 2026-12-13)
"""
from __future__ import annotations

import csv
import statistics as stt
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


def fig_evidence():
    ev = rows(ST / "S23_amplitude_28nm_v2" / "evidence.csv")
    fig, ax = plt.subplots(figsize=(3.5, 3.7))
    lab = []
    for i, r in enumerate(ev):
        y = len(ev) - i
        x = float(r["ratio"])
        inr = r["in_model_range"] == "yes"
        lb = r["kind"].startswith("lower")
        col = S.BLUE if inr else S.ORANGE
        ax.plot(x, y, ">" if lb else "o", ms=6, color=col, mfc=col if (inr or lb) else "none", mew=1.5)
        if lb:
            ax.annotate("", xy=(x * 1.35, y), xytext=(x, y), arrowprops=dict(arrowstyle="->", color=col, lw=1.2))
        v = r["V"].split(" ")[0]
        lab.append((y, f"{r['lab']} {float(r['Tj_C']):g}C {v}V" + (" DC1" if "DC1" in r["id"] else "")))
    ax.set_yticks([a for a, _ in lab])
    ax.set_yticklabels([b for _, b in lab], fontsize=6.5)
    ax.axvline(1.0, color=S.MUTED, lw=1, ls="--")
    ax.set_xscale("log")
    ax.set_xticks([0.5, 1, 2, 3])
    ax.set_xticklabels(["0.5", "1", "2", "3"])
    ax.xaxis.set_minor_formatter(plt.NullFormatter())
    ax.set_xlabel("measured / Coutet model", fontsize=8)
    ax.plot([], [], "o", color=S.BLUE, label="in fitted range")
    ax.plot([], [], "o", color=S.ORANGE, mfc="none", label="outside / unstated")
    ax.plot([], [], ">", color=S.ORANGE, label="lower bound")
    ax.set_xlim(0.4, 3.6)
    ax.legend(loc="upper center", bbox_to_anchor=(0.35, -0.2), ncol=3, fontsize=5.8, handletextpad=0.2, columnspacing=0.6)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(OUT / "fig_evidence.png")
    plt.close(fig)


def fig_duty():
    d = defaultdict(list)
    for r in rows(ST / "S15_element_model_v2" / "duty_factor.csv"):
        d[r["table"]].append((float(r["duty_SP"]), float(r["D_worst_edge_over_RO_mean"])))
    res = [(float(r["duty_SP"]), float(r["D_resource_RO_L1B"])) for r in rows(ST / "S24_usp_sensitivity" / "duty_curves.csv")]
    fig, ax = plt.subplots(figsize=(3.5, 2.6))
    x, y = zip(*sorted(d["28nm_1.10V_115C"]))
    ax.plot(x, y, color=S.BLUE, marker="o", ms=4, label="28 nm, Coutet 1.10 V")
    x, y = zip(*sorted(d["28nm_1.50V_115C"]))
    ax.plot(x, y, color=S.BLUE, marker="s", ms=3.5, ls="--", lw=1.4, label="28 nm, Coutet 1.50 V")
    k16 = next(k for k in d if k.startswith("16nm_model"))
    x, y = zip(*sorted(p for p in d[k16] if 0.05 <= p[0] <= 0.95 or p[0] in (0.0, 1.0)))
    ax.plot(x, y, color=S.AQUA, label="16 nm, RO-level model")
    x, y = zip(*sorted(p for p in res if 0.05 <= p[0] <= 0.95 or p[0] in (0.0, 1.0)))
    ax.plot(x, y, color=S.AQUA, ls="--", lw=1.4, label="16 nm, per-resource fits")
    ax.axhline(1.0, color=S.MUTED, lw=1, ls=":")
    ax.set_xlabel("signal probability SP", fontsize=8)
    ax.set_ylabel("D (worst edge / RO mean)", fontsize=8)
    ax.set_xlim(0, 1)
    ax.legend(fontsize=6, loc="upper center", ncol=2)
    ax.set_ylim(0.5, 4.2)
    fig.tight_layout()
    fig.savefig(OUT / "fig_duty.png")
    plt.close(fig)


def fig_margins():
    v = defaultdict(dict)
    for r in rows(ST / "S25_model_variants" / "variants.csv"):
        v[(r["part"], r["design"])][(r["variant"], r["workload"])] = float(r["margin_pct_of_critical_delay"])
    series = [(("a_naive", "random"), "naive: g on every element", S.MUTED),
              (("d_v2_activity", "random"), "this model, random workload", S.AQUA),
              (("d_v2_activity", "idle"), "this model, idle", S.BLUE),
              (("c_v2_bound", "random"), "this model, bound", S.ORANGE)]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.7))
    for ax, part, title in zip(axs, ("xc7a35tcpg236-1", "xczu3eg-sbva484-1-i"), ("28 nm xc7a35t, 1.05 V", "16 nm xczu3eg, 0.876 V")):
        ds = sorted(d for p, d in v if p == part)
        x = np.arange(len(ds))
        w = 0.2
        for i, (key, lab, col) in enumerate(series):
            ax.bar(x + (i - 1.5) * w, [v[(part, d)].get(key, np.nan) for d in ds], w * 0.9, color=col, label=lab)
        ax.set_xticks(x)
        ax.set_xticklabels(ds, rotation=30, ha="right", fontsize=7.5)
        ax.set_title(title, fontsize=9)
        ax.set_ylabel("margin, % of P - WNS", fontsize=8)
        ax.grid(axis="x", visible=False)
    h, l_ = axs[0].get_legend_handles_labels()
    fig.legend(h, l_, loc="lower center", ncol=4, fontsize=7)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(OUT / "fig_margins.png")
    plt.close(fig)


def fig_budget():
    bs = rows(ST / "S31_budget_v3" / "band_summary.csv")
    sob = rows(ST / "S31_budget_v3" / "sobol.csv")
    names = {"loguniform_near_nominal": "log-unif., near nominal", "lognormal_near_nominal": "lognormal, near nominal",
             "empirical_lab_weighted": "empirical, per lab", "empirical_lab_weighted_plus_ebrahimi_lower_bound": "empirical + Ebrahimi",
             "loguniform_S16_old": "log-unif. 0.54-2.62", "loguniform_S14": "16 nm, log-unif. 0.88-1.49",
             "lognormal_near_nominal_without_coutet_1V": "lognormal, without Coutet 1.0 V"}
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw={"width_ratios": [1.25, 1]})
    ax = axs[0]
    lab = []
    i = 0
    for r in bs:
        if r["workload"] != "random":
            continue
        c = S.BLUE if r["family"] == "7s" else S.AQUA
        p5, p50, p95 = (float(r[k]) for k in ("median_p5_crit", "median_p50_crit", "median_p95_crit"))
        ax.plot([p5, p95], [i, i], color=c, lw=4, solid_capstyle="round")
        ax.plot(p50, i, "o", color=S.SURFACE, mec=c, mew=2, ms=6)
        ax.plot(float(r["max_p95_x_pop90_crit"]), i, "|", color=S.INK2, ms=9, mew=1.5)
        lab.append(names[r["amplitude_case"]])
        i += 1
    ax.set_yticks(range(len(lab)))
    ax.set_yticklabels(lab, fontsize=7)
    ax.set_xlabel("margin, % of P - WNS (P5-P95, dot P50; | : max P95 x 90 % pop.)", fontsize=7)
    ax.grid(axis="y", visible=False)
    ax.set_title("random workload, median over designs", fontsize=8.5)
    ax = axs[1]
    order = ["s", "impl", "kappa_u", "duty_model", "threshold", "years", "duty_table", "V", "r", "f_RO", "freq"]
    pretty = {"s": "amplitude s", "impl": "implementation", "kappa_u": "kappa (16 nm)", "threshold": "q.-static threshold", "duty_model": "duty model (16 nm)", "years": "horizon 10-20 y",
              "duty_table": "duty table (28 nm)", "V": "VCCINT", "r": "routing ratio r", "f_RO": "f_RO", "freq": "freq. factor (28 nm)"}
    y = np.arange(len(order))
    for fam, case, col, off in (("7s", "empirical_lab_weighted", S.BLUE, -0.18), ("usp", "loguniform_S14", S.AQUA, 0.18)):
        med, lo, hi = [], [], []
        for n in order:
            rs = [r for r in sob if r["family"] == fam and r["amplitude_case"] == case and r["input"] == n and r["workload"] == "random"]
            if rs:
                med.append(stt.median(float(r["ST"]) for r in rs))
                lo.append(min(float(r["ST_lo95"]) for r in rs))
                hi.append(max(float(r["ST_hi95"]) for r in rs))
            else:
                med.append(np.nan); lo.append(np.nan); hi.append(np.nan)
        med, lo, hi = map(np.array, (med, lo, hi))
        ax.barh(y + off, med, 0.34, color=col, label="28 nm" if fam == "7s" else "16 nm")
        ax.errorbar(med, y + off, xerr=[np.clip(med - lo, 0, None), np.clip(hi - med, 0, None)], fmt="none", ecolor=S.INK2, lw=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels([pretty[n] for n in order], fontsize=7)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.05)
    ax.set_xlabel("total Sobol index (median, 95 % CI range)", fontsize=7)
    ax.legend(fontsize=7, loc="lower right")
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(OUT / "fig_budget.png")
    plt.close(fig)


def main():
    S.apply()
    OUT.mkdir(parents=True, exist_ok=True)
    fig_evidence()
    fig_duty()
    fig_margins()
    fig_budget()


if __name__ == "__main__":
    main()
