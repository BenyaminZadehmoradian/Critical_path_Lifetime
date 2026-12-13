"""Study S23: 28 nm drift-amplitude evidence against the Coutet model, rebuilt (review 2026-10-28, R-4/R-5/R-6).

    python3 scripts/s23_amplitude_28nm_v2.py

S16 compared four external datasets with the Coutet 2020 model using text values. The review (R1, R4, R6)
found: Coutet's own 1.0 V data (thesis Figs. 117/118) lie below the model and were not used; Slimani's text
value is contradicted by his Fig. 9; Gehrer's reference point is at day 7; the clock periods of Ebrahimi &
Navabi (TCAD 2020) are stated, so their path drift can be expressed relative to the period; and the log-uniform
0.54-2.62 amplitude prior has no sourced basis. This study rebuilds the evidence:

1. Coutet Figs. 117 (DC1) and 118 (DC0): the embedded raster images (thesis PDF pp. 184, 186; pdfimages, no
   resampling) are calibrated from their own gridlines (log10 value against pixel row/column; every minor
   gridline k x 10^m is assigned and fitted, rms residual reported). Each voltage colour has its exp-form model
   line drawn in the same colour (thesis p. 163: "Les lignes colorees sont les previsions du modele avec facteur
   d'acceleration en tension en loi exponentielle"; the predictions use the mean voltage observed in each range).
   The line is found as the mode of row - slope*column over the colour's pixels, with slope = n * (x scale) /
   (y scale) and n from Tables 26/27. The measured/line ratio at time T is 10^(median of log10(point) -
   log10(line)) over the colour's pixels within +-0.05 decade of T, excluding pixels within 1.5 px of the line.
   The line value itself is compared with Eq. 103 at the label voltage and panel temperature (a check of the
   calibration and of the voltage/temperature offset of the plotted predictions).
2. Slimani 2017 Fig. 9 (embedded raster image, PDF p. 5): last DC0 marker at 312 h, y calibrated from the
   tick labels (11 labels per panel).
3. Li 2022 and Gehrer 2015: text values as in S16; Gehrer's curves start at 1.000 at about day 7 (Fig. 5,
   rendered PDF p. 4), which the text does not explain; the value is used as printed and the effect of a day-7
   reference is given as a sensitivity only.
4. Ebrahimi & Navabi 2020: Table V (measured aging-induced path delay, ns, after 4 and 6 months; PDF p. 12)
   and Table III (clock frequencies; PDF p. 11) are image tables, transcribed from the rendered pages. The
   drift relative to the period is a lower bound of the drift relative to the path delay. It is compared with
   the largest path drift the paper's element model allows (all elements logic, worst edge D(0) = 1.534:
   1.534 g / (1 - f_RO (1 - r)) with f_RO = 0.30, r = 0.57), so the ratio is a lower bound. Their Table I
   (aging-induced delay of an examinee block vs duty at 310-350 K, PDF p. 6) is reported as an RO-mean duty law.
5. Voltage slope: local gamma from Coutet's 1.0 V and 1.1 V data in the same panel (data ratio, label voltages
   0.1 V apart), Coutet's statistical fit (n * gamma_stat, thesis Eq. 111) and Bernstein 2017 Table 1 (gamma on
   FIT, converted with the authors' stated time laws). Amplitude at 1.05 V relative to the model under each slope.
6. Evidence set and alternative amplitude distributions for the budget (distributions.csv).
"""
from __future__ import annotations

import json
import math
import statistics as stt
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))
from fpga_aging.params import load_device  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402
import digitise as DG  # noqa: E402

SRC = ROOT / "sources"
K = 273.15
HPY = 8760.0
COL = {"1.0": (248, 118, 109), "1.1": (183, 159, 0), "1.2": (0, 186, 56), "1.3": (0, 191, 196),
       "1.4": (97, 156, 255), "1.5": (245, 100, 227)}
GRID = (235, 235, 235)
TIMES = (1000, 3000, 8000)
MIN_PX = 30
MAX_IQR = 2.0     # q3/q1 of the data/line ratio above which a reading is bimodal or noise-dominated (not used)

# panels: name -> (x0, x1, y0, y1, x pixel of the '100' label, y pixel of the '1.00%' label, guess px/decade y)
# frames from the dark-grey panel borders, label positions from the tick-label centres (checked in the run log)
FIG118 = {"55": (82, 483, 65, 399, 161, 217, 239), "90": (491, 892, 65, 399, 570, 217, 239),
          "115": (82, 483, 438, 772, 161, 590, 239)}
FIG117 = {"55": (91, 487, 65, 399, 169, 233, 151), "90": (496, 892, 65, 399, 573, 233, 151),
          "115": (91, 487, 438, 772, 169, 606, 151)}


def gridvals(lo, hi):
    return np.array([k * 10.0 ** e for e in range(-3, 7) for k in range(1, 10) if lo <= k * 10.0 ** e <= hi])


def merge(v):
    out, cur = [], []
    for p in v:
        if cur and p - cur[-1] > 1:
            out.append(float(np.mean(cur)))
            cur = []
        cur.append(p)
    if cur:
        out.append(float(np.mean(cur)))
    return out


def grid_lines(a, x0, x1, y0, y1):
    g = np.abs(a - np.array(GRID)).sum(2) < 6
    rows = [y for y in range(y0, y1) if g[y, x0:x1].sum() > 0.3 * (x1 - x0)]
    cols = [x for x in range(x0, x1) if g[y0:y1, x].sum() > 0.3 * (y1 - y0)]
    return merge(rows), merge(cols)


def calib(pos, p0, l0, ppd, sign, vals):
    """log10(value) = a * pixel + b; gridlines assigned to the nearest k x 10^m value, iteratively refitted."""
    pos = np.array(pos, float)
    lv = np.log10(vals)
    a = sign / ppd
    b = l0 - a * p0
    for _ in range(6):
        idx = np.abs((a * pos + b)[:, None] - lv[None, :]).argmin(1)
        A = np.vstack([pos, np.ones_like(pos)]).T
        (a, b), *_ = np.linalg.lstsq(A, lv[idx], rcond=None)
    res = A @ np.array([a, b]) - lv[idx]
    return float(a), float(b), float(np.sqrt(np.mean(res ** 2))), len(pos)


def read_figure(png, panels, n_line, stress, model):
    a = np.asarray(Image.open(png).convert("RGB")).astype(int)
    rows_out, cal_out = [], []
    for T, (x0, x1, y0, y1, xa, ya, ppd) in panels.items():
        r, c = grid_lines(a, x0, x1, y0, y1)
        ay, by, ry, ny = calib(r, ya, 0.0, ppd, -1, gridvals(0.01, 100))
        ax, bx, rx, nx = calib(c, xa, 2.0, 138, 1, gridvals(1, 1e6))
        cal_out.append([png.name, stress, T, ny, round(ry, 4), round(-1 / ay, 2), nx, round(rx, 4), round(1 / ax, 2)])
        slope = n_line * ax / ay
        for v, col in COL.items():
            m = np.abs(a[y0 + 1:y1 - 1, x0 + 1:x1 - 1] - np.array(col)).sum(2) < 20
            ys, xs = np.nonzero(m)
            ys, xs = ys + y0 + 1, xs + x0 + 1
            if len(xs) < 50:
                continue
            ci = ys - slope * xs
            h, e = np.histogram(ci, bins=np.arange(ci.min() - 1, ci.max() + 2, 0.5))
            j = int(h.argmax())
            c0 = (e[j] + e[j + 1]) / 2
            on = np.abs(ci - c0) <= 1.5
            ncols = len(np.unique(xs[on]))
            lt = ax * xs + bx
            lv = ay * ys + by
            line_lv = ay * (c0 + slope * xs) + by
            for t in TIMES:
                w = (np.abs(lt - math.log10(t)) <= 0.05) & ~on
                xline = (math.log10(t) - bx) / ax
                line_val = 10 ** (ay * (c0 + slope * xline) + by)
                mod = abs(float(model.drift_percent(t, float(T) + K, float(v))))
                if w.sum() < 5:
                    rows_out.append([stress, T, v, t, int(w.sum()), "", "", "", round(line_val, 4), round(mod, 4),
                                     round(line_val / mod, 3), ncols, ""])
                    continue
                q1, med, q3 = np.percentile(lv[w] - line_lv[w], [25, 50, 75])
                rows_out.append([stress, T, v, t, int(w.sum()), round(10 ** med, 3), round(10 ** q1, 3), round(10 ** q3, 3),
                                 round(line_val, 4), round(mod, 4), round(line_val / mod, 3), ncols,
                                 round(10 ** med * line_val / mod, 3)])
    return rows_out, cal_out


def slimani_fig9(jpg):
    a = DG.load(jpg)
    out = []
    # panel x-ranges (axis frames at columns 65/404 and 512/850 from the dark-column scan) and tick labels
    for name, (xl, xr, lab_x0, lab_x1, step) in {"DC0-35": (60, 420, 20, 62, -0.05), "DC0-125": (510, 860, 470, 508, -0.2)}.items():
        labs = DG.label_centres(a.transpose(1, 0, 2), 0, 440, lab_x0, lab_x1, gap=4)[:11]
        vals = [step * i for i in range(11)]
        coef = np.polyfit(labs, vals, 1)
        rms = float(np.sqrt(np.mean((np.polyval(coef, labs) - vals) ** 2)))
        mag = (a[:, :, 0] > 150) & (a[:, :, 2] > 150) & (a[:, :, 1] < 120)
        ys, xs = np.nonzero(mag)
        sel = (xs >= xl) & (xs < xr)
        xm, ym = xs[sel], ys[sel]
        last = xm > xm.max() - 14
        yc = float(ym[last].mean())
        out.append([name, round(float(np.polyval(coef, yc)), 4), round(rms, 5), int(last.sum())])
    return out


def main() -> int:
    st = Study("S23", "amplitude_28nm_v2", "28 nm drift-amplitude evidence against the Coutet model, rebuilt",
               "Measured against the Coutet 2020 model at their own conditions, what do all usable 28 nm data say about "
               "the drift amplitude near nominal voltage (incl. Coutet's own 1.0 V data, Slimani's figure, Ebrahimi's "
               "path data relative to the clock period), what voltage slope do they imply, and which amplitude "
               "distributions can a budget defend?")
    thesis = SRC / "coutet2020_thesis.pdf"
    st.use(thesis, source="Coutet 2020 thesis (tel-03352879): Figs. 117 (p. 163, PDF p. 184) and 118 (p. 165, PDF p. 186); "
                          "text p. 163 (coloured lines = exp-form model at the mean voltage of each range), p. 165 "
                          "(DC0 'encore proches de la marge de bruit'), noise 850 kHz = 0.42 % (txt line 4835-4837); "
                          "Tables 26-27 (model), Table 29 and Eq. 111 (statistical gamma)")
    st.use(ROOT / "params" / "coutet2020_artix7_28nm.yaml", Path(__file__), HERE / "digitise.py",
           ROOT / "studies" / "S16_interdataset_28nm" / "ratios.csv", ROOT / "studies" / "S13_coutet_dynamic_stress" / "fig99_duty.csv")
    st.use(SRC / "slimani2017_mr_artix7-ageing.pdf", source="Slimani et al., MR 76-77 (2017) 168-173: Fig. 9 (PDF p. 5, embedded "
           "raster image), text p. 170 ('1.8% ... at 125 C versa 0.3% at 35 C'), time exponent 0.25")
    st.use(SRC / "li2022_sensors_7series-aging.pdf", source="Li et al., Sensors 22 (2022) 4439: Sec. 4.2.1 p. 8 (1.8 % at 100 C, "
           "0.9 % at 25 C after 1000 h), Table 1 p. 5 (stress 1.1 V, 373 K)")
    st.use(SRC / "gehrer2015_reconfig_ro-puf-aging-zynq.pdf", source="Gehrer, Leger, Sigl, ReConFig 2015: p. 4 text ('around 99%' "
           "high V/T, '99.5%' low V/T after 4 months), Fig. 5 (curves start at 1.000 at about day 7), stress/measure cycle p. 4")
    st.use(SRC / "ebrahimi2020_tcad_representative-critical-paths.pdf", source="Ebrahimi & Navabi, IEEE TCAD 39(10) 2020: Table I "
           "(PDF p. 6), Table III (PDF p. 11), Table V (PDF p. 12), validation on XC7A200T (txt line 350-351), six months (line 763)")
    st.use(SRC / "bernstein2017_mr_mtol-28nm.pdf", source="Bernstein, Bensoussan, Bender, MR 68 (2017): Table 1 (BTI 28 nm Ea 0.52 eV, "
           "gamma 17.2 /V on FIT), Eqs. 4-7 (FIT from sqrt(t) slope), BTI decay 'proportional to the 4th root of time' (txt l. 340-343)")

    dev = load_device("artix7")
    m0, m1 = dev.bti["DC0_exp"], dev.bti["DC1_exp"]

    # ---------------- 1. Coutet Figs. 117 / 118
    tmp = Path(tempfile.mkdtemp(prefix="s23_"))
    subprocess.run(["pdfimages", "-png", "-f", "184", "-l", "186", str(thesis), str(tmp / "img")], check=True)
    f117, f118 = tmp / "img-000.png", tmp / "img-001.png"
    for f in (f117, f118):
        st.use(f)
    r118, c118 = read_figure(f118, FIG118, m0.n, "DC0", m0)
    r117, c117 = read_figure(f117, FIG117, m1.n, "DC1", m1)
    hdr = ["stress", "panel_Tj_C", "label_V", "t_h", "pixels", "ratio_to_line_median", "ratio_q1", "ratio_q3", "line_value_pct",
           "eq103_at_label_pct", "line_over_eq103", "line_columns", "ratio_to_eq103_at_label"]
    st.write_csv("coutet_fig117_118_ratios.csv", hdr, r118 + r117)
    st.write_csv("calibration.csv", ["image", "stress", "panel", "y_gridlines", "y_rms_decades", "y_px_per_decade",
                                     "x_gridlines", "x_rms_decades", "x_px_per_decade"], c118 + c117)

    def own(stress, T, v):
        rr = [r for r in (r118 if stress == "DC0" else r117) if r[1] == T and r[2] == v and r[5] != "" and r[4] >= MIN_PX
              and r[7] / r[6] <= MAX_IQR]
        return rr

    # ---------------- 2. Slimani Fig. 9
    stmp = Path(tempfile.mkdtemp(prefix="s23s_"))
    subprocess.run(["pdfimages", "-j", "-f", "5", "-l", "5", str(SRC / "slimani2017_mr_artix7-ageing.pdf"), str(stmp / "sl")], check=True)
    sl = slimani_fig9(stmp / "sl-000.jpg")
    st.use(stmp / "sl-000.jpg")

    # ---------------- 3./4. evidence rows
    def mod_env(Tc, V, t):
        return max(abs(float(m0.drift_percent(t, Tc + K, V))), abs(float(m1.drift_percent(t, Tc + K, V))))

    def mod0(Tc, V, t):
        return abs(float(m0.drift_percent(t, Tc + K, V)))

    ev = []   # id, lab, quantity, Tj, V, t, measured, model, ratio, in_range, near_nominal, kind, caveat, location

    def inr(Tc, V):
        return "yes" if (55 <= Tc <= 115 and 1.0 <= V <= 1.5) else "no"
    for T in ("55", "90", "115"):
        rr = own("DC0", T, "1.0")
        if not rr:
            continue
        rat = round(stt.median([r[5] for r in rr]), 3)
        ev.append([f"coutet_1V_{T}C", "Coutet", "DC0 RO, 1.0 V data / model line (Fig. 118)", float(T), 1.0,
                   "/".join(str(r[3]) for r in rr), "", "", rat, inr(float(T), 1.0), "yes", "ratio",
                   "data near the 0.42 % noise (thesis p. 165); 1.0 V markers drawn first, partly covered by later series; "
                   f"median over {len(rr)} times with >= {MIN_PX} px and IQR ratio <= {MAX_IQR}", "thesis Fig. 118, PDF p. 186"])
    for T in ("55", "90", "115"):
        rr = own("DC1", T, "1.0")
        if rr:
            ev.append([f"coutet_1V_DC1_{T}C", "Coutet", "DC1 RO, 1.0 V data / model line (Fig. 117)", float(T), 1.0,
                       "/".join(str(r[3]) for r in rr), "", "", round(stt.median([r[5] for r in rr]), 3), inr(float(T), 1.0), "yes",
                       "ratio (DC1, not governing at 1.0 V)", "DC1 is below DC0 at 1.0 V; not the stress of the margin", "thesis Fig. 117, PDF p. 184"])
    for r in __import__("csv").DictReader(open(ROOT / "studies" / "S16_interdataset_28nm" / "ratios.csv", encoding="utf-8")):
        if r["dataset"].startswith("Coutet") and r["quantity"].startswith("DC0") and float(r["V"]) <= 1.1:
            ev.append([f"coutet_fig99_{int(float(r['Tj_C']))}C_{r['V']}V", "Coutet", "DC0 RO 12,000 h (Fig. 99 via S13)", float(r["Tj_C"]),
                       float(r["V"]), r["t_h"], r["measured_pct"], r["model_compared_pct"], float(r["ratio_measured_over_model"]),
                       r["in_model_range"], "yes", "ratio", "fit data of the model", "thesis Fig. 99 (S13)"])
    # Slimani: figure values at 312 h, voltage not stated (1.0 V assumed as in S16)
    for name, val, rms, npx in sl:
        Tc = 35.0 if name.endswith("35") else 125.0
        m = mod0(Tc, 1.0, 312)
        ev.append([f"slimani_fig9_{int(Tc)}C", "Slimani", "DC0 RO, Fig. 9 last marker (312 h)", Tc, 1.0, 312, round(abs(val), 3),
                   round(m, 4), round(abs(val) / m, 3), inr(Tc, 1.0), "unknown V", "ratio",
                   "voltage not stated (1.0 V assumed); plate temperature; outside 55-115 C; text value "
                   f"{'0.3' if Tc == 35 else '1.8'} % differs from the figure", "Slimani Fig. 9 (PDF p. 5)"])
    li = [r for r in __import__("csv").DictReader(open(ROOT / "studies" / "S16_interdataset_28nm" / "ratios.csv", encoding="utf-8")) if r["dataset"] == "Li 2022"]
    for r in li:
        ev.append([f"li_{int(float(r['Tj_C']))}C", "Li", "largest stress, text (1000 h)", float(r["Tj_C"]), 1.1, 1000, r["measured_pct"],
                   r["model_compared_pct"], float(r["ratio_measured_over_model"]), r["in_model_range"], "yes", "ratio",
                   "part not named; 1.1 V is the absolute maximum (Li p. 5); 'working temperature' taken as Tj", "Li p. 8"])
    ge = [r for r in __import__("csv").DictReader(open(ROOT / "studies" / "S16_interdataset_28nm" / "ratios.csv", encoding="utf-8")) if r["dataset"] == "Gehrer 2015"]
    day7 = 1.0 - (7.0 / 120.0) ** m0.n
    for r in ge:
        ev.append([f"gehrer_{int(float(r['Tj_C']))}C", "Gehrer", "median of all ROs and stress types, text (120 d)", float(r["Tj_C"]),
                   float(r["V"]), 2880, r["measured_pct"], r["model_compared_pct"], float(r["ratio_measured_over_model"]), r["in_model_range"],
                   "yes", "ratio",
                   "median over all stress types incl. 'no' stress and 300 MHz; measured cold after cool-down every 6 h (recovery); "
                   f"Fig. 5 curves start at 1.000 at ~day 7: if stress began at day 0 the ratio would be {1 / day7:.2f} x larger "
                   "(sensitivity, not used)", "Gehrer p. 4, Fig. 5"])

    # Ebrahimi: Table III clocks, Table V measured (ns) at 4 / 6 months (transcribed from the rendered pages)
    clocks = {"B20": 136.0, "FIR": 131.0, "AES": 156.0}
    tabv = {"B20": [(0.24, 0.25), (0.22, 0.23), (0.22, 0.23), (0.22, 0.23)],
            "FIR": [(0.25, 0.27), (0.22, 0.22), (0.23, 0.24), (0.22, 0.25)],
            "AES": [(0.22, 0.24), (0.18, 0.19), (0.19, 0.20), (0.19, 0.20)]}
    paths = ["RCP", "CP1", "CP2", "CP3"]
    eb_rows = []
    for d, vals in tabv.items():
        P = 1000.0 / clocks[d]
        for p, (m4, m6) in zip(paths, vals):
            eb_rows.append([d, p, clocks[d], round(P, 3), m4, m6, round(100 * m4 / P, 3), round(100 * m6 / P, 3)])
    st.write_csv("ebrahimi_table5_relative.csv", ["design", "path", "clock_MHz", "period_ns", "measured_4mo_ns", "measured_6mo_ns",
                                                   "pct_of_period_4mo", "pct_of_period_6mo"], eb_rows)
    # model: largest path drift of the element model (all logic, worst edge D(0)); g = DC0/DC1 envelope, exact mapping
    p = ROOT / "params" / "element_model_v2.yaml"
    import yaml
    P2 = yaml.safe_load(open(p, encoding="utf-8"))
    f_ro, r_ = P2["f28"]["f_RO"], P2["f28"]["r"]
    st.use(p)
    dmax = 1.5338  # D(0), S15 duty_factor.csv 28nm_1.10V_115C
    st.use(ROOT / "studies" / "S15_element_model_v2" / "duty_factor.csv")
    kmax = dmax / (1 - f_ro * (1 - r_))
    eb_cmp = []
    for months, col in ((4, 6), (6, 7)):
        t = months * HPY / 12
        pct = [r[col] for r in eb_rows]
        for Tc in (310 - K, 350 - K, 100.0):
            for V in (1.0, 1.05):
                g = mod_env(Tc, V, t) / (100 - mod_env(Tc, V, t)) * 100   # exact delay drift, %
                eb_cmp.append([months, round(Tc, 2), V, round(t), round(g, 4), round(kmax * g, 4), round(min(pct), 3), round(max(pct), 3),
                               round(min(pct) / (kmax * g), 2), round(max(pct) / (kmax * g), 2)])
    st.write_csv("ebrahimi_vs_model.csv", ["months", "Tj_C", "V", "t_h", "g_RO_mean_pct", "max_path_drift_model_pct",
                                           "measured_min_pct_of_period", "measured_max_pct_of_period",
                                           "ratio_min_lower_bound", "ratio_max_lower_bound"], eb_cmp)
    # Table I: aging-induced delay (ps) of an examinee block vs duty, 3 M/s, 4 months (measured columns)
    tab1 = {310: [421, 369, 367, 366, 353, 374, 394, 414, 431], 320: [463, 444, 426, 408, 377, 399, 394, 420, 432],
            330: [470, 462, 459, 406, 385, 419, 470, 492, 507], 340: [500, 472, 461, 449, 467, 467, 465, 489, 517],
            350: [567, 510, 507, 497, 517, 497, 542, 530, 541]}
    duty = [0.1 * i for i in range(1, 10)]
    t1rows = []
    for TK, v in tab1.items():
        ref = max(v[0], v[-1])
        t1rows.append([TK, *v, min(v), round(v[4] / ref, 3), round(min(v) / ref, 3), duty[int(np.argmin(v))]])
    st.write_csv("ebrahimi_table1_duty.csv", ["T_K"] + [f"meas_ps_Y{int(round(d * 100))}" for d in duty] +
                 ["min_ps", "Y50_over_larger_extreme", "min_over_larger_extreme", "duty_of_min"], t1rows)
    # one evidence row per Ebrahimi condition bound (lower bound ratio at 100 C and at 77 C, 1.05 V, 6 months)
    for Tc in (100.0, 350 - K):
        rr = [r for r in eb_cmp if r[0] == 6 and abs(r[1] - round(Tc, 2)) < 0.01 and r[2] == 1.05][0]
        ev.append([f"ebrahimi_6mo_{int(round(Tc))}C", "Ebrahimi", "path drift / period (Table V) vs largest model path drift",
                   round(Tc, 2), "1.0-1.05 (not stated)", rr[3], f"{rr[6]}-{rr[7]}", rr[5], rr[8],
                   "unknown (T, V of the validation not stated)", "unknown", "lower bound",
                   "supply and junction temperature of the 6-month validation not stated; sensor step ~Tclk/256 "
                   "(Ghaderi 2017); path delay <= period, so % of period <= % of path; continuous stress assumed", "Ebrahimi Tables III, V"])

    # ---------------- 5. voltage slope
    gam = []
    for T in ("90", "115"):
        for t in TIMES:
            a1 = [r for r in r118 if r[1] == T and r[2] == "1.0" and r[3] == t and r[5] != "" and r[4] >= MIN_PX]
            b1 = [r for r in r118 if r[1] == T and r[2] == "1.1" and r[3] == t and r[5] != "" and r[4] >= MIN_PX]
            if a1 and b1:
                d10 = a1[0][5] * a1[0][8]
                d11 = b1[0][5] * b1[0][8]
                ok = a1[0][7] / a1[0][6] <= MAX_IQR and b1[0][7] / b1[0][6] <= MAX_IQR
                gam.append(["Coutet Fig. 118 DC0, 1.0 vs 1.1 V data", T, t, round(d10, 4), round(d11, 4),
                            round(math.log(d11 / d10) / 0.1, 2),
                            "label voltages 0.1 V apart; data medians" + ("" if ok else
                            f"; NOT USED: IQR ratio > {MAX_IQR} (bimodal or noise-dominated cloud)")])
    gam.append(["Coutet DC0 fit (Table 27)", "", "", "", "", m0.gamma_per_V, "model of the paper"])
    gam.append(["Coutet DC1 fit (Table 26)", "", "", "", "", m1.gamma_per_V, ""])
    gam.append(["Coutet statistical fit, n x gamma_stat (Eq. 111, Table 29)", "", "", "", "", round(m0.n * 11.88, 2),
                "gamma_stat 11.88 /V from DC1 ROs to 10 % (thesis Table 29); n of DC0"])
    gam.append(["Bernstein 2017 BTI 28 nm, gamma_FIT 17.2 /V x n = 1/4 (stated BTI decay)", "", "", "", "", round(17.2 / 4, 2),
                "FIT ~ a^(1/n) for a power law a t^n reaching a fixed criterion"])
    gam.append(["Bernstein 2017, gamma_FIT / 2 (authors' sqrt(t) FIT convention, Eqs. 4-7)", "", "", "", "", round(17.2 / 2, 2),
                "authors' FIT convention, inconsistent with their stated t^(1/4)"])
    st.write_csv("voltage_slope.csv", ["source", "panel_Tj_C", "t_h", "drift_1p0V_pct", "drift_1p1V_pct", "gamma_per_V", "note"], gam)
    # amplitude at 1.05 V relative to the model, anchored at 1.1 V on Coutet's own 1.1 V data / model ratio
    anchors = [r for r in ev if r[0].startswith("coutet_fig99_") and r[4] == 1.1]
    r11 = stt.median([r[8] for r in anchors]) if anchors else 1.0
    loc = [g[5] for g in gam if g[0].startswith("Coutet Fig. 118") and "NOT USED" not in g[6]]
    slopes = [("DC0 fit", m0.gamma_per_V)] + ([("Coutet local 1.0-1.1 V (median)", round(stt.median(loc), 2))] if loc else []) + \
             [("statistical n*gamma_stat", round(m0.n * 11.88, 2)), ("Bernstein n*gamma_FIT", 4.3), ("Bernstein gamma_FIT/2", 8.6)]
    amp = []
    for name, gmm in slopes:
        f105 = r11 * math.exp(-(gmm - m0.gamma_per_V) * 0.05)
        f100 = r11 * math.exp(-(gmm - m0.gamma_per_V) * 0.10)
        amp.append([name, gmm, round(r11, 3), round(f105, 3), round(f100, 3)])
    st.write_csv("amplitude_at_1p05V.csv", ["slope", "gamma_per_V", "ratio_at_1p1V_anchor", "amplitude_factor_1p05V", "amplitude_factor_1p00V"], amp)

    # ---------------- 6. evidence and distributions
    ev_hdr = ["id", "lab", "quantity", "Tj_C", "V", "t_h", "measured_pct", "model_pct", "ratio", "in_model_range", "near_nominal_V",
              "kind", "caveat", "location"]
    st.write_csv("evidence.csv", ev_hdr, ev)
    idx = {r[0]: r for r in ev}
    near = [r for r in ev if r[9] == "yes" and r[10] == "yes" and r[11] == "ratio" and not r[2].startswith("DC1")]
    near_ids = [r[0] for r in near]
    lnr = np.log([r[8] for r in near])
    mu, sd = float(lnr.mean()), float(lnr.std(ddof=1)) if len(lnr) > 1 else 0.0
    # empirical: every lab weight 1, split equally over its rows; Cook excluded (not BTI alone, S16)
    allr = [r for r in ev if r[11] == "ratio" and not r[2].startswith("DC1")]
    labs = {}
    for r in allr:
        labs.setdefault(r[1], []).append(r)
    emp_vals, emp_w = [], []
    for lab, rr in labs.items():
        for r in rr:
            emp_vals.append(r[8])
            emp_w.append(round(1.0 / len(labs) / len(rr), 5))
    ebl = [r for r in ev if r[1] == "Ebrahimi"]
    dists = [
        ["loguniform_near_nominal", "log-uniform", json.dumps({"low": round(min(r[8] for r in near), 3), "high": round(max(r[8] for r in near), 3)}),
         " ".join(near_ids)],
        ["lognormal_near_nominal", "lognormal", json.dumps({"mu_ln": round(mu, 4), "sigma_ln": round(sd, 4), "n": len(near)}), " ".join(near_ids)],
        ["empirical_lab_weighted", "empirical", json.dumps({"values": emp_vals, "weights": emp_w}), " ".join(r[0] for r in allr)],
        ["empirical_lab_weighted_plus_ebrahimi_lower_bound", "empirical",
         json.dumps({"values": emp_vals + [r[8] for r in ebl],
                     "weights": [w * len(labs) / (len(labs) + 1) for w in emp_w] + [1.0 / (len(labs) + 1) / len(ebl)] * len(ebl)}),
         " ".join([r[0] for r in allr] + [r[0] for r in ebl])],
        ["loguniform_S16_old", "log-uniform", json.dumps({"low": 0.542, "high": 2.618}), "S16 summary.csv (external, all except Cook)"],
    ]
    rng = np.random.default_rng(20261028)
    qrows = []
    for name, typ, par, _ in dists:
        q = json.loads(par)
        if typ == "log-uniform":
            s = np.exp(rng.uniform(math.log(q["low"]), math.log(q["high"]), 200000))
        elif typ == "lognormal":
            s = np.exp(rng.normal(q["mu_ln"], q["sigma_ln"], 200000))
        else:
            w = np.array(q["weights"], float)
            s = rng.choice(np.array(q["values"], float), 200000, p=w / w.sum())
        qrows.append([name, *[round(float(x), 3) for x in np.percentile(s, [5, 50, 95])]])
    st.write_csv("distributions.csv", ["name", "type", "parameters", "source_rows"], dists)
    st.write_csv("distribution_quantiles.csv", ["name", "s_p5", "s_p50", "s_p95"], qrows)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rr)
    own_tab = [[r[0], r[1], r[2], r[3], r[4], r[5], f"{r[6]}-{r[7]}" if r[5] != "" else "", r[10], r[12]] for r in r118 + r117
               if r[2] in ("1.0", "1.1")]
    rep = f"""
## Method
See the module docstring. Image calibration (calibration.csv): every panel's log axes are fitted on 12-21 gridlines
(y) and 27 gridlines (x), rms residual at most {max(c[4] for c in c118 + c117):.4f} decade (y) and
{max(c[7] for c in c118 + c117):.4f} decade (x). The plotted model lines agree with Eq. 103 at the label voltage and panel
temperature to {min(r[10] for r in r118 + r117 if r[2] == '1.0'):.2f}-{max(r[10] for r in r118 + r117 if r[2] == '1.0'):.2f} (1.0 V lines; the
thesis draws them at the mean voltage of each range), which checks the calibration.

## Results
### Coutet's own data at 1.0 and 1.1 V (Figs. 117/118; all voltages in coutet_fig117_118_ratios.csv)
{md(["stress", "Tj", "V", "t h", "px", "data/line", "IQR", "line/Eq.103", "data/Eq.103 (label)"], own_tab)}

### Slimani Fig. 9 (312 h)
{md(["panel", "drift %", "y-cal rms", "marker px"], sl)}

### Ebrahimi & Navabi, path drift relative to the period (ebrahimi_table5_relative.csv)
Measured aging-induced path delay is {min(r[6] for r in eb_rows):.2f}-{max(r[6] for r in eb_rows):.2f} % of the clock period after 4 months and
{min(r[7] for r in eb_rows):.2f}-{max(r[7] for r in eb_rows):.2f} % after 6 months (12 paths, 3 designs). Against the largest path drift the
element model allows (factor {kmax:.3f} x g):

{md(["months", "Tj C", "V", "g %", "max model path %", "measured % of P", "ratio (lower bound)"], [[r[0], r[1], r[2], r[4], r[5], f'{r[6]}-{r[7]}', f'{r[8]}-{r[9]}'] for r in eb_cmp])}

Table I (examinee-block ageing vs duty, RO mean): the 50 % duty value is
{min(r[-3] for r in t1rows):.2f}-{max(r[-3] for r in t1rows):.2f} of the larger extreme (10 % or 90 %), the minimum
{min(r[-2] for r in t1rows):.2f}-{max(r[-2] for r in t1rows):.2f} at duty {sorted(set(r[-1] for r in t1rows))} (ebrahimi_table1_duty.csv).

### Voltage slope (voltage_slope.csv) and amplitude at 1.05 V (amplitude_at_1p05V.csv)
{md(["source", "Tj", "t h", "1.0 V %", "1.1 V %", "gamma /V", "note"], gam)}

{md(["slope", "gamma /V", "data/model at 1.1 V (anchor)", "amplitude factor 1.05 V", "amplitude factor 1.00 V"], amp)}

### Evidence set (evidence.csv) and distributions (distributions.csv)
{md(["id", "lab", "Tj", "V", "ratio", "in range", "near nominal", "kind"], [[r[0], r[1], r[3], r[4], r[8], r[9], r[10], r[11]] for r in ev])}

{md(["distribution", "s P5", "s P50", "s P95"], qrows)}

## Findings
1. Coutet's own DC0 data at 1.0 V lie below the model in every panel: data/line
   {', '.join(f'{r[0].split("_")[-1]} {r[8]}' for r in ev if r[0].startswith('coutet_1V_') and 'DC1' not in r[0])} (medians of the 1,000/3,000/8,000 h readings that pass the pixel-count and IQR filters).
   At 1.1-1.5 V the same figures give 0.9-1.4 (coutet_fig117_118_ratios.csv). The data closest to nominal voltage
   therefore put the amplitude below the model, not above it.
2. Slimani's Fig. 9 gives {sl[0][1]:.3f} % (35 C) and {sl[1][1]:.3f} % (125 C) at 312 h, i.e. ratios
   {idx['slimani_fig9_35C'][8]} and {idx['slimani_fig9_125C'][8]}; both temperatures are outside the fitted range and the voltage is not stated.
3. Ebrahimi & Navabi measured path drifts of {min(r[7] for r in eb_rows):.1f}-{max(r[7] for r in eb_rows):.1f} % of the period in six months. Even
   against the largest path drift the model allows, at 100 C and 1.05 V, this is {min(r[8] for r in eb_cmp if r[0] == 6 and r[1] == 100.0 and r[2] == 1.05)}-{max(r[9] for r in eb_cmp if r[0] == 6 and r[1] == 100.0 and r[2] == 1.05)} times the model
   (lower bound), and {min(r[8] for r in eb_cmp if r[0] == 6 and abs(r[1] - 76.85) < 0.01 and r[2] == 1.05)}-{max(r[9] for r in eb_cmp if r[0] == 6 and abs(r[1] - 76.85) < 0.01 and r[2] == 1.05)} times at 350 K. Their voltage and the temperature of the validation are
   not stated; the result is the strongest evidence for an amplitude above the model and cannot be reconciled with
   Coutet's 1.0 V data without knowing those conditions.
4. Voltage slope: Coutet's own 1.0/1.1 V data imply gamma {', '.join(str(g[5]) for g in gam if g[0].startswith('Coutet Fig. 118') and 'NOT USED' not in g[6])} /V
   where both clouds are unimodal (115 C; the 90 C readings are bimodal and not used), against the DC0 fit's
   1.231 /V; the statistical fit and Bernstein give 3.1-8.6 /V. With the 1.1 V anchor
   ({r11:.3f}), the amplitude factor at 1.05 V is {min(a[3] for a in amp):.2f}-{max(a[3] for a in amp):.2f} and at 1.00 V {min(a[4] for a in amp):.2f}-{max(a[4] for a in amp):.2f}.
5. Distributions of the amplitude factor s (distribution_quantiles.csv): the S16 prior (log-uniform 0.54-2.62)
   has P50 {[q[2] for q in qrows if q[0] == 'loguniform_S16_old'][0]} and P95 {[q[3] for q in qrows if q[0] == 'loguniform_S16_old'][0]}; the in-range points at 1.0-1.1 V (n = {len(near)}: {', '.join(near_ids)})
   give P50 {[q[2] for q in qrows if q[0] == 'lognormal_near_nominal'][0]} and P95 {[q[3] for q in qrows if q[0] == 'lognormal_near_nominal'][0]} (lognormal) or {[q[2] for q in qrows if q[0] == 'loguniform_near_nominal'][0]} / {[q[3] for q in qrows if q[0] == 'loguniform_near_nominal'][0]}
   (log-uniform); the lab-weighted empirical set gives {[q[2] for q in qrows if q[0] == 'empirical_lab_weighted'][0]} / {[q[3] for q in qrows if q[0] == 'empirical_lab_weighted'][0]}, unchanged in P95 by Ebrahimi's
   lower bounds ({', '.join(str(r[8]) for r in ebl)}), which lie inside the set. The in-range points at 1.0-1.1 V centre the amplitude near or
   below the model (P50 0.86-1.05); Li at 100 C / 1.1 V (2.03) is the only in-range point well above it; the
   other points above the model are outside the fitted range or have unstated conditions (Slimani 1.41-2.38,
   Ebrahimi lower bounds 1.32-1.58).
   The budget has to be run under these alternatives.

## Limitations
- Fig. 117/118 points are single RO measurements near the measurement noise; markers of later series cover
  earlier ones (the 1.0 V series is drawn first). The ratio to the drawn line removes the calibration of the
  absolute scale but not these biases.
- Coutet Fig. 99 points are fit data of the model; they test the fit, not an independent amplitude.
- Ebrahimi Tables I, III, V are image tables transcribed from the rendered pages; the 'model' ratio uses the
  largest element-model factor, so it is a lower bound; continuous stress is assumed.
- Bernstein 2017 gives no drift at 1.0 V without choosing a time law (its FIT uses sqrt(t) while it states t^(1/4)
  for BTI); it is used for the voltage slope only.
- Sangani 2023 (28 nm bulk CMOS, not an FPGA, 1.4-2.0 V at 25 C) is not used: its slope at 1.5-2 x nominal says
  nothing about 1.00-1.05 V without extrapolating the voltage law.
"""
    st.finish(rep, command="s23_amplitude_28nm_v2.py")
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
