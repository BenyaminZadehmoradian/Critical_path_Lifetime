"""Figures added in the October 2026 revision of paper/main.tex.

    python scripts/make_revision_figures.py

1. margin_band_artix7.png   tornado chart of the 20-year required margin at the Artix-7
                            data-sheet limit (100 degC, 1.05 V): central value and the
                            effect of every bounded or scattered input, read from
                            results/bounded_eol_margin.csv and scripts/audit_numbers.py.
2. activity_static_share.png run 6: share of quasi-static nets and toggles per cycle on the
                            100 worst paths (results/studies/20261017T125327Z_activity/).
3. rho_pin_corrected.png    run 5: composition factor before and after booking the LUT
                            input-pin delay as logic (results/studies/20261017T134926Z_resources/).
4. fraunhofer_spread.png    fresh-device spread on XC7A35T (scripts/analyze_fraunhofer.py
                            output table, transcribed in results/fraunhofer_xc7a35t_spread.csv).
"""

import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import _plotstyle as S  # noqa: E402

plt = S.plt
OUT = ROOT / "paper" / "figures"
RES = ROOT / "results"


def _rows(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def margin_band():
    b = {r["Tj_C"] + r["V"]: r for r in _rows(RES / "bounded_eol_margin.csv") if r["device"].startswith("Artix")}
    r = b["1001.05"]
    m1 = float(r["K1_RO_mean"])                       # 3.34 % at K = 1
    k_meas = float(r["K_measured_fig105"]) / m1       # 1.56
    central = m1 * k_meas                             # 5.21 %
    # (label, low, high) in percent; every factor applied to the central value alone
    items = [
        ("Edge factor $\\kappa$ = 1 … 2 (Coutet Fig. 105; single-edge limit)", m1 * 1.0, m1 * 2.0),
        ("Composition $\\rho$ = 0.79 … 1.05 (run 5, Coutet packing, pin-corrected)", central * 0.79, central * 1.05),
        ("Cross-laboratory amplitude ×0.55 … ×2.0, in fitted T range (Gehrer, Li)", central * 0.55, central * 2.0),
        ("DC0 voltage law $\\gamma$ = 1.23 … 4.80 /V, floored at the DC1 fit", 2.70, central),
        ("Time exponent n = 1/6 … 0.30, anchored at 11,650 h", central * 0.77, central * 1.11),
        ("Population: median device … 99 % of devices (Coutet Table 29)", central, central * 1.63),
        ("Static-stress exposure: 4–36 % of path nets quasi-static (run 6)", np.nan, central),
        ("Full envelope of $K$ = 0.47 … 4.22", float(r["K_min"]), float(r["K_max"])),
    ]
    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    y = np.arange(len(items))[::-1]
    for yi, (lab, lo, hi) in zip(y, items):
        if np.isnan(lo):
            ax.annotate("", xy=(0.3, yi), xytext=(hi, yi), arrowprops=dict(arrowstyle="->", color=S.ORANGE, lw=2))
            ax.text(hi + 0.15, yi, "upper bound (toggling nodes age less)", va="center", fontsize=8, color=S.INK2)
        else:
            ax.barh(yi, hi - lo, left=lo, height=0.55, color=S.BLUE, alpha=0.85)
            ax.text(hi + 0.15, yi, f"{lo:.1f}–{hi:.1f} %", va="center", fontsize=8.5, color=S.INK)
    ax.axvline(central, color=S.INK, ls="--", lw=1.2)
    ax.text(central + 0.1, len(items) - 0.55, f"central {central:.1f} %", fontsize=9, color=S.INK)
    ax.axvline(10, color=S.MUTED, ls=":", lw=1)
    ax.text(10.1, -0.6, "customary 10 % margin", fontsize=8, color=S.INK2)
    ax.set_yticks(y)
    ax.set_yticklabels([i[0] for i in items], fontsize=8.5)
    ax.set_xlabel("Required 20-year delay margin, Artix-7 at 100 °C / 1.05 V (%)")
    ax.set_xlim(0, 16.5)
    ax.set_ylim(-0.9, len(items) - 0.3)
    ax.set_title("One input at a time, the others at their central value", loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "margin_band_artix7.png")
    plt.close(fig)


def activity():
    rows = _rows(RES / "studies" / "20261017T125327Z_activity" / "activity_table.csv")
    names = [r["design"] for r in rows]
    static = [100 * float(r["static_share"]) for r in rows]
    mid = [100 * float(r["mid_share"]) for r in rows]
    tpc = [float(r["tpc_median"]) for r in rows]
    tpc_max = [float(r["tpc_max"]) for r in rows]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.2, 3.3))
    x = np.arange(len(names))
    a1.bar(x - 0.2, static, 0.4, color=S.BLUE, label="quasi-static (SP ≤ 0.05 or ≥ 0.95)")
    a1.bar(x + 0.2, mid, 0.4, color=S.ORANGE, label="SP between 0.25 and 0.75")
    a1.set_xticks(x)
    a1.set_xticklabels(names)
    a1.set_ylabel("Share of nets on the 100 worst paths (%)")
    a1.set_ylim(0, 100)
    a1.legend(loc="upper left")
    a1.set_title("Static probability of critical-path nets", loc="left")
    a2.bar(x - 0.2, tpc, 0.4, color=S.BLUE, label="median")
    a2.bar(x + 0.2, tpc_max, 0.4, color=S.AQUA, label="maximum")
    a2.set_xticks(x)
    a2.set_xticklabels(names)
    a2.set_ylabel("Transitions per clock cycle")
    a2.legend(loc="upper left")
    a2.set_title("Switching activity of the same nets", loc="left")
    fig.suptitle("Run 6: 200 µs post-implementation simulation, xc7a35t, own testbenches", x=0.01, ha="left", fontsize=9, color=S.INK2)
    fig.tight_layout()
    fig.savefig(OUT / "activity_static_share.png")
    plt.close(fig)


def rho_corrected():
    rows = [r for r in _rows(RES / "studies" / "20261017T134926Z_resources" / "resources_table.csv") if r["corner"] == "Slow"]
    labels, before, after = [], [], []
    for r in rows:
        part = "Artix-7 28 nm" if r["part"].startswith("xc7a") else "Zynq US+ 16 nm"
        labels.append(f"{part}\n{r['chain']}")
        before.append((float(r["rho_min"]), float(r["rho_max"])))
        after.append((float(r["rho_corr_min"]), float(r["rho_corr_max"])))
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    y = np.arange(len(labels))[::-1]
    for yi, (lo, hi), (lo2, hi2) in zip(y, before, after):
        ax.barh(yi + 0.17, hi - lo, left=lo, height=0.3, color=S.MUTED, label="Vivado net share as routing (run 4 proxy)" if yi == y[0] else None)
        ax.barh(yi - 0.17, hi2 - lo2, left=lo2, height=0.3, color=S.BLUE, label="pin delay booked as LUT (run 5)" if yi == y[0] else None)
    ax.axvline(1.0, color=S.INK2, ls="--", lw=1)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.set_xlabel("Composition factor ρ  (r = 0.47–0.67, 10 designs, slow corner)")
    ax.legend(loc="lower right")
    ax.set_title("Run 5: moving the LUT input-pin delay from net to logic lowers ρ", loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "rho_pin_corrected.png")
    plt.close(fig)


def fraunhofer():
    rows = _rows(RES / "fraunhofer_xc7a35t_spread.csv")
    q = [r["quantity"] for r in rows]
    cols = [c for c in rows[0] if c != "quantity"]
    fig, ax = plt.subplots(figsize=(8.2, 3.2))
    pick = ["within_die_sd_pct", "die_to_die_sd_pct"]
    x = np.arange(len(cols))
    for i, k in enumerate(pick):
        vals = [float(rows[q.index(k)][c]) for c in cols]
        ax.bar(x + (i - 0.5) * 0.36, vals, 0.36, color=[S.AQUA, S.BLUE][i],
               label={"within_die_sd_pct": "within-die SD of RO frequency", "die_to_die_sd_pct": "die-to-die SD of the device mean"}[k])
    ax.axhspan(3.34, 6.67, color=S.ORANGE, alpha=0.18, label="20-year ageing margin, K = 1 … 2 (this work)")
    ax.set_xticks(x)
    ax.set_xticklabels(cols)
    ax.set_ylabel("%")
    ax.set_title("Fresh XC7A35T devices (Hesselbarth 2018 data, 50 devices, 25 °C): process spread vs ageing margin", loc="left", fontsize=10)
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(OUT / "fraunhofer_spread.png")
    plt.close(fig)


if __name__ == "__main__":
    S.apply()
    OUT.mkdir(parents=True, exist_ok=True)
    margin_band()
    activity()
    rho_corrected()
    fraunhofer()
    print("written:", *sorted(p.name for p in OUT.glob("*.png")))
