"""Study S27: uncertainty budget v2 of the end-of-life margin (review 2026-10-28, SYNTHESIS R-1, R-2, R-5, R-7 and
the Monte Carlo remarks of R6/R9).

    python3 scripts/s27_budget_v2.py <folder with the run directories> [N]

Differences to S18:
  * one implementation per design (six designs), workloads random and idle (S22): run directories
    *_activity_wl_<part> (aes, picorv32, sha256) and *_activity_act6_<part> (sha512, chacha, blake2s);
  * margin reported against the period P and against the fresh critical delay P - WNS (S22, R-2);
  * 28 nm amplitude factor s from the distributions of S23 (distributions.csv), each run separately;
  * discrete choices sampled as choices (28 nm: duty table 1.10 V / 1.50 V, frequency factor off / on;
    16 nm: duty model RO-level (S15) / thesis per-resource (S24)), not blended;
  * 16 nm edge factor kappa from the lowest measured value 2.41 (S14) to the 20-year DC0 extrapolation of S24
    (kappa_growth.csv), applied to the RO-level duty model (anchored scaling as S15/S24);
  * N = 16384 base samples, centred estimators (Saltelli 2010 first order, Jansen 1999 total) with bootstrap
    95 % intervals (200 resamples of the base rows);
  * implementation factor (added 2026-10-31 after study S28): the margin of one implementation divided by the
    median over the implementations of the same design, sampled from the empirical distribution of S28
    impl_factors.csv (activity case, per part; 32 implementations at 28 nm, 30 at 16 nm). S28 measured it with
    the random workload only, so it multiplies the random-workload margins; for the idle workload it is 1;
  * population factor (90 % of devices) reported separately: 28 nm 1.31 (Coutet Table 29, n sigma), 16 nm 1.30
    (S24, Sobas thesis Table 4.5).
Element model: S15 model v2 (scripts/s15_element_model_v2.py), per-path sums as in S18 (28 nm incl. LUT pin split)
and S24 (16 nm per-resource curves).
"""
from __future__ import annotations

import csv
import json
import math
import statistics as stt
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import s15_element_model_v2 as M  # noqa: E402
import s18_uncertainty_budget as B18  # noqa: E402
import s24_usp_sensitivity as B24  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

A, AG, R = M.A, M.AG, M.R
RUNS = {"7s": ["20261022T120331Z_activity_wl_a35t", "20261025T095925Z_activity_act6_a35t"],
        "usp": ["20261022T120331Z_activity_wl_zu3eg", "20261025T105903Z_activity_act6_zu3eg"]}
WORKLOADS = ("random", "idle")
S23 = ROOT / "studies" / "S23_amplitude_28nm_v2" / "distributions.csv"
S24K = ROOT / "studies" / "S24_usp_sensitivity" / "kappa_growth.csv"
S28F = ROOT / "studies" / "S28_implementation_spread" / "impl_factors.csv"
PART = {"7s": "xc7a35tcpg236-1", "usp": "xczu3eg-sbva484-1-i"}


def impl_sampler(fam):
    """Inverse empirical CDF of S28 margin / design median (activity case) for the part of the family."""
    xs = np.sort([float(r["margin_over_design_median"]) for r in csv.DictReader(open(S28F, encoding="utf-8"))
                  if r["part"] == PART[fam] and r["case"] == "activity"])
    return (lambda u: xs[np.minimum((u * len(xs)).astype(int), len(xs) - 1)]), len(xs), float(xs[0]), float(xs[-1])


POP = {"7s": (1.31, "Coutet 2020 Table 29: sigma 0.8021, n 0.262 -> exp(1.2816 n sigma)"),
       "usp": (1.30, "S24 population_factor.csv: Sobas thesis Table 4.5 sigma 0.82, n 0.251")}


def kappa_20y_dc0():
    for r in csv.DictReader(open(S24K, encoding="utf-8")):
        if r["stress"] == "DC0" and abs(float(r["t_h"]) - 175320.0) < 1:
            return float(r["kappa_fixed_b"])
    raise RuntimeError("kappa_growth.csv: no DC0 row at 175320 h")


def amp_dists():
    out = {}
    for r in csv.DictReader(open(S23, encoding="utf-8")):
        out[r["name"]] = (r["type"], json.loads(r["parameters"]), r["source_rows"])
    return out


def amp_sampler(kind, p):
    if kind == "log-uniform":
        lo, hi = math.log(p["low"]), math.log(p["high"])
        return lambda u: np.exp(lo + u * (hi - lo))
    if kind == "lognormal":
        from statistics import NormalDist
        nd = NormalDist(p["mu_ln"], p["sigma_ln"])
        return lambda u: np.exp(np.array([nd.inv_cdf(min(max(x, 1e-12), 1 - 1e-12)) for x in u]))
    if kind == "empirical":
        v, w = np.array(p["values"]), np.array(p["weights"], dtype=float)
        o = np.argsort(v)
        v, cw = v[o], np.cumsum(w[o]) / w.sum()
        return lambda u: v[np.minimum(np.searchsorted(cw, u, side="left"), len(v) - 1)]
    raise ValueError(kind)


def lin(lo, hi):
    return lambda u: lo + u * (hi - lo)


def collect_28(base):
    runs = [base / r for r in RUNS["7s"]]
    dcs = B18.collect(runs, {r: None for r in runs})
    return [d for d in dcs if d["design"].split(".")[-1] in WORKLOADS]


def collect_16(base):
    """Per path: RO-level sums (S15 D, threshold 0.05) and per-resource sums (S24 curves / RO mean static)."""
    dm = B24.d_model()
    d16max = float(np.max(dm))
    lw, rw, _, mean_s, _, _ = B24.resource_edges()
    fD, _ = B24.make_fun(dm, 0.05)
    fL, _ = B24.make_fun(lw / mean_s, 0.05)
    fR, _ = B24.make_fun(rw / mean_s, 0.05)
    out = []
    for rid in RUNS["usp"]:
        for d, (paths, Pn) in sorted(B24.load(base / rid).items()):
            sl, SA, SB = [], [], []
            for _, s, els, sps in paths:
                aL = aR = bL = bR = 0.0
                for i, e in enumerate(els):
                    if e["kind"] == "net":
                        v = sps.get(A._norm(e["net"]))
                        aR += fD(v) * e["delay"]
                        bR += fR(v) * e["delay"]
                    else:
                        nxt = next((x for x in els[i + 1:] if x["kind"] == "net"), None)
                        v = sps.get(A._norm(nxt["net"])) if nxt else None
                        aL += fD(v) * e["delay"]
                        bL += fL(v) * e["delay"]
                sl.append(s)
                SA.append((aL, aR))
                SB.append((bL, bR))
            out.append(dict(run=rid, design=d, fam="usp", period=Pn, slack=np.array(sl),
                            SA=np.array(SA), SB=np.array(SB), d16max=d16max))
    return out


def _impl(fam):
    f, n, lo, hi = impl_sampler(fam)
    return (f, f"empirical, {n} implementations, {lo:.3f}-{hi:.3f} (random workload only; idle: 1)",
            "S28 impl_factors.csv (activity case), Vivado spread runs 2026-10-28")


def inputs(fam, amp=None):
    """name -> (sampler of u in [0,1), description, source)."""
    if fam == "7s":
        kind, p, src = amp
        return {
            "s": (amp_sampler(kind, p), f"{kind} {json.dumps(p)[:80]}", f"S23 distributions.csv ({src})"),
            "V": (lin(1.00, 1.05), "uniform 1.00-1.05 V", "AMD DS181 Table 2"),
            "years": (lin(10.0, 20.0), "uniform 10-20 y", "AMD WP517 10 y; this work 20 y (S17)"),
            "f_RO": (lin(0.26, 0.35), "uniform 0.26-0.35", "run 5 pin-corrected Coutet packing (S18)"),
            "r": (lin(0.4737, 0.6667), "uniform 0.47-0.67", "params/path_mapping_factors.yaml (S18)"),
            "duty_table": (lambda u: (u >= 0.5).astype(float), "choice 1.10 V / 1.50 V (p 0.5)", "Coutet Fig. 105 via S13/S15"),
            "freq": (lambda u: (u >= 0.5).astype(float), "choice off / on (p 0.5)", "Coutet Fig. 103 via S13/S15"),
            "impl": _impl("7s"),
        }
    k20 = kappa_20y_dc0()
    return {
        "s": (lambda u: np.exp(math.log(0.882) + u * (math.log(1.494) - math.log(0.882))),
              "log-uniform 0.882-1.494", "S14 drift.csv: ESREF 2025 long / thesis to short / thesis (no second laboratory, S24)"),
        "V": (lin(0.850, 0.876), "uniform 0.850-0.876 V", "AMD DS925 v1.30 Table 2"),
        "years": (lin(10.0, 20.0), "uniform 10-20 y", "AMD WP517 10 y; this work 20 y (S17)"),
        "f_RO": (lin(0.61, 0.64), "uniform 0.61-0.64", "Sobas thesis Fig. 3.27 (S14)"),
        "r": (lin(0.4737, 0.6667), "uniform 0.47-0.67", "params/path_mapping_factors.yaml"),
        "kappa": (lin(2.41, k20), f"uniform 2.41-{k20:.2f}", "S14 kappa.csv (lowest measured) to S24 kappa_growth.csv (DC0, 20 y)"),
        "duty_model": (lambda u: (u >= 0.5).astype(float), "choice RO-level (S15) / per-resource (S24) (p 0.5)", "MR 2023 Eqs. 3, 7-10; thesis Tables 4.1-4.2, Eq. 4.12 (S24)"),
        "impl": _impl("usp"),
    }


def margins(dc, c):
    """Margin against P and against P - WNS for parameter arrays c (each shape (n,))."""
    fam = dc["fam"]
    g = B18.g_of(fam, c["V"], c["years"])
    wns = dc["slack"].min()
    if fam == "7s":
        S = dc["S"]
        key = np.where(c["duty_table"] > 0.5, 1, 0) * 2 + np.where(c["freq"] > 0.5, 1, 0)
        SL = np.stack([S[k][:, 0] for k in ("00", "01", "10", "11")])[key]
        SR = np.stack([S[k][:, 1] for k in ("00", "01", "10", "11")])[key]
        coef = (c["s"] * g / (1.0 - c["f_RO"] * (1.0 - c["r"])))[:, None]
        age = coef * (SL + c["r"][:, None] * SR)
    else:
        coefA = (c["s"] * g / (1.0 - c["f_RO"] * (1.0 - c["r"])) * c["kappa"] / dc["d16max"])[:, None]
        ageA = coefA * (dc["SA"][:, 0][None, :] + c["r"][:, None] * dc["SA"][:, 1][None, :])
        ageB = (c["s"] * g)[:, None] * (dc["SB"][:, 0] + dc["SB"][:, 1])[None, :]
        age = np.where((c["duty_model"] > 0.5)[:, None], ageB, ageA)
    d = wns - (dc["slack"][None, :] - age).min(axis=1)
    if "impl" in c and dc["design"].endswith("random"):
        d = d * c["impl"]
    return d / dc["period"], d / (dc["period"] - wns)


def evaluate(dc, inp, U):
    names = list(inp)
    c = {n: inp[n][0](U[:, j]) for j, n in enumerate(names)}
    return margins(dc, c)


def sobol(dc, inp, N, rng, nboot=200):
    k = len(inp)
    Am, Bm = rng.random((N, k)), rng.random((N, k))
    fA, fAc = evaluate(dc, inp, Am)
    fB, _ = evaluate(dc, inp, Bm)
    fAB = []
    for j in range(k):
        X = Am.copy()
        X[:, j] = Bm[:, j]
        fAB.append(evaluate(dc, inp, X)[0])

    def est(ix):
        a, b = fA[ix], fB[ix]
        f0 = np.mean(np.r_[a, b])
        a0, b0 = a - f0, b - f0
        var = np.var(np.r_[a0, b0])
        s1, st = [], []
        for j in range(k):
            ab = fAB[j][ix] - f0
            s1.append(float(np.mean(b0 * (ab - a0)) / var))            # Saltelli 2010, centred
            st.append(float(0.5 * np.mean((a0 - ab) ** 2) / var))      # Jansen 1999
        return s1, st
    S1, ST = est(np.arange(N))
    bs1, bst = [], []
    for _ in range(nboot):
        ix = rng.integers(0, N, N)
        a, b = est(ix)
        bs1.append(a)
        bst.append(b)
    bs1, bst = np.array(bs1), np.array(bst)
    ci = lambda x: (np.percentile(x, 2.5, axis=0), np.percentile(x, 97.5, axis=0))
    return fA, fAc, S1, ST, ci(bs1), ci(bst)


def main(argv=None) -> int:
    argv = argv or sys.argv
    base = Path(argv[1])
    N = int(argv[2]) if len(argv) > 2 else 16384
    st = Study("S27", "budget_v2", "Uncertainty budget v2 (one implementation per design, critical-delay normalisation, rebuilt amplitude, 16 nm kappa growth)",
               "With one implementation per design, the margin also normalised to the fresh critical delay, the 28 nm amplitude "
               "distributions rebuilt in S23, the 16 nm edge factor extended to its 20-year value and the two published 16 nm duty "
               "models as a choice, what are the band and the variance shares of the end-of-life margin, and how much do they "
               "depend on the amplitude distribution?")
    st.use(Path(__file__), HERE / "s15_element_model_v2.py", HERE / "s18_uncertainty_budget.py", HERE / "s24_usp_sensitivity.py",
           ROOT / "params" / "element_model_v2.yaml", S23, S24K, S28F, ROOT / "studies" / "S22_per_design_margins" / "per_design.csv")
    st.cite("Saltelli et al., Comput. Phys. Commun. 181 (2010) 259-270; Jansen, Comput. Phys. Commun. 117 (1999) 35-43")
    st.cite("Coutet 2020 thesis Table 29 p. 172 (sigma 0.8021); Sobas 2023 thesis Table 4.5 p. 162 via S24")
    for fam in RUNS:
        for rid in RUNS[fam]:
            run = base / rid
            st.use(run / "net_activity.csv", run / "design_paths.csv")
            for f in sorted((run / "reports").glob("des_*_Slow.txt")):
                st.use(f)
    d28, d16 = collect_28(base), collect_16(base)
    dists = amp_dists()
    rng = np.random.default_rng(20261028)

    # check at central values against S22 per_design.csv (P-normalised v2 activity)
    chk = []
    for dc in d28 + d16:
        f = dc["fam"]
        one = np.array([1.0])
        if f == "7s":
            c = dict(s=one, V=np.array([1.05]), years=np.array([20 * 8766 / 8760]), f_RO=np.array([0.30]), r=np.array([0.57]),
                     duty_table=np.array([0.0]), freq=np.array([1.0]))
        else:
            c = dict(s=one, V=np.array([0.876]), years=np.array([20 * 8766 / 8760]), f_RO=np.array([0.625]), r=np.array([0.53]),
                     kappa=np.array([dc["d16max"]]), duty_model=np.array([0.0]))
        mP, mC = margins(dc, c)
        chk.append([dc["run"], dc["design"], f, round(100 * float(mP[0]), 4), round(100 * float(mC[0]), 4)])
    st.write_csv("central_values.csv", ["run", "design", "family", "v2_activity_pct_of_P", "v2_activity_pct_of_crit"], chk)

    cases = [("7s", n, dists[n]) for n in dists] + [("usp", "loguniform_S14", None)]
    band, sob, inrows = [], [], []
    for fam, dname, amp in cases:
        inp = inputs(fam, amp)
        for n, (_, desc, src) in inp.items():
            inrows.append([fam, dname, n, desc, src])
        for dc in (d28 if fam == "7s" else d16):
            fA, fAc, S1, ST, (s1l, s1h), (stl, sth) = sobol(dc, inp, N, rng)
            qP = np.percentile(100 * fA, [5, 50, 95])
            qC = np.percentile(100 * fAc, [5, 50, 95])
            pop = POP[fam][0]
            band.append([fam, dname, dc["design"], round(qP[0], 3), round(qP[1], 3), round(qP[2], 3), round(qC[0], 3),
                         round(qC[1], 3), round(qC[2], 3), round(qP[2] * pop, 3), round(qC[2] * pop, 3)])
            for j, n in enumerate(inp):
                sob.append([fam, dname, dc["design"], n, round(S1[j], 4), round(float(s1l[j]), 4), round(float(s1h[j]), 4),
                            round(ST[j], 4), round(float(stl[j]), 4), round(float(sth[j]), 4)])
            print(fam, dname, dc["design"], [round(x, 2) for x in qC], flush=True)
    st.write_csv("inputs.csv", ["family", "amplitude_case", "input", "distribution", "source"], inrows)
    st.write_csv("bands.csv", ["family", "amplitude_case", "design", "p5_pct_P", "p50_pct_P", "p95_pct_P", "p5_pct_crit",
                               "p50_pct_crit", "p95_pct_crit", "p95_x_pop90_pct_P", "p95_x_pop90_pct_crit"], band)
    st.write_csv("sobol.csv", ["family", "amplitude_case", "design", "input", "S1", "S1_lo95", "S1_hi95", "ST", "ST_lo95", "ST_hi95"], sob)

    summ = []
    for fam, dname, _ in cases:
        for wl in WORKLOADS:
            rs = [b for b in band if b[0] == fam and b[1] == dname and b[2].endswith(wl)]
            if not rs:
                continue
            md_ = lambda i: round(stt.median([r[i] for r in rs]), 2)
            summ.append([fam, dname, wl, len(rs), md_(3), md_(4), md_(5), md_(6), md_(7), md_(8), round(max(r[8] for r in rs), 2),
                         round(max(r[10] for r in rs), 2)])
    st.write_csv("band_summary.csv", ["family", "amplitude_case", "workload", "designs", "median_p5_P", "median_p50_P", "median_p95_P",
                                      "median_p5_crit", "median_p50_crit", "median_p95_crit", "max_p95_crit", "max_p95_x_pop90_crit"], summ)
    ssum = []
    for fam, dname, _ in cases:
        for n in inputs(fam, dists[dname] if fam == "7s" else None):
            rs = [s for s in sob if s[0] == fam and s[1] == dname and s[3] == n and s[2].endswith("random")]
            if rs:
                ssum.append([fam, dname, n, len(rs), round(stt.median([r[7] for r in rs]), 3), round(max(r[9] for r in rs), 3),
                             round(stt.median([r[4] for r in rs]), 3)])
    st.write_csv("sobol_summary.csv", ["family", "amplitude_case", "input", "designs", "median_ST", "max_ST_hi95", "median_S1"], ssum)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rr)
    prim = [s for s in summ if s[2] == "random"]
    rep = f"""
## Method
See the module docstring. Designs: {len(d28)} 28 nm and {len(d16)} 16 nm design-workload cases (six designs, random and
idle, one implementation each). N = {N} base samples per case and amplitude distribution, seed 20261028; Sobol indices
with bootstrap 95 % intervals (200 resamples). Central-value check against S15/S22: central_values.csv.
Inputs (inputs.csv):

{md(["family", "amplitude case", "input", "distribution", "source"], inrows[:len(inputs('7s', dists[next(iter(dists))]))] + [r for r in inrows if r[0] == 'usp'])}

The 28 nm amplitude factor s is sampled from each S23 distribution in turn (rows of band_summary.csv).

## Results
Band (medians over the six designs; % of the period P and of the fresh critical delay P - WNS; last two columns:
largest P95 over the designs, and the same times the population factor for 90 % of devices, {POP['7s'][0]} at 28 nm,
{POP['usp'][0]} at 16 nm):

{md(["family", "amplitude", "workload", "n", "P5 (P)", "P50 (P)", "P95 (P)", "P5 (crit)", "P50 (crit)", "P95 (crit)", "max P95 (crit)", "max P95 x pop (crit)"], summ)}

Total Sobol indices, random workload (median over designs; largest upper 95 % bound; median first order):

{md(["family", "amplitude", "input", "n", "median ST", "max ST hi95", "median S1"], ssum)}

## Findings
Revision 2026-10-31 (implementation factor of S28 added as an input; random workload only):
- 28 nm: the amplitude s keeps a total index of 0.93-0.96 (median over designs) under every distribution; the
  implementation factor carries 0.01-0.02, as much as the horizon. The band hardly changes (median P95 of the
  critical-delay margin 6.33-8.03 %, before 6.33-8.02 %; largest P95 x population 8.84-11.27 %).
- 16 nm, random workload: the implementation factor is the second-largest input (total index 0.28) after the
  amplitude (0.39), ahead of the duty model (0.23), kappa (0.13) and the horizon (0.04). The band widens
  downwards: P5 / P50 / P95 0.87 / 1.44 / 2.05 % of the critical delay (before 0.98 / 1.46 / 2.03 %); largest
  P95 2.50 %, x population 3.25 %.
- Idle workloads (no implementation factor) are unchanged within the Monte Carlo resampling.

## Limitations
- The implementation factor of S28 was measured with the random workload; for idle designs it is set to 1, and it is
  sampled independently of the other inputs (the 16 nm factor depends on the quasi-static share of the worst path,
  which the duty model and kappa also act on).
- Temperature fixed at 100 degC; the population factor is applied to the P95, not sampled.
- Structural variants of S25 (worst LUT pin, r by stress state) are not sampled; S25 gives their size.
"""
    st.finish(rep, command=f"s27_budget_v2.py <runs> {N}")
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
