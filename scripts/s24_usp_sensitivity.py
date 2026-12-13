"""Study S24: sensitivity of the 16 nm (Zynq UltraScale+ xczu3eg) end-of-life margin to the edge factor, the duty
model, the quasi-static threshold, the amplitude and the population spread (review 2026-10-28, SYNTHESIS R-7).

    python3 scripts/s24_usp_sensitivity.py <folder with the run directories>

Run directories (read only): 20261022T120331Z_activity_wl_zu3eg (aes, picorv32, sha256) and
20261025T105903Z_activity_act6_zu3eg (sha512, chacha, blake2s), workloads random and idle - one implementation per
design, the same netlists and SAIFs as study S15.

Element ageing as S15 model v2 (scripts/s15_element_model_v2.py, ageing_v2 for the 16 nm family: no LUT pin split,
F = 1, a cell takes the SP of its output net, an unmatched net the largest coefficient):
    logic element:   c_L(SP) * d,    routing element: c_R(SP) * d,    margin = (WNS - aged WNS) / P.
Variants of (c_L, c_R):
  model     S15: c_L = D(SP) a_L, c_R = r D(SP) a_L, a_L = g / (1 - f_RO (1 - r)); D from Sobas & Marc MR 2023
            Eqs. 3, 7-10, Table 2 (RO B), evaluated by s15.edges16 at 100 degC, 0.876 V, 20 y on a 0.001 grid.
  anchored  the same D shape scaled so that max D = kappa (S15 'alt' uses the measured median 2.90; here also the
            kappa extrapolated to 20 y with the published time exponents, item 1).
  resource  thesis per-resource static fits (Sobas 2023 thesis Table 4.1 LUT, Table 4.2 routing, Eq. 4.4/4.6/4.27)
            combined over the duty with Eq. 4.12 and the recovery fractions of MR 2023 p. 6 (the thesis'
            per-resource recovery polynomials, Table 4.3 with Eqs. 4.13-4.14, are not used: Eq. 4.13/4.14 print
            p00/q00 on the voltage term, Eq. 4.26 prints (alpha t) on the DC0 LUT term, and neither the unit of
            T - Tnom / V - Vnom nor Tnom is stated). The absolute level is rescaled to the g of S14/S15
            (thesis Table 4.4 at 0.876 V) through the RO mean of an L1 B oscillator (LUT share 0.39, Fig. 3.27):
            c_X(SP) = g * worst_edge_X(SP) / RO_mean_static, X = LUT or routing.
Quasi-static thresholds: SP <= th -> 0 and SP >= 1 - th -> 1 for th = 0.02, 0.05 (S15), 0.10; and 'interp':
no snapping, D linear between duty 0 and 0.1 and between 0.9 and 1 (the lowest measured stress duty of the
recovery fit is 0.1, Sobas thesis Table 2.1 p. 61).
"""
from __future__ import annotations

import csv
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import s15_element_model_v2 as M  # noqa: E402
from fpga_aging.constants import KB_EV_PER_K  # noqa: E402
from fpga_aging.params import load_device  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

A, AG, R = M.A, M.AG, M.R
P16 = M.P["f16"]
G16, FRO, RR = P16["g_delay"], P16["f_RO"], P16["r"]
AL = G16 / (1 - FRO * (1 - RR))
EV = P16["evaluate"]
TK, VV, TH = EV["Tj_C"] + 273.15, EV["V"], EV["years"] * 8766.0
FINE = np.round(np.linspace(0, 1, 1001), 3)
RUNS = ["20261022T120331Z_activity_wl_zu3eg", "20261025T105903Z_activity_act6_zu3eg"]
WORKLOADS = ("random", "idle")
S14K = ROOT / "studies" / "S14_usp_parameters" / "kappa_fig6_readings.csv"
B_D, B_I = P16["duty_model"]["degradation"]["b"], P16["duty_model"]["improvement"]["b"]   # 0.312, 0.392 (MR 2023 Table 2)


# ------------------------------------------------------------------ item 1: kappa growth
def kappa_growth():
    rd = defaultdict(dict)
    for r in csv.DictReader(open(S14K, encoding="utf-8")):
        rd[r["panel"]][float(r["t_h"])] = float(r["drift_ps"])
    pairs = {"DC0": ("DC0 fall", "DC0 rise"), "DC1": ("DC1 rise", "DC1 fall")}   # (degrading, improving edge)
    rows, k20 = [], {}
    for s, (wk, ik) in pairs.items():
        ts = sorted(rd[wk])
        # fixed published exponents: amplitude = least squares through the origin in t^b
        tw = np.array([t ** B_D for t in ts]); w = np.array([rd[wk][t] for t in ts])
        ti = np.array([t ** B_I for t in ts]); i = np.array([rd[ik][t] for t in ts])
        aw, ai = float(tw @ w / (tw @ tw)), float(ti @ i / (ti @ ti))
        # free exponents (log-log on the four readings) as a check of the extrapolation
        bw, lw = np.polyfit(np.log(ts), np.log(w), 1)
        bi, li = np.polyfit(np.log(ts), np.log(-i), 1)
        for t in ts + [20000.0, 175320.0]:
            W, I = aw * t ** B_D, ai * t ** B_I
            Wf, If = math.exp(lw) * t ** bw, -math.exp(li) * t ** bi
            meas = (rd[wk].get(t), rd[ik].get(t))
            km = (meas[0] / ((meas[0] + meas[1]) / 2)) if None not in meas else ""
            rows.append([s, t, round(W, 3), round(I, 3), round(W / ((W + I) / 2), 3), round(Wf / ((Wf + If) / 2), 3),
                         round(bw, 3), round(bi, 3), (round(km, 3) if km != "" else "")])
        k20[s] = (aw * 175320.0 ** B_D) / ((aw * 175320.0 ** B_D + ai * 175320.0 ** B_I) / 2)
    return rows, k20


# ------------------------------------------------------------------ item 2: duty factor curves
def d_model():
    fr = [M.edges16(a, TK, VV, TH) for a in FINE]
    norm = max((fr[0][0] + fr[0][1]) / 2, (fr[-1][0] + fr[-1][1]) / 2)
    return np.array([max(f, r) / norm for f, r in fr])


def resource_edges():
    """Worst-edge relative degradation of LUT and routing vs duty (thesis Tables 4.1, 4.2, 3.4; Eq. 4.12; MR 2023 RF)."""
    kB = KB_EV_PER_K
    af = lambda g, ea: math.exp(g * (VV - 0.85)) * math.exp(ea / kB * (1 / 298.0 - 1 / TK))   # Eq. 4.27, Vop 0.85 V, Top 25 degC
    tau_lut = 847.0 / 13        # Table 3.4, L1 B, LUT fall 847 ps at 25 degC Vnom; 13 LUTs per SP RO (thesis :6639)
    tau_rf, tau_rr = 1044.0, 1053.0                     # Table 3.4, L1 B routing fall / rise
    avg = lambda v: sum(v) / len(v)                     # L1 B uses one input per LUT, which one is not stated: mean of A1-A6
    lut = {"fD0": avg([15.4, 17.1, 11.4, 12.2, 7.6, 5.1]), "rD1": avg([10.0, 10.6, 2.9, 12.8, 4.9, 1.4]),
           "fI1": avg([0.4, 5.9, 4.4, -4.8, 0.6, -2.1]), "rI0": avg([1.1, -1.2, -2.1, -1.8, 0.7, -3.9])}   # Table 4.1, 1e-3 ps h^-b
    L = {k: v * 1e-3 / tau_lut * (af(4.21, 0.31) if k[1] == "D" else af(5.98, 0.31)) for k, v in lut.items()}
    bL = {"D": 0.27, "I": 0.24}
    rt = {"fD0": -16.6e-9 * tau_rf + 12.4e-5, "rD1": -12.5e-9 * tau_rr + 11.4e-5,
          "fI1": 7.8e-9 * tau_rf - 4.5e-5, "rI0": 10.9e-9 * tau_rr - 7.1e-5}    # Table 4.2: A = A_t0 tau + B (Eq. 4.5)
    Rt = {k: v * (af(5.17, 0.29) if k[1] == "D" else af(3.61, 0.34)) for k, v in rt.items()}
    bR = {"D": 0.29, "I": 0.29}
    rc = P16["duty_model"]["recovery"]

    def edges(m, b, a):
        if a <= 0:
            rf0, rf1 = 1.0, 0.0
        elif a >= 1:
            rf0, rf1 = 0.0, 1.0
        else:
            rf0 = 1 / (1 + rc["B0"] * (a / (1 - a)) ** rc["beta0"])
            rf1 = 1 / (1 + rc["B1"] * ((1 - a) / a) ** rc["beta1"])
        fall = m["fD0"] * ((1 - a) * TH) ** b["D"] * rf0 + m["fI1"] * (a * TH) ** b["I"] * rf1    # Eq. 4.12
        rise = m["rD1"] * (a * TH) ** b["D"] * rf1 + m["rI0"] * ((1 - a) * TH) ** b["I"] * rf0
        return fall, rise
    le = [edges(L, bL, a) for a in FINE]
    re_ = [edges(Rt, bR, a) for a in FINE]
    fl = 0.39                                           # LUT share of L1 B (thesis Fig. 3.27)
    ro = [(fl * l[0] + (1 - fl) * q[0], fl * l[1] + (1 - fl) * q[1]) for l, q in zip(le, re_)]
    mean_static = max(sum(ro[0]) / 2, sum(ro[-1]) / 2)
    return (np.array([max(x) for x in le]), np.array([max(x) for x in re_]),
            np.array([max(x) for x in ro]), mean_static, le, re_)


def make_fun(y, th):
    """D or coefficient vs SP on FINE with threshold th; th == 'interp': linear 0..0.1 and 0.9..1."""
    ymax = float(np.max(y))
    if th == "interp":
        xs = np.array([0.0] + list(FINE[(FINE >= 0.1) & (FINE <= 0.9)]) + [1.0])
        ys = np.array([y[0]] + list(y[(FINE >= 0.1) & (FINE <= 0.9)]) + [y[-1]])
    else:
        xs, ys = FINE, y

    def f(v):
        if v is None:
            return ymax
        if th != "interp":
            v = 0.0 if v <= th else 1.0 if v >= 1 - th else v
        return float(np.interp(v, xs, ys))
    return f, ymax


# ------------------------------------------------------------------ path ageing (16 nm: as s15.ageing_v2 for 'usp')
def path_age(els, sps, cL, cR):
    tot = 0.0
    for i, e in enumerate(els):
        if e["kind"] == "net":
            tot += cR(sps.get(A._norm(e["net"]))) * e["delay"]
        else:
            nxt = next((x for x in els[i + 1:] if x["kind"] == "net"), None)
            tot += cL(sps.get(A._norm(nxt["net"])) if nxt else None) * e["delay"]
    return tot


def load(run: Path):
    sp, rate, belpin, slack, part, period, info = M.load_run(run)
    out = {}
    for f in sorted((run / "reports").glob("des_*_Slow.txt")):
        d = f.name[len("des_"):-len("_Slow.txt")]
        if d not in part or d.split(".")[-1] not in WORKLOADS:
            continue
        paths = []
        for idx, txt in R.split_reports(f.read_text(encoding="utf-8")):
            if (d, idx) not in slack:
                continue
            els = AG.elements(txt)
            if els:
                paths.append((idx, slack[(d, idx)], els, sp.get((d, idx), {})))
        out[d] = (paths, period[d])
    return out


def margin(paths, Pn, cL, cR):
    wns = min(p[1] for p in paths)
    aged = min(p[1] - path_age(p[2], p[3], cL, cR) for p in paths)
    return (wns - aged) / Pn, (wns - aged) / (Pn - wns), wns


def main(argv=None) -> int:
    argv = argv or sys.argv
    base = Path(argv[1])
    st = Study("S24", "usp_sensitivity", "16 nm margin: edge-factor growth, duty model, quasi-static threshold, amplitude, population",
               "How much do the 16 nm (xczu3eg) bound and activity-aware margins change with the edge factor extrapolated "
               "to 20 years, with the thesis' per-resource duty model instead of the RO-level one, with the quasi-static "
               "threshold and the low-duty extrapolation, with a second laboratory's amplitude, and what is the 16 nm "
               "population factor?")
    st.use(Path(__file__), HERE / "s15_element_model_v2.py", ROOT / "params" / "element_model_v2.yaml", S14K,
           ROOT / "params" / "sobas2023_zynqusp_16nm.yaml")
    st.cite("Sobas & Marc, Microelectron. Reliab. 150 (2023) 115065: Eqs. 3, 7-10; Table 2 (b = 0.312 degradation, 0.392 improvement); Fig. 6 via S14")
    st.cite("Sobas 2023 thesis: Table 4.1 p. 141 (LUT, Eq. 4.4), Table 4.2 p. 145 (routing, Eqs. 4.5-4.6), Table 3.4 p. 125 (L1 B tau), "
            "Eq. 4.12 p. 150, Eqs. 4.26-4.27 p. 164, Fig. 3.27 p. 119 (LUT share 0.39), Table 4.5 p. 162 (sigma), Table 4.4 p. 157 (n), "
            "Table 2.1 p. 61 (lowest stress duty 0.1), SP RO = 13 LUTs (sources/txt/sobas2023_thesis.txt:6639)")
    st.cite("Bender, Bernstein, Bensoussan, Microelectron. Reliab. 114 (2020) 113809: Table I, Fig. 2, Fig. 3, Eq. (1), Table II")

    # item 1
    krows, k20 = kappa_growth()
    st.write_csv("kappa_growth.csv", ["stress", "t_h", "worst_edge_ps_fit", "other_edge_ps_fit", "kappa_fixed_b",
                                      "kappa_free_b", "b_worst_free", "b_other_free", "kappa_measured"], krows)

    # item 2: curves
    dm = d_model()
    lw, rw, ro_w, mean_s, _, _ = resource_edges()
    km = P16["kappa_measured"]
    variants = {}                                         # name -> (logic curve, routing curve) as coefficients
    variants["model"] = (dm * AL, dm * AL * RR)
    for lab, kap in [("anchored_k2.90", km["median"]), ("anchored_k3.25", km["max"]),
                     ("anchored_k20y_DC1", k20["DC1"]), ("anchored_k20y_DC0", k20["DC0"])]:
        s = kap / float(np.max(dm))
        variants[lab] = (dm * s * AL, dm * s * AL * RR)
    scale = G16 / mean_s
    variants["resource"] = (lw * scale, rw * scale)
    drows = []
    for j, a in enumerate(FINE):
        if round(a * 100) % 5 == 0 or a in (0.01, 0.02, 0.06, 0.94, 0.98, 0.99):
            drows.append([a, round(dm[j], 4), round(lw[j] * scale / AL, 4), round(rw[j] * scale / (AL * RR), 4),
                          round(ro_w[j] / mean_s, 4)])
    st.write_csv("duty_curves.csv", ["duty_SP", "D_model_RO_B", "D_resource_LUT_equiv", "D_resource_ROUT_equiv",
                                     "D_resource_RO_L1B"], drows)
    res_summary = [["RO mean static (tables, %)", round(100 * mean_s, 4)], ["LUT worst static (%)", round(100 * lw[0], 4)],
                   ["routing worst static (%)", round(100 * rw[0], 4)], ["RO kappa (tables)", round(ro_w[0] / mean_s, 3)],
                   ["routing / LUT worst static (r_deg)", round(rw[0] / lw[0], 3)], ["scale to g (S14)", round(scale, 4)],
                   ["model D(0)", round(dm[0], 4)], ["model D(0.5)", round(dm[500], 4)],
                   ["resource RO D(0.5)", round(ro_w[500] / mean_s, 4)]]
    st.write_csv("resource_model_summary.csv", ["quantity", "value"], res_summary)

    # load runs
    data = {}
    for rid in RUNS:
        run = base / rid
        st.use(run / "net_activity.csv", run / "design_paths.csv", run / "arcs.csv")
        for f in sorted((run / "reports").glob("des_*_Slow.txt")):
            st.use(f)
        for d, v in load(run).items():
            data[(rid, d)] = v

    # items 2-3: margins
    ths = [0.02, 0.05, 0.10, "interp"]
    mrows, check = [], []
    for (rid, d), (paths, Pn) in sorted(data.items()):
        for name, (yl, yr) in variants.items():
            for th in ths:
                if name.startswith("anchored") and th != 0.05:
                    continue
                cL, mL = make_fun(yl, th)
                cR, mR = make_fun(yr, th)
                m_act, m_act_c, wns = margin(paths, Pn, cL, cR)
                m_b, m_b_c, _ = margin(paths, Pn, lambda v: mL, lambda v: mR)
                mrows.append([rid.split("_", 2)[-1], d, name, th, round(Pn, 3), round(wns, 3),
                              round(100 * m_b, 3), round(100 * m_act, 3), round(100 * (1 - m_act / m_b), 1),
                              round(100 * m_b_c, 3), round(100 * m_act_c, 3)])
    st.write_csv("margins.csv", ["run", "design", "variant", "threshold", "period_ns", "wns_ns", "bound_pct", "activity_pct",
                                 "removed_pct", "bound_vs_crit_pct", "activity_vs_crit_pct"], mrows)
    # check against S15 (model, 0.05)
    s15 = {(r["run"], r["design"]): r for r in csv.DictReader(open(ROOT / "studies" / "S15_element_model_v2" / "margins.csv", encoding="utf-8"))}
    st.use(ROOT / "studies" / "S15_element_model_v2" / "margins.csv")
    for r in mrows:
        if r[2] == "model" and r[3] == 0.05:
            full = next(k for k in s15 if k[0].endswith(r[0]) and k[1] == r[1])
            s = s15[full]
            check.append([r[0], r[1], r[6], round(100 * float(s["margin_v2_bound"]), 3), r[7],
                          round(100 * float(s["margin_v2_activity"]), 3)])
        if r[2] == "anchored_k2.90" and r[3] == 0.05:
            full = next(k for k in s15 if k[0].endswith(r[0]) and k[1] == r[1])
            check.append([r[0], r[1] + " (anchored 2.90 vs S15 alt)", "", "", r[7],
                          round(100 * float(s15[full]["margin_v2_activity_alt"]), 3)])
    st.write_csv("check_vs_s15.csv", ["run", "design", "bound_here", "bound_S15", "activity_here", "activity_S15"], check)

    # item 3: SP distribution of the path nets
    hist, bands = [], []
    conds = [lambda v: v == 0.0, lambda v: (v > 0) & (v <= 0.02), lambda v: (v > 0.02) & (v <= 0.05),
             lambda v: (v > 0.05) & (v <= 0.10), lambda v: (v > 0.10) & (v < 0.90), lambda v: (v >= 0.90) & (v < 0.95),
             lambda v: (v >= 0.95) & (v < 0.98), lambda v: (v >= 0.98) & (v < 1.0), lambda v: v == 1.0]
    for (rid, d), (paths, Pn) in sorted(data.items()):
        vals = {}
        for p in paths:
            vals.update(p[3])
        v = np.array(list(vals.values()), dtype=float)
        cnt, _ = np.histogram(v, bins=np.linspace(0, 1, 101))
        for k, c in enumerate(cnt):
            hist.append([rid.split("_", 2)[-1], d, round(k / 100, 2), round((k + 1) / 100, 2), int(c)])
        row = [rid.split("_", 2)[-1], d, len(v)] + [int(np.sum(c(v))) for c in conds]
        bands.append(row)
    st.write_csv("sp_histogram.csv", ["run", "design", "sp_lo", "sp_hi", "path_nets"], hist)
    st.write_csv("sp_bands.csv", ["run", "design", "path_nets_matched", "SP=0", "0<SP<=0.02", "0.02<SP<=0.05", "0.05<SP<=0.10",
                                  "0.10<SP<0.90", "0.90<=SP<0.95", "0.95<=SP<0.98", "0.98<=SP<1", "SP=1"], bands)

    # item 4: Bender 2020 against the thesis model (TTF to 10 % drift)
    dev = load_device("zynq_usp")
    ttf = {k: m.time_to_drift_h(10.0 * (1 if m.A > 0 else -1), 117 + 273.15, 1.06) for k, m in dev.bti.items() if m.form == "exp"}
    tmod = min(ttf.values())                      # envelope: the earlier crossing of 10 %
    nb = 0.25                                      # Bender Fig. 2 / p. 2: n = 0.25 (fits 0.241-0.253)
    brows = []
    for lab, t in [("Fig. 4 lowest early failure, ln(TTF) = 17.3", math.exp(17.3)),
                   ("Fig. 4 highest of the first 60 failures, ln(TTF) = 18.3", math.exp(18.3)),
                   ("Eq. (1) Weibull scale theta (small rings, ~970 MHz)", 1.4e8),
                   ("theta / 0.339 (Table II: 1 GHz TTF = 33.9 % of 0 Hz)", 1.4e8 / 0.339)]:
        brows.append([lab, f"{t:.3e}", f"{tmod:.3e}", round((tmod / t) ** nb, 3)])
    st.write_csv("bender2020_ratio.csv", ["Bender TTF to 10 % (117 degC core, 1.06 V)", "TTF_bender_h",
                                         "TTF_thesis_model_h (Table 4.4 envelope)", "amplitude_ratio_bender_over_model"], brows)

    # item 5: population factor
    prow = []
    for lab, n in [("n = 0.251 (Table 4.4 DC0, governs at 0.876 V)", 0.251), ("b = 0.30 (thesis Eq. 4.24)", 0.30)]:
        for sl, sg in [("sigma 0.70 (lower)", 0.70), ("sigma 0.82 (standard)", 0.82), ("sigma 0.94 (upper)", 0.94)]:
            prow.append(["16 nm", lab, sl, round(n * sg, 4), round(math.exp(1.2816 * n * sg), 3), round(math.exp(2.3263 * n * sg), 3)])
    prow.append(["28 nm (paper)", "n = 0.262", "sigma 0.8021 (Coutet Table 29)", round(0.262 * 0.8021, 4),
                 round(math.exp(1.2816 * 0.262 * 0.8021), 3), round(math.exp(2.3263 * 0.262 * 0.8021), 3)])
    st.write_csv("population_factor.csv", ["node", "exponent", "sigma (lognormal TTF)", "sigma_ln_amplitude",
                                           "factor_90pct", "factor_99pct"], prow)

    # ---- report
    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rr)
    import statistics as sts
    summ = []
    for name in variants:
        for th in ths:
            for wl in WORKLOADS:
                rr = [r for r in mrows if r[2] == name and r[3] == th and r[1].endswith("." + wl)]
                if not rr:
                    continue
                summ.append([name, th, wl, len(rr), round(sts.median(r[6] for r in rr), 2),
                             f"{min(r[6] for r in rr):.2f}-{max(r[6] for r in rr):.2f}",
                             round(sts.median(r[7] for r in rr), 2), f"{min(r[7] for r in rr):.2f}-{max(r[7] for r in rr):.2f}",
                             round(sts.median(r[8] for r in rr), 1), round(sts.median(r[10] for r in rr), 2)])
    st.write_csv("summary.csv", ["variant", "threshold", "workload", "designs", "bound_median_pct", "bound_range",
                                 "activity_median_pct", "activity_range", "removed_median_pct", "activity_vs_crit_median_pct"], summ)
    maxdev = max((abs(c[2] - c[3]) for c in check if c[2] != ""), default=0)
    maxdev_a = max(abs(c[4] - c[5]) for c in check)
    sb = {r[1]: r for r in bands}
    lowshare = [(r[1], r[2], (r[3] + r[11]) / r[2], (r[4] + r[5] + r[9] + r[10]) / r[2], (r[6] + r[8]) / r[2])
                for r in bands if r[2]]
    krow20 = [r for r in krows if r[1] == 175320.0]
    med = {(r[0], r[1], r[2]): r for r in summ}
    g_ = lambda v, th, wl, i: med[(v, th, wl)][i]
    findings = "\n".join([
        f"1. Edge factor: measured 2.41-3.25 at 2,000-4,000 h; with the published exponents {k20['DC1']:.2f} (DC1) to "
        f"{k20['DC0']:.2f} (DC0) at 20 years. Anchoring D to these values gives a 16 nm bound of "
        f"{g_('anchored_k20y_DC1', 0.05, 'random', 4)}-{g_('anchored_k20y_DC0', 0.05, 'random', 4)} % and an activity margin "
        f"(random) of {g_('anchored_k20y_DC1', 0.05, 'random', 6)}-{g_('anchored_k20y_DC0', 0.05, 'random', 6)} % "
        f"(medians over 6 designs), against {g_('model', 0.05, 'random', 4)} % and {g_('model', 0.05, 'random', 6)} % with the "
        f"MR 2023 model (D(0) = {dm[0]:.2f}).",
        f"2. Duty model: the thesis' per-resource fits give a bound of {g_('resource', 0.05, 'random', 4)} % and an activity "
        f"margin of {g_('resource', 0.05, 'random', 6)} % (random), the RO-level fit {g_('model', 0.05, 'random', 4)} % and "
        f"{g_('model', 0.05, 'random', 6)} %. The share of the bound removed by activity is nearly the same "
        f"({g_('resource', 0.05, 'random', 8)} % vs {g_('model', 0.05, 'random', 8)} %): the choice moves the level, not the "
        f"activity effect.",
        f"3. Threshold: activity margins (random, median) {g_('model', 0.02, 'random', 6)} / {g_('model', 0.05, 'random', 6)} / "
        f"{g_('model', 0.1, 'random', 6)} / {g_('model', 'interp', 'random', 6)} % for thresholds 0.02 / 0.05 / 0.10 / interp "
        f"(model); {g_('resource', 0.02, 'random', 6)} / {g_('resource', 0.05, 'random', 6)} / {g_('resource', 0.1, 'random', 6)} / "
        f"{g_('resource', 'interp', 'random', 6)} % (resource). The low-duty extrapolation does not carry the result: under "
        f"the random workload at most {max(x[4] for x in lowshare if x[0].endswith('.random')):.1%} of the path nets of a design lie "
        f"in 0.05 < SP <= 0.10 or 0.90 <= SP < 0.95 (aes; none in four of six designs), and the idle path nets are static or near-static (SP <= 0.05 or >= 0.95) in every design.",
        f"4. Amplitude: Bender 2020 gives {min(r[3] for r in brows):.2f}-{max(r[3] for r in brows):.2f} of the thesis model "
        f"(TTF to 10 %, indicative); no second-laboratory evidence above the thesis model.",
        f"5. Population: 16 nm factors {prow[1][4]} (90 %) and {prow[1][5]} (99 %) with the thesis' own sigma 0.82 and n = 0.251 "
        f"(range {min(r[4] for r in prow[:6])}-{max(r[4] for r in prow[:6])} and {min(r[5] for r in prow[:6])}-"
        f"{max(r[5] for r in prow[:6])}); close to the 28 nm 1.31 / 1.63, now from a 16 nm source.",
    ])
    rep = f"""
## Method
See the module docstring. One implementation per design (6 designs), workloads random and idle, 100 reported paths
each (the S15 inputs). The script reproduces S15 for the 'model' variant at threshold 0.05 (largest difference
{maxdev:.3f} percentage points in the bound and {maxdev_a:.3f} in the activity margin, check_vs_s15.csv, which also
compares the 'anchored 2.90' rows with S15 'v2_activity_alt').

## 1. Edge factor over time (kappa_growth.csv)
Fit of the S14 readings of MR 2023 Fig. 6 (100 degC, Vnom) with the published common exponents b = {B_D} (degrading edge)
and {B_I} (improving edge), amplitude by least squares through the origin. At 20 years (175,320 h):

{md(["stress", "worst edge ps", "other edge ps", "kappa (published b)", "kappa (free b)", "b worst (free)", "b other (free)"], [[r[0], r[2], r[3], r[4], (r[5] if r[5] > 0 else "undefined (mean <= 0)"), r[6], r[7]] for r in krow20])}

With exponents fitted freely to the four readings (1,000-4,000 h) the improving edge grows faster (b about 0.55-0.65)
and overtakes the degrading one before 20 years, so the RO mean would turn negative: the free fit cannot be
extrapolated, and the published common exponents are used.

The measured range used until now (2.41-3.25) is the 2,000-4,000 h value; with the published exponents the edge factor
grows to {k20['DC1']:.2f} (DC1) and {k20['DC0']:.2f} (DC0) at 20 years, as S14 extrapolated. The duty model itself
(MR 2023 Eqs. 3, 7-10, RO B) gives D(0) = {dm[0]:.3f} at 20 years because its fitted improvement amplitude is smaller
than Fig. 6 shows (S14).

## 2. Duty models (duty_curves.csv, resource_model_summary.csv)
{md(["quantity", "value"], res_summary)}

The per-resource tables give a static RO edge factor of {ro_w[0] / mean_s:.2f} and D_RO(0.5) = {ro_w[500] / mean_s:.3f},
against {dm[0]:.3f} and {dm[500]:.3f} for the RO-level fit (MR 2023): the two published fits of the same campaign disagree.
In the 'resource' variant LUTs and routing age with their own curves (LUT static worst edge {100 * lw[0]:.2f} %,
routing {100 * rw[0]:.2f} % before rescaling to g).

## 3. Margins (summary.csv; per design in margins.csv; % of the period, 20 y, 100 degC, 0.876 V)
{md(["variant", "threshold", "workload", "designs", "bound median", "bound range", "activity median", "activity range", "removed % (median)", "activity vs P-WNS"], summ)}

Path-net SP distribution (sp_bands.csv; shares of the matched path nets): exactly 0 or 1; snapped to static by the
0.05 threshold without being exactly static (0 < SP <= 0.05 or 0.95 <= SP < 1); and in the band below the lowest
measured stress duty that the 0.05 threshold leaves to the recovery fit (0.05 < SP <= 0.10 or 0.90 <= SP < 0.95):

{md(["design", "path nets", "SP = 0 or 1", "0 < SP <= 0.05 or 0.95 <= SP < 1", "0.05 < SP <= 0.10 or 0.90 <= SP < 0.95"], [[a, n, f"{b:.3f}", f"{c:.3f}", f"{e:.3f}"] for a, n, b, c, e in lowshare])}

## 4. Amplitude: Bender et al. 2020 (bender2020_ratio.csv)
Bender et al. aged the same part (XCZU3EG on Ultra96, MR 114 (2020) 113809) with free-running ring oscillators.
A drift amplitude comparable with the thesis model cannot be read from their Fig. 2: its fitted curves
(e.g. y = 9.71E+05 x^0.245 for the 1 GHz ring) are three orders of magnitude below the plotted points (about 1.5E+09
to 3E+09 Hz on an axis labelled f0 + |delta f|), so the plotted quantity is not the drift. Their time to 10 % drift at
117 degC core and 1.06 V can be compared: the thesis model (Table 4.4 envelope) reaches 10 % at {tmod:.2e} h; Bender's
values (Fig. 4 early failures, Eq. (1) scale 1.4E+08 h of the ~970 MHz rings, and that scale corrected to 0 Hz with
their Table II) give amplitude ratios Bender / model of
{', '.join(str(r[3]) for r in brows)} (n = 0.25). Bender's text and figures are not consistent with each other
(Fig. 3 caption: 1 GHz TTF about 75 % of the low-frequency TTF; Table II: 33.9 %), 117 degC is 2 K above the thesis'
fitted range, and both extrapolate to 10 %. The second laboratory therefore gives no evidence above the thesis model
(ratios 0.50-0.95); it does not support the upper end 1.49 of the S18 16 nm amplitude range (the short-window fit,
which its authors show over-predicts their own 20,000 h data).

## 5. Population factor (population_factor.csv)
{md(["node", "exponent", "sigma", "sigma ln a", "90 %", "99 %"], [[r[0], r[1], r[2], r[3], r[4], r[5]] for r in prow])}

## Findings
{findings}

## Limitations
- The 'resource' variant uses the mean of the six LUT-input amplitudes (the input of the L1 B oscillator is not stated),
  the RO-level recovery fractions of MR 2023 for both resources, and Table 3.4 L1 B delays; it is indicative.
- The kappa extrapolation assumes the published common exponents hold to 20 years; Sobas & Marc MR 2026 report a slope
  change at about 1,000 h for the RO drift (the 20,000 h data), which would lower the extrapolation.
- One implementation per design; the implementation spread is a separate study.
"""
    st.finish(rep, command=f"s24_usp_sensitivity.py {base}")
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
