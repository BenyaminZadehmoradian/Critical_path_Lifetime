"""Study S18: uncertainty budget of the end-of-life margin (Monte Carlo + Sobol indices).

    python3 scripts/s18_uncertainty_budget.py <runs folder> <study_registry.csv> <PLAN_*.md> [N]

For every design-condition of S15 the per-path sums of model v2 are formed once (logic-weighted and
routing-weighted delay, with the duty and frequency factors applied), then the margin
    M = (WNS - min_i (slack_i - c (S_L,i + r S_R,i))) / period,   c = s_data g(V, t) / (1 - f_RO (1 - r))
is sampled over the uncertain inputs. Ranges come from the studies (every range is cited in INPUTS); the
distributions inside the ranges are uniform (log-uniform for factors), which is an assumption of this study.
Sobol first-order (Saltelli 2010) and total (Jansen 1999) indices are estimated with N base samples
(N (k + 2) model evaluations per design-condition).
"""
from __future__ import annotations

import csv
import math
import statistics as stt
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))
import s15_element_model_v2 as M  # noqa: E402
from fpga_aging.constants import KB_EV_PER_K  # noqa: E402
from fpga_aging.params import load_device  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

A, AG, R = M.A, M.AG, M.R
HY = 8760.0
TJ = 100.0 + 273.15
S14 = ROOT / "studies" / "S14_usp_parameters"

# name: (low, high, kind, source)
INPUTS = {
    "7s": {
        "s_data": (0.542, 2.618, "log", "S16 summary.csv: external 28 nm datasets / Coutet model (all except Cook)"),
        "V": (1.00, 1.05, "lin", "AMD DS181 Table 2: VCCINT 1.00 V nominal, 1.05 V maximum (-1 grade)"),
        "years": (10.0, 20.0, "lin", "S17: AMD WP517 10 y to the paper's 20 y"),
        "f_RO": (0.26, 0.35, "lin", "analyze_aged.py docstring: pin-corrected Coutet packing, run 5, xc7a 0.26-0.35"),
        "r": (0.4737, 0.6667, "lin", "params/path_mapping_factors.yaml routing_to_lut_ratio.range_used (Sobas 2023 p. 143, Stott 2010 via Sobas p. 52)"),
        "w_duty": (0.0, 1.0, "lin", "S15: duty table 1.10 V (0) to 1.50 V (1), Coutet Fig. 105 via S13"),
        "w_freq": (0.0, 1.0, "lin", "S15: frequency factor off (0) to on (1), Coutet Fig. 103 via S13"),
    },
    "usp": {
        "s_data": (0.882, 1.494, "log", "S14 drift.csv at 0.876 V: ESREF 2025 HT long / thesis to HT short / thesis"),
        "V": (0.850, 0.876, "lin", "DS925 v1.30 Table 2: VCCINT 0.850 V typical, 0.876 V maximum (-1I)"),
        "years": (10.0, 20.0, "lin", "S17: AMD WP517 10 y to the paper's 20 y"),
        "f_RO": (0.61, 0.64, "lin", "S14: thesis Fig. 3.27 (L1 B 0.61, L2 XB 0.64)"),
        "r": (0.4737, 0.6667, "lin", "params/path_mapping_factors.yaml routing_to_lut_ratio.range_used (Sobas 2023 p. 143, Stott 2010 via Sobas p. 52)"),
        "kappa": (2.41, 3.25, "lin", "S14 kappa.csv: measured 16 nm kappa 2000-4000 h; scales the duty factor D"),
    },
}


def path_sums(els, sps, rts, bp, fam, dfun, ffun):
    SL = SR = 0.0
    for i, e in enumerate(els):
        d = e["delay"]
        if e["kind"] == "net":
            nxt = els[i + 1] if i + 1 < len(els) else None
            pin = 0.0
            if fam == "7s" and nxt and nxt["kind"] == "cell" and nxt["ref"].startswith("LUT"):
                pin = min(AG.PIN_7S_SLOW.get(bp.get(nxt.get("in_pin") or "", "?"), 0.0), d)
            k = A._norm(e["net"])
            w = dfun(sps.get(k)) * ffun(rts.get(k), sps.get(k))
            SL += w * pin
            SR += w * (d - pin)
        else:
            nxt = next((x for x in els[i + 1:] if x["kind"] == "net"), None)
            k = A._norm(nxt["net"]) if nxt else None
            v, f = (sps.get(k), rts.get(k)) if k else (None, None)
            SL += dfun(v) * ffun(f, v) * d
    return SL, SR


def collect(runs, sel):
    x28, y28 = M.duty28(M.P["f28"]["duty_table"]["condition"])
    x28b, y28b = M.duty28(M.P["f28"]["duty_table_alt"]["condition"])
    x16, y16, _ = M.duty16()
    d28, _ = M.make_dfun(x28, y28)
    d28b, _ = M.make_dfun(x28b, y28b)
    d16, d16max = M.make_dfun(x16, y16)
    one = lambda f, v: 1.0
    var = {"7s": {"00": (d28, one), "01": (d28, M.ffac28), "10": (d28b, one), "11": (d28b, M.ffac28)},
           "usp": {"00": (d16, one)}}
    out = []
    for run in runs:
        sp, rate, belpin, slack, part, period, _ = M.load_run(run)
        for f in sorted((run / "reports").glob("des_*_Slow.txt")):
            d = f.name[len("des_"):-len("_Slow.txt")]
            if d not in part or (sel[run] is not None and d.split(".")[0] not in sel[run]):
                continue
            fam = AG.family(part[d])
            sl, S = [], defaultdict(list)
            for idx, txt in R.split_reports(f.read_text(encoding="utf-8")):
                if (d, idx) not in slack:
                    continue
                els = AG.elements(txt)
                if not els:
                    continue
                sps, rts = sp.get((d, idx), {}), rate.get((d, idx), {})
                bp = {k[2]: v for k, v in belpin.items() if k[0] == d and k[1] == idx}
                sl.append(slack[(d, idx)])
                for key, (df, ff) in var[fam].items():
                    S[key].append(path_sums(els, sps, rts, bp, fam, df, ff))
            if sl:
                out.append(dict(run=run.name, design=d, fam=fam, period=period[d], slack=np.array(sl),
                                S={k: np.array(v) for k, v in S.items()}, d16max=d16max))
    return out


def g_of(fam, V, years):
    """Delay drift of the DC0/DC1 envelope at 100 degC, vectorised over V and years."""
    dev = load_device("artix7" if fam == "7s" else "zynq_usp")
    t = years * HY
    best = None
    for k in ("DC0_exp", "DC1_exp"):
        m = dev.bti[k]
        f = np.abs(m.A * np.exp(m.gamma_per_V * V) * math.exp(-m.Ea_eV / (KB_EV_PER_K * TJ)) * t ** m.n) / 100.0
        best = f if best is None else np.maximum(best, f)
    return 1.0 / (1.0 - best) - 1.0


def sample(fam, X):
    names = list(INPUTS[fam])
    cols = {}
    for j, n in enumerate(names):
        lo, hi, kind, _ = INPUTS[fam][n]
        u = X[:, j]
        cols[n] = np.exp(math.log(lo) + u * (math.log(hi) - math.log(lo))) if kind == "log" else lo + u * (hi - lo)
    return cols


def margin(dc, c):
    fam = dc["fam"]
    g = g_of(fam, c["V"], c["years"])
    coef = c["s_data"] * g / (1.0 - c["f_RO"] * (1.0 - c["r"]))
    S = dc["S"]
    if fam == "7s":
        wd, wf = c["w_duty"][:, None], c["w_freq"][:, None]
        SL = ((1 - wd) * (1 - wf) * S["00"][:, 0] + (1 - wd) * wf * S["01"][:, 0] + wd * (1 - wf) * S["10"][:, 0] + wd * wf * S["11"][:, 0])
        SR = ((1 - wd) * (1 - wf) * S["00"][:, 1] + (1 - wd) * wf * S["01"][:, 1] + wd * (1 - wf) * S["10"][:, 1] + wd * wf * S["11"][:, 1])
    else:
        sc = (c["kappa"] / dc["d16max"])[:, None]
        SL, SR = sc * S["00"][:, 0][None, :], sc * S["00"][:, 1][None, :]
    age = coef[:, None] * (SL + c["r"][:, None] * SR)
    wns = dc["slack"].min()
    return (wns - (dc["slack"][None, :] - age).min(axis=1)) / dc["period"]


def sobol(dc, N, rng):
    fam = dc["fam"]
    k = len(INPUTS[fam])
    Am, Bm = rng.random((N, k)), rng.random((N, k))
    fA, fB = margin(dc, sample(fam, Am)), margin(dc, sample(fam, Bm))
    var = np.var(np.r_[fA, fB])
    S1, ST = [], []
    for j in range(k):
        ABj = Am.copy()
        ABj[:, j] = Bm[:, j]
        fAB = margin(dc, sample(fam, ABj))
        S1.append(float(np.mean(fB * (fAB - fA)) / var))              # Saltelli 2010
        ST.append(float(0.5 * np.mean((fA - fAB) ** 2) / var))          # Jansen 1999
    return np.r_[fA, fB], S1, ST


def main(argv=None) -> int:
    argv = argv or sys.argv
    base = Path(argv[1])
    N = int(argv[4]) if len(argv) > 4 else 4096
    st = Study("S18", "uncertainty_budget", "Uncertainty budget of the end-of-life margin (Monte Carlo + Sobol)",
               "Over the sourced ranges of the uncertain inputs, what is the band of the activity-aware end-of-life margin "
               "of every design-condition, and which input dominates its variance?")
    sel = M.select_runs(base, Path(argv[2]), Path(argv[3]))
    st.use(Path(argv[2]), Path(argv[3]), Path(__file__), HERE / "s15_element_model_v2.py",
           ROOT / "params" / "element_model_v2.yaml", ROOT / "studies" / "S16_interdataset_28nm" / "summary.csv",
           S14 / "drift.csv", S14 / "kappa.csv", ROOT / "studies" / "S17_horizon_profiles" / "profiles.csv")
    st.use(ROOT / "params" / "path_mapping_factors.yaml")
    st.cite("Saltelli et al., Comput. Phys. Commun. 181 (2010) 259-270 (first-order estimator); Jansen, Comput. Phys. Commun. 117 (1999) 35-43 (total-effect estimator)")
    runs = sorted(sel)
    for run in runs:
        st.use(run / "net_activity.csv", run / "design_paths.csv")
    dcs = collect(runs, sel)
    # check: at the S15 constants the closed form reproduces the S15 v2_activity margins
    s15 = {(r["run"], r["design"]): float(r["margin_v2_activity"]) for r in csv.DictReader(open(ROOT / "studies" / "S15_element_model_v2" / "margins.csv", encoding="utf-8"))}
    chk = []
    for dc in dcs:
        f = dc["fam"]
        c = {"s_data": np.array([1.0]), "V": np.array([1.05 if f == "7s" else 0.876]), "years": np.array([20 * 8766 / HY]),
             "f_RO": np.array([M.P["f28" if f == "7s" else "f16"]["f_RO"]]), "r": np.array([M.P["f28" if f == "7s" else "f16"]["r"]])}
        if f == "7s":
            c.update(w_duty=np.array([0.0]), w_freq=np.array([1.0]))
        else:
            c["kappa"] = np.array([dc["d16max"]])
        m = float(margin(dc, c)[0])
        ref = s15[(dc["run"], dc["design"])]
        chk.append([dc["run"], dc["design"], f, round(100 * ref, 4), round(100 * m, 4), round(m / ref, 4) if ref else ""])
    st.write_csv("check_vs_s15.csv", ["run", "design", "family", "s15_v2_activity_pct", "s18_closed_form_pct", "ratio"], chk)
    chk_dev = max(abs(r[5] - 1) for r in chk if r[5] != "")
    rng = np.random.default_rng(20261027)
    rows, idx = [], []
    for dc in dcs:
        y, S1, ST = sobol(dc, N, rng)
        q = np.percentile(100 * y, [5, 50, 95])
        rows.append([dc["run"], dc["design"], dc["fam"], len(dc["slack"]), round(q[0], 3), round(q[1], 3), round(q[2], 3),
                     round(float(np.min(100 * y)), 3), round(float(np.max(100 * y)), 3)])
        for n, s1, stt_ in zip(INPUTS[dc["fam"]], S1, ST):
            idx.append([dc["run"], dc["design"], dc["fam"], n, round(s1, 4), round(stt_, 4)])
        print(dc["run"], dc["design"], [round(x, 2) for x in q], flush=True)
    st.write_csv("margin_bands.csv", ["run", "design", "family", "paths", "p5_pct", "p50_pct", "p95_pct", "min_pct", "max_pct"], rows)
    st.write_csv("sobol_indices.csv", ["run", "design", "family", "input", "S1", "ST"], idx)
    st.write_csv("inputs.csv", ["family", "input", "low", "high", "distribution", "source"],
                 [[f, n, lo, hi, "log-uniform" if kd == "log" else "uniform", src] for f, d in INPUTS.items() for n, (lo, hi, kd, src) in d.items()])
    agg = []
    for f in INPUTS:
        for n in INPUTS[f]:
            s1 = [r[4] for r in idx if r[2] == f and r[3] == n]
            stv = [r[5] for r in idx if r[2] == f and r[3] == n]
            if s1:
                agg.append([f, n, len(s1), round(stt.median(s1), 3), round(stt.median(stv), 3), round(max(stv), 3)])
    st.write_csv("sobol_summary.csv", ["family", "input", "n", "median_S1", "median_ST", "max_ST"], agg)
    band = []
    for f in INPUTS:
        rs = [r for r in rows if r[2] == f]
        if rs:
            band.append([f, len(rs), round(stt.median([r[4] for r in rs]), 3), round(stt.median([r[5] for r in rs]), 3),
                         round(stt.median([r[6] for r in rs]), 3), round(max(r[6] for r in rs), 3)])
    st.write_csv("band_summary.csv", ["family", "n", "median_p5_pct", "median_p50_pct", "median_p95_pct", "max_p95_pct"], band)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rr)
    inp = [[f, n, lo, hi, "log-uniform" if kd == "log" else "uniform", src] for f, d in INPUTS.items() for n, (lo, hi, kd, src) in d.items()]
    top = {f: max((a for a in agg if a[0] == f), key=lambda a: a[4]) for f in INPUTS if any(a[0] == f for a in agg)}
    rep = f"""
## Method
Per design-condition (the {len(dcs)} of S15) the per-path sums S_L (logic, incl. the 7 series LUT pin delay) and
S_R (routing) of model v2 are formed once; the margin is then a closed function of the inputs (module docstring).
Inputs and ranges (inputs.csv):

{md(["family", "input", "low", "high", "distribution", "source"], inp)}

Monte Carlo with N = {N} base samples (seed 20261027); Sobol indices: first order (Saltelli 2010),
total (Jansen 1999), each design-condition separately ({N * (len(INPUTS['7s']) + 2)} / {N * (len(INPUTS['usp']) + 2)} evaluations for 28 / 16 nm).

## Results
Check: at the S15 constants the closed form reproduces the S15 v2_activity margin of every design-condition
within a factor {1 + chk_dev:.4f} (check_vs_s15.csv; the g of 28 nm differs by the 1.05 V / 8766 h-per-year evaluation).

Margin band (band_summary.csv, % of the period; medians over the design-conditions):

{md(["family", "n", "median P5", "median P50", "median P95", "largest P95"], band)}

Sobol indices (sobol_summary.csv, medians over the design-conditions):

{md(["family", "input", "n", "median S1", "median ST", "largest ST"], agg)}

## Findings
1. 28 nm: the 90 % band of the margin is {band[0][2]:.2f}-{band[0][4]:.2f} % of the period (medians); the largest P95 of any
   design-condition is {band[0][5]:.2f} %. The dominant input is {top['7s'][1]} (median total index {top['7s'][4]:.2f}).
2. 16 nm: {band[1][2]:.2f}-{band[1][4]:.2f} % (largest P95 {band[1][5]:.2f} %); dominant input {top['usp'][1]} (median total index {top['usp'][4]:.2f}).
3. Inputs with total index below 0.05 can be fixed at any value of their range without changing the result.

## Limitations
- Uniform / log-uniform distributions inside the ranges are assumptions; the ranges are sourced.
- The per-path sums use the S15 element model (worst edge per element; cell stress from the output net).
- The 28 nm duty-table and frequency choices are mixed linearly between the two tables (an interpolation of a
  discrete choice).
- Temperature is fixed at 100 degC (the design condition), not sampled.
"""
    st.finish(rep, command=f"s18_uncertainty_budget.py <runs> <registry> <plan> {N}")
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
