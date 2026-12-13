"""Study S13: 28 nm dynamic-stress data from the Coutet 2020 thesis (Figs. 99, 103, 105).

    python3 scripts/s13_coutet_dynamic.py

Reads the original raster figures from sources/coutet2020_thesis.pdf (pdfimages, no resampling),
digitises them with scripts/digitise.py and writes studies/S13_coutet_dynamic_stress/:
  fig99_duty.csv        RO frequency drift (%) vs stress duty, per Tj (90, 115 degC) and VCCINT (1.1, 1.3, 1.5 V)
  fig103_frequency.csv  RO frequency drift (%) vs stress frequency (25 Hz ... 800 MHz), 1.5 V, Tj -30..115 degC
  fig105_edges.csv      per-stage rise / fall delay drift (ps) vs duty, 115 degC, 1.1 and 1.5 V
  weights.csv           derived ratios (RO level, worst edge, mean edge, edge asymmetry) at 12,000 h
  calibration.csv       gridline fit residual and label positions of every panel
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))
import digitise as D  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

PDF = ROOT / "sources" / "coutet2020_thesis.pdf"
TIMES = [1000, 2000, 4000, 8000, 12000]
WIN, WIN_WIDE, NMIN = 300, 800, 5

# figure -> (PDF page, image size, panels, series names, legend box, label row, x label values)
FIGS = {
    "fig99": dict(page=162, size=(1038, 723), names=["0.00", "0.25", "0.50", "0.75", "1.00"], legend=(835, 870, 85, 215),
                  label_rows=(671, 686), xlabels=[0, 4000, 8000],
                  cols=[((116, 340), "1.1"), ((341, 565), "1.3"), ((567, 790), "1.5")],
                  rows=[((104, 380), "90", list(range(0, -10, -1)), "bottom"), ((383, 660), "115", list(range(0, -10, -1)), "bottom")]),
    "fig105": dict(page=167, size=(1045, 729), names=["0.00", "0.25", "0.50", "0.75", "1.00"], legend=(870, 895, 65, 190),
                   label_rows=(672, 688), xlabels=[0, 2000, 4000, 6000, 8000, 10000],
                   cols=[((75, 447), "rise"), ((449, 821), "fall")],
                   rows=[((66, 360), "1.10", list(range(60, -20, -10)), "top"), ((366, 662), "1.50", list(range(60, -20, -10)), "top")]),
    "fig103": dict(page=165, size=(1012, 732), names=["25", "50e6", "400e6", "800e6"], legend=(840, 865, 90, 190),
                   label_rows=(668, 684), xlabels=[0, 2000, 4000, 6000, 8000, 10000, 12000, 14000],
                   cols=[((120, 794), "1.5")],
                   rows=[((107, 243), "-30", [0, -0.4, -0.8, -1.2, -1.6], "top"), ((247, 382), "55", [-0.5, -1, -1.5, -2, -2.5, -3], "top"),
                         ((386, 520), "90", [-1, -2, -3, -4, -5, -6], "top"), ((525, 662), "115", [-2.5, -5, -7.5], "top")]),
}


def extract_images(tmp: Path) -> dict[str, Path]:
    out = {}
    for fig, cfg in FIGS.items():
        p = cfg["page"]
        subprocess.run(["pdfimages", "-png", "-f", str(p), "-l", str(p), str(PDF), str(tmp / fig)], check=True)
        cands = sorted(tmp.glob(f"{fig}-*.png"), key=lambda f: f.stat().st_size, reverse=True)
        img = cands[0]
        a = D.load(img)
        if (a.shape[1], a.shape[0]) != cfg["size"]:
            raise RuntimeError(f"{fig}: unexpected image size {a.shape[1]}x{a.shape[0]}")
        out[fig] = img
    return out


def digitise(fig: str, img: Path, calib: list, times=TIMES):
    cfg = FIGS[fig]
    a = D.load(img)
    legend = D.legend_colours(a, *cfg["legend"], cfg["names"])
    rows_out = []
    for (x0, x1), colname in cfg["cols"]:
        lc = D.label_centres(a, x0 + 2, x1, *cfg["label_rows"])
        xs = lc[:len(cfg["xlabels"])]
        xc = D.fit_x(xs, cfg["xlabels"])
        for (y0, y1), rowname, gvals, anchor in cfg["rows"]:
            g = D.gridline_rows(a, x0 + 5, x1 - 5, y0, y1)
            yc, rms, ng = D.fit_y(g, gvals, anchor=anchor)
            calib.append([fig, rowname, colname, ng, round(rms, 4), " ".join(f"{c:.1f}" for c in xs)])
            px = D.classify(a, (x0 + 2, x1 - 2, y0 + 2, y1 - 2), legend)
            for name, p in px.items():
                r = D.read_series(p, xc, yc, times, WIN)
                rw = D.read_series(p, xc, yc, times, WIN_WIDE)
                for (T, med, q1, q3, n), (_, medw, q1w, q3w, nw) in zip(r, rw):
                    if n >= NMIN:
                        rows_out.append([rowname, colname, name, T, round(med, 3), round(q1, 3), round(q3, 3), n, WIN, ""])
                    elif nw >= NMIN:
                        rows_out.append([rowname, colname, name, T, round(medw, 3), round(q1w, 3), round(q3w, 3), nw, WIN_WIDE, "wide window"])
                    else:
                        rows_out.append([rowname, colname, name, T, "", "", "", nw, WIN_WIDE, "hidden by other series"])
    return rows_out


def findings(W) -> str:
    def g(q, cond, ser):
        for r in W:
            if r[0] == q and r[1].startswith(cond) and r[2] == ser and r[5] != "":
                return float(r[5])
        return float("nan")
    c11 = "Tj 115 degC, 1.10 V"
    w = {d: g("fig105 worst edge", c11, d) for d in ("0.25", "0.50", "0.75", "1.00")}
    m = {d: g("fig105 mean edge", c11, d) for d in ("0.25", "0.50", "0.75", "1.00")}
    k = {d: g("fig105 edge asymmetry worst/mean", c11, d) for d in ("0.00", "0.25", "0.50", "0.75", "1.00")}
    ro = {d: g("fig99 RO mean", "Tj 90 degC, 1.1 V", d) for d in ("0.50", "0.75")}
    f50 = [g("fig103 frequency", f"Tj {t} degC", "50e6") for t in ("-30", "55", "90", "115")]
    f800 = [g("fig103 frequency", f"Tj {t} degC", "800e6") for t in ("90", "115")]
    return "\n".join([
        f"1. Near use conditions (1.1 V) the RO mean drift barely depends on the duty: at 90 degC the 50 % and 75 % "
        f"duty ROs drift {ro['0.50']:.2f} and {ro['0.75']:.2f} times the larger static (DC0/DC1) drift (Fig. 99).",
        f"2. Per edge (Fig. 105, 1.1 V, 115 degC) the worst edge under 25/50/75 % duty drifts "
        f"{w['0.25']:.2f}/{w['0.50']:.2f}/{w['0.75']:.2f} of the worst DC edge (DC1: {w['1.00']:.2f}); the mean of "
        f"the two edges drifts {m['0.25']:.2f}/{m['0.50']:.2f}/{m['0.75']:.2f} of the DC mean.",
        f"3. What changes with the duty is the edge asymmetry (worst/mean, i.e. kappa): DC0 {k['0.00']:.2f}, "
        f"25 % {k['0.25']:.2f}, 50 % {k['0.50']:.2f}, 75 % {k['0.75']:.2f}, DC1 {k['1.00']:.2f}. The DC0 value "
        f"reproduces the kappa = 1.56 of params/path_mapping_factors.yaml (same figure, independent reading).",
        f"4. Stress frequency (Fig. 103, 1.5 V): 50 MHz drifts {min(f50):.2f}-{max(f50):.2f} times the 25 Hz drift at "
        f"-30..115 degC, i.e. no reduction; only 400-800 MHz reduce it at 90-115 degC (800 MHz: "
        f"{f800[0]:.2f}, {f800[1]:.2f}), and at -30 degC high frequency increases it (HCI).",
        "5. Consequence for the activity model: under switching stress the drift of a path element is close to the "
        "static drift; the reduction is in kappa, not in g. Relative to the static worst edge the 28 nm weight is "
        f"about {min(w['0.25'], w['0.50'], w['0.75']):.2f}-{max(w['0.25'], w['0.50'], w['0.75']):.2f}, far from WP224's 0.1 "
        "and from Sobas' 1/3 (16 nm). The weight model must act on kappa (study S15).",
    ])


def main() -> int:
    st = Study("S13", "coutet_dynamic_stress", "28 nm dynamic-stress data from the Coutet 2020 thesis (Figs. 99, 103, 105)",
               "What do Coutet's measured ring-oscillator data at 28 nm (Artix-7) give for the drift under duty-cycled "
               "and high-frequency stress relative to static stress, per edge and for the RO mean, and which of our "
               "dynamic-stress weight models (WP224 0.1, Sobas 1/3, Naouss 2026) do they support?")
    st.use(PDF, source="J. Coutet, PhD thesis, Univ. Bordeaux 2020 (tel-03352879): Fig. 99 p. 142, Fig. 103 p. 145, "
                       "Fig. 105 p. 147 (printed page numbers), section 3.3.2")
    st.use(HERE / "digitise.py", HERE / "s13_coutet_dynamic.py")
    calib = []
    with tempfile.TemporaryDirectory() as td:
        imgs = extract_images(Path(td))
        f99 = digitise("fig99", imgs["fig99"], calib)
        f105 = digitise("fig105", imgs["fig105"], calib)
        f103 = digitise("fig103", imgs["fig103"], calib, times=TIMES + [16000])
    H = ["row", "col", "series", "t_h", "median", "q1", "q3", "pixels", "window_h", "note"]
    st.write_csv("fig99_duty.csv", ["Tj_C", "VCCINT_V", "duty", "t_h", "drift_pct", "q1", "q3", "pixels", "window_h", "note"], f99)
    st.write_csv("fig105_edges.csv", ["VCCINT_V", "edge", "duty", "t_h", "drift_ps", "q1", "q3", "pixels", "window_h", "note"], f105)
    st.write_csv("fig103_frequency.csv", ["Tj_C", "VCCINT_V", "f_stress_Hz", "t_h", "drift_pct", "q1", "q3", "pixels", "window_h", "note"], f103)
    st.write_csv("calibration.csv", ["figure", "row", "col", "gridlines_used", "gridline_fit_rms", "x_label_centres_px"], calib)

    def val(rows, a, b, s, T=12000):
        for r in rows:
            if r[0] == a and r[1] == b and r[2] == s and r[3] == T and r[4] != "":
                return float(r[4])
        return np.nan

    W = []
    # RO level, Fig. 99: |drift(duty)| / max(|DC0|, |DC1|)
    for T_ in ("90", "115"):
        for V in ("1.1", "1.3", "1.5"):
            d = {s: abs(val(f99, T_, V, s)) for s in FIGS["fig99"]["names"]}
            ref_ok = d["0.00"] == d["0.00"] and d["1.00"] == d["1.00"]
            ref = max(d["0.00"], d["1.00"]) if ref_ok else np.nan
            for s in ("0.25", "0.50", "0.75"):
                ok = ref_ok and d[s] == d[s]
                W.append(["fig99 RO mean", f"Tj {T_} degC, {V} V, 25 Hz", s, round(d[s], 3) if d[s] == d[s] else "",
                          round(ref, 3) if ref_ok else "", round(d[s] / ref, 3) if ok else "",
                          "RO drift / larger of DC0, DC1" if ok else "not computed: a series is hidden under the others"])
    # per edge, Fig. 105 (115 degC)
    for V in ("1.10", "1.50"):
        e = {s: (val(f105, V, "rise", s), val(f105, V, "fall", s)) for s in FIGS["fig105"]["names"]}
        worst_dc = max(max(e["0.00"]), max(e["1.00"]))
        mean_dc = max(np.mean(e["0.00"]), np.mean(e["1.00"]))
        for s in FIGS["fig105"]["names"]:
            r_, f_ = e[s]
            worst, mean = max(r_, f_), (r_ + f_) / 2
            W.append(["fig105 worst edge", f"Tj 115 degC, {V} V, 25 Hz", s, round(worst, 2), round(worst_dc, 2), round(worst / worst_dc, 3),
                      f"rise {r_:.2f} ps, fall {f_:.2f} ps"])
            W.append(["fig105 mean edge", f"Tj 115 degC, {V} V, 25 Hz", s, round(mean, 2), round(mean_dc, 2), round(mean / mean_dc, 3), ""])
            W.append(["fig105 edge asymmetry worst/mean", f"Tj 115 degC, {V} V, 25 Hz", s, round(worst, 2), round(mean, 2),
                      round(worst / mean, 3) if mean > 0 else "", "kappa of this duty"])
    # frequency, Fig. 103 (1.5 V, 50 % duty for AC)
    for T_ in ("-30", "55", "90", "115"):
        ref = abs(val(f103, T_, "1.5", "25"))
        for s in ("50e6", "400e6", "800e6"):
            v = abs(val(f103, T_, "1.5", s))
            W.append(["fig103 frequency", f"Tj {T_} degC, 1.5 V, 50 % duty", s, round(v, 3), round(ref, 3), round(v / ref, 3),
                      "RO drift / RO drift at 25 Hz"])
    st.write_csv("weights.csv", ["quantity", "condition", "series", "value", "reference", "ratio", "note"], W)

    def tab(rows, filt):
        return "\n".join(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} |" for r in rows if filt(r))

    cal_max = max(c[4] for c in calib)
    md = f"""
## Method
The three figures are the original raster images embedded in the thesis PDF (about 1040 x 730 px),
extracted with `pdfimages` without resampling. `scripts/digitise.py` calibrates each panel from the image:
the dotted horizontal gridlines are detected and fitted against the printed gridline values (largest RMS
residual of all panels: {cal_max:.3f} in axis units, see `calibration.csv`); the x axis is fitted to the
centres of the printed time labels (the last label is excluded because the plotting tool moves it to fit
the panel). Each saturated pixel is assigned to the nearest legend colour (colours read from the legend
markers). The value at a time T is the median of the series' pixels within +-{WIN} h ({WIN_WIDE} h if fewer
than {NMIN} pixels); `q1`/`q3` give the spread of the marker pixels. Values marked "hidden" are covered by
later-drawn series (the curves overlap there; they are not missing data in the thesis).

Uncertainty of a reading: gridline fit residual plus marker spread; typically +-0.05 % (Figs. 99, 103) and
+-0.5 ps (Fig. 105). Each curve is the mean of 8-16 ROs on 2-4 DUTs (thesis captions); device spread is
not visible in these mean figures.

Conditions (thesis section 3.3.2): Artix-7 28 nm (thesis DUT XC7A15T per Coutet MR 2023), 9-stage buffer RO,
stress signal 25 Hz with duty 0-100 % (Figs. 99, 105) or 50 % duty at 25 Hz-800 MHz (Fig. 103); the nominal
core voltage of the part is 1.0 V, so 1.1 V is +10 %, 1.5 V is +50 %.

## Results at 12,000 h

RO mean frequency drift relative to the larger of DC0/DC1 (Fig. 99):

| quantity | condition | duty | drift % | ref % | ratio | note |
|---|---|---|---|---|---|---|
{tab(W, lambda r: r[0] == 'fig99 RO mean')}

Per-stage edge drift (Fig. 105, 115 degC):

| quantity | condition | duty | value ps | ref ps | ratio | note |
|---|---|---|---|---|---|---|
{tab(W, lambda r: r[0].startswith('fig105'))}

Stress frequency (Fig. 103, 1.5 V):

| quantity | condition | f | drift % | 25 Hz % | ratio | note |
|---|---|---|---|---|---|---|
{tab(W, lambda r: r[0] == 'fig103 frequency')}

## Findings
{findings(W)}

## Limitations
- Per-edge data (Fig. 105) exist only at 115 degC and at 1.1 / 1.5 V; Fig. 103 (frequency) only at 1.5 V.
  The 1.1 V rows are the closest to use conditions (+10 % over the 1.0 V nominal).
- The stress is a 25 Hz square wave on a 9-stage buffer RO; a design net toggles irregularly at MHz rates.
  Fig. 103 shows no reduction from 25 Hz to 50 MHz at any temperature, so the 25 Hz duty data are taken
  to represent the duty dependence at our toggle rates (5-16 MHz on the path nets of run 6).
- Curves are means over 8-16 ROs; device spread and the measurement read-out delay are not visible here.
- Where series overlap, the covered series cannot be read ("hidden"); no value is interpolated.
- DUT: XC7A15T (Coutet MR 2023), the same 28 nm process as our XC7A35T.
"""
    st.cite("This study's digitiser: scripts/digitise.py")
    report = st.finish(md)
    print(report.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
