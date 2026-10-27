"""Study S14: 16 nm (Zynq UltraScale+) parameters re-derived from the sources.

    python3 scripts/s14_usp_parameters.py

Writes studies/S14_usp_parameters/: drift.csv (g at the supply/temperature/horizon of interest for
every published 16 nm model), kappa.csv (per-edge drift of Sobas MR 2023 Fig. 6 digitised at 100 degC /
Vnom), mapping.csv (f_RO, r, kappa, resulting logic ageing coefficient a_L, old vs new), checks.csv
(reproduction of published values).
"""
from __future__ import annotations

import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
from fpga_aging.constants import KB_EV_PER_K  # noqa: E402
from fpga_aging.params import load_device, load_yaml  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

TK = 373.15                    # 100 degC
T20 = 20 * 8766.0              # 20 years in hours (365.25 d)
V_OLD, V_DS925, V_NOM = 0.90, 0.876, 0.85
MR2023 = ROOT / "sources" / "sobas2023_mr_16nm-static-dynamic-bti.pdf"
THESIS = ROOT / "sources" / "sobas2023_thesis.pdf"
ESREF = ROOT / "sources" / "sobas2025_esref_20000h-hal.pdf"
DS925 = ROOT / "sources" / "amd-ds925-v1.30_zynqusp-datasheet.pdf"

# ESREF 2025 Table 1 (DC0 stress, high-temperature groups): A (fraction / h^b), gamma (1/V), Ea (eV), b
ESREF_T1 = {"HT short (<=1000 h)": (-0.143, 2.38, 0.26, 0.32), "HT long (<=20000 h)": (-0.097, 2.05, 0.22, 0.23)}
# ESREF 2025 Table 2: |delta f| in % (65 degC, 1.15 Vnom, 20000 h / 30 y; 25 degC, 1.3 Vnom, 20000 h / 30 y)
ESREF_T2 = {"HT short (<=1000 h)": (0.474, 1.078, 0.194, 0.442), "HT long (<=20000 h)": (0.399, 0.729, 0.189, 0.345)}


def esref(A, g, Ea, b, V, TK_, t_h):
    """|delta f| as a fraction: A exp(gamma V) exp(-Ea/kT) t^b (ESREF 2025 Sec. 4, Table 1)."""
    return abs(A * math.exp(g * V) * math.exp(-Ea / (KB_EV_PER_K * TK_)) * t_h ** b)


def delay_pct(freq_frac):
    return 100.0 * (1.0 / (1.0 - freq_frac) - 1.0)


def _groups(idx):
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > 1:
            out.append(float(np.mean(cur))); cur = []
        cur.append(i)
    if cur:
        out.append(float(np.mean(cur)))
    return out


def digitise_mr2023_fig6(tmp: Path):
    """Sobas & Marc MR 2023 Fig. 6 (page 4): per-edge drift (ps) of the 100 degC / Vnom group (orange)."""
    subprocess.run(["pdftoppm", "-f", "4", "-l", "4", "-r", "400", "-png", str(MR2023), str(tmp / "p")], check=True)
    img = next(tmp.glob("p*.png"))
    a = np.asarray(Image.open(img).convert("RGB")).astype(float)
    g = a.mean(2)
    if a.shape[:2] != (4410, 3308):
        raise RuntimeError(f"unexpected render size {a.shape}")
    target = np.array([255, 165, 70.0])         # legend colour of "100 degC-0 %" (sampled from the legend box)
    panels = {"DC0 fall": (937, 1577, 358, 809), "DC1 fall": (1784, 2443, 358, 809),
              "DC0 rise": (937, 1577, 1112, 1563), "DC1 rise": (1784, 2443, 1112, 1563)}
    rows, out = [], {}
    for k, (L, R, T, B) in panels.items():
        # y ticks: short black marks on the inner side of the left frame (labels 3, 2, 1, 0, -1 ps from the
        # top; marks hidden by data are missing). Each mark gets the nearest integer index from the top mark
        # and the rows are fitted with a straight line.
        dark = (g < 100) & (np.ptp(a, axis=2) < 30)      # black, achromatic (data markers are coloured)
        ys_t = [y for y in range(T + 5, B - 5) if dark[y, L + 2:L + 8].sum() >= 5 and dark[y, R - 7:R - 1].sum() >= 5]
        ytk = _groups(ys_t)
        guess = 90.0                                     # px per ps at 400 dpi (rough, only for indexing)
        yi = np.rint((np.array(ytk) - ytk[0]) / guess)
        ycoef = np.polyfit(yi, ytk, 1)                   # row = step * k + top
        res = np.abs(np.polyval(ycoef, yi) - ytk)
        if res.max() > 2.0:
            raise RuntimeError(f"y tick fit residual {res.max():.1f} px in {k}: {ytk}")
        step, top = ycoef
        if not (T + 30 < top < T + 60):                 # the first mark must be the 3 ps label (45 px below the frame top)
            raise RuntimeError(f"top y tick of {k} at {top:.1f}, expected near {T + 45}")
        # x ticks: short marks on the inner side of the bottom frame at 1000 h steps; frame at 0 h = L
        xs_t = [x for x in range(L + 4, R - 4) if (g[B - 6:B - 1, x] < 100).sum() >= 4]
        xtk = _groups(xs_t)
        xi = np.rint((np.array(xtk) - L) / 128.0)
        xcoef = np.polyfit(np.r_[0, xi], np.r_[L, xtk], 1)  # col = px_per_1000h * k + x0
        px_per_1000h, x0 = xcoef
        sub = a[T + 2:B - 2, L + 2:R - 2]
        d = np.linalg.norm(sub - target, axis=2)
        ys, xs = np.nonzero(d < 45)
        ys, xs = ys + T + 2, xs + L + 2
        t = (xs - x0) / px_per_1000h * 1000.0
        v = 3.0 - (ys - top) / step
        for T_ in (1000, 2000, 3000, 4000):
            m = np.abs(t - T_) <= 100
            q1, med, q3 = np.percentile(v[m], [25, 50, 75])
            out[(k, T_)] = med
            rows.append([k, T_, round(med, 3), round(q1, 3), round(q3, 3), int(m.sum()), round(step, 2), round(px_per_1000h, 1), len(ytk), len(xtk)])
    return rows, out


def main() -> int:
    st = Study("S14", "usp_parameters", "16 nm (Zynq UltraScale+) parameters re-derived from the sources",
               "At the data-sheet supply of our part (xczu3eg -1I) and 100 degC / 20 y: what drift g do the "
               "published 16 nm models give (thesis, long-window ESREF 2025 / MR 2026), and what are the edge "
               "factor kappa, the routing share f_RO of the ROs behind g, and the degraded-edge ratio r at 16 nm?")
    st.use(DS925, source="AMD DS925 v1.30 (2026-07-09) Table 2 p. 4: VCCINT 0.825 / 0.850 / 0.876 V (min/typ/max) for the PL; "
                         "Table 3: 0.90 V is the -3E grade")
    st.use(THESIS, source="Sobas 2023 thesis: Table 4.4 p. 157 (DC0/DC1 model), Fig. 3.27 p. 119 (LUT share of the RO "
                          "propagation time: L1 B 0.39, L2 XB 0.36, printed in the figure), Fig. 3.32 p. 123 (degraded-edge "
                          "slopes LUT 0.017, routing 0.009 at 100 degC / Vnom, printed in the figure), p. 156 (model ROs: L1 B, L2 XB)")
    st.use(ESREF, source="Sobas & Marc, ESREF 2025 (HAL hal-05323090): Table 1 (DC0 HT short/long parameters), Table 2 (check values)")
    st.use(MR2023, source="Sobas & Marc, Microelectron. Reliab. 150 (2023) 115065, Fig. 6 p. 4 (per-edge drift, 100 degC-0 % group)")
    st.use(ROOT / "params" / "sobas2023_zynqusp_16nm.yaml", ROOT / "params" / "path_mapping_factors.yaml", Path(__file__))

    dev = load_device("zynq_usp")
    raw = load_yaml("sobas2023_zynqusp_16nm.yaml")
    drift, checks = [], []
    for V in (V_NOM, V_DS925, V_OLD):
        env = max(abs(float(dev.bti[m].drift_percent(T20, TK, V))) for m in ("DC0_exp", "DC1_exp"))
        for m in ("DC0_exp", "DC1_exp"):
            f = abs(float(dev.bti[m].drift_percent(T20, TK, V))) / 100
            drift.append([f"thesis {m} (Table 4.4, 8000 h fit)", V, 100, 20, round(100 * f, 4), round(delay_pct(f), 4)])
        drift.append(["thesis envelope max(DC0, DC1)", V, 100, 20, round(env, 4), round(delay_pct(env / 100), 4)])
        for name, (A, g, Ea, b) in ESREF_T1.items():
            f = esref(A, g, Ea, b, V, TK, T20)
            drift.append([f"ESREF 2025 DC0 {name}", V, 100, 20, round(100 * f, 4), round(delay_pct(f), 4)])
        for grp in ("short_path_DC1", "long_path_DC1"):
            p = raw["sobas2026_long_window"][grp]["HT_long_20000h"]
            f = esref(p["A"], p["gamma_per_V"], p["Ea_eV"], p["n"], V, TK, T20) / 100.0   # MR 2026: A in percent
            drift.append([f"MR 2026 {grp} HT long", V, 100, 20, round(100 * f, 4), round(delay_pct(f), 4)])
    # reproduce ESREF Table 2 from Table 1 (rounded parameters -> expected agreement within ~20 %)
    for name, (A, g, Ea, b) in ESREF_T1.items():
        pub = ESREF_T2[name]
        cond = [(338.15, 1.15 * V_NOM, 20000), (338.15, 1.15 * V_NOM, 30 * 8766), (298.15, 1.3 * V_NOM, 20000), (298.15, 1.3 * V_NOM, 30 * 8766)]
        for (TK_, V, t), p in zip(cond, pub):
            calc = 100 * esref(A, g, Ea, b, V, TK_, t)
            checks.append([f"ESREF Table 2 {name}", f"{TK_ - 273.15:.0f} degC, {V:.4f} V, {t:.0f} h", p, round(calc, 3), round(calc / p, 3)])
    old_g = 1.234
    env_old = [r for r in drift if r[0].startswith("thesis envelope") and r[1] == V_OLD][0][5]
    checks.append(["project g (16 nm) as used", "100 degC, 0.90 V, 20 y", old_g, env_old, round(env_old / old_g, 4)])

    with tempfile.TemporaryDirectory() as td:
        krows, kv = digitise_mr2023_fig6(Path(td))
    kappa = []
    for T_ in (2000, 4000):
        for s, worst, other in (("DC0", "DC0 fall", "DC0 rise"), ("DC1", "DC1 rise", "DC1 fall")):
            w, o = kv[(worst, T_)], kv[(other, T_)]
            mean = (w + o) / 2
            kappa.append([s, T_, round(w, 3), round(o, 3), round(mean, 3), round(w / mean, 3)])
    kv_meas = len(kappa)
    kvals = [r[5] for r in kappa[:kv_meas]]
    # indicative only (not used): power law from the 4000 h reading with the published mean exponents
    # (MR 2023 p. 5 / Table 2: b = 0.312 degradation, 0.392 improvement)
    for s_, worst, other in (("DC0", "DC0 fall", "DC0 rise"), ("DC1", "DC1 rise", "DC1 fall")):
        for T_ in (20000, T20):
            w = kv[(worst, 4000)] * (T_ / 4000) ** 0.312
            o = kv[(other, 4000)] * (T_ / 4000) ** 0.392
            kappa.append([s_ + " extrapolated (not used)", round(T_), round(w, 3), round(o, 3), round((w + o) / 2, 3), round(2 * w / (w + o), 3)])
    k_lo, k_hi = min(kvals), max(kvals)
    k_mid = float(np.median(kvals))

    # mapping: a_L = kappa g / (1 - f_RO (1 - r)); routing coefficient a_R = r a_L
    g_new = [r for r in drift if r[0].startswith("thesis envelope") and r[1] == V_DS925][0][5] / 100
    g_long = [r for r in drift if r[0].startswith("ESREF 2025 DC0 HT long") and r[1] == V_DS925][0][5] / 100
    mapping = []
    cases = [("old (as used until 2026-10-27)", 1.56, 0.01234, 0.45, 0.57),
             ("supply 0.876 V only", 1.56, g_new, 0.45, 0.57),
             ("+ f_RO of the model ROs (0.61-0.64, mean 0.625)", 1.56, g_new, 0.625, 0.57),
             ("+ r degraded edge 16 nm (0.53)", 1.56, g_new, 0.625, 0.53),
             (f"+ kappa 16 nm (median {k_mid:.2f})", k_mid, g_new, 0.625, 0.53),
             (f"same, kappa low {k_lo:.2f}", k_lo, g_new, 0.625, 0.53),
             (f"same, kappa high {k_hi:.2f}", k_hi, g_new, 0.625, 0.53),
             (f"kappa {k_mid:.2f}, long-window DC0 g (ESREF HT long)", k_mid, g_long, 0.625, 0.53)]
    base = None
    for name, k, g, f, r in cases:
        aL = k * g / (1 - f * (1 - r))
        base = base or aL
        mapping.append([name, round(k, 3), round(100 * g, 4), f, r, round(100 * aL, 4), round(100 * r * aL, 4), round(aL / base, 3)])

    st.write_csv("drift.csv", ["model", "VCCINT_V", "Tj_C", "years", "freq_drift_pct", "delay_drift_pct"], drift)
    st.write_csv("kappa_fig6_readings.csv", ["panel", "t_h", "drift_ps", "q1", "q3", "pixels", "px_per_ps", "px_per_1000h", "y_ticks_used", "x_ticks_used"], krows)
    st.write_csv("kappa.csv", ["stress", "t_h", "worst_edge_ps", "other_edge_ps", "mean_ps", "kappa_worst_over_mean"], kappa)
    st.write_csv("mapping.csv", ["case", "kappa", "g_delay_pct", "f_RO", "r", "a_L_pct", "a_R_pct", "a_L_relative_to_old"], mapping)
    st.write_csv("checks.csv", ["check", "condition", "published", "computed", "ratio"], checks)

    def md_table(header, rows):
        return "| " + " | ".join(header) + " |\n|" + "---|" * len(header) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rows)

    d876 = [r for r in drift if r[1] == V_DS925]
    rep = f"""
## Method
1. Supply: DS925 v1.30 Table 2 gives the PL VCCINT of our part (xczu3eg-sbva484-1-i) as 0.825/0.850/0.876 V
   (min/typ/max); 0.90 V, used until now, is the -3E grade (Table 3). g is evaluated at 0.85, 0.876 and 0.90 V.
2. Drift models: thesis Table 4.4 (DC0/DC1, 8000 h fit, as in params/sobas2023_zynqusp_16nm.yaml); ESREF 2025
   Table 1 (DC0, fits on <=1000 h and <=20000 h); MR 2026 Tables 1/3 (DC1, long window). Frequency drift
   f -> delay drift 1/(1-f)-1. 100 degC, 20 y = {T20:.0f} h.
3. kappa at 16 nm: Sobas & Marc MR 2023 Fig. 6 (vector figure) rendered at 400 dpi; axes calibrated from the
   tick marks on the frame (y: 1 ps steps, x: 1000 h steps); the 100 degC / Vnom group (legend colour
   255,165,70) read at 1000-4000 h (+-100 h). kappa = worst edge / mean of the two edges (the other edge
   improves at 16 nm, which makes kappa larger than at 28 nm).
4. f_RO and r: values printed in thesis Figs. 3.27 (LUT share 0.39 / 0.36 for the model ROs L1 B / L2 XB) and
   3.32 (degraded-edge slopes 0.017 LUT, 0.009 routing).

## Results
Drift at 0.876 V, 100 degC, 20 y:

{md_table(["model", "V", "Tj", "y", "freq drift %", "delay drift %"], d876)}

Edge factor at 16 nm (MR 2023 Fig. 6, 100 degC / Vnom):

{md_table(["stress", "t h", "worst edge ps", "other edge ps", "mean ps", "kappa"], kappa)}

Effect on the logic ageing coefficient a_L = kappa g / (1 - f_RO (1 - r)) (routing a_R = r a_L):

{md_table(["case", "kappa", "g %", "f_RO", "r", "a_L %", "a_R %", "a_L / old"], mapping)}

Checks:

{md_table(["check", "condition", "published", "computed", "ratio"], checks)}

## Findings
1. The supply correction lowers the thesis 16 nm g from {env_old:.3f} % (0.90 V) to
   {[r for r in d876 if r[0].startswith('thesis envelope')][0][5]:.3f} % (0.876 V).
2. The long-window DC0 fit (ESREF 2025, <=20000 h) gives {100 * g_long:.3f} % at 0.876 V, below the thesis
   value; the short-window fit gives more. ESREF Table 2 is reproduced within the rounding of the printed
   parameters (ratios in checks.csv).
3. kappa at 16 nm is {k_lo:.2f}-{k_hi:.2f} (median {k_mid:.2f}) at 2000-4000 h, not 1.56: at 16 nm the
   non-degraded edge improves, so the worst edge is far above the RO mean. kappa grows with time
   (MR 2023 p. 5: mean time exponent 0.312 for degradation, 0.392 for improvement). A power-law
   extrapolation of the 4000 h readings (kappa.csv, rows 'not used') gives
   {kappa[-3][5]:.2f} (DC0) / {kappa[-1][5]:.2f} (DC1) at 20 y; it is shown only to document the
   instability, the measured range is what the model uses.
4. f_RO of the ROs behind g is 0.61-0.64 (not 0.45) and r on the degraded edge is 0.53.
5. Net effect on the 16 nm logic coefficient: x{mapping[4][7]:.2f} of the old value with the median kappa
   (range x{mapping[5][7]:.2f}-x{mapping[6][7]:.2f}); with the long-window g x{mapping[7][7]:.2f}. The 16 nm
   static-bound margins rise accordingly (S15 recomputes them).

## Limitations
- The DC1 fall (improving edge) series is partly covered by other groups (48-189 pixels per window,
  kappa_fig6_readings.csv); its reading has the largest uncertainty.
- kappa comes from one figure (the 100 degC / Vnom group, mean over that group's ROs) read at <= 4000 h.
- MR 2023 Fig. 6 does not state the RO architecture of the plotted group; the thesis model ROs are L1 B / L2 XB.
- The 0.876 V supply is the data-sheet maximum; with a regulator at 0.85 V the drift is lower (row 0.85 V
  in drift.csv).
"""
    st.finish(rep)
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
