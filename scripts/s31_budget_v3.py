"""Study S31: uncertainty budget v3 - the implementation as a sampled choice, kappa tied to the horizon.

    python3 scripts/s31_budget_v3.py <spreadwl a35t> <spreadwl zu3eg> <tightb a35t> <tightb zu3eg> [N]

Corrects study S27 (docs/review_2026-10-31/REVIEW.md, audit findings B1, B2, B6, B7):
  B1  S27 multiplied the margin of the reference implementation by a factor pooled over all designs of a part
      (S28 margin / design median). The reference implementation is itself one of those implementations, so the
      spread of picorv32 was counted twice and sha256, sha512 and blake2s received a spread they do not have.
      Here every design has its own set of implementations (S29: five placer directives, 'tight', and the
      shortest-period 'tightb'; identical ones once), each with its own paths and its own SAIF, for the random
      and for the idle workload. The implementation is a discrete input: one of the set, equal weights. No
      multiplicative factor.
  B2  the 16 nm edge factor kappa was sampled from 2.41 (a 2,000-4,000 h reading) upwards, independent of the
      10-20 year horizon. Here kappa lies between the DC1 and the DC0 power-law fits of S24 (kappa_growth.csv,
      fixed exponents) evaluated at the sampled horizon: kappa = k_DC1(t) + u (k_DC0(t) - k_DC1(t)).
  B6  the quasi-static threshold of the 16 nm duty model (0.05) becomes a choice 0.02 / 0.05 / 0.10 (S25).
  B7  the idle workload now has measured implementations (S29) instead of a factor 1.
Everything else as S27: amplitude distributions of S23 (28 nm) and S14 (16 nm), V, horizon, f_RO, r, duty table
and frequency factor (28 nm), duty model (16 nm), Saltelli 2010 / Jansen 1999 estimators, N = 16384, bootstrap.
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
import s18_uncertainty_budget as B18  # noqa: E402
import s24_usp_sensitivity as B24  # noqa: E402
import s27_budget_v2 as B27  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

A, AG, R = M.A, M.AG, M.R
THR = (0.02, 0.05, 0.10)
WL = ("random", "idle")
ORDER = ["Default", "Explore", "ExtraTimingOpt", "ExtraNetDelay_high", "WLDrivenBlockPlacement", "tight", "tightb"]
HY = 8766.0


def kappa_fits():
    """Power laws of the worst and the other edge (S24 fixed-exponent fits) through the 20,000 h and 20 y rows."""
    out = {}
    rows = list(csv.DictReader(open(B27.S24K, encoding="utf-8")))
    for s in ("DC0", "DC1"):
        p = {float(r["t_h"]): (float(r["worst_edge_ps_fit"]), float(r["other_edge_ps_fit"])) for r in rows if r["stress"] == s}
        t1, t2 = 20000.0, 175320.0
        bw = math.log(p[t2][0] / p[t1][0]) / math.log(t2 / t1)
        bo = math.log(p[t2][1] / p[t1][1]) / math.log(t2 / t1)
        out[s] = (p[t1][0], bw, p[t1][1], bo, t1)
    return out


def kappa_of(fit, years):
    w0, bw, o0, bo, t1 = fit
    t = years * HY
    w, o = w0 * (t / t1) ** bw, o0 * (t / t1) ** bo
    return 2 * w / (w + o)


def collect_16(runs):
    dm = B24.d_model()
    d16max = float(np.max(dm))
    lw, rw, _, mean_s, _, _ = B24.resource_edges()
    funs = {th: (B24.make_fun(dm, th)[0], B24.make_fun(lw / mean_s, th)[0], B24.make_fun(rw / mean_s, th)[0]) for th in THR}
    out = []
    for run in runs:
        sp, rate, belpin, slack, part, period, _ = M.load_run(run)
        for f in sorted((run / "reports").glob("des_*_Slow.txt")):
            d = f.name[len("des_"):-len("_Slow.txt")]
            if d not in part:
                continue
            sl, SA, SB = [], {th: [] for th in THR}, {th: [] for th in THR}
            for idx, txt in R.split_reports(f.read_text(encoding="utf-8")):
                if (d, idx) not in slack:
                    continue
                els = AG.elements(txt)
                if not els:
                    continue
                sps = sp.get((d, idx), {})
                sl.append(slack[(d, idx)])
                for th, (fD, fL, fR) in funs.items():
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
                    SA[th].append((aL, aR))
                    SB[th].append((bL + bR,))
            if sl:
                out.append(dict(run=run.name, design=d, fam="usp", period=period[d], slack=np.array(sl),
                                SA={th: np.array(v) for th, v in SA.items()}, SB={th: np.array(v)[:, 0] for th, v in SB.items()},
                                d16max=d16max))
    return out


def group(dcs):
    """(base, workload) -> implementations in ORDER, identical ones (same period and slacks) once."""
    g = defaultdict(list)
    for dc in sorted(dcs, key=lambda d: ORDER.index(d["design"].split(".")[1])):
        base, impl, wl, _ = dc["design"].split(".")
        dc["impl"] = impl
        if any(x["period"] == dc["period"] and x["slack"].shape == dc["slack"].shape and np.array_equal(x["slack"], dc["slack"])
               for x in g[(base, wl)]):
            continue
        g[(base, wl)].append(dc)
    return g


def age(dc, c):
    fam = dc["fam"]
    g = B18.g_of(fam, c["V"], c["years"])
    if fam == "7s":
        S = dc["S"]
        key = np.where(c["duty_table"] > 0.5, 1, 0) * 2 + np.where(c["freq"] > 0.5, 1, 0)
        SL = np.stack([S[k][:, 0] for k in ("00", "01", "10", "11")])[key]
        SR = np.stack([S[k][:, 1] for k in ("00", "01", "10", "11")])[key]
        coef = (c["s"] * g / (1.0 - c["f_RO"] * (1.0 - c["r"])))[:, None]
        return coef * (SL + c["r"][:, None] * SR)
    ti = np.minimum((c["threshold"] * len(THR)).astype(int), len(THR) - 1)
    SAl = np.stack([dc["SA"][th][:, 0] for th in THR])[ti]
    SAr = np.stack([dc["SA"][th][:, 1] for th in THR])[ti]
    SBs = np.stack([dc["SB"][th] for th in THR])[ti]
    coefA = (c["s"] * g / (1.0 - c["f_RO"] * (1.0 - c["r"])) * c["kappa"] / dc["d16max"])[:, None]
    ageA = coefA * (SAl + c["r"][:, None] * SAr)
    ageB = (c["s"] * g)[:, None] * SBs
    return np.where((c["duty_model"] > 0.5)[:, None], ageB, ageA)


def margins(impls, c):
    """Margin (fraction of the critical delay of the sampled implementation) for parameter arrays c."""
    n = len(c["s"])
    ii = np.minimum((c["impl"] * len(impls)).astype(int), len(impls) - 1)
    out = np.empty(n)
    for j, dc in enumerate(impls):
        m = ii == j
        if not m.any():
            continue
        cj = {k: v[m] for k, v in c.items()}
        wns = dc["slack"].min()
        d = wns - (dc["slack"][None, :] - age(dc, cj)).min(axis=1)
        out[m] = d / (dc["period"] - wns)
    return out


def inputs(fam, amp, fits):
    base = B27.inputs(fam, amp)
    base.pop("impl")
    ident = lambda u: u
    base["impl"] = (ident, "choice: one of the design's implementations, equal weights", "S29 (Vivado runs spreadwl, tightb)")
    if fam == "usp":
        base.pop("kappa")
        base["kappa_u"] = (ident, "uniform position between the DC1 and DC0 fits at the sampled horizon",
                           "S24 kappa_growth.csv (fixed-exponent fits)")
        base["threshold"] = (ident, "choice 0.02 / 0.05 / 0.10 (p 1/3)", "quasi-static threshold of the duty model (S25)")
    return base


def realise(inp, U, fam, fits):
    c = {n: inp[n][0](U[:, j]) for j, n in enumerate(inp)}
    if fam == "usp":
        k1, k0 = kappa_of(fits["DC1"], c["years"]), kappa_of(fits["DC0"], c["years"])
        c["kappa"] = k1 + c["kappa_u"] * (k0 - k1)
    return c


def sobol(impls, inp, fam, fits, N, rng, nboot=200):
    k = len(inp)
    Am, Bm = rng.random((N, k)), rng.random((N, k))
    ev = lambda U: margins(impls, realise(inp, U, fam, fits))
    fA, fB = ev(Am), ev(Bm)
    fAB = []
    for j in range(k):
        X = Am.copy()
        X[:, j] = Bm[:, j]
        fAB.append(ev(X))

    def est(ix):
        a, b = fA[ix], fB[ix]
        f0 = np.mean(np.r_[a, b])
        a0, b0 = a - f0, b - f0
        var = np.var(np.r_[a0, b0])
        s1, st_ = [], []
        for j in range(k):
            ab = fAB[j][ix] - f0
            s1.append(float(np.mean(b0 * (ab - a0)) / var))
            st_.append(float(0.5 * np.mean((a0 - ab) ** 2) / var))
        return s1, st_
    S1, ST = est(np.arange(N))
    bst = np.array([est(rng.integers(0, N, N))[1] for _ in range(nboot)])
    return fA, S1, ST, np.percentile(bst, 2.5, axis=0), np.percentile(bst, 97.5, axis=0)


def main(argv=None) -> int:
    argv = argv or sys.argv
    runs = [Path(a) for a in argv[1:5]]
    N = int(argv[5]) if len(argv) > 5 else 16384
    st = Study("S31", "budget_v3", "Uncertainty budget v3 (implementation as a sampled choice, kappa tied to the horizon)",
               "With every design represented by its own measured implementations for the random and the idle workload, "
               "the 16 nm edge factor tied to the sampled horizon and the quasi-static threshold as a choice, what are "
               "the band and the variance shares of the end-of-life margin, and what changes against S27?")
    st.use(Path(__file__), HERE / "s27_budget_v2.py", HERE / "s24_usp_sensitivity.py", HERE / "s18_uncertainty_budget.py",
           HERE / "s15_element_model_v2.py", ROOT / "params" / "element_model_v2.yaml", B27.S23, B27.S24K,
           ROOT / "studies" / "S27_budget_v2" / "band_summary.csv")
    st.cite("Vivado runs 20261102T093407Z_activity_spreadwl_a35t, 20261103T165536Z_activity_spreadwl_zu3eg, "
            "20261104T115256Z_activity_tightb_a35t, 20261104T133544Z_activity_tightb_zu3eg (activity-14)")
    st.cite("Saltelli et al., Comput. Phys. Commun. 181 (2010) 259-270; Jansen, Comput. Phys. Commun. 117 (1999) 35-43")
    st.cite("docs/review_2026-10-31/REVIEW.md audit findings B1, B2, B6, B7; studies S23, S24, S27, S29")
    for r in runs:
        st.use(r / "net_activity.csv", r / "design_paths.csv", r / "arcs.csv")
    r28 = [r for r in runs if "a35t" in r.name]
    r16 = [r for r in runs if "zu3eg" in r.name]
    g28 = group(B18.collect(r28, {r: None for r in r28}))
    g16 = group(collect_16(r16))
    fits = kappa_fits()
    dists = B27.amp_dists()
    # audit finding B4: the three Coutet 1.0 V points (Fig. 118) cannot be separated from digitisation error (the
    # 90 degC fitting-series panels digitise to 0.31-0.61 of the model as well). Sensitivity: the near-nominal
    # lognormal without them, from the remaining near-nominal in-range rows of S23 evidence.csv.
    ev = {r["id"]: float(r["ratio"]) for r in csv.DictReader(open(B27.S23.parent / "evidence.csv", encoding="utf-8"))}
    keep = ["coutet_fig99_90C_1.1V", "li_100C", "gehrer_85C"]
    ln = np.log([ev[k] for k in keep])
    dists["lognormal_near_nominal_without_coutet_1V"] = (
        "lognormal", {"mu_ln": round(float(ln.mean()), 4), "sigma_ln": round(float(ln.std(ddof=1)), 4), "n": len(keep)}, " ".join(keep))
    st.use(B27.S23.parent / "evidence.csv")
    rng = np.random.default_rng(20261116)
    st.write_csv("kappa_horizon.csv", ["years", "kappa_DC1", "kappa_DC0"],
                 [[y, round(float(kappa_of(fits["DC1"], y)), 3), round(float(kappa_of(fits["DC0"], y)), 3)] for y in (10, 12, 15, 20)])
    st.write_csv("implementation_sets.csv", ["family", "design", "workload", "implementations", "names"],
                 [[f, b, w, len(v), " ".join(x["impl"] for x in v)] for f, g in (("7s", g28), ("usp", g16)) for (b, w), v in sorted(g.items())])

    # central values per implementation (S27 constants: s 1, V max, 20 y, model defaults)
    cen = []
    one = np.array([1.0])
    for fam, g in (("7s", g28), ("usp", g16)):
        for (b, w), v in sorted(g.items()):
            for dc in v:
                if fam == "7s":
                    c = dict(s=one, V=np.array([1.05]), years=np.array([20 * 8766 / 8760]), f_RO=np.array([0.30]), r=np.array([0.57]),
                             duty_table=np.array([0.0]), freq=np.array([1.0]), impl=np.array([0.0]))
                else:
                    c = dict(s=one, V=np.array([0.876]), years=np.array([20 * 8766 / 8760]), f_RO=np.array([0.625]), r=np.array([0.53]),
                             kappa=np.array([dc["d16max"]]), duty_model=np.array([0.0]), threshold=np.array([0.5]), impl=np.array([0.0]))
                cen.append([fam, b, w, dc["impl"], dc["period"], round(float(dc["slack"].min()), 3),
                            round(100 * float(margins([dc], c)[0]), 4)])
    st.write_csv("central_values.csv", ["family", "design", "workload", "impl", "period_ns", "wns_ns", "v2_activity_pct_of_crit"], cen)

    cases = [("7s", n, dists[n]) for n in dists] + [("usp", "loguniform_S14", None)]
    band, sob, inrows = [], [], []
    for fam, dname, amp in cases:
        inp = inputs(fam, amp, fits)
        for n, (_, desc, src) in inp.items():
            inrows.append([fam, dname, n, desc, src])
        g = g28 if fam == "7s" else g16
        for (b, w), impls in sorted(g.items()):
            fA, S1, ST, lo, hi = sobol(impls, inp, fam, fits, N, rng)
            q = np.percentile(100 * fA, [5, 50, 95])
            pop = B27.POP[fam][0]
            band.append([fam, dname, b, w, len(impls), round(q[0], 3), round(q[1], 3), round(q[2], 3), round(q[2] * pop, 3)])
            for j, n in enumerate(inp):
                sob.append([fam, dname, b, w, n, round(S1[j], 4), round(ST[j], 4), round(float(lo[j]), 4), round(float(hi[j]), 4)])
            print(fam, dname, b, w, [round(x, 2) for x in q], flush=True)
    st.write_csv("inputs.csv", ["family", "amplitude_case", "input", "distribution", "source"], inrows)
    st.write_csv("bands.csv", ["family", "amplitude_case", "design", "workload", "implementations", "p5_pct_crit", "p50_pct_crit",
                               "p95_pct_crit", "p95_x_pop90_pct_crit"], band)
    st.write_csv("sobol.csv", ["family", "amplitude_case", "design", "workload", "input", "S1", "ST", "ST_lo95", "ST_hi95"], sob)

    old = {(r["family"], r["amplitude_case"], r["workload"]): r for r in csv.DictReader(open(ROOT / "studies" / "S27_budget_v2" / "band_summary.csv", encoding="utf-8"))}
    summ = []
    for fam, dname, _ in cases:
        for w in WL:
            rs = [x for x in band if x[0] == fam and x[1] == dname and x[3] == w]
            o = old.get((fam, dname, w), {})
            md_ = lambda i: round(stt.median([r[i] for r in rs]), 2)
            summ.append([fam, dname, w, len(rs), md_(5), md_(6), md_(7), round(max(r[7] for r in rs), 2), round(max(r[8] for r in rs), 2),
                         max(rs, key=lambda r: r[7])[2], o.get("median_p5_crit", ""), o.get("median_p50_crit", ""),
                         o.get("median_p95_crit", ""), o.get("max_p95_crit", ""), o.get("max_p95_x_pop90_crit", "")])
    st.write_csv("band_summary.csv", ["family", "amplitude_case", "workload", "designs", "median_p5_crit", "median_p50_crit",
                                      "median_p95_crit", "max_p95_crit", "max_p95_x_pop90_crit", "design_of_max",
                                      "s27_median_p5", "s27_median_p50", "s27_median_p95", "s27_max_p95", "s27_max_p95_x_pop"], summ)
    ssum, sdes = [], []
    for fam, dname, amp in cases:
        for w in WL:
            for n in inputs(fam, amp, fits):
                rs = [s for s in sob if s[0] == fam and s[1] == dname and s[3] == w and s[4] == n]
                ssum.append([fam, dname, w, n, len(rs), round(stt.median([r[6] for r in rs]), 3), round(min(r[6] for r in rs), 3),
                             round(max(r[6] for r in rs), 3), round(max(r[8] for r in rs), 3)])
    for s in sob:
        if s[4] == "impl" and s[1] in ("empirical_lab_weighted", "loguniform_S14"):
            sdes.append([s[0], s[1], s[2], s[3], s[6], s[7], s[8]])
    st.write_csv("sobol_summary.csv", ["family", "amplitude_case", "workload", "input", "designs", "median_ST", "min_ST", "max_ST",
                                       "max_ST_hi95"], ssum)
    st.write_csv("sobol_impl_per_design.csv", ["family", "amplitude_case", "design", "workload", "ST_impl", "lo95", "hi95"], sdes)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)

    findings = HERE / "s31_findings.md"
    body = f"""## Method
See the module docstring. N = {N} base samples per design, workload and amplitude distribution; seed 20261116;
bootstrap 95 % intervals of the total indices (200 resamples). Margin = (WNS - WNS_aged) / (P - WNS) of the sampled
implementation.

16 nm kappa at the horizon (kappa_horizon.csv):

{md(["years", "kappa DC1", "kappa DC0"], [[y, round(float(kappa_of(fits["DC1"], y)), 3), round(float(kappa_of(fits["DC0"], y)), 3)] for y in (10, 12, 15, 20)])}

Implementation sets (implementation_sets.csv): {sum(len(v) for v in g28.values())} design-workload-implementations at
28 nm and {sum(len(v) for v in g16.values())} at 16 nm.

## Band (band_summary.csv; % of the fresh critical delay; medians over the six designs; S27 values for comparison)

{md(["family", "amplitude", "workload", "n", "P5", "P50", "P95", "max P95", "max P95 x pop", "design of max", "S27 P5", "S27 P50", "S27 P95", "S27 max P95", "S27 max P95 x pop"], summ)}

## Total Sobol indices (sobol_summary.csv: median, smallest and largest over the six designs)

{md(["family", "amplitude", "workload", "input", "n", "median ST", "min ST", "max ST", "max ST hi95"], [s for s in ssum if s[1] in ("empirical_lab_weighted", "loguniform_S14")])}

Implementation, per design (sobol_impl_per_design.csv):

{md(["family", "amplitude", "design", "workload", "ST impl", "lo95", "hi95"], sdes)}

## Per design (bands.csv, amplitude: empirical per laboratory at 28 nm)

{md(["family", "amplitude", "design", "workload", "implementations", "P5", "P50", "P95", "P95 x pop"], [b for b in band if b[1] in ("empirical_lab_weighted", "loguniform_S14")])}
"""
    st.finish((findings.read_text(encoding="utf-8") + "\n" if findings.exists() else "") + body,
              command=f"python3 scripts/s31_budget_v3.py <spreadwl a35t> <spreadwl zu3eg> <tightb a35t> <tightb zu3eg> {N}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
