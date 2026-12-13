"""Run every simulation in the project and write results/ (CSV, JSON, PNG, SUMMARY.md).

    python scripts/run_simulations.py

Only published parameters are used (params/*.yaml). Inputs that are not from a
source are the illustrative path of the report (T_req = 10 ns, d0 = 9.70 ns) and
the operating points swept below; they are labelled as such in every output.
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import _plotstyle as S  # noqa: E402
from fpga_aging import (  # noqa: E402
    HOURS_PER_YEAR,
    TimingPath,
    celsius_to_kelvin,
    crossover_voltage,
    load_bti_statistical,
    load_device,
    factor_bounds,
    measured_kappa_near_nominal,
    required_delay_margin_percent,
    solve_lifetime,
    xfel_checks,
)
from fpga_aging.params import default_delay_factor, load_yaml  # noqa: E402

plt = S.plt
OUT = ROOT / "results"
ART = load_device("artix7")
ZUS = load_device("zynq_usp")
# data-sheet maximum VCCINT of the -1I part used in every Vivado study (DS925 Table 2; 0.90 V is the -3E grade).
# Review 2026-12-13 M5: 0.90 V was used here, 0.876 V in the studies.
ZUS_VMAX = float(ZUS.raw["s14_mapping"]["vccint_max_V"])
REPORT_PATH = TimingPath(T_req_ns=10.0, d0_ns=9.70)  # illustrative, from the report


def write_csv(name, header, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


# 1. Report example -----------------------------------------------------------------
def report_example():
    T = celsius_to_kelvin(70)
    bti = solve_lifetime(REPORT_PATH, ART.bti_models("exp"), T, 1.0)
    comb = solve_lifetime(REPORT_PATH, ART.bti_models("exp"), T, 1.0, hci=ART.hci, f_Hz=1e8)
    pw = solve_lifetime(REPORT_PATH, ART.bti_models("pow"), T, 1.0)
    vx = crossover_voltage(ART.bti["DC0_exp"], ART.bti["DC1_exp"], T, 1.0, 1.5)
    res = {
        "inputs": {"T_req_ns": 10.0, "d0_ns": 9.70, "Tj_C": 70, "VCCINT_V": 1.0,
                   "hci_toggle_Hz": 1e8, "note": "illustrative inputs from the report, not a measured design"},
        "failure_drift_percent": REPORT_PATH.failure_drift_percent,
        "bti_only": {"years": bti.t_fail_years, "governing": bti.governing, "warnings": bti.warnings},
        "bti_only_power_law_AFV": {"years": pw.t_fail_years, "governing": pw.governing},
        "bti_plus_hci": {"years": comb.t_fail_years, "warnings": comb.warnings},
        "dc0_dc1_crossover_V_at_70C": vx,
    }
    (OUT / "report_example.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    return res


# 2. Lifetime vs slack, two devices --------------------------------------------------
def device_comparison():
    frac = np.append(np.geomspace(0.005, 0.15, 60), 0.03)  # slack / T_req, plus exactly 3 %
    frac.sort()
    cases = [
        ("Artix-7 28 nm", ART, ART.vnom_V, 70, S.BLUE, "-"),
        ("Artix-7 28 nm", ART, ART.vnom_V, 100, S.BLUE, "--"),
        ("Zynq UltraScale+ 16 nm", ZUS, ZUS.vnom_V, 70, S.ORANGE, "-"),
        ("Zynq UltraScale+ 16 nm", ZUS, ZUS.vnom_V, 100, S.ORANGE, "--"),
    ]
    rows = []
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    for label, dev, V, tc, col, ls in cases:
        T = celsius_to_kelvin(tc)
        yrs = []
        for fr in frac:
            p = TimingPath(10.0, 10.0 * (1 - fr))
            r = solve_lifetime(p, dev.bti_models("exp"), T, V)
            yrs.append(r.t_fail_years)
            rows.append([label, tc, V, round(fr * 100, 4), r.t_fail_years, r.governing])
        ax.plot(frac * 100, yrs, color=col, ls=ls, label=f"{label}, {tc} °C, {V:.2f} V (Vnom)")
    ax.axhline(10, color=S.MUTED, lw=1, ls=":")
    ax.text(0.52, 11.5, "10 years", color=S.INK2, fontsize=8)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Initial slack as % of the timing requirement")
    ax.set_ylabel("Predicted time to zero slack (years)")
    ax.set_title("BTI-only lifetime, static-stress worst case (DC0/DC1 envelope)", loc="left")
    ax.legend(loc="lower right")
    ax.set_ylim(1e-3, 1e5)
    fig.tight_layout()
    fig.savefig(OUT / "lifetime_vs_slack_devices.png")
    fig.savefig(ROOT / "paper" / "figures" / "lifetime_vs_slack_devices.png")
    plt.close(fig)
    write_csv("lifetime_vs_slack_devices.csv",
              ["device", "Tj_C", "V", "slack_percent_of_Treq", "years", "governing"], rows)
    return rows


# 3. Artix-7 lifetime map over the fitted (Tj, V) domain ----------------------------------
def artix_map():
    Tc = np.linspace(55, 115, 61)
    Vs = np.linspace(1.0, 1.5, 51)
    Y = np.zeros((len(Vs), len(Tc)))
    G = np.zeros_like(Y)
    rows = []
    for i, V in enumerate(Vs):
        for j, tc in enumerate(Tc):
            r = solve_lifetime(REPORT_PATH, ART.bti_models("exp"), celsius_to_kelvin(tc), V)
            Y[i, j] = r.t_fail_years
            G[i, j] = 1.0 if "DC1" in r.governing else 0.0
            rows.append([round(tc, 3), round(V, 4), r.t_fail_years, "DC1" if G[i, j] else "DC0"])
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    from matplotlib.colors import LinearSegmentedColormap, LogNorm

    cmap = LinearSegmentedColormap.from_list("blue_seq", ["#0d3b73", "#2a78d6", "#a9cdf5", "#f1f6fd"])
    m = ax.pcolormesh(Tc, Vs, Y, cmap=cmap, norm=LogNorm(vmin=Y.min(), vmax=Y.max()), shading="auto")
    cs = ax.contour(Tc, Vs, Y, levels=[0.1, 1, 10, 50], colors=S.INK, linewidths=0.8)
    ax.clabel(cs, fmt=lambda v: f"{v:g} y", fontsize=8)
    # exact DC0/DC1 boundary: equal time-to-failure for both stress models
    from scipy.optimize import brentq

    dc0, dc1 = ART.bti["DC0_exp"], ART.bti["DC1_exp"]
    crit = REPORT_PATH.failure_drift_percent
    vb = [brentq(lambda V: np.log(dc0.time_to_drift_h(crit, celsius_to_kelvin(t), V))
                 - np.log(dc1.time_to_drift_h(crit, celsius_to_kelvin(t), V)), 1.0, 1.5) for t in Tc]
    ax.plot(Tc, vb, color=S.ORANGE, lw=1.8, ls="--")
    ax.text(57, 1.39, "DC1 (PBTI-like) governs", color=S.INK, fontsize=8)
    ax.text(86, 1.02, "DC0 (NBTI-like) governs", color=S.INK, fontsize=8)
    cb = fig.colorbar(m, ax=ax)
    cb.set_label("Time to zero slack (years)")
    ax.grid(False)
    ax.set_xlabel("Junction temperature (°C)")
    ax.set_ylabel("VCCINT (V)")
    ax.set_title("Artix-7, path with 3 % slack (10 ns / 9.70 ns), fitted domain only", loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "artix7_lifetime_map.png")
    plt.close(fig)
    write_csv("artix7_lifetime_map.csv", ["Tj_C", "V", "years", "governing"], rows)


# 4. Voltage-form spread (Eq. 103 vs Eq. 104, both published) --------------------------------
def model_form_spread():
    Vs = np.linspace(1.0, 1.5, 51)
    rows = []
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    for tc, ls in ((70, "-"), (100, "--")):
        T = celsius_to_kelvin(tc)
        e = [solve_lifetime(REPORT_PATH, ART.bti_models("exp"), T, V).t_fail_years for V in Vs]
        p = [solve_lifetime(REPORT_PATH, ART.bti_models("pow"), T, V).t_fail_years for V in Vs]
        rows += [[tc, round(V, 4), a, b, b / a] for V, a, b in zip(Vs, e, p)]
        ax.plot(Vs, e, color=S.BLUE, ls=ls, label=f"Exponential AFV, Eq. (103), {tc} °C")
        ax.plot(Vs, p, color=S.AQUA, ls=ls, label=f"Power-law AFV, Eq. (104), {tc} °C")
    ax.set_yscale("log")
    ax.set_xlabel("VCCINT (V)")
    ax.set_ylabel("Time to zero slack (years)")
    ax.set_title("Artix-7, 3 % slack: spread between the two published voltage forms", loc="left")
    ax.legend(loc="upper right", ncol=1)
    fig.tight_layout()
    fig.savefig(OUT / "artix7_model_form_spread.png")
    plt.close(fig)
    write_csv("artix7_model_form_spread.csv", ["Tj_C", "V", "years_exp", "years_pow", "ratio_pow_over_exp"], rows)
    return rows


# 5. Statistical model, Coutet Table 30 check --------------------------------------------------
def statistical_check():
    s = load_bti_statistical()
    T, V = celsius_to_kelvin(100), 1.05
    pub = ART.raw["bti_statistical"]["published_table30_years"]
    rows = []
    for key, p in (("t50", 0.5), ("t10", 0.1), ("t1", 0.01), ("t0_1", 0.001)):
        rows.append([key, pub[key], s.quantile_h(p, T, V) / HOURS_PER_YEAR])
    rows.append(["MTTF (Eq. 112)", pub["MTTF"], s.mttf_h(T, V) / HOURS_PER_YEAR])
    write_csv("coutet_table30_check.csv", ["quantity", "published_years", "recomputed_years"], rows)
    return rows


# 6. Required end-of-life delay margin at data-sheet corners ----------------------------------
def required_margin():
    """Static-stress BTI delay increase at DS181 Tj limits; the number a vendor guardband
    must at least cover. Artix-7 Tj=55 °C is the lower edge of the fit; 1.05 V = DS181 max."""
    rows = []
    for label, dev, Vs in (("Artix-7 28 nm", ART, (1.0, 1.05)), ("Zynq UltraScale+ 16 nm", ZUS, (0.85, ZUS_VMAX))):
        for tc in (55, 85, 100):
            for V in Vs:
                for yrs in (10, 20):
                    m = required_delay_margin_percent(dev.bti_models("exp"), yrs, celsius_to_kelvin(tc), V)
                    rows.append([label, tc, V, yrs, round(m, 3)])
    write_csv("required_eol_margin.csv", ["device", "Tj_C", "V", "years", "delay_increase_percent"], rows)
    return rows


def summary(rep, cmp_rows, spread, stat, margin, bounded, field, amouri):
    def get(dev, tc, fr):
        for r in cmp_rows:
            if r[0] == dev and r[1] == tc and abs(r[3] - fr) < 1e-9:
                return r[4]
        return None

    fr = 3.0  # exactly 3 % slack, the report's illustrative path (included in the grid)
    sp = [r for r in spread if r[0] == 70]
    lines = [
        "# Simulation results",
        "",
        "Generated by `scripts/run_simulations.py`. Parameters: `params/*.yaml` (published values only).",
        "The timing path (T_req = 10 ns, d0 = 9.70 ns) is the report's illustrative input, not a measured design.",
        "",
        "## Report example (Artix-7, 70 °C, 1.00 V)",
        f"- Failure criterion: {rep['failure_drift_percent']:.3f} % RO-frequency drift",
        f"- BTI only, exponential voltage form: **{rep['bti_only']['years']:.2f} years** ({rep['bti_only']['governing']})",
        f"- BTI only, power-law voltage form (Eq. 104): {rep['bti_only_power_law_AFV']['years']:.2f} years",
        f"- BTI + HCI at 100 MHz: {rep['bti_plus_hci']['years']:.2f} years",
        f"- DC0/DC1 crossover at 70 °C: {rep['dc0_dc1_crossover_V_at_70C']:.3f} V",
        "- Validity warnings for BTI+HCI:",
        *[f"  - {w}" for w in rep["bti_plus_hci"]["warnings"]],
        "",
        f"## Two devices at their own Vnom, slack = {fr:.3f} % of T_req",
        "| Device | 70 °C | 100 °C |",
        "|---|---|---|",
        f"| Artix-7 28 nm (1.00 V) | {get('Artix-7 28 nm', 70, fr):.1f} y | {get('Artix-7 28 nm', 100, fr):.1f} y |",
        f"| Zynq UltraScale+ 16 nm (0.85 V) | {get('Zynq UltraScale+ 16 nm', 70, fr):.1f} y | {get('Zynq UltraScale+ 16 nm', 100, fr):.1f} y |",
        "",
        "## Published voltage-form spread at 70 °C (Eq. 104 / Eq. 103 lifetime ratio)",
        f"- min {min(r[4] for r in sp):.2f}, max {max(r[4] for r in sp):.2f} over 1.0–1.5 V",
        "",
        "## Coutet Table 30 recomputed (100 °C, 1.05 V, 10 % criterion)",
        "| Quantity | Published (y) | Recomputed (y) |",
        "|---|---|---|",
        *[f"| {q} | {p} | {r:.0f} |" for q, p, r in stat],
        "",
        "",
        "## Required end-of-life delay margin (static-stress BTI, DS181 Tj limits)",
        "| Device | Tj (°C) | V | 10 y | 20 y |",
        "|---|---|---|---|---|",
        *[f"| {d} | {tc} | {V:.3f} | +{m10:.2f} % | +{m20:.2f} % |"
          for (d, tc, V, _, m10), (_, _, _, _, m20) in zip(margin[0::2], margin[1::2])],
        "",
        "",
        "## Bounded RO-to-path mapping (K = edge factor x resource-mix factor)",
        f"K range: {bounded[2].k_min:.3f} – {bounded[2].k_max:.3f} (28 nm bounds, edge factor 1-2); K = 2 is the single-edge limit.",
        "Measured K: 1.56 at 28 nm (Coutet Fig. 105); 3.93 at 16 nm (edge factor at 20 years, S24/S31), above the 28 nm bounds.",
        "| Device | Tj (°C) | V | 20 y, K_min | K = 1 (RO mean) | K measured | K = 2 (single edge) | K_max (28 nm) |",
        "|---|---|---|---|---|---|---|---|",
        *[f"| {d} | {tc} | {V:.3f} | {a:.2f} % | {b1:.2f} % | {bm:.2f} % | {b2:.2f} % | {c:.2f} % |"
          for d, tc, V, _, a, b1, bm, b2, c in bounded[0]],
        "",
        "Report path (70 °C, 1.0 V, 3 % slack): " + ", ".join(f"{k}: {v:.3g} y" for k, v in bounded[1].items()),
        "",
        "## Field consistency (European XFEL, 298 Virtex-6)",
        "| Increment | Delta (%) | dt (y) | implied cumulative drift (%) | n if whole 3–5 % gap were ageing |",
        "|---|---|---|---|---|",
        *[f"| {c.name} | {c.delta_percent:.4f} | {c.dt_years:.3f} | {c.implied_D_min:.2f}–{c.implied_D_max:.2f} | "
          f"{c.implied_n_min:.3f}–{c.implied_n_max:.3f} |" for c in field],
        "",
        "## Amouri case-study assumption (15 % in 5 y) vs measured Artix-7",
        "| Tj (°C) | V | 5 y, K = 1 | 5 y, K = 2 (like-for-like) | assumed | ratio |",
        "|---|---|---|---|---|---|",
        *[f"| {tc} | {V:.2f} | {m1:.2f} % | {m2:.2f} % | {a:.0f} % | {q:.1f}x |" for tc, V, _, m1, m2, a, q in amouri],
        "",
        "Figures: `lifetime_vs_slack_devices.png`, `artix7_lifetime_map.png`, `artix7_model_form_spread.png`,",
        "`bounded_margin_artix7.png`, `field_consistency_xfel.png`.",
    ]
    (OUT / "SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


# 7. Bounded required margin and lifetime (edge factor kappa, resource-mix factor rho) -------
def bounded_margin():
    b = factor_bounds()
    km, _ = measured_kappa_near_nominal()
    rows = []
    for label, dev, V in (("Artix-7 28 nm", ART, 1.05), ("Zynq UltraScale+ 16 nm", ZUS, ZUS_VMAX)):
        for tc in (85, 100):
            m = required_delay_margin_percent(dev.bti_models("exp"), 20, celsius_to_kelvin(tc), V)
            # measured edge factor of each node: 28 nm Coutet Fig. 105 (1.56); 16 nm the largest edge factor at the
            # 20-year horizon (3.93, S24/S31; review 2026-12-13 M4: the 28 nm bounds K <= 2 do not hold at 16 nm)
            km_val = round((km if dev is ART else default_delay_factor("zynq_usp")) * m, 3)
            rows.append([label, tc, V, 20, round(b.k_min * m, 3), round(m, 3), km_val,
                         round(2 * m, 3), round(b.k_max * m, 3)])
    write_csv("bounded_eol_margin.csv",
              ["device", "Tj_C", "V", "years", "K_min", "K1_RO_mean", "K_measured", "K2_single_edge",
               "K_max"], rows)

    T = celsius_to_kelvin(70)
    life = {}
    for name, K in (("K_min", b.k_min), ("K1_RO_mean", 1.0), ("K_measured_1.56", km), ("K2_single_edge", 2.0),
                    ("K_max", b.k_max)):
        life[name] = solve_lifetime(REPORT_PATH, ART.bti_models("exp"), T, 1.0, delay_factor=K).t_fail_years

    # figure: margin vs mission time, Artix-7 at the data-sheet limit, with the K band
    yrs = np.linspace(0.25, 25, 200)
    m = np.array([required_delay_margin_percent(ART.bti_models("exp"), y, celsius_to_kelvin(100), 1.05) for y in yrs])
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    ax.fill_between(yrs, b.k_min * m, b.k_max * m, color=S.BLUE, alpha=0.12, lw=0,
                    label=f"Full bound, K = {b.k_min:.2f}–{b.k_max:.2f}")
    ax.plot(yrs, 2 * m, color=S.BLUE, label="K = 2, single-edge limit (conservative)")
    ax.plot(yrs, km * m, color=S.AQUA, label=f"K = {km:.2f}, edges read from Coutet Fig. 105 (1.10 V)")
    ax.plot(yrs, m, color=S.BLUE, ls="--", label="K = 1, RO mean (Coutet assumption)")
    ax.axhline(10, color=S.INK2, lw=1, ls=":")
    ax.text(0.6, 10.3, "customary 10 % design margin (Coutet p.167)", color=S.INK2, fontsize=8)
    ax.set_xlabel("Mission time (years)")
    ax.set_ylabel("Path delay increase (%)")
    ax.set_title("Artix-7 at the data-sheet limit (100 °C, 1.05 V), static-stress BTI", loc="left")
    ax.set_ylim(0, 16)
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "bounded_margin_artix7.png")
    fig.savefig(ROOT / "paper" / "figures" / "bounded_margin_artix7.png")
    plt.close(fig)
    return rows, life, b


# 8. Field consistency check (European XFEL, Virtex-6) --------------------------------------
def field_check():
    checks = xfel_checks()
    rows = [[c.name, round(c.delta_percent, 4), c.dt_years, round(c.implied_D_min, 3), round(c.implied_D_max, 3),
             round(c.implied_n_min, 3), round(c.implied_n_max, 3)] for c in checks]
    write_csv("field_consistency_xfel.csv",
              ["increment", "delta_percent", "dt_years", "implied_D_min", "implied_D_max",
               "implied_n_min_if_gap_is_ageing", "implied_n_max_if_gap_is_ageing"], rows)

    p = load_yaml("lanzieri2024_virtex6_field.yaml")
    gap = p["used_vs_unused_percent"]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    labels = {"shutdown_pair": "Shutdown pair (6 months)",
              "continuous_endpoint_windows": "Continuous, endpoint windows",
              "continuous_linear_slope": "Continuous, median linear slope"}
    for i, c in enumerate(checks):
        ax.plot([c.implied_D_min, c.implied_D_max], [i, i], color=S.BLUE, lw=6, solid_capstyle="butt")
        ax.text(c.implied_D_max + 0.08, i, f"{c.implied_D_min:.1f}–{c.implied_D_max:.1f} %", va="center",
                fontsize=8.5, color=S.INK)
    ax.axvspan(gap[0], gap[1], color=S.ORANGE, alpha=0.15, lw=0)
    ax.text(gap[0] + 0.05, len(checks) - 0.45, "used − unused boards: 3–5 %\n(estimate, unknown bias)",
            fontsize=8, color=S.INK2, va="top")
    ax.set_yticks(range(len(checks)))
    ax.set_yticklabels([labels[c.name] for c in checks])
    ax.set_ylim(-0.6, len(checks) - 0.3)
    ax.set_xlim(0, 6)
    ax.set_xlabel("Cumulative drift implied after 6–7.5 years (%)")
    fig.suptitle("European XFEL, 298 Virtex-6: field increments with published BTI exponent n = 0.24–0.265",
                 x=0.02, ha="left", fontsize=10.5, color=S.INK)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(OUT / "field_consistency_xfel.png")
    fig.savefig(ROOT / "paper" / "figures" / "field_consistency_xfel.png")
    plt.close(fig)
    return checks


# 9. Amouri case-study assumption versus measured models ---------------------------------------
def amouri_comparison():
    a = load_yaml("amouri2015_assumptions.yaml")["design_level_case_study"]
    rows = []
    for tc, V in ((85, 1.0), (100, 1.0), (100, 1.05)):
        m = required_delay_margin_percent(ART.bti_models("exp"), a["years"], celsius_to_kelvin(tc), V)
        rows.append([tc, V, a["years"], round(m, 3), round(2 * m, 3), a["delay_increase_percent"],
                     round(a["delay_increase_percent"] / (2 * m), 2)])
    write_csv("amouri_vs_measured.csv",
              ["Tj_C", "V", "years", "artix7_K1", "artix7_K2", "amouri_assumed", "ratio_assumed_over_K2"], rows)
    return rows


def write_provenance():
    """results/PROVENANCE.json: the code and parameters that produced results/, and the
    SHA-256 of every output, so each number in results/ can be traced and re-checked."""
    import hashlib
    import json
    import subprocess

    def sha(p):
        return hashlib.sha256(Path(p).read_bytes()).hexdigest()

    def git(*a):
        try:
            return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return ""

    inputs = sorted([*ROOT.glob("params/*.yaml"), *ROOT.glob("src/fpga_aging/*.py"),
                     ROOT / "scripts" / "run_simulations.py", ROOT / "scripts" / "_plotstyle.py"])
    # only the files this run wrote (review 2026-12-13 R3: other scripts also write into results/)
    outputs = sorted(p for p in OUT.glob("*") if p.is_file() and p.name != "PROVENANCE.json"
                     and p.stat().st_mtime >= _START)
    import platform
    import matplotlib
    import numpy
    import scipy
    prov = {
        "producer": "scripts/run_simulations.py",
        "code_commit": git("rev-parse", "HEAD"),
        "dirty": bool(git("status", "--porcelain", "--", "params", "src", "scripts")),
        "inputs_sha256": {str(p.relative_to(ROOT)): sha(p) for p in inputs},
        "outputs_sha256": {p.name: sha(p) for p in outputs},
        "environment": {"python": platform.python_version(), "numpy": numpy.__version__,
                        "scipy": scipy.__version__, "matplotlib": matplotlib.__version__},
        "note": "Deterministic: no random numbers; re-running on the same inputs reproduces "
                "the same CSV/JSON/MD outputs (PNG bytes may differ with the matplotlib version).",
    }
    (OUT / "PROVENANCE.json").write_text(json.dumps(prov, indent=2) + "\n", encoding="utf-8")


_START = 0.0

if __name__ == "__main__":
    import time
    _START = time.time() - 1.0
    S.apply()
    OUT.mkdir(exist_ok=True)
    rep = report_example()
    cmp_rows = device_comparison()
    artix_map()
    spread = model_form_spread()
    stat = statistical_check()
    margin = required_margin()
    bounded = bounded_margin()
    field = field_check()
    amouri = amouri_comparison()
    summary(rep, cmp_rows, spread, stat, margin, bounded, field, amouri)
    write_provenance()
