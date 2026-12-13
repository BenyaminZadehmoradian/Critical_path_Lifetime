"""Study S15: element ageing model v2, re-run on every activity study.

    python3 scripts/s15_element_model_v2.py <folder with the run directories> <study_registry.csv> <PLAN_*.md>

The run directories are the Vivado activity studies of the user's machine (vivado/local_run/runs/<run_id>/
with net_activity.csv, design_paths.csv, arcs.csv, reports/des_*_Slow.txt, sim_*/activity.saif). They are
read, never written. Results go to studies/S15_element_model_v2/.

Model v1 (analyze_aged.py): element ageing a_e = w(SP) * a * d_e with a = kappa g / (1 - f_RO (1 - r)) for
logic and r times that for routing; w = 1 for quasi-static nets, a dynamic weight (WP224 0.1, ...) otherwise.
Model v2 (this study):
  * the duty acts on the edge factor, not on the mean drift: S13 (Coutet Fig. 105) and Sobas MR 2023
    (Eqs. 9-10) show that the RO-mean drift hardly changes with the duty while the asymmetry between the
    edges does. a_e = D(SP_e) * F(f_e) * g / (1 - f_RO (1 - r)) * d_e (routing: times r), where D(SP) is the
    worst-edge drift at duty SP divided by the RO-mean drift that g describes; for a static stress D is the
    kappa of the device;
  * D is continuous in the duty (piecewise linear between the measured duties at 28 nm; the published
    edge-level model at 16 nm);
  * F is the stress-frequency factor (28 nm Coutet Fig. 103; 16 nm 1 by Sobas MR 2023 p. 6);
  * constants from params/element_model_v2.yaml and the S13 / S14 results (16 nm: 0.876 V, f_RO 0.625, r 0.53);
  * one margin method, (WNS - aged WNS) / period, as v1;
  * a SAIF-match guard: share of path nets with a SAIF value per design-condition; unmatched nets get the
    largest D (conservative).
"""
from __future__ import annotations

import csv
import math
import statistics as stt
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LR = ROOT / "vivado" / "local_run"
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(LR))
import analyze_activity as A  # noqa: E402
import analyze_aged as AG  # noqa: E402
import analyze_resources as R  # noqa: E402
from fpga_aging.constants import KB_EV_PER_K  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

P = yaml.safe_load(open(ROOT / "params" / "element_model_v2.yaml", encoding="utf-8"))
S13W = ROOT / "studies" / "S13_coutet_dynamic_stress" / "weights.csv"
S14D = ROOT / "studies" / "S14_usp_parameters" / "drift.csv"
GRID = np.linspace(0.0, 1.0, 21)


# ---------------------------------------------------------------- 28 nm duty and frequency factors (S13)
def _s13():
    return list(csv.DictReader(open(S13W, encoding="utf-8")))


def duty28(condition: str):
    rows = [r for r in _s13() if r["condition"] == condition]
    worst = {float(r["series"]): float(r["value"]) for r in rows if r["quantity"] == "fig105 worst edge"}
    mean = {float(r["series"]): float(r["value"]) for r in rows if r["quantity"] == "fig105 mean edge"}
    norm = max(mean[0.0], mean[1.0])
    x = sorted(worst)
    return np.array(x), np.array([worst[a] / norm for a in x])


def freq28():
    """(f_Hz points, ratio) at 100 degC: linear in T between the 90 and 115 degC rows of Coutet Fig. 103."""
    rows = [r for r in _s13() if r["quantity"] == "fig103 frequency"]
    by = defaultdict(dict)
    for r in rows:
        tj = float(r["condition"].split()[1])
        by[tj][float(r["series"])] = float(r["ratio"])
    w = (100 - 90) / (115 - 90)
    fs = sorted(by[90.0])
    return np.array(fs), np.array([(1 - w) * by[90.0][f] + w * by[115.0][f] for f in fs])


FREQ28_F, FREQ28_R = freq28()


def ffac28(f_toggle_mhz: float | None, sp: float | None) -> float:
    if f_toggle_mhz is None or sp is None or AG.static(sp) or f_toggle_mhz <= 0:
        return 1.0 if (sp is not None and AG.static(sp)) else float(FREQ28_R[0])  # unmatched: ratio at 50 MHz (>= 1)
    f = f_toggle_mhz * 1e6 / 2.0                         # stress frequency = toggle rate / 2
    if f <= FREQ28_F[0]:
        return float(FREQ28_R[0])
    return float(np.interp(math.log(f), np.log(FREQ28_F), FREQ28_R))


# ---------------------------------------------------------------- 16 nm duty factor (Sobas MR 2023 Eqs. 3, 7-10)
def edges16(alpha: float, TK: float, V: float, t_h: float, m=P["f16"]["duty_model"]):
    kT = KB_EV_PER_K
    acc = lambda p: math.exp(p["gamma"] * (V - m["V_op"])) * math.exp(p["Ea"] / kT * (1 / m["T_op_K"] - 1 / TK))
    D, I, rc = m["degradation"], m["improvement"], m["recovery"]
    a = lambda blk, k: blk[k]["A"] * blk[k]["tau0_ps"] * acc(blk)
    eps = 1e-12
    al = min(max(alpha, eps), 1 - eps)
    rf0 = 1.0 / (1.0 + rc["B0"] * (al / (1 - al)) ** rc["beta0"])
    rf1 = 1.0 / (1.0 + rc["B1"] * ((1 - al) / al) ** rc["beta1"])
    if alpha <= 0:
        rf0, rf1 = 1.0, 0.0
    if alpha >= 1:
        rf0, rf1 = 0.0, 1.0
    fall = a(D, "DC0_fall") * ((1 - alpha) * t_h) ** D["b"] * rf0 + a(I, "DC1_fall") * (alpha * t_h) ** I["b"] * rf1
    rise = a(D, "DC1_rise") * (alpha * t_h) ** D["b"] * rf1 + a(I, "DC0_rise") * ((1 - alpha) * t_h) ** I["b"] * rf0
    return fall, rise


def duty16():
    ev = P["f16"]["evaluate"]
    TK, V, t = ev["Tj_C"] + 273.15, ev["V"], ev["years"] * 8766.0
    fr = [edges16(a, TK, V, t) for a in GRID]
    norm = max((fr[0][0] + fr[0][1]) / 2, (fr[-1][0] + fr[-1][1]) / 2)
    return GRID, np.array([max(f, r) / norm for f, r in fr]), fr


# ---------------------------------------------------------------- per-element ageing
def load_run(run: Path):
    paths, _ = A.load_activity(run)
    info = A.apply_saif(run, paths)
    sp, rate = defaultdict(dict), defaultdict(dict)
    nets_all = defaultdict(set)
    for r in paths:
        key = (r["design"], int(r["path_index"]))
        nets_all[r["design"]].add(A._norm(r["net"]))
        v = A._f(r.get("static_probability"))
        if v is not None and r.get("saif") == "1":
            sp[key][A._norm(r["net"])] = v
            rate[key][A._norm(r["net"])] = A._f(r.get("signal_rate"))
    belpin = {}
    if (run / "arcs.csv").exists():
        for r in csv.DictReader(open(run / "arcs.csv", encoding="utf-8")):
            belpin[(r["design"], int(r["path_index"]), r["in_pin"])] = r["bel_pin"].rsplit("/", 1)[-1]
    slack, part, period = {}, {}, {}
    for r in csv.DictReader(open(run / "design_paths.csv", encoding="utf-8")):
        if r["corner"] != "Slow":
            continue
        slack[(r["design"], int(r["path_index"]))] = float(r["slack_ns"])
        part[r["design"]] = r["part"]
        period[r["design"]] = float(r["period_ns"])
    return sp, rate, belpin, slack, part, period, info


def ageing_v2(els, sps, rts, bp, fam, dfun, ffun, g, f_ro, r):
    aL = g / (1.0 - f_ro * (1.0 - r))
    aR = r * aL
    tot = 0.0
    n_all = n_match = 0
    for i, e in enumerate(els):
        d = e["delay"]
        if e["kind"] == "net":
            nxt = els[i + 1] if i + 1 < len(els) else None
            pin = 0.0
            if fam == "7s" and nxt and nxt["kind"] == "cell" and nxt["ref"].startswith("LUT"):
                pin = min(AG.PIN_7S_SLOW.get(bp.get(nxt.get("in_pin") or "", "?"), 0.0), d)
            k = A._norm(e["net"])
            v, f = sps.get(k), rts.get(k)
            n_all += 1
            n_match += v is not None
            w = dfun(v) * ffun(f, v)
            tot += aR * w * (d - pin) + aL * w * pin
        else:
            nxt = next((x for x in els[i + 1:] if x["kind"] == "net"), None)
            k = A._norm(nxt["net"]) if nxt else None
            v, f = (sps.get(k), rts.get(k)) if k else (None, None)
            tot += aL * dfun(v) * ffun(f, v) * d
    return tot, n_match, n_all


def make_dfun(x, y):
    """D(SP): quasi-static nets (SP <= 0.05 or >= 0.95, analyze_activity.SP_STATIC) take the static value
    D(0) or D(1); the 16 nm recovery fit jumps steeply next to duty 0 and 1 (beta0 = 0.0934), which the
    measured duties (stress signals of MR 2023) do not resolve. Unmatched nets: the largest D."""
    ymax = float(np.max(y))

    def f(v):
        if v is None:
            return ymax
        v = 0.0 if v <= A.SP_STATIC else 1.0 if v >= 1 - A.SP_STATIC else v
        return float(np.interp(v, x, y))
    return f, ymax


def analyse_run(run: Path, cfg):
    sp, rate, belpin, slack, part, period, info = load_run(run)
    out = []
    for f in sorted((run / "reports").glob("des_*_Slow.txt")):
        d = f.name[len("des_"):-len("_Slow.txt")]
        if d not in part:
            continue
        fam = AG.family(part[d])
        c = cfg[fam]
        res = []
        nm = na = 0
        for idx, txt in R.split_reports(f.read_text(encoding="utf-8")):
            if (d, idx) not in slack:
                continue
            els = AG.elements(txt)
            if not els:
                continue
            sps, rts = sp.get((d, idx), {}), rate.get((d, idx), {})
            bp = {k[2]: v for k, v in belpin.items() if k[0] == d and k[1] == idx}
            row = {"v1_static": AG.path_ageing(els, sps, bp, fam, 1.0)[0],
                   "v1_wp224": AG.path_ageing(els, sps, bp, fam, 0.1)[0]}
            for name, (dfun, ffun) in c["cases"].items():
                t, m_, a_ = ageing_v2(els, sps, rts, bp, fam, dfun, ffun, c["g"], c["f_ro"], c["r"])
                row[name] = t
                if name == "v2_activity":
                    nm += m_
                    na += a_
            res.append((idx, slack[(d, idx)], row))
        if not res:
            continue
        wns = min(x[1] for x in res)
        Pn = period[d]
        worst0 = min(res, key=lambda x: x[1])[0]
        rec = {"run": run.name, "design": d, "part": part[d], "family": fam, "period_ns": Pn, "paths": len(res), "wns_ns": wns,
               "saif_matched_share": nm / na if na else float("nan"),
               "saif_nets_in_design": info.get(d, {}).get("nets_all", 0)}
        for name in res[0][2]:
            aged = min(x[1] - x[2][name] for x in res)
            rec[f"margin_{name}"] = (wns - aged) / Pn
            rec[f"worst_changes_{name}"] = int(min(res, key=lambda x: x[1] - x[2][name])[0] != worst0)
        out.append(rec)
    return out


def select_runs(base: Path, registry: Path, plan: Path) -> dict:
    """{run dir: None (all designs) or set of designs}: registry rows with use yes/partial and the activity
    runs of the plan with status complete. 'partial' rows list their usable designs in the scope column."""
    use = {}
    for r in csv.DictReader(open(registry, encoding="utf-8")):
        if "activity" not in r["run_id"] or r["use"] not in ("yes", "partial"):
            continue
        use[r["run_id"]] = None if r["use"] == "yes" else set(r["scope"].replace("designs", "").split())
    for line in open(plan, encoding="utf-8"):
        c = [x.strip() for x in line.split("|")]
        if len(c) > 5 and c[2] == "activity" and c[4] == "complete":
            use.setdefault(c[3], None)
    out = {}
    for rid, scope in use.items():
        p = base / rid
        if (p / "design_paths.csv").exists() and (p / "reports").exists():
            out[p] = scope
        else:
            print("missing run directory", rid, file=sys.stderr)
    return out


def build_cfg():
    """Model-v2 cases per family and the duty tables (also used by S28)."""
    x28, y28 = duty28(P["f28"]["duty_table"]["condition"])
    x28b, y28b = duty28(P["f28"]["duty_table_alt"]["condition"])
    x16, y16, fr16 = duty16()
    km = P["f16"]["kappa_measured"]["median"]
    y16m = y16 * km / float(np.max(y16))                 # measured-anchored: largest D = measured kappa
    one = lambda f, v: 1.0
    d28, d28max = make_dfun(x28, y28)
    d28b, _ = make_dfun(x28b, y28b)
    d16, d16max = make_dfun(x16, y16)
    d16m, _ = make_dfun(x16, y16m)
    fmax28 = float(np.max(FREQ28_R[FREQ28_F <= 50e6])) if (FREQ28_F <= 50e6).any() else 1.0
    cfg = {
        "7s": {"g": P["f28"]["g_delay"], "f_ro": P["f28"]["f_RO"], "r": P["f28"]["r"], "cases": {
            "v2_bound": (lambda v: d28max, lambda f, v: fmax28),
            "v2_activity": (d28, ffac28),
            "v2_activity_nofreq": (d28, one),
            "v2_activity_alt": (d28b, ffac28)}},
        "usp": {"g": P["f16"]["g_delay"], "f_ro": P["f16"]["f_RO"], "r": P["f16"]["r"], "cases": {
            "v2_bound": (lambda v: d16max, one),
            "v2_activity": (d16, one),
            "v2_activity_nofreq": (d16, one),
            "v2_activity_alt": (d16m, one)}},
    }
    return cfg, (x28, y28, x28b, y28b, x16, y16, fr16, y16m)


def main(argv=None) -> int:
    argv = argv or sys.argv
    base = Path(argv[1])
    st = Study("S15", "element_model_v2", "Element ageing model v2 on all activity studies",
               "With the duty acting on the edge factor (continuous, measured), the stress-frequency factor, the "
               "corrected 16 nm constants and a SAIF-match guard, how large is the activity-aware end-of-life "
               "margin of every design and workload, and how does it compare with model v1?")
    st.use(ROOT / "params" / "element_model_v2.yaml", S13W, S14D, Path(__file__), LR / "analyze_aged.py",
           LR / "analyze_activity.py", LR / "analyze_resources.py")
    st.cite("Coutet 2020 thesis Figs. 103 and 105 via study S13 (weights.csv)")
    st.cite("Sobas & Marc, Microelectron. Reliab. 150 (2023) 115065: Eqs. (3), (7)-(10), Table 2 (RO B, A***), B0/B1/beta0/beta1 p. 6")
    st.cite("Study S14 (16 nm g at 0.876 V, f_RO 0.625, r 0.53, measured kappa)")

    cfg, (x28, y28, x28b, y28b, x16, y16, fr16, y16m) = build_cfg()
    # duty tables as CSV
    drows = [["28nm_1.10V_115C", a, round(b, 4)] for a, b in zip(x28, y28)] + \
            [["28nm_1.50V_115C", a, round(b, 4)] for a, b in zip(x28b, y28b)] + \
            [["16nm_model_100C_0.876V_20y", round(a, 3), round(b, 4)] for a, b in zip(x16, y16)] + \
            [["16nm_model_anchored_kappa_measured", round(a, 3), round(b, 4)] for a, b in zip(x16, y16m)]
    st.write_csv("duty_factor.csv", ["table", "duty_SP", "D_worst_edge_over_RO_mean"], drows)
    st.write_csv("edges16_model.csv", ["duty", "fall_ps", "rise_ps"], [[round(a, 3), round(f, 4), round(r, 4)] for a, (f, r) in zip(x16, fr16)])
    st.write_csv("freq_factor_28nm.csv", ["stress_freq_Hz", "ratio_100C"], [[f, round(r, 4)] for f, r in zip(FREQ28_F, FREQ28_R)])

    sel = select_runs(base, Path(argv[2]), Path(argv[3]))
    st.use(Path(argv[2]), Path(argv[3]), source="study selection: study_registry.csv (use = yes / partial) and the plan "
                                               "PLAN_20261025T081610Z.md (status complete), both from the user's machine")
    runs = sorted(sel)
    allrec = []
    for run in runs:
        st.use(run / "net_activity.csv", run / "design_paths.csv", run / "arcs.csv")
        rec = [r for r in analyse_run(run, cfg) if sel[run] is None or r["design"].split(".")[0] in sel[run]]
        allrec += rec
        print(run.name, len(rec), "design-conditions", flush=True)
    keys = ["run", "design", "part", "family", "period_ns", "paths", "wns_ns", "saif_matched_share", "saif_nets_in_design"]
    cases = ["v1_static", "v1_wp224", "v2_bound", "v2_activity", "v2_activity_nofreq", "v2_activity_alt"]
    hdr = keys + [f"margin_{c}" for c in cases] + [f"worst_changes_{c}" for c in cases]
    rows = [[(round(r[k], 6) if isinstance(r[k], float) else r[k]) for k in hdr] for r in allrec]
    st.write_csv("margins.csv", hdr, rows)

    # summary per run and family
    def pct(x):
        return f"{100 * x:.2f}"
    summ = []
    for run in runs:
        rs = [r for r in allrec if r["run"] == run.name]
        if not rs:
            continue
        for r in rs:
            summ.append([run.name.split("_", 2)[-1], r["design"], pct(r["margin_v1_static"]), pct(r["margin_v1_wp224"]),
                         pct(r["margin_v2_bound"]), pct(r["margin_v2_activity"]), pct(r["margin_v2_activity_alt"]),
                         f"{r['saif_matched_share']:.2f}", "LOW" if r["saif_matched_share"] < P["common"]["saif_match_guard"] else ""])
    st.write_csv("summary.csv", ["study", "design", "v1_static_pct", "v1_wp224_pct", "v2_bound_pct", "v2_activity_pct",
                                  "v2_activity_alt_pct", "saif_matched", "guard"], summ)

    fam = defaultdict(list)
    for r in allrec:
        fam[r["family"]].append(r)
    agg = []
    for f_, rs in fam.items():
        for c in cases:
            v = [r[f"margin_{c}"] for r in rs]
            agg.append([f_, c, len(v), round(100 * min(v), 3), round(100 * stt.median(v), 3), round(100 * max(v), 3)])
        red = [1 - r["margin_v2_activity"] / r["margin_v2_bound"] for r in rs if r["margin_v2_bound"] > 0]
        agg.append([f_, "share_removed_by_activity_v2", len(red), round(100 * min(red), 1), round(100 * stt.median(red), 1), round(100 * max(red), 1)])
    st.write_csv("aggregate.csv", ["family", "case", "n", "min_pct", "median_pct", "max_pct"], agg)

    # reproduction of model v1 against the analyze_aged.py logs written on the user's machine
    repro = []
    for run in runs:
        log = base / f"{run.name}.analyze_aged.py.log"
        if not log.exists():
            continue
        st.use(log)
        for line in log.read_text(encoding="utf-8").splitlines():
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) < 9 or not c[7].endswith("%") or c[0] == "design":
                continue
            r = next((x for x in allrec if x["run"] == run.name and x["design"] == c[0]), None)
            if r is None:
                continue
            ls_, la_ = float(c[7].rstrip(" %")), float(c[8].rstrip(" %"))
            repro.append([run.name, c[0], ls_, round(100 * r["margin_v1_static"], 2), la_, round(100 * r["margin_v1_wp224"], 2)])
    st.write_csv("v1_reproduction.csv", ["run", "design", "log_margin_static_pct", "s15_v1_static_pct",
                                         "log_margin_activity_wp224_pct", "s15_v1_wp224_pct"], repro)
    dev = max([max(abs(a[2] - a[3]), abs(a[4] - a[5])) for a in repro] or [float("nan")])

    def md(header, rr):
        return "| " + " | ".join(header) + " |\n|" + "---|" * len(header) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rr)

    low = [s for s in summ if s[-1]]

    def ag(f_, c, k):
        return next(a[k] for a in agg if a[0] == f_ and a[1] == c)
    fl = [f"1. Model v1 is reproduced: {len(repro)} design-conditions compared with the analyze_aged.py logs of the user's "
          f"machine, largest difference {dev:.2f} percentage points (v1_reproduction.csv; logs print two decimals)."]
    for f_, name in (("7s", "28 nm (xc7a35t)"), ("usp", "16 nm (xczu3eg)")):
        if f_ not in fam:
            continue
        fl.append(f"{len(fl) + 1}. {name}, median over {ag(f_, 'v2_bound', 2)} design-conditions: v1 static "
                  f"{ag(f_, 'v1_static', 4):.2f} %, v1 WP224 {ag(f_, 'v1_wp224', 4):.2f} %, v2 bound {ag(f_, 'v2_bound', 4):.2f} %, "
                  f"v2 activity {ag(f_, 'v2_activity', 4):.2f} % (range {ag(f_, 'v2_activity', 3):.2f}-{ag(f_, 'v2_activity', 5):.2f} %), "
                  f"alternative duty table {ag(f_, 'v2_activity_alt', 4):.2f} %. The activity removes a median "
                  f"{ag(f_, 'share_removed_by_activity_v2', 4):.0f} % of the v2 bound (range "
                  f"{ag(f_, 'share_removed_by_activity_v2', 3):.0f}-{ag(f_, 'share_removed_by_activity_v2', 5):.0f} %).")
    if "7s" in fam:
        fl.append(f"{len(fl) + 1}. 28 nm stress frequency: with F = 1 the median v2 activity margin is "
                  f"{ag('7s', 'v2_activity_nofreq', 4):.2f} % instead of {ag('7s', 'v2_activity', 4):.2f} %.")
    fl.append(f"{len(fl) + 1}. SAIF guard: {len(low)} design-conditions below {P['common']['saif_match_guard']:.0%} of path nets "
              f"matched" + (f" ({', '.join(x[0] + '/' + x[1] for x in low[:12])})." if low else "."))
    findings = "\n".join(fl)
    rep = f"""
## Method
Model v2 (module docstring of `scripts/s15_element_model_v2.py`): element ageing
a_e = D(SP_e) F(f_e) g / (1 - f_RO (1 - r)) d_e for logic, times r for routing (net-booked LUT pin delay on
7 series moved to the LUT, as v1). D(SP) = worst-edge drift at duty SP / RO-mean drift of the static stress
that g describes; F = stress-frequency factor. Margin = (WNS - aged WNS) / period over the reported paths.
Cases: v1_static and v1_wp224 (model v1, reproduced); v2_bound (largest D and F for every element, no
activity); v2_activity (D and F from each net's SAIF); v2_activity_nofreq (F = 1); v2_activity_alt (28 nm:
D from the 1.50 V table; 16 nm: D scaled so that its maximum equals the measured kappa of S14).
Constants: 28 nm g {P['f28']['g_delay']}, f_RO {P['f28']['f_RO']}, r {P['f28']['r']}; 16 nm g {P['f16']['g_delay']} (0.876 V),
f_RO {P['f16']['f_RO']}, r {P['f16']['r']}. Inputs: {len(runs)} activity run directories (copied read-only from the
user's machine, hashes in study.json), {len(allrec)} design-conditions.

Duty factor D (duty_factor.csv):

{md(["table", "SP 0", "0.25", "0.5", "0.75", "1"], [["28 nm 1.10 V", *[f"{v:.3f}" for v in y28]], ["28 nm 1.50 V", *[f"{v:.3f}" for v in y28b]], ["16 nm model", *[f"{float(np.interp(a, x16, y16)):.3f}" for a in (0, .25, .5, .75, 1)]], ["16 nm anchored", *[f"{float(np.interp(a, x16, y16m)):.3f}" for a in (0, .25, .5, .75, 1)]]])}

28 nm frequency factor at 100 degC (freq_factor_28nm.csv): {", ".join(f"{f / 1e6:.0f} MHz {r:.3f}" for f, r in zip(FREQ28_F, FREQ28_R))}.

## Results
Aggregate over all design-conditions (aggregate.csv; margins in % of the period):

{md(["family", "case", "n", "min", "median", "max"], agg)}

Per design-condition (summary.csv):

{md(["study", "design", "v1 static", "v1 wp224", "v2 bound", "v2 activity", "v2 alt", "SAIF matched", "guard"], summ)}

## Findings
{findings}

## Limitations
- The worst edge is applied to every element (STA does not tell which edge each element sees); this is
  the conservative choice.
- 28 nm duty table: one RO, 115 degC, 1.10 V, 12,000 h; frequency table measured at 1.5 V only.
- 16 nm duty model: Table 2 RO B parameters with the common exponents; at 4000 h / 100 degC / Vnom its
  improving edge is smaller than the MR 2023 Fig. 6 reading (S14), hence the anchored variant.
- Cells are stressed like their output net (as v1); the LUT input transistors see the input nets.
"""
    st.finish(rep, command=f"s15_element_model_v2.py <runs: {len(runs)} activity studies>")
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
