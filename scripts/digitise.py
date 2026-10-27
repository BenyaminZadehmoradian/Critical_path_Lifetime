"""Pixel digitiser for the raster figures of the Coutet 2020 thesis (study S13).

The figures are the original embedded raster images (extracted with `pdfimages -png`, no resampling).
Calibration is taken from the image itself, not by eye:
  * y: the dotted horizontal gridlines are detected (rows with many light-grey pixels); their
    positions are fitted with a straight line against the gridline values printed on the axis
    (given per figure in the configuration, e.g. 0 %, -1 %, ... -9 %);
  * x: the centres of the printed tick labels (0, 4000, 8000 h) are found as clusters of dark pixels
    below each panel and fitted with a straight line (the last label is not used because the plotting
    tool shifts it to fit the panel edge);
  * series: every saturated pixel inside a panel is assigned to the nearest legend colour in
    chromaticity (r, g, b)/(r+g+b); pixels farther than a threshold from every legend colour are dropped.
At a requested time T the value of a series is the median of its pixels within +-W hours of T, with the
inter-quartile range and the pixel count as reading uncertainty. Overlapping markers hide each other:
a small pixel count means the series is mostly covered by a later-drawn series at that time.
"""
from __future__ import annotations

import numpy as np
from PIL import Image


def load(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(float)


def gridline_rows(a, x0, x1, y0, y1, min_frac=0.2):
    lum = a.mean(2)
    grey = np.ptp(a, axis=2) < 10
    rows = []
    for y in range(y0, y1):
        seg = grey[y, x0:x1] & (lum[y, x0:x1] > 150) & (lum[y, x0:x1] < 235)
        if seg.sum() > min_frac * (x1 - x0):
            rows.append(y)
    # merge adjacent rows
    out, cur = [], []
    for y in rows:
        if cur and y - cur[-1] > 1:
            out.append(np.mean(cur)); cur = []
        cur.append(y)
    if cur:
        out.append(np.mean(cur))
    return out


def fit_y(rows, values, spacing_guess=None, anchor="bottom"):
    """Assign detected gridline rows to the known gridline values (equally spaced, top = first value)
    and fit pixel row -> value. Rows hidden by data are simply missing. anchor: which detected
    gridline is certainly visible ('bottom' = last value, 'top' = first value)."""
    rows = sorted(rows)
    vals = np.array(values, float)
    step = np.median(np.diff(rows)) if spacing_guess is None else spacing_guess
    top = rows[-1] - (len(vals) - 1) * step if anchor == "bottom" else rows[0]
    idx = np.rint((np.array(rows) - top) / step).astype(int)
    ok = (idx >= 0) & (idx < len(vals))
    A = np.vstack([np.array(rows)[ok], np.ones(ok.sum())]).T
    coef, res, *_ = np.linalg.lstsq(A, vals[idx[ok]], rcond=None)
    pred = A @ coef
    rms = float(np.sqrt(np.mean((pred - vals[idx[ok]]) ** 2)))
    return coef, rms, int(ok.sum())


def label_centres(a, x0, x1, y0, y1, gap=8):
    lum = a.mean(2)
    cols = [x for x in range(x0, x1) if (lum[y0:y1, x] < 150).any()]
    groups, cur = [], []
    for x in cols:
        if cur and x - cur[-1] > gap:
            groups.append(cur); cur = []
        cur.append(x)
    if cur:
        groups.append(cur)
    return [(g[0] + g[-1]) / 2 for g in groups]


def fit_x(centres, values):
    A = np.vstack([centres, np.ones(len(centres))]).T
    coef, *_ = np.linalg.lstsq(A, np.array(values, float), rcond=None)
    return coef


def chroma(c):
    c = np.asarray(c, float)
    return c / np.maximum(c.sum(-1, keepdims=True), 1)


def classify(a, box, legend, max_dist=0.06, min_ptp=25):
    x0, x1, y0, y1 = box
    sub = a[y0:y1, x0:x1]
    sat = np.ptp(sub, axis=2) > min_ptp
    ch = chroma(sub)
    lc = chroma(np.array(list(legend.values())))
    d = np.linalg.norm(ch[:, :, None, :] - lc[None, None, :, :], axis=3)
    k = d.argmin(2)
    good = sat & (d.min(2) < max_dist)
    ys, xs = np.nonzero(good)
    names = list(legend)
    return {n: (xs[k[ys, xs] == i] + x0, ys[k[ys, xs] == i] + y0) for i, n in enumerate(names)}


def read_series(px, xcoef, ycoef, times, win):
    xs, ys = px
    t = xcoef[0] * xs + xcoef[1]
    v = ycoef[0] * ys + ycoef[1]
    out = []
    for T in times:
        m = np.abs(t - T) <= win
        if m.sum() == 0:
            out.append((T, np.nan, np.nan, np.nan, 0))
            continue
        q1, med, q3 = np.percentile(v[m], [25, 50, 75])
        out.append((T, float(med), float(q1), float(q3), int(m.sum())))
    return out


def legend_colours(a, x0, x1, y0, y1, names, min_ptp=25):
    """Colours of the legend markers, top to bottom, assigned to `names` in order."""
    sub = a[y0:y1, x0:x1]
    sat = np.ptp(sub, axis=2) > min_ptp
    rows = np.nonzero(sat.any(1))[0]
    blobs, cur = [], []
    for r in rows:
        if cur and r - cur[-1] > 2:
            blobs.append(cur); cur = []
        cur.append(r)
    if cur:
        blobs.append(cur)
    blobs = [b for b in blobs if len(b) >= 6]
    if len(blobs) != len(names):
        raise ValueError(f"found {len(blobs)} legend markers, expected {len(names)}")
    out = {}
    for n, b in zip(names, blobs):
        mid = b[len(b) // 2]
        px = sub[b[len(b) // 4]:b[3 * len(b) // 4] + 1][sat[b[len(b) // 4]:b[3 * len(b) // 4] + 1]]
        out[n] = tuple(px.mean(0))
    return out
