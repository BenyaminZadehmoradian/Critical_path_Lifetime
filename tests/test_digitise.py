"""scripts/digitise.py on a synthetic figure with known values (study S13)."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def test_digitise_synthetic(tmp_path):
    mpl = pytest.importorskip("matplotlib")
    mpl.use("Agg")
    import matplotlib.pyplot as plt
    import digitise as D

    t = np.linspace(0, 12000, 400)
    truth = {"a": -2.0 * (t / 12000) ** 0.25, "b": -5.0 * (t / 12000) ** 0.3}
    cols = {"a": (31, 119, 180), "b": (214, 39, 40)}
    fig = plt.figure(figsize=(6, 4), dpi=150)
    ax = fig.add_axes([0.15, 0.15, 0.8, 0.8])
    for k, y in truth.items():
        ax.scatter(t, y, s=4, color=np.array(cols[k]) / 255)
    ax.set_ylim(-6.3, 0.3)
    ax.set_xlim(-500, 12500)
    ax.set_yticks(range(0, -7, -1))
    ax.set_xticks([0, 4000, 8000, 12000])
    ax.yaxis.grid(True, color=(0.8, 0.8, 0.8), linestyle=":")
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    f = tmp_path / "fig.png"
    fig.savefig(f)
    a = D.load(f)
    H, W = a.shape[:2]
    x0, x1, y0, y1 = int(0.15 * W) + 3, int(0.95 * W) - 3, int(0.05 * H), int(0.85 * H)
    g = D.gridline_rows(a, x0, x1, y0 - 5, y1 + 5)
    yc, rms, n = D.fit_y(g, list(range(0, -7, -1)))
    assert n >= 5 and rms < 0.03
    lc = D.label_centres(a, x0 - 20, x1 + 20, y1 + 2, H - 5)
    xc = D.fit_x(lc[:3], [0, 4000, 8000])
    px = D.classify(a, (x0, x1, y0, y1), cols)
    for k in truth:
        (T, med, *_rest) = D.read_series(px[k], xc, yc, [6000], 300)[0]
        exact = truth[k][np.argmin(abs(t - 6000))]
        assert abs(med - exact) < 0.08, (k, med, exact)
