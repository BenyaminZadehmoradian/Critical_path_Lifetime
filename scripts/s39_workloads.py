# ruff: noqa: B023  (the lambdas are used inside their iteration)
"""Study S39: real program, idle, net aliases and timing-simulated activity on the deep path lists (plan items V7, V10, V12, V13).

    python3 scripts/s39_workloads.py <runs folder>

The fresh paths are those of S35 (up to 2000 setup paths per implementation, 10 per endpoint) and stay the same; only the
source of the net activity changes. Element model v2 and its rules as in S15 / S35.
  V7   picorv32: path nets without a SAIF value (distributed-RAM pins) took the largest duty factor. deep_nets.csv lists the
       segments and the parent net that Vivado joins to each net; a net without a value now takes that of a segment that has one.
       'direct' = names as before, 'alias' = with segments. The alias rule is used for every picorv32 result below.
  V12  picorv32 with Dhrystone (2 ms, seven implementations) against the random-instruction firmware.
  V13  serv and xgmii_tx with the idle workload (random: S35).
  V10  activity from the SDF timing simulation (glitches included) against the functional simulation, shortest-period
       implementations, only simulations without any setup / hold message after the stimulus fix
       and in which the design runs
       (docs/review_2026-11-18/TIMING_SIM_STIMULUS.md; blake2s on xczu3eg has one message and is marked).
"""
from __future__ import annotations

import csv
import statistics as S
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))
import s26_checks_v2 as S26  # noqa: E402
import s35_nworst_ageing as S35  # noqa: E402
from fpga_aging.params import load_device  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

M, AG, A, R = S26.M, S26.AG, S26.A, S26.R
P7, PU = "xc7a35tcpg236-1", "xczu3eg-sbva484-1-i"
DEEP = {P7: "20261120T111536Z_activity_deep_a35t", PU: "20261122T100058Z_activity_deep_zu3eg"}
DEEP_PICO = {P7: "20261208T143919Z_activity_deep_picorv32_a35t", PU: "20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg"}
DHRY = {P7: "20261208T190448Z_activity_dhry_a35t_fix", PU: "20261209T221407Z_activity_dhry_zu3eg"}
TIMING = {P7: "20261214T100533Z_activity_tightx_infix_a35t", PU: "20261214T131905Z_activity_tightx_infix_zu3eg"}
CLEAN = [("aes", P7), ("sha256", P7), ("xgmii_tx", P7), ("chacha", P7), ("blake2s", P7), ("sha256", PU), ("sha512", PU), ("chacha", PU), ("blake2s", PU)]
IMPLS = ("Default", "Explore", "ExtraTimingOpt", "ExtraNetDelay_high", "WLDrivenBlockPlacement", "tight", "tightb")
S35M = ROOT / "studies" / "S35_nworst_ageing" / "margins.csv"


def read_saif(f: Path, base: str):
    """SAIF of the design; the testbench block (Dhrystone: one million memory bits) is skipped before parsing."""
    strip = f"{A._tb_module(base)}/dut"
    if f.stat().st_size < 30e6:
        nets, dur = A.parse_saif(f, strip=strip)
    else:
        head, body, top = [], [], False
        with open(f, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if body or line.strip().startswith("(INSTANCE  dut"):
                    body.append(line)
                elif not top:
                    head.append(line)
                    top = "(INSTANCE" in line
        with tempfile.NamedTemporaryFile("w", suffix=".saif", encoding="utf-8") as t:
            t.write("".join(head + body))
            t.flush()
            nets, dur = A.parse_saif(Path(t.name), strip=strip)
    sp = {n: v[1] / (v[0] + v[1]) for n, v in nets.items() if v[0] + v[1] > 0}
    return sp, {n: nets[n][2] / dur / 1e6 for n in sp}


def add_aliases(sp, rt, alias):
    n = 0
    for net, segs in alias.items():
        if net in sp:
            continue
        s = next((x for x in segs if x in sp), None)
        if s is not None:
            sp[net], rt[net] = sp[s], rt[s]
            n += 1
    return n


def running_share(func: Path, sdf: Path, base: str) -> tuple[float, float]:
    """(share of the nets that toggle in the functional simulation and also toggle in the SDF simulation, ratio of all transitions)."""
    _, rf = read_saif(func, base)
    _, rs = read_saif(sdf, base)
    act = [n for n, r in rf.items() if r > 0.1 and n in rs]                  # more than 5 transitions in 50 us
    return sum(rs[n] > 0.1 for n in act) / len(act), sum(rs.values()) / sum(rf.values())


def hci_over_bti(rate_mtps: float) -> float:
    """HCI drift (Coutet Eq. (115), frequency = transitions / 2) in % of the BTI drift; 28 nm, 20 years, 100 degC, 1.05 V."""
    d, t, tk = load_device("artix7"), 20 * 8766.0, 373.15
    bti = max(abs(float(d.bti[k].drift_percent(t, tk, 1.05))) for k in ("DC0_exp", "DC1_exp"))
    return 100 * abs(float(d.hci.drift_percent(3600 * t, tk, 1.05, rate_mtps * 1e6 / 2))) / bti


def job(a):
    kind, run, label, paths, pins, alias, saifs = a
    base, _, part = label.split(".")
    fam = AG.family(part)
    c = S26.cfg_v2()[fam]
    reps = []
    for idx, txt in R.split_reports((run / "reports" / f"deep_nworst_{label}.txt").read_text(encoding="utf-8")):
        els = AG.elements(txt)
        if els and idx in paths:
            reps.append((idx, paths[idx][0], paths[idx][1], els))
    wns, req = min(x[1] for x in reps), max(x[2] for x in reps)
    out = []
    for wl, f, use_alias in saifs:
        sp, rt = read_saif(f, base)
        na = add_aliases(sp, rt, alias) if use_alias else 0
        nm = nt = 0
        best = None
        flat = float("inf")                                                 # stress-frequency factor fixed at its value up to 50 MHz
        f0 = float(M.FREQ28_R[0]) if fam == "7s" else 1.0
        for idx, s, _, els in reps:
            t, m_, n_ = M.ageing_v2(els, sp, rt, pins, fam, *c["act"], c["g"], c["f_ro"], c["r"])
            nm, nt = nm + m_, nt + n_
            if kind == "timing":
                flat = min(flat, s - M.ageing_v2(els, sp, rt, pins, fam, c["act"][0], lambda f_, v: 1.0 if v is not None and AG.static(v) else f0,
                                                 c["g"], c["f_ro"], c["r"])[0])
            if best is None or s - t < best[0]:
                best = (s - t, idx, els)
        nets = {A._norm(e["net"]) for e in best[2] if e["kind"] == "net"}
        qs = sum(AG.static(sp[n]) for n in nets if n in sp)
        out.append([kind, part, base, label.split(".")[1], wl, req, round(wns, 4), round(nm / nt, 4), na,
                    round(100 * (wns - best[0]) / (req - wns), 3), best[1], len(nets), qs,
                    round(100 * (wns - flat) / (req - wns), 3) if kind == "timing" else "",
                    round(max(rt.get(A._norm(e["net"]), 0.0) for *_, els in reps for e in els if e["kind"] == "net"), 1)])
    return out


def main(argv=None) -> int:
    argv = argv or sys.argv
    base = Path(argv[1])
    st = Study("S39", "workloads", "Dhrystone, idle, net aliases and timing-simulated activity on the deep path lists",
               "How far do the margins move with a real program instead of the synthetic workload, for two further designs at idle, "
               "when RAM pin nets get their simulated activity, and when glitches are simulated?")
    st.use(Path(__file__), HERE / "s35_nworst_ageing.py", HERE / "s26_checks_v2.py", HERE / "s15_element_model_v2.py", S35M,
           ROOT / "docs" / "review_2026-11-18" / "TIMING_SIM_STIMULUS.md")
    st.cite("Studies S15, S29, S35; Dhrystone 2.1 from the picorv32 repository (vivado/local_run/tb/dhrystone)")
    jobs = []
    for part in (P7, PU):
        run, prun = base / DEEP[part], base / DEEP_PICO[part]
        for r in (run, prun):
            st.use(r / "deep_paths.csv", r / "deep_luts.csv")
        paths, pins = S35.load(run)
        ppaths, ppins = S35.load(prun)
        st.use(prun / "deep_nets.csv")
        alias = defaultdict(dict)
        for r in csv.DictReader(open(prun / "deep_nets.csv", encoding="utf-8")):
            alias[r["impl"]][A._norm(r["net"])] = [A._norm(x) for x in [*r["segments"].split("|"), r["parent"]] if x]
        for i in IMPLS:
            k = f"picorv32.{i}.{part}"
            rnd = prun / f"sim_picorv32.{i}.random.{part}" / "activity.saif"
            dh = base / DHRY[part] / f"sim_picorv32.{i}.dhry.{part}" / "activity.saif"
            jobs.append(("picorv32", prun, k, ppaths[k], ppins[k], alias[k], [("random_direct", rnd, False), ("random", rnd, True), ("dhrystone", dh, True)]))
            for d in ("serv", "xgmii_tx"):
                k = f"{d}.{i}.{part}"
                jobs.append(("new", run, k, paths[k], pins[k], {}, [(w, run / f"sim_{d}.{i}.{w}.{part}" / "activity.saif", False) for w in ("random", "idle")]))
        for d, p in CLEAN:
            if p == part:
                k = f"{d}.tightb.{part}"
                r = prun if d == "blake2s" and part == PU else run
                pp, qq = (ppaths, ppins) if r is prun else (paths, pins)
                jobs.append(("timing", r, k, pp[k], qq[k], {}, [("functional", r / f"sim_{d}.tightb.random.{part}" / "activity.saif", False),
                                                               ("sdf", base / TIMING[part] / f"sim_{d}.tightb.timing.{part}" / "activity.saif", False)]))
    for _, run, k, *_, saifs in jobs:
        st.use(run / "reports" / f"deep_nworst_{k}.txt", *[f for _, f, _ in saifs])
    # periods of the runs that supply only a SAIF must be those of the paths
    per = {}
    for part in (P7, PU):
        st.use(base / DHRY[part] / "design_paths.csv", base / TIMING[part] / "periods.csv")
        for r in csv.DictReader(open(base / DHRY[part] / "design_paths.csv", encoding="utf-8")):
            per[("picorv32", r["design"].split(".")[1], part, "dhrystone")] = float(r["period_ns"])
        for r in csv.DictReader(open(base / TIMING[part] / "periods.csv", encoding="utf-8")):
            per[(r["design"], "tightb", part, "sdf")] = float(r["period_ns"])
    with ProcessPoolExecutor(2) as ex:
        rows = [r for o in ex.map(job, jobs) for r in o]
    bad = [r for r in rows if (r[2], r[3], r[1], r[4]) in per and abs(per[(r[2], r[3], r[1], r[4])] - r[5]) > 1e-3]
    H = ["set", "part", "design", "impl", "activity", "period_ns", "wns_ns", "saif_matched_share", "nets_from_alias", "margin_pct",
         "worst_aged_path_index", "nets_on_worst_path", "quasi_static_nets", "margin_no_frequency_factor_pct", "largest_toggle_rate_on_paths_Mtps"]
    st.write_csv("margins.csv", H, rows)
    m = {(r[1], r[2], r[3], r[4]): r[9] for r in rows}
    bound = {(r["part"], r["design"], r["impl"]): float(r["margin_all_paths_pct"]) for r in csv.DictReader(open(S35M, encoding="utf-8")) if r["case"] == "bound"}
    s35 = {(r["part"], r["design"], r["impl"]): float(r["margin_all_paths_pct"]) for r in csv.DictReader(open(S35M, encoding="utf-8")) if r["case"] == "activity"}
    dev = max(abs(m[(r[1], r[2], r[3], w)] - s35[(r[1], r[2], r[3])]) for r in rows for w in ("random_direct", "random", "functional")
              if r[4] == w and not (r[2] == "picorv32" and w == "random"))
    summ = []
    for part in (P7, PU):
        for d, wls in (("picorv32", ("random_direct", "random", "dhrystone")), ("serv", ("random", "idle")), ("xgmii_tx", ("random", "idle"))):
            for w in wls:
                v = [m[(part, d, i, w)] for i in IMPLS]
                b = S.median(bound[(part, d, i)] for i in IMPLS)
                cov = [r[7] for r in rows if (r[1], r[2], r[4]) == (part, d, w)]
                summ.append([part, d, w, len(v), round(S.median(v), 3), min(v), max(v), round(b, 3), min(cov)])
    HS = ["part", "design", "activity", "implementations", "median_margin_pct", "min_pct", "max_pct", "median_bound_pct", "smallest_matched_share"]
    st.write_csv("summary.csv", HS, summ)
    flat = {(r[1], r[2], r[4]): r[13] for r in rows if r[0] == "timing"}
    top = {(r[1], r[2], r[4]): r[14] for r in rows if r[0] == "timing"}
    tim = []
    for d, p in CLEAN:
        fu = next(f for k, r, q, *_, sf in jobs if k == "timing" and q == f"{d}.tightb.{p}" for w, f, _ in sf if w == "functional")
        sd = base / TIMING[p] / f"sim_{d}.tightb.timing.{p}" / "activity.saif"
        run_, ratio = running_share(fu, sd, d)
        a_, b_ = m[(p, d, "tightb", "functional")], m[(p, d, "tightb", "sdf")]
        ok = "design not running: excluded" if run_ < 0.9 else ("one message" if (d, p) == ("blake2s", PU) else "usable")
        tim.append([p, d, round(run_, 3), round(ratio, 3), a_, b_, round(b_ - a_, 3), flat[(p, d, "functional")], flat[(p, d, "sdf")],
                    round(flat[(p, d, "sdf")] - flat[(p, d, "functional")], 3), top[(p, d, "sdf")],
                    round(hci_over_bti(top[(p, d, "sdf")]), 2) if p == P7 else "", ok])
    HT = ["part", "design", "active_nets_also_active_in_sdf", "transitions_sdf_over_functional", "margin_functional_pct", "margin_sdf_pct",
          "difference_pp", "margin_functional_no_F_pct", "margin_sdf_no_F_pct", "difference_no_F_pp",
          "largest_toggle_rate_on_paths_sdf_Mtps", "hci_pct_of_bti", "status"]
    st.write_csv("timing_vs_functional.csv", HT, tim)
    pair = [[p, i, m[(p, "picorv32", i, "random_direct")], m[(p, "picorv32", i, "random")], m[(p, "picorv32", i, "dhrystone")],
             round(m[(p, "picorv32", i, "random")] - m[(p, "picorv32", i, "random_direct")], 3),
             round(m[(p, "picorv32", i, "dhrystone")] - m[(p, "picorv32", i, "random")], 3)] for p in (P7, PU) for i in IMPLS]
    HP = ["part", "impl", "random_direct_pct", "random_pct", "dhrystone_pct", "alias_effect_pp", "dhrystone_minus_random_pp"]
    st.write_csv("picorv32.csv", HP, pair)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)

    rep = f"""## Medians over the seven implementations

{md(HS, summ)}

Margins: (WNS - aged WNS) / critical delay in %, all listed paths aged. random_direct: names matched as in S29 / S35.

## picorv32: net aliases (V7) and Dhrystone (V12)

{md(HP, pair)}

## Timing simulation against functional simulation (V10)

{md(HT, tim)}

All nine simulations have no (or one) setup / hold message. A design that does not run has none either: rows where fewer than 90 % of the
functionally active nets toggle are excluded. 'no_F': stress-frequency factor held at its value up to 50 MHz (28 nm only; the factor was
measured at 1.5 V with square waves, not with glitches). HCI in % of the BTI drift (28 nm): Coutet Eq. (115), a trend model fitted below
60 degC, at 100 degC, 1.05 V, 20 years and the largest toggle rate on any net of the listed paths.

## Checks

random_direct, random (serv, xgmii_tx) and functional reproduce S35 within {dev:.4f} pp. Period of the Dhrystone and SDF runs different from the
period of the paths: {len(bad)} cases.
"""
    st.finish(rep, command="python3 scripts/s39_workloads.py <runs>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
