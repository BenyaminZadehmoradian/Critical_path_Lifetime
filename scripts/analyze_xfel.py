"""Recompute the European XFEL field-ageing numbers from the raw ring-oscillator data.

Data: Lanzieri et al., figshare 10.6084/m9.figshare.29950100.v1 (two shutdown campaigns) and
10.6084/m9.figshare.29949176.v1 (continuous monitoring), CC BY 4.0, fetched by
scripts/fetch_external.sh into external/data/. Devices: XC6VLX130T (40 nm), in operation
since 2017 (arXiv:2407.06643 p.5).

Numbers checked against the papers (docs/VERIFICATION.md rows "Shutdown pair" and
"Continuous"):
  * shutdown pair, winter 2023 -> summer 2024: paper -0.0496 % (arXiv:2412.15720 p.4, Fig. 4)
  * continuous, first vs last 30 days of ~280 days: paper -0.064 % (arXiv:2412.15720 p.6);
    the paper extracts the trend with an EWMA (30-day half-life) before comparing, which is
    not reproduced here (plain medians), so only agreement in magnitude is expected.

The counts are taken over a fixed gate time, so relative count change = relative frequency
change. Per RO the median of its samples is used; the reported statistic is the median over
ROs (and over devices of their per-device medians).

Usage: python3 scripts/analyze_xfel.py [external/data]   (needs pandas + pyarrow)
"""
import sys
from pathlib import Path

import pandas as pd


def rel_change(a, b):
    j = pd.concat([a.rename("a"), b.rename("b")], axis=1).dropna()
    return (j.b / j.a - 1.0) * 100.0


def shutdown_pair(data):
    w = pd.read_parquet(data / "xfel_winter_shutdown_2023.parquet")
    s = pd.read_parquet(data / "xfel_summer_shutdown_2024.parquet")
    k = ["host", "device_number", "id_number"]
    r = rel_change(w.groupby(k).counts.median(), s.groupby(k).counts.median())
    dev = r.groupby(level=[0, 1]).median()
    rep = (w.groupby(k).counts.std() / w.groupby(k).counts.median() * 100.0).median()
    return {
        "ros": len(r), "devices": len(dev),
        "median_pct": r.median(), "mean_pct": r.mean(),
        "p5_pct": r.quantile(0.05), "p95_pct": r.quantile(0.95),
        "frac_ro_slower": (r < 0).mean(),
        "device_median_pct": dev.median(), "device_p5_pct": dev.quantile(0.05),
        "device_p95_pct": dev.quantile(0.95), "frac_dev_slower": (dev < 0).mean(),
        "repeat_sd_pct": rep,
    }


def continuous(data, window_days=30):
    d = pd.read_parquet(data / "xfel_continuous_2024.parquet")
    t0, t1 = d._time.min(), d._time.max()
    k = ["host", "device", "id_number"]
    w = pd.Timedelta(days=window_days)
    a = d[d._time < t0 + w].groupby(k).counts.median()
    b = d[d._time > t1 - w].groupby(k).counts.median()
    r = rel_change(a, b)
    return {
        "first": str(t0), "last": str(t1), "days": (t1 - t0).days,
        "devices": d.groupby(["host", "device"]).ngroups, "ros": len(r),
        "median_pct": r.median(), "mean_pct": r.mean(), "frac_ro_slower": (r < 0).mean(),
    }


def main(argv):
    data = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parents[1] / "external" / "data"
    sp = shutdown_pair(data)
    print("shutdown pair winter 2023 -> summer 2024 (paper: -0.0496 %)")
    for k, v in sp.items():
        print(f"  {k:20s} {v:.5f}" if isinstance(v, float) else f"  {k:20s} {v}")
    co = continuous(data)
    print("continuous, first vs last 30 days (paper: -0.064 %, EWMA trend)")
    for k, v in co.items():
        print(f"  {k:20s} {v:.5f}" if isinstance(v, float) else f"  {k:20s} {v}")


if __name__ == "__main__":
    main(sys.argv)
