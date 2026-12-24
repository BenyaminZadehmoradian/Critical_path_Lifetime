"""Educational figures of the Persian book (book/). Labels are in English (the captions in
the book are Persian).

    python3 scripts/make_book_figures.py

Every figure that shows data computes it from the project's parameter files or result
files; figures marked "conceptual" in their title show a shape, not measured data.
"""
import csv
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mp  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "book" / "figures"
sys.path.insert(0, str(ROOT / "src"))
from fpga_aging.params import load_yaml  # noqa: E402

BLUE, ORANGE, AQUA, RED, INK, INK2, MUTED, GRID = "#2a78d6", "#eb6834", "#1baf7a", "#c0392b", "#0b0b0b", "#52514e", "#8a8984", "#e4e3df"
plt.rcParams.update({"font.family": "DejaVu Sans", "figure.dpi": 150, "savefig.dpi": 170, "axes.grid": True,
                     "grid.color": GRID, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": MUTED, "legend.frameon": False, "font.size": 10, "axes.unicode_minus": False, "axes.axisbelow": True})
KB = 8.617333262e-5


def fa(s: str) -> str:
    """Identity (labels are English); kept so the label calls stay uniform."""
    return s


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name)
    plt.close(fig)


def digital_signal():
    t = np.linspace(0, 10, 1000)
    v = 1.0 / (1 + np.exp(-6 * (np.sin(t * 1.2) )))
    fig, ax = plt.subplots(figsize=(7, 2.8))
    ax.plot(t, v, color=BLUE)
    ax.axhspan(0.7, 1.05, color=AQUA, alpha=0.15)
    ax.axhspan(-0.05, 0.3, color=ORANGE, alpha=0.15)
    ax.text(10.1, 0.87, fa("logic '1'"), va="center", ha="left", color=AQUA)
    ax.text(10.1, 0.13, fa("logic '0'"), va="center", ha="left", color=ORANGE)
    ax.text(10.1, 0.5, fa("forbidden zone"), va="center", ha="left", color=MUTED)
    ax.set_xlim(0, 12.5)
    ax.set_xlabel(fa("time"))
    ax.set_ylabel(fa("voltage (fraction of supply)"))
    ax.set_title(fa("A digital signal: the voltage is continuous, only two zones carry meaning"))
    save(fig, "f01_digital_signal.png")


def inverter_delay():
    t = np.linspace(0, 10, 2000)
    vin = np.where((t > 2) & (t < 6), 1.0, 0.0)
    tau = 0.35

    def resp(t0, up):
        x = np.clip(t - t0, 0, None)
        return 1 - np.exp(-x / tau) if up else np.exp(-x / tau)
    vout = np.where(t < 2, 1.0, np.where(t < 6, resp(2, False), resp(6, True)))
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7, 3.6), sharex=True)
    a1.plot(t, vin, color=BLUE)
    a1.set_ylabel(fa("input"))
    a2.plot(t, vout, color=ORANGE)
    a2.set_ylabel(fa("output"))
    for ax in (a1, a2):
        ax.axhline(0.5, color=MUTED, ls=":", lw=1)
        ax.set_yticks([0, 1])
    t50f = 2 + tau * math.log(2)
    t50r = 6 + tau * math.log(2)
    a2.annotate("", xy=(t50f, 0.5), xytext=(2, 0.5), arrowprops=dict(arrowstyle="<->", color=INK))
    a2.text(2.1, 0.62, fa("falling-edge delay"), fontsize=8.5)
    a2.annotate("", xy=(t50r, 0.5), xytext=(6, 0.5), arrowprops=dict(arrowstyle="<->", color=INK))
    a2.text(6.1, 0.62, fa("rising-edge delay"), fontsize=8.5)
    a2.set_xlabel(fa("time (arbitrary units)"))
    a1.set_title(fa("Inverter: output is the inverse of the input and changes a little later (conceptual)"))
    save(fig, "f02_inverter_delay.png")


def clock():
    t = np.linspace(0, 4.2, 2000)
    c = ((t % 1.0) < 0.5).astype(float)
    fig, ax = plt.subplots(figsize=(7, 2.4))
    ax.plot(t, c, color=BLUE, drawstyle="steps-post")
    ax.annotate("", xy=(2, 1.18), xytext=(1, 1.18), arrowprops=dict(arrowstyle="<->", color=INK))
    ax.text(1.5, 1.25, fa("one period T"), ha="center")
    for k in range(5):
        ax.annotate("", xy=(k, 0.55), xytext=(k, 0.15), arrowprops=dict(arrowstyle="->", color=ORANGE))
    ax.text(3.05, 0.25, fa("rising edge = the 'tick'"), color=ORANGE, fontsize=9)
    ax.set_ylim(-0.2, 1.45)
    ax.set_yticks([0, 1])
    ax.set_xlabel(fa("time (in clock periods)"))
    ax.set_title(fa("Clock signal: one tick per period; frequency = 1 / period"))
    save(fig, "f03_clock.png")


def timing_path():
    fig, ax = plt.subplots(figsize=(8, 2.6))
    ax.axis("off")
    def box(x, w, label, col):
        ax.add_patch(mp.FancyBboxPatch((x, 0.35), w, 0.5, boxstyle="round,pad=0.02", fc=col, ec=INK, alpha=0.9))
        ax.text(x + w / 2, 0.6, fa(label), ha="center", va="center", fontsize=9)
    box(0.0, 1.2, "launch flip-flop", "#dbe8f8")
    box(2.0, 0.9, "LUT", "#fde3d6")
    box(3.6, 0.9, "LUT", "#fde3d6")
    box(5.2, 0.9, "LUT", "#fde3d6")
    box(6.9, 1.2, "capture flip-flop", "#dbe8f8")
    for x0, x1 in ((1.2, 2.0), (2.9, 3.6), (4.5, 5.2), (6.1, 6.9)):
        ax.annotate("", xy=(x1, 0.6), xytext=(x0, 0.6), arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.8))
    ax.text(1.6, 0.92, fa("wire"), ha="center", fontsize=8, color=BLUE)
    ax.text(4.05, 0.12, fa("path delay = cell delays + wire delays"), ha="center", fontsize=10)
    ax.set_xlim(-0.2, 8.3)
    ax.set_ylim(0, 1.1)
    ax.set_title(fa("A timing path: data must arrive before the next clock tick"))
    save(fig, "f04_timing_path.png")


def slack():
    fig, ax = plt.subplots(figsize=(8, 2.8))
    ax.set_xlim(-0.5, 11)
    ax.set_ylim(0, 3)
    ax.axis("off")
    ax.annotate("", xy=(10.6, 0.5), xytext=(-0.3, 0.5), arrowprops=dict(arrowstyle="->", color=INK))
    ax.text(10.6, 0.25, fa("time (ns)"), ha="right")
    ax.plot([0, 0], [0.4, 2.6], color=BLUE, lw=2)
    ax.text(0, 2.7, fa("launch edge"), ha="center", color=BLUE)
    ax.plot([10, 10], [0.4, 2.6], color=BLUE, lw=2)
    ax.text(10, 2.7, fa("capture edge (10 ns)"), ha="center", color=BLUE)
    ax.add_patch(mp.Rectangle((0, 1.0), 9.7, 0.6, fc=ORANGE, alpha=0.6))
    ax.text(4.85, 1.3, fa("path delay d = 9.7 ns"), ha="center", va="center")
    ax.add_patch(mp.Rectangle((9.7, 1.0), 0.3, 0.6, fc=AQUA, alpha=0.9))
    ax.annotate(fa("slack s = 0.3 ns"), xy=(9.85, 1.6), xytext=(7.4, 2.1), arrowprops=dict(arrowstyle="->", color=AQUA), color=AQUA)
    ax.set_title(fa("Slack: time between data arrival and the moment it would be too late"))
    save(fig, "f05_slack.png")


def fpga_grid():
    fig, ax = plt.subplots(figsize=(6.5, 5))
    ax.axis("off")
    for i in range(4):
        for j in range(4):
            x, y = 2 * i, 2 * j
            ax.add_patch(mp.Rectangle((x, y), 1.0, 1.0, fc="#fde3d6", ec=INK))
            ax.text(x + 0.5, y + 0.5, "CLB", ha="center", va="center", fontsize=8)
            ax.add_patch(mp.Rectangle((x + 1.25, y + 1.25), 0.5, 0.5, fc="#dbe8f8", ec=INK))
    for k in range(5):
        ax.plot([2 * k - 0.5, 2 * k - 0.5], [-0.5, 7.5], color=BLUE, lw=0.8, alpha=0.5)
        ax.plot([-0.5, 7.5], [2 * k - 0.5, 2 * k - 0.5], color=BLUE, lw=0.8, alpha=0.5)
        ax.plot([2 * k + 1.5, 2 * k + 1.5], [-0.5, 7.5], color=BLUE, lw=0.8, alpha=0.5)
        ax.plot([-0.5, 7.5], [2 * k + 1.5, 2 * k + 1.5], color=BLUE, lw=0.8, alpha=0.5)
    ax.text(8.0, 6.4, fa("Logic block (CLB): LUTs and flip-flops"), fontsize=9, color=ORANGE)
    ax.text(8.0, 5.6, fa("Switch box: connects wires"), fontsize=9, color=BLUE)
    ax.text(8.0, 4.8, fa("Routing wires"), fontsize=9, color=BLUE)
    ax.set_xlim(-1, 13)
    ax.set_ylim(-1, 8)
    ax.set_title(fa("FPGA seen from above: logic blocks and programmable wires (simplified)"))
    save(fig, "f06_fpga_grid.png")


def ring_oscillator():
    fig, (a0, a1) = plt.subplots(2, 1, figsize=(7.5, 4.6), gridspec_kw={"height_ratios": [1, 1.2]})
    a0.axis("off")
    for i, x in enumerate((1, 3.5, 6)):
        a0.add_patch(mp.Polygon([[x, 0.2], [x, 0.8], [x + 0.8, 0.5]], fc="#dbe8f8", ec=INK))
        a0.add_patch(mp.Circle((x + 0.88, 0.5), 0.07, fc="white", ec=INK))
        a0.text(x + 0.35, 0.95, f"inverter {i + 1}", ha="center", fontsize=8.5)
    for x0, x1 in ((1.95, 3.5), (4.45, 6.0)):
        a0.annotate("", xy=(x1, 0.5), xytext=(x0, 0.5), arrowprops=dict(arrowstyle="->", color=BLUE))
    a0.plot([6.95, 7.6, 7.6, 0.5, 0.5, 1.0], [0.5, 0.5, -0.1, -0.1, 0.5, 0.5], color=ORANGE)
    a0.text(4.0, -0.32, fa("last output feeds the first input: the loop never settles"), ha="center", color=ORANGE, fontsize=9)
    a0.set_xlim(0, 8.5)
    a0.set_ylim(-0.5, 1.15)
    t = np.linspace(0, 12, 1200)
    a1.plot(t, ((t % 6) < 3).astype(float), color=BLUE, drawstyle="steps-post")
    a1.annotate("", xy=(6, 1.15), xytext=(0, 1.15), arrowprops=dict(arrowstyle="<->", color=INK))
    a1.text(3, 1.22, fa("one period = 2 x (number of stages) x (stage delay)"), ha="center", fontsize=9)
    a1.set_ylim(-0.2, 1.45)
    a1.set_yticks([0, 1])
    a1.set_xlabel(fa("time (in stage delays)"))
    a0.set_title(fa("Three-stage ring oscillator and its output waveform"))
    save(fig, "f07_ring_oscillator.png")


def power_law():
    t = np.linspace(0, 20, 400)
    fig, ax = plt.subplots(figsize=(7, 3.4))
    ax.plot(t, (t / 20) ** 0.262, color=BLUE, label=fa("power law, n = 0.262 (BTI aging)"))
    ax.plot(t, t / 20, color=MUTED, ls="--", label=fa("linear (for comparison)"))
    ax.axvline(1, color=ORANGE, ls=":")
    ax.text(1.2, 0.08, fa("first year: 45 % of the 20-year aging"), color=ORANGE)
    ax.set_xlabel(fa("time (years)"))
    ax.set_ylabel(fa("aging relative to 20-year value"))
    ax.legend(loc="lower right")
    ax.set_title(fa("Aging is fast at first, then slows: t to a small power n"))
    save(fig, "f08_power_law.png")


def arrhenius():
    T = np.linspace(25, 125, 200)
    fig, ax = plt.subplots(figsize=(7, 3.4))
    for ea, lab, col in ((0.0887, "Ea = 0.089 eV (Coutet DC0 drift)", BLUE), (0.21, "Ea = 0.21 eV", AQUA), (0.8126, "Ea = 0.81 eV (Coutet statistical)", ORANGE)):
        r = np.exp(-ea / (KB * (T + 273.15))) / math.exp(-ea / (KB * 298.15))
        ax.semilogy(T, r, color=col, label=fa(lab))
    ax.set_xlabel(fa("Junction temperature (°C)"))
    ax.set_ylabel(fa("acceleration relative to 25 °C"))
    ax.legend()
    ax.set_title(fa("Arrhenius law: larger activation energy, stronger temperature effect"))
    save(fig, "f09_arrhenius.png")


def coutet_drift():
    P = load_yaml("coutet2020_artix7_28nm.yaml")
    m = None
    for sec in P.values():
        if isinstance(sec, dict) and "models" in sec and "DC0_exp" in sec["models"]:
            m = sec["models"]
    t = np.logspace(0, math.log10(20 * 8760), 300)
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    for (T, V, col) in ((70, 1.0, BLUE), (100, 1.05, ORANGE), (115, 1.5, RED)):
        for key, ls in (("DC0_exp", "-"), ("DC1_exp", "--")):
            p = m[key]
            nu = abs(p["A"] * math.exp(p["gamma_per_V"] * V) * math.exp(-p["Ea_eV"] / (KB * (T + 273.15))) * t ** p["n"])
            ax.semilogx(t / 8760, nu, color=col, ls=ls, label=f"{key[:3]}, {T} °C, {V} V")
    ax.set_xlabel(fa("time (years)"))
    ax.set_ylabel(fa("frequency loss (%)"))
    ax.legend(ncol=2, fontsize=8)
    ax.set_title(fa("Coutet model: Artix-7 ring-oscillator frequency loss under three conditions"))
    save(fig, "f10_coutet_drift.png")


def margin_bars():
    rows = list(csv.DictReader(open(ROOT / "results" / "required_eol_margin.csv", encoding="utf-8")))
    groups = {}
    for r in rows:
        k = (r["device"].split()[0], r["Tj_C"], r["V"])
        groups.setdefault(k, {})[r["years"]] = float(r["delay_increase_percent"])
    keys = list(groups)
    labs = [f"{d} {t}°C {v} V" for d, t, v in keys]
    v10 = [groups[k].get("10", 0) for k in keys]
    v20 = [groups[k].get("20", 0) for k in keys]
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    x = np.arange(len(labs))
    ax.bar(x - 0.2, v10, 0.4, color=BLUE, label=fa("10 years"))
    ax.bar(x + 0.2, v20, 0.4, color=ORANGE, label=fa("20 years"))
    ax.set_xticks(x)
    ax.set_xticklabels(labs, rotation=35, ha="right", fontsize=7.5)
    ax.set_ylabel(fa("Required margin (%)"))
    ax.legend()
    ax.set_title(fa("Required delay margin for BTI aging, K = 1"))
    save(fig, "f11_margin_bars.png")


def kappa():
    data = [("1.10 V\nDC0", 3.0, 10.0), ("1.10 V\nDC1", 7.5, 2.0), ("1.50 V\nDC0", -10.0, 25.5), ("1.50 V\nDC1", 62.0, -9.0)]
    fig, ax = plt.subplots(figsize=(7, 3.4))
    x = np.arange(len(data))
    ax.bar(x - 0.2, [d[1] for d in data], 0.4, color=BLUE, label=fa("rising edge"))
    ax.bar(x + 0.2, [d[2] for d in data], 0.4, color=ORANGE, label=fa("falling edge"))
    for i, d in enumerate(data):
        k = max(d[1], d[2]) / ((d[1] + d[2]) / 2)
        ax.text(i, max(d[1], d[2]) + 3, f"κ = {k:.2f}", ha="center", fontsize=9)
    ax.axhline(0, color=INK, lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels([d[0] for d in data])
    ax.set_ylabel(fa("Delay increase per stage (ps)"))
    ax.legend()
    ax.set_title(fa("The two edges do not age alike (read from Coutet Fig. 105, 115 °C, 12,000 h)"))
    save(fig, "f12_kappa_edges.png")


def rho_curve():
    f = np.linspace(0, 1, 200)
    fig, ax = plt.subplots(figsize=(7, 3.4))
    for r, col in ((0.47, BLUE), (0.57, AQUA), (0.67, ORANGE)):
        ax.plot(f, (1 - f * (1 - r)) / (1 - 0.30 * (1 - r)), color=col, label=f"r = {r}")
    ax.axhline(1, color=MUTED, ls=":")
    ax.axvspan(0.27, 0.61, color=GRID, alpha=0.8)
    ax.text(0.44, 1.13, fa("real paths (run 5)"), fontsize=9, ha="center")
    ax.set_xlabel(fa("routing share of the path delay, f_path"))
    ax.set_ylabel("ρ")
    ax.legend()
    ax.set_title(fa("Composition factor ρ: more routing, less aging (f_RO = 0.30)"))
    save(fig, "f13_rho_curve.png")


def pin_delays():
    pins = ["A1", "A2", "A3", "A4", "A5"]
    run5 = [0.528, 0.533, 0.303, 0.282, 0.061]
    prj = [0.511, 0.502, 0.339, 0.279, 0.107]
    zu = [105, 81, 61, 25, 17]
    sob = [90, 77, 55, 48, 17]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.6, 3.4))
    x = np.arange(5)
    a1.bar(x - 0.2, run5, 0.4, color=BLUE, label=fa("Vivado 2025 (run 5)"))
    a1.bar(x + 0.2, prj, 0.4, color=AQUA, label=fa("Vivado 2017 database (prjxray)"))
    a1.set_xticks(x); a1.set_xticklabels(pins)
    a1.set_ylabel(fa("Extra delay relative to A6 (ns)"))
    a1.set_title(fa("Artix-7 (28 nm)"))
    a1.legend(fontsize=7.5)
    a2.bar(x - 0.2, zu, 0.4, color=BLUE, label=fa("Vivado (run 5)"))
    a2.bar(x + 0.2, sob, 0.4, color=ORANGE, label=fa("Sobas, measured on silicon"))
    a2.set_xticks(x); a2.set_xticklabels(pins)
    a2.set_ylabel(fa("Extra delay relative to A6 (ps)"))
    a2.set_title(fa("Zynq UltraScale+ (16 nm)"))
    a2.legend(fontsize=7.5)
    fig.suptitle(fa("Every LUT input pin has its own delay"), fontsize=11)
    save(fig, "f14_pin_delays.png")


def aged_activity():
    p = ROOT / "results" / "studies" / "20261017T125327Z_activity" / "aged_table.csv"
    rows = list(csv.DictReader(open(p, encoding="utf-8")))
    fig, ax = plt.subplots(figsize=(7, 3.4))
    x = np.arange(len(rows))
    s = [100 * float(r["margin_static"]) for r in rows]
    a = [100 * float(r["margin_activity"]) for r in rows]
    ax.bar(x - 0.2, s, 0.4, color=ORANGE, label=fa("every element under static stress"))
    ax.bar(x + 0.2, a, 0.4, color=BLUE, label=fa("with measured activity"))
    ax.set_xticks(x); ax.set_xticklabels([r["design"] for r in rows])
    ax.set_ylabel(fa("Required 20-year margin (%)"))
    ax.legend()
    ax.set_title(fa("Element-by-element aging of the 100 worst paths (100 °C, 1.05 V)"))
    save(fig, "f15_aged_activity.png")


def oparu_columns():
    rows = list(csv.DictReader(open(ROOT / "results" / "oparu_xc7z010_site_pattern.csv", encoding="utf-8")))
    cols = sorted({int(r["slice_x"]) for r in rows})
    m = [np.mean([float(r["f_rel_systematic"]) for r in rows if int(r["slice_x"]) == c]) for c in cols]
    fig, ax = plt.subplots(figsize=(7.5, 3.2))
    ax.bar(range(len(cols)), [100 * (v - 1) for v in m], color=[ORANGE if c % 2 else BLUE for c in cols])
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(cols, fontsize=7)
    ax.set_xlabel(fa("slice column (X)"))
    ax.set_ylabel(fa("frequency vs. mean (%)"))
    ax.set_title(fa("Fixed within-die pattern, mean of 19 Zybo boards: odd columns (orange) 5 % faster"))
    save(fig, "f16_oparu_columns.png")


def concept_bti():
    t = np.linspace(0, 10, 500)
    v = np.where(t < 6, 0.3 * t ** 0.3, 0.3 * 6 ** 0.3 * (1 - 0.25 * (1 - np.exp(-(t - 6) / 0.8))))
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.plot(t, v, color=BLUE)
    ax.axvline(6, color=ORANGE, ls=":")
    ax.text(3, 0.12, fa("under stress"), ha="center")
    ax.text(8, 0.12, fa("stress removed: part recovers"), ha="center", color=ORANGE)
    ax.set_xlabel(fa("time"))
    ax.set_ylabel(fa("Threshold-voltage increase"))
    ax.set_yticks([])
    ax.set_title(fa("BTI (conceptual): sub-linear growth under stress, partial recovery after it"))
    save(fig, "f17_bti_concept.png")


def dc_stress():
    t = np.linspace(0, 10, 1000)
    fig, ax = plt.subplots(3, 1, figsize=(7, 3.8), sharex=True)
    ax[0].plot(t, np.zeros_like(t), color=BLUE); ax[0].set_ylabel("DC0", rotation=0, labelpad=18)
    ax[1].plot(t, np.ones_like(t), color=ORANGE); ax[1].set_ylabel("DC1", rotation=0, labelpad=18)
    ax[2].plot(t, ((t % 1) < 0.5).astype(float), color=AQUA, drawstyle="steps-post"); ax[2].set_ylabel("AC", rotation=0, labelpad=18)
    for a in ax:
        a.set_ylim(-0.2, 1.2); a.set_yticks([0, 1])
    ax[2].set_xlabel(fa("time"))
    ax[0].set_title(fa("Three stress states: node always 0, always 1, or switching"))
    save(fig, "f18_dc_stress.png")


CROSS = ROOT / "results" / "cross" / "2026-10"


def campaign_settings():
    """C1: median change of the aged margin per condition (11 designs), both nodes."""
    rows = list(csv.DictReader(open(CROSS / "C1_impl_settings.csv", encoding="utf-8")))
    conds = [r["condition"] for r in rows if r["node"].startswith("28") and r["condition"] != "(base level)"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.2), sharey=True)
    for ax, node, col in zip(axes, ("28nm xc7a35t", "16nm xczu3eg"), (ORANGE, BLUE)):
        d = {r["condition"]: r for r in rows if r["node"] == node}
        y = np.arange(len(conds))
        med = [float(d[c]["d_aged_margin_pp_median"]) for c in conds]
        lo = [float(d[c]["d_aged_margin_pp_min"]) for c in conds]
        hi = [float(d[c]["d_aged_margin_pp_max"]) for c in conds]
        ax.hlines(y, lo, hi, color=MUTED, lw=1.5, label="range over designs")
        ax.plot(med, y, "o", color=col, label="median over designs")
        ax.axvline(0, color=INK2, lw=0.8)
        base = d["(base level)"]
        ax.set_title(f"{node}: base margin {float(base['d_aged_margin_pp_median']):.2f} %")
        ax.set_xlabel("Change of the 20-year aged margin vs base (percentage points)")
        ax.set_yticks(y); ax.set_yticklabels(conds, fontsize=8)
        ax.legend(loc="lower left", fontsize=8)
    save(fig, "f19_campaign_settings.png")


def campaign_guard():
    """C2: aged period of base / flat / aware per design, relative to base."""
    rows = list(csv.DictReader(open(CROSS / "C2_guard_band.csv", encoding="utf-8")))
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for ax, node in zip(axes, ("28nm xc7a35t", "16nm xczu3eg")):
        rs = [r for r in rows if r["node"] == node]
        x = np.arange(len(rs))
        b = np.array([float(r["aged_period_base"]) for r in rs])
        fl = 100 * (np.array([float(r["aged_period_flat"]) for r in rs]) / b - 1)
        aw = 100 * (np.array([float(r["aged_period_aware"]) for r in rs]) / b - 1)
        ax.bar(x - 0.2, fl, 0.4, color=AQUA, label="flat guard (clock uncertainty)")
        ax.bar(x + 0.2, aw, 0.4, color=RED, label="ageing-aware guard (set_max_delay)")
        ax.axhline(0, color=INK2, lw=0.8)
        ax.set_xticks(x); ax.set_xticklabels([r["design"] for r in rs], rotation=60, fontsize=8)
        ax.set_title(node)
        ax.set_ylabel("Aged period vs base (%)  [lower = better]")
        ax.legend(fontsize=8)
    save(fig, "f20_campaign_guard.png")


def campaign_families():
    """C3: pin-corrected rho range per part."""
    rows = list(csv.DictReader(open(CROSS / "C3_families.csv", encoding="utf-8")))
    rows.sort(key=lambda r: (r["part"].startswith(("xcau", "xcku", "xczu")), r["part"]))
    fig, ax = plt.subplots(figsize=(8, 5))
    y = np.arange(len(rows))
    for i, r in enumerate(rows):
        usp = r["part"].startswith(("xcau", "xcku", "xczu"))
        ax.hlines(i, float(r["rho_corr_min"]), float(r["rho_corr_max"]), color=BLUE if usp else ORANGE, lw=6)
    ax.axvline(1.0, color=INK2, lw=0.8, ls="--")
    ax.set_yticks(y); ax.set_yticklabels([r["part"] for r in rows], fontsize=8)
    ax.set_xlabel("Pin-corrected composition factor rho (Coutet packing, slow corner)")
    ax.set_title("rho per part: orange 28 nm 7 series, blue 16 nm UltraScale+")
    save(fig, "f21_campaign_families.png")


def campaign_spread():
    """C7: paired change of the aged period (strategy vs base, same placer directive), per design."""
    rows = list(csv.DictReader(open(CROSS / "C7_guard_spread_per_design.csv", encoding="utf-8")))
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for ax, part, title in zip(axes, ("xc7a35tcpg236-1", "xczu3eg-sbva484-1-i"), ("28 nm xc7a35t", "16 nm xczu3eg")):
        designs = [r["design"] for r in rows if r["part"] == part and r["strategy"] == "guard_flat"]
        x = np.arange(len(designs))
        for off, strat, col, lab in ((-0.18, "guard_flat", AQUA, "flat guard"), (0.18, "guard_aware", RED, "ageing-aware guard")):
            rs = {r["design"]: r for r in rows if r["part"] == part and r["strategy"] == strat}
            med = [float(rs[d]["paired_change_median_pct"]) for d in designs]
            lo = [float(rs[d]["paired_change_min_pct"]) for d in designs]
            hi = [float(rs[d]["paired_change_max_pct"]) for d in designs]
            ax.vlines(x + off, lo, hi, color=col, lw=1.2, alpha=0.6)
            ax.plot(x + off, med, "o", color=col, label=f"{lab}: median of 5 directives (bar: range)")
        ax.axhline(0, color=INK2, lw=0.8)
        ax.set_xticks(x); ax.set_xticklabels(designs, rotation=60, fontsize=8)
        ax.set_title(title)
        ax.set_ylabel("Aged period vs base (%), lower = better")
        ax.legend(fontsize=7)
    save(fig, "f22_campaign_spread.png")


# ---------------------------------------------------------------- chapters 23-31 (element model v2, studies S13-S41)
ST = ROOT / "studies"
P28, P16 = "xc7a35tcpg236-1", "xczu3eg-sbva484-1-i"
TITLES = ((P28, "28 nm (Artix-7)"), (P16, "16 nm (Zynq UltraScale+)"))


def rd(path):
    with open(ST / path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def duty_edges():
    """S41 edge_factors.csv: drift of each edge against the duty, relative to the static RO mean."""
    rows = rd("S41_edge_resolved/edge_factors.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9))
    for ax, fam, title in zip(axes, ("7s", "usp"), ("28 nm (Coutet, 5 measured duties)", "16 nm (Sobas & Marc, fitted model)")):
        r = [q for q in rows if q["family"] == fam]
        x, up, dn = ([float(q[k]) for q in r] for k in ("duty", "D_rise", "D_fall"))
        mk = "o" if fam == "7s" else ""
        ax.plot(x, up, color=BLUE, marker=mk, label="rising edge")
        ax.plot(x, dn, color=ORANGE, marker=mk, label="falling edge")
        ax.plot(x, [(a + b) / 2 for a, b in zip(up, dn)], color=MUTED, ls="--", label="mean of the two edges")
        ax.axhline(0, color=INK2, lw=0.8)
        ax.set_xlabel("share of the time at logic 1 (duty)")
        ax.set_ylabel("slow-down / static RO mean")
        ax.set_title(title)
        ax.legend(fontsize=8)
    save(fig, "f23_duty_edges.png")


# aged worst path of serv, Default implementation, xc7a35t (S35 run): element, delay ns, ageing ps (table of chapter 24)
EXAMPLE = [("FF", 0.456, 19.86), ("net 1", 0.958, 33.77), ("LUT 1", 0.124, 5.65), ("net 2", 0.822, 31.70), ("LUT 2", 0.124, 6.61),
           ("net 3", 0.497, 15.10), ("LUT 3", 0.124, 6.59), ("net 4", 0.423, 14.20), ("LUT 4", 0.124, 6.47), ("net 5", 0.451, 13.41),
           ("LUT 5", 0.124, 7.29), ("net 6", 0.611, 22.03), ("LUT 6", 0.124, 7.29), ("net 7", 0.538, 18.04)]


def example_path():
    fig, ax = plt.subplots(figsize=(8.6, 3.6))
    x = np.arange(len(EXAMPLE))
    ax.bar(x, [e[2] for e in EXAMPLE], color=[AQUA if e[0].startswith("net") else BLUE for e in EXAMPLE], width=0.7)
    for i, e in enumerate(EXAMPLE):
        ax.text(i, e[2] + 0.6, f"{e[2]:.1f}", ha="center", fontsize=8, color=INK2)
    ax.set_xticks(x)
    ax.set_xticklabels([e[0] for e in EXAMPLE], rotation=45, fontsize=8)
    ax.set_ylabel("added delay after 20 years (ps)")
    ax.set_title(f"One real path, element by element: {sum(e[2] for e in EXAMPLE):.0f} ps in total")
    ax.legend(handles=[mp.Patch(color=BLUE, label="logic (flip-flop, LUT)"), mp.Patch(color=AQUA, label="net (wire + switches)")], fontsize=8)
    save(fig, "f24_example_path.png")


def eight_designs():
    rows = rd("S41_edge_resolved/per_design.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
    for ax, (part, title) in zip(axes, TITLES):
        v = {(r["design"], r["case"]): float(r["median_worst_edge_pct"]) for r in rows if r["part"] == part}
        ds = sorted({d for d, _ in v})
        x = np.arange(len(ds))
        ax.bar(x - 0.2, [v[(d, "bound")] for d in ds], 0.38, color=ORANGE, label="bound (no activity known)")
        ax.bar(x + 0.2, [v[(d, "random")] for d in ds], 0.38, color=BLUE, label="running workload")
        ax.set_xticks(x)
        ax.set_xticklabels(ds, rotation=45, fontsize=8)
        ax.set_title(title)
        ax.set_ylabel("margin (% of critical delay)")
        ax.set_ylim(0, 6.2)
        ax.legend(fontsize=8, loc="upper right")
    save(fig, "f25_eight_designs.png")


def overtake():
    """Conceptual: a path that is second today can be the worst after ageing."""
    t = np.linspace(0, 20, 200)
    grow = (t / 20) ** 0.262
    fig, ax = plt.subplots(figsize=(7, 3.4))
    ax.plot(t, 100 - 60 * grow, color=BLUE, label="path A: worst today, toggling nets")
    ax.plot(t, 115 - 95 * grow, color=ORANGE, label="path B: second today, static nets")
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xlabel("years")
    ax.set_ylabel("slack (ps)")
    ax.set_ylim(-5, 125)
    ax.set_title("Two paths change places (conceptual)")
    ax.legend(fontsize=8)
    save(fig, "f26_overtake.png")


def implementation_spread():
    rows = [r for r in rd("S29_idle_spread_tightb/implementations.csv") if r["workload"] == "random" and r["activity_pct_crit"]]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
    for ax, (part, title) in zip(axes, TITLES):
        ds = sorted({r["design"] for r in rows if r["part"] == part})
        for i, d in enumerate(ds):
            v = [float(r["activity_pct_crit"]) for r in rows if r["part"] == part and r["design"] == d]
            ax.plot([i] * len(v), v, "o", color=BLUE, alpha=0.55, ms=6)
            ax.plot([i - 0.25, i + 0.25], [np.median(v)] * 2, color=ORANGE, lw=2)
        ax.set_xticks(range(len(ds)))
        ax.set_xticklabels(ds, rotation=45, fontsize=8)
        ax.set_ylim(0, 5)
        ax.set_title(title)
        ax.set_ylabel("margin, running (% of critical delay)")
    axes[1].plot([], [], "o", color=BLUE, alpha=0.55, label="one implementation")
    axes[1].plot([], [], color=ORANGE, lw=2, label="median of the design")
    axes[1].legend(fontsize=8)
    save(fig, "f27_implementation_spread.png")


def edge_followed():
    rows = rd("S41_edge_resolved/per_design.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
    for ax, (part, title) in zip(axes, TITLES):
        q = sorted((r for r in rows if r["part"] == part and r["case"] == "random"), key=lambda r: r["design"])
        x = np.arange(len(q))
        ax.bar(x - 0.2, [float(r["median_worst_edge_pct"]) for r in q], 0.38, color=ORANGE, label="worst edge everywhere (used)")
        ax.bar(x + 0.2, [float(r["median_edge_resolved_pct"]) for r in q], 0.38, color=AQUA, label="one edge followed (S41)")
        ax.set_xticks(x)
        ax.set_xticklabels([r["design"] for r in q], rotation=45, fontsize=8)
        ax.set_ylim(0, 5.4)
        ax.set_title(title)
        ax.set_ylabel("margin, running (% of critical delay)")
        ax.legend(fontsize=8, loc="upper right")
    save(fig, "f28_edge_followed.png")


def final_band():
    rows = rd("S31_budget_v3/band_summary.csv")
    names = {"loguniform_near_nominal": "28 nm, log-uniform", "lognormal_near_nominal": "28 nm, lognormal",
             "empirical_lab_weighted": "28 nm, laboratories equal", "empirical_lab_weighted_plus_ebrahimi_lower_bound": "28 nm, same + path data",
             "loguniform_S16_old": "28 nm, all outside data", "lognormal_near_nominal_without_coutet_1V": "28 nm, without 1.0 V points",
             "loguniform_S14": "16 nm"}
    q = [r for r in rows if r["workload"] == "random"]
    fig, ax = plt.subplots(figsize=(8.6, 3.9))
    for i, r in enumerate(q[::-1]):
        lo, mid, hi = (float(r[k]) for k in ("median_p5_crit", "median_p50_crit", "median_p95_crit"))
        c = AQUA if r["family"] == "usp" else BLUE
        ax.plot([lo, hi], [i, i], color=c, lw=7, alpha=0.45, solid_capstyle="butt")
        ax.plot(mid, i, "o", color=c)
        ax.text(hi + 0.15, i, f"{lo:.1f} - {hi:.1f} %", va="center", fontsize=8, color=INK2)
    ax.axvline(10, color=RED, ls="--", lw=1)
    ax.text(10.05, len(q) - 0.45, "10 % rule", color=RED, fontsize=8)
    ax.set_yticks(range(len(q)))
    ax.set_yticklabels([names[r["amplitude_case"]] for r in q[::-1]], fontsize=8)
    ax.set_xlim(0, 12.8)
    ax.set_xlabel("margin of the mean device, running workload (% of critical delay): 5th, 50th, 95th percentile")
    save(fig, "f29_final_band.png")


def sobol_bars():
    rows = rd("S31_budget_v3/sobol_summary.csv")
    lab = {"s": "drift amplitude", "years": "10 or 20 years", "duty_table": "duty table", "duty_model": "duty model", "impl": "implementation",
           "kappa_u": "edge factor", "V": "supply voltage", "freq": "frequency factor", "threshold": "static threshold", "r": "wire / logic ratio",
           "f_RO": "wire share of the RO"}
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7))
    for ax, (case, title) in zip(axes, (("loguniform_near_nominal", "28 nm"), ("loguniform_S14", "16 nm"))):
        q = sorted((r for r in rows if r["amplitude_case"] == case and r["workload"] == "random"), key=lambda r: float(r["median_ST"]))
        ax.barh([lab[r["input"]] for r in q], [float(r["median_ST"]) for r in q], color=BLUE)
        for i, r in enumerate(q):
            ax.text(float(r["median_ST"]) + 0.01, i, f"{float(r['median_ST']):.2f}", va="center", fontsize=8, color=INK2)
        ax.set_xlim(0, 1.1)
        ax.set_title(f"{title}: total Sobol index")
        ax.tick_params(axis="y", labelsize=8)
    save(fig, "f30_sobol.png")


def workloads():
    rows = rd("S39_workloads/picorv32.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7), sharey=True)
    for ax, (part, title) in zip(axes, TITLES):
        q = [r for r in rows if r["part"] == part]
        x = np.arange(len(q))
        ax.bar(x - 0.2, [float(r["random_pct"]) for r in q], 0.38, color=BLUE, label="random test firmware")
        ax.bar(x + 0.2, [float(r["dhrystone_pct"]) for r in q], 0.38, color=ORANGE, label="Dhrystone program")
        ax.set_xticks(x)
        ax.set_xticklabels([r["impl"] for r in q], rotation=40, ha="right", fontsize=7)
        ax.set_title(f"picorv32, {title}")
        ax.set_ylabel("margin (% of critical delay)")
        ax.set_ylim(0, 5.8)
        ax.legend(fontsize=8)
    save(fig, "f31_dhrystone.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for fn in (digital_signal, inverter_delay, clock, timing_path, slack, fpga_grid, ring_oscillator, power_law,
               arrhenius, coutet_drift, margin_bars, kappa, rho_curve, pin_delays, aged_activity, oparu_columns,
               concept_bti, dc_stress, campaign_settings, campaign_guard, campaign_families, campaign_spread,
               duty_edges, example_path, eight_designs, overtake, implementation_spread, edge_followed, final_band, sobol_bars, workloads):
        fn()
    print("written:", *sorted(p.name for p in OUT.glob("*.png")))
