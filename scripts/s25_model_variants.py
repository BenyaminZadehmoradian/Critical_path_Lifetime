"""Study S25: how much does the element ageing model change the end-of-life margin? Variants against model v2.

    python3 scripts/s25_model_variants.py <folder with the run directories>

Run directories (read only): the workload studies 20261022T120331Z_activity_wl_{a35t,zu3eg} (aes, picorv32,
sha256) and 20261025T*_activity_act6_{a35t,zu3eg} (sha512, chacha, blake2s), each with reports/des_*_Slow.txt,
design_paths.csv, net_activity.csv, arcs.csv and sim_<design>.<workload>/activity.saif; the routed functional
netlist sim_<design>.random/netlist.v (write_verilog -mode funcsim; the netlists of the random, constant and
idle simulations of one design differ only in the output path printed in their header comment).

Variants, per design, workload random and idle, both parts (the element list of every reported path and its
slack as in S15; margin = (WNS - min(slack - ageing)) / P, also relative to the critical delay P - WNS):
  a naive         every element ages by g (RO-mean delay drift): no edge factor, no logic/routing split.
  b kappa_g       every element ages by D_max g (worst static edge, kappa), no logic/routing split.
  c v2_bound      S15 bound (largest D and F on every element, logic/routing split, 7-series pin split).
  d v2_activity   S15 activity case (the reference of this study).
  e worst_pin     as d, but a LUT cell ages with the largest D of its output net and of all its input-pin nets
                  (SP of each input-pin net from the full SAIF, connections from the netlist); S15 stresses a cell
                  like its output net only.
  f r_dc0 / r_dc1 as d with the routing ratio r of every routing element set to Stott et al. FPL 2010 R24/LUT
                  delay increase under DC0 (169/266 = 0.64) or DC1 (2/29 = 0.07) stress; r_state: r = 0.64 for nets
                  with SP <= 0.05, 0.07 for SP >= 0.95, the mean of the LF and HF ratios (80/144, 95/161) for the
                  others. The logic coefficient a_L stays calibrated with the r of S15 (the RO behind g).
                  Stott's numbers are 65 nm Cyclone III measurements: a sensitivity, not a 28/16 nm model.
  g sp_thr_0.02 / sp_thr_0.10   as d with the quasi-static threshold 0.05 of S15 replaced.
"""
from __future__ import annotations

import csv
import re
import statistics as stt
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import s15_element_model_v2 as M  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

A, AG, R, P = M.A, M.AG, M.R, M.P
RUNS = ["20261022T120331Z_activity_wl_a35t", "20261022T120331Z_activity_wl_zu3eg",
        "20261025T095925Z_activity_act6_a35t", "20261025T105903Z_activity_act6_zu3eg"]
WORKLOADS = ("random", "idle")
# Stott, Wong, Cheung, FPL 2010 (sources/txt/stott2010_fpl_degradation-mitigation.txt): mean delay increase of
# the R24 interconnect circuits (Fig. 7, lines 438-464) and of the LUT circuits (Fig. 5, lines 319-381) after
# 1000 h, by stress regime.
STOTT = {"DC0": (169, 266), "DC1": (2, 29), "LF": (80, 144), "HF": (95, 161)}
R_DC0 = STOTT["DC0"][0] / STOTT["DC0"][1]
R_DC1 = STOTT["DC1"][0] / STOTT["DC1"][1]
R_DYN = (STOTT["LF"][0] / STOTT["LF"][1] + STOTT["HF"][0] / STOTT["HF"][1]) / 2


# ---------------------------------------------------------------- netlist: LUT cell -> pin nets
def _skip_paren(s: str, i: int) -> int:
    d = 0
    while i < len(s):
        if s[i] == "(":
            d += 1
        elif s[i] == ")":
            d -= 1
            if d == 0:
                return i + 1
        i += 1
    return i


def lut_pins(netlist: Path, top: str) -> dict[str, dict[str, str]]:
    """{hierarchical LUT cell name: {pin: hierarchical net name}} of a write_verilog -mode funcsim netlist.
    Constant inputs (1'b0 ...) are dropped."""
    txt = netlist.read_text(encoding="utf-8", errors="replace")
    txt = re.sub(r"\(\*.*?\*\)", "", txt, flags=re.S)
    txt = re.sub(r"//[^\n]*", "", txt)
    mods = {m.group(1): m.group(2) for m in re.finditer(r"\bmodule\s+(\S+?)\s*(?:\(|;)(.*?)\bendmodule", txt, re.S)}
    per = {}
    for mod, body in mods.items():
        luts, subs = {}, {}
        for st in body.split(";"):
            s = st.strip()
            m = re.match(r"(\S+)\s*", s)
            if not m:
                continue
            typ = m.group(1)
            if not (typ.startswith("LUT") or typ in mods):
                continue
            i = m.end()
            if i < len(s) and s[i] == "#":
                i = _skip_paren(s, s.index("(", i))
            rest = s[i:].lstrip()
            if rest.startswith("\\"):
                k = re.match(r"\\(\S+)", rest)
                name, rest = k.group(1), rest[k.end():]
            else:
                k = re.match(r"(\S+?)\s*\(", rest)
                if not k:
                    continue
                name, rest = k.group(1), rest[len(k.group(1)):]
            if typ.startswith("LUT"):
                pins = {pm.group(1): pm.group(2).strip()
                        for pm in re.finditer(r"\.(I\d|O)\s*\(\s*((?:\\\S+\s)|[^()\s]+)\s*\)", rest)}
                luts[name] = pins
            else:
                subs[name] = typ
        per[mod] = (luts, subs)
    out = {}

    def walk(mod, prefix):
        luts, subs = per[mod]
        for n, pins in luts.items():
            out[A._norm(prefix + n)] = {p: A._norm(prefix + v) for p, v in pins.items() if not re.match(r"\d+'", v)}
        for n, t in subs.items():
            walk(t, prefix + n + "/")
    walk(top, "")
    return out


# ---------------------------------------------------------------- ageing with variants
def ageing(els, sps, rts, bp, fam, dfun, ffun, g, f_ro, r_cal, *, r_of=None, cell_d=None):
    """S15 ageing_v2 with two hooks: r_of(sp) gives the routing ratio of a routing element (default r_cal),
    cell_d(element, D_out) gives the duty factor of a cell (default D of its output net)."""
    aL = g / (1.0 - f_ro * (1.0 - r_cal))
    tot = 0.0
    for i, e in enumerate(els):
        d = e["delay"]
        if e["kind"] == "net":
            nxt = els[i + 1] if i + 1 < len(els) else None
            pin = 0.0
            if fam == "7s" and nxt and nxt["kind"] == "cell" and nxt["ref"].startswith("LUT"):
                pin = min(AG.PIN_7S_SLOW.get(bp.get(nxt.get("in_pin") or "", "?"), 0.0), d)
            k = A._norm(e["net"])
            v, f = sps.get(k), rts.get(k)
            w = dfun(v) * ffun(f, v)
            rr = r_of(v) if r_of else r_cal
            tot += rr * aL * w * (d - pin) + aL * w * pin
        else:
            nxt = next((x for x in els[i + 1:] if x["kind"] == "net"), None)
            k = A._norm(nxt["net"]) if nxt else None
            v, f = (sps.get(k), rts.get(k)) if k else (None, None)
            dv = dfun(v)
            if cell_d:
                dv = cell_d(e, dv)
            tot += aL * dv * ffun(f, v) * d
    return tot


def margin(res, P_ns):
    """res: [(slack, ageing)]; returns (WNS - aged WNS) / P and / (P - WNS) in %."""
    wns = min(s for s, _ in res)
    aged = min(s - a for s, a in res)
    return 100 * (wns - aged) / P_ns, 100 * (wns - aged) / (P_ns - wns), wns


def main(argv=None) -> int:
    argv = argv or sys.argv
    base = Path(argv[1])
    st = Study("S25", "model_variants", "Element-model variants against model v2: naive, uniform kappa g, worst LUT pin, "
               "routing ratio by stress state, quasi-static threshold",
               "Does the structure of the element ageing model (edge factor, logic/routing split, which net stresses a LUT, "
               "the routing ratio and the quasi-static threshold) change the end-of-life margin by more than the spread of "
               "the drift amplitude between 28 nm data sets?")
    st.use(Path(__file__), HERE / "s15_element_model_v2.py", ROOT / "params" / "element_model_v2.yaml",
           ROOT / "studies" / "S15_element_model_v2" / "margins.csv")
    st.use(ROOT / "sources" / "stott2010_fpl_degradation-mitigation.pdf",
           source="Stott, Wong, Cheung, FPL 2010: Fig. 5 (LUT circuits DC0 +266 ps, DC1 +29, LF +144, HF +161 ps) and "
                  "Fig. 7 (R24 interconnect DC0 +169, DC1 +2, LF +80, HF +95 ps), 1000 h; "
                  "sources/txt/stott2010_fpl_degradation-mitigation.txt lines 319-381 and 438-464")
    st.cite("Study S15 (model v2 constants, duty and frequency factors); S16 (amplitude ratios 0.54-2.62)")
    st.cite("docs/review_2026-10-28/SYNTHESIS.md items R-12, R-13; R3 (worst-pin screening), R10 (naive comparison)")

    x28, y28 = M.duty28(P["f28"]["duty_table"]["condition"])
    x16, y16, _ = M.duty16()
    d28, d28max = M.make_dfun(x28, y28)
    d16, d16max = M.make_dfun(x16, y16)
    fmax28 = float(max(M.FREQ28_R[M.FREQ28_F <= 50e6]))
    one = lambda f, v: 1.0
    cfg = {"7s": dict(g=P["f28"]["g_delay"], f_ro=P["f28"]["f_RO"], r=P["f28"]["r"], d=d28, dmax=d28max, f=M.ffac28, fmax=fmax28),
           "usp": dict(g=P["f16"]["g_delay"], f_ro=P["f16"]["f_RO"], r=P["f16"]["r"], d=d16, dmax=d16max, f=one, fmax=1.0)}
    s15 = {(r["run"], r["design"]): r for r in csv.DictReader(open(ROOT / "studies" / "S15_element_model_v2" / "margins.csv", encoding="utf-8"))}

    rows, cover, checks = [], [], []
    for rid in RUNS:
        run = base / rid
        st.use(run / "design_paths.csv", run / "net_activity.csv", run / "arcs.csv")
        sp, rate, belpin, slack, part, period, _ = M.load_run(run)
        for f in sorted((run / "reports").glob("des_*_Slow.txt")):
            dname = f.name[len("des_"):-len("_Slow.txt")]
            dbase, _, wl = dname.partition(".")
            if wl not in WORKLOADS or dname not in part:
                continue
            st.use(f)
            fam = AG.family(part[dname])
            c = cfg[fam]
            saif = run / f"sim_{dname}" / "activity.saif"
            nl = run / f"sim_{dbase}.random" / "netlist.v"
            st.use(saif, nl)
            nets, _dur = A.parse_saif(saif, strip=f"{A._tb_module(dname)}/dut")
            spall = {k: t1 / (t0 + t1) for k, (t0, t1, tc) in nets.items() if t0 + t1 > 0}
            pins = lut_pins(nl, dbase)
            n_lut = n_lut_found = n_in = n_in_sp = 0

            def worst_pin(e, dout, dfun):
                nonlocal n_lut, n_lut_found, n_in, n_in_sp
                if not e["ref"].startswith("LUT") or not e.get("in_pin"):
                    return dout
                cell = A._norm(e["in_pin"].rsplit("/", 1)[0])
                n_lut += 1
                pm = pins.get(cell)
                if pm is None:
                    return dout
                n_lut_found += 1
                ds = [dout]
                for p, net in pm.items():
                    if p == "O":
                        continue
                    n_in += 1
                    v = spall.get(net)
                    if v is not None:
                        n_in_sp += 1
                        ds.append(dfun(v))
                return max(ds)

            def r_state(v):
                if v is None:
                    return R_DC0
                if v <= A.SP_STATIC:
                    return R_DC0
                if v >= 1 - A.SP_STATIC:
                    return R_DC1
                return R_DYN

            variants = {
                "a_naive": lambda els, sps, rts, bp: c["g"] * sum(e["delay"] for e in els),
                "b_kappa_g": lambda els, sps, rts, bp: c["dmax"] * c["g"] * sum(e["delay"] for e in els),
                "c_v2_bound": lambda els, sps, rts, bp: ageing(els, sps, rts, bp, fam, lambda v: c["dmax"], lambda f_, v: c["fmax"], c["g"], c["f_ro"], c["r"]),
                "d_v2_activity": lambda els, sps, rts, bp: ageing(els, sps, rts, bp, fam, c["d"], c["f"], c["g"], c["f_ro"], c["r"]),
                "e_worst_pin": lambda els, sps, rts, bp: ageing(els, sps, rts, bp, fam, c["d"], c["f"], c["g"], c["f_ro"], c["r"],
                                                                  cell_d=lambda e, dv: worst_pin(e, dv, c["d"])),
                "f_r_dc0": lambda els, sps, rts, bp: ageing(els, sps, rts, bp, fam, c["d"], c["f"], c["g"], c["f_ro"], c["r"], r_of=lambda v: R_DC0),
                "f_r_dc1": lambda els, sps, rts, bp: ageing(els, sps, rts, bp, fam, c["d"], c["f"], c["g"], c["f_ro"], c["r"], r_of=lambda v: R_DC1),
                "f_r_state": lambda els, sps, rts, bp: ageing(els, sps, rts, bp, fam, c["d"], c["f"], c["g"], c["f_ro"], c["r"], r_of=r_state),
            }
            res = defaultdict(list)
            reps = R.split_reports(f.read_text(encoding="utf-8"))
            parsed = []
            for idx, txt in reps:
                if (dname, idx) not in slack:
                    continue
                els = AG.elements(txt)
                if not els:
                    continue
                bp = {k[2]: v for k, v in belpin.items() if k[0] == dname and k[1] == idx}
                parsed.append((idx, els, sp.get((dname, idx), {}), rate.get((dname, idx), {}), bp))
            for idx, els, sps, rts, bp in parsed:
                for name, fn in variants.items():
                    res[name].append((slack[(dname, idx)], fn(els, sps, rts, bp)))
            # quasi-static threshold variants (make_dfun and ffac28 read A.SP_STATIC at call time)
            keep = A.SP_STATIC
            for thr in (0.02, 0.10):
                A.SP_STATIC = thr
                try:
                    for idx, els, sps, rts, bp in parsed:
                        res[f"g_sp_thr_{thr:.2f}"].append((slack[(dname, idx)], ageing(els, sps, rts, bp, fam, c["d"], c["f"], c["g"], c["f_ro"], c["r"])))
                finally:
                    A.SP_STATIC = keep
            Pn = period[dname]
            ref = margin(res["d_v2_activity"], Pn)
            for name in res:
                mP, mC, wns = margin(res[name], Pn)
                rows.append([part[dname], dbase, wl, Pn, round(wns, 3), name, round(mP, 4), round(mC, 4),
                             round(100 * (mP / ref[0] - 1), 1)])
            s = s15.get((rid, dname))
            if s:
                checks.append([part[dname], dname, round(100 * float(s["margin_v2_bound"]), 4), round(margin(res["c_v2_bound"], Pn)[0], 4),
                               round(100 * float(s["margin_v2_activity"]), 4), round(ref[0], 4)])
            cover.append([part[dname], dname, n_lut, n_lut_found, n_in, n_in_sp,
                          round(n_lut_found / n_lut, 4) if n_lut else "", round(n_in_sp / n_in, 4) if n_in else ""])
            print(rid, dname, "done", flush=True)

    hdr = ["part", "design", "workload", "period_ns", "wns_ns", "variant", "margin_pct_of_P", "margin_pct_of_critical_delay",
           "change_vs_v2_activity_pct"]
    st.write_csv("variants.csv", hdr, rows)
    st.write_csv("check_vs_s15.csv", ["part", "design", "s15_bound_pct", "s25_bound_pct", "s15_activity_pct", "s25_activity_pct"], checks)
    st.write_csv("worst_pin_coverage.csv", ["part", "design", "lut_arcs_on_paths", "lut_cells_found_in_netlist", "lut_input_pins",
                                            "lut_input_pins_with_saif", "share_cells_found", "share_pins_with_saif"], cover)

    # summary per variant and part over designs (random and idle)
    names = sorted({r[5] for r in rows})
    summ = []
    for part in sorted({r[0] for r in rows}):
        for wl in WORKLOADS:
            for n in names:
                ch = [r[8] for r in rows if r[0] == part and r[2] == wl and r[5] == n]
                mv = [r[6] for r in rows if r[0] == part and r[2] == wl and r[5] == n]
                if ch:
                    summ.append([part, wl, n, len(ch), round(stt.median(mv), 3), f"{min(mv):.2f}-{max(mv):.2f}",
                                 round(stt.median(ch), 1), f"{min(ch):.1f}-{max(ch):.1f}"])
    st.write_csv("summary.csv", ["part", "workload", "variant", "designs", "margin_P_median", "margin_P_range",
                                 "change_vs_v2_activity_median_pct", "change_range_pct"], summ)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)
    maxdev = max(abs(a - b) for _, _, a, b, _, _ in checks) if checks else float("nan")
    maxdev2 = max(abs(a - b) for _, _, _, _, a, b in checks) if checks else float("nan")

    def ch(part, wl, n, i):
        return next((s[i] for s in summ if s[0] == part and s[1] == wl and s[2] == n), "n/a")
    a7, u16 = "xc7a35tcpg236-1", "xczu3eg-sbva484-1-i"
    struct = [s for s in summ if s[1] == "random" and s[2] not in ("d_v2_activity",)]
    rng = [(s[0], s[2], s[7]) for s in struct]
    amp = {a7: (0.542, 2.618), u16: (0.882, 1.494)}          # S16 / S18 amplitude ranges (28 nm, 16 nm)
    lines = []
    for part, lab in ((a7, "28 nm"), (u16, "16 nm")):
        lo, hi = 100 * (amp[part][0] - 1), 100 * (amp[part][1] - 1)
        for wl in WORKLOADS:
            for n in names:
                if n == "d_v2_activity":
                    continue
                ch_ = [r[8] for r in rows if r[0] == part and r[2] == wl and r[5] == n]
                if ch_ and (min(ch_) < lo or max(ch_) > hi):
                    lines.append(f"{lab} {wl} {n}: {min(ch_):.1f} to {max(ch_):.1f} %")
    inside_text = (f"Amplitude ranges used by S18 as relative change of the margin: 28 nm {100 * (amp[a7][0] - 1):.0f} to "
                   f"+{100 * (amp[a7][1] - 1):.0f} %, 16 nm {100 * (amp[u16][0] - 1):.0f} to +{100 * (amp[u16][1] - 1):.0f} %. "
                   "Variants whose per-design change leaves that range: " + ("; ".join(lines) if lines else "none") + ". "
                   f"The naive model lies close to v2 activity for the random workload but not for idle designs "
                   f"(idle: {ch(a7, 'idle', 'a_naive', 7)} % on 28 nm, {ch(u16, 'idle', 'a_naive', 7)} % on 16 nm), "
                   "because it has no dependence on the stress state.")
    rep = f"""
## Method
See the module docstring. Runs: {", ".join(RUNS)} (six designs, both parts). The variants c and d reproduce S15
(largest difference {maxdev:.4f} and {maxdev2:.4f} percentage points; check_vs_s15.csv). Worst-pin coverage
(worst_pin_coverage.csv): share of the LUT arcs on the reported paths whose cell was found in the netlist, and share of
their input pins with a SAIF value.

Stott FPL 2010 routing ratios (absolute ps; the R24 and LUT circuits have similar fresh delays, about 3.2-3.8 ns, Figs. 5
and 7): DC0 {R_DC0:.3f}, DC1 {R_DC1:.3f}, LF/HF mean {R_DYN:.3f}.

## Results
Summary over designs (summary.csv; change relative to v2 activity of the same design and workload):

{md(["part", "workload", "variant", "designs", "margin % P median", "range", "change % median", "change range"], summ)}

Per design (variants.csv):

{md(["part", "design", "wl", "P", "WNS", "variant", "% P", "% crit", "change %"], rows)}

Worst-pin coverage:

{md(["part", "design", "LUT arcs", "cells found", "input pins", "pins with SAIF", "share cells", "share pins"], cover)}

## Findings
1. Naive model (every element ages by g, random workload): median change against v2 activity
   {ch(a7, 'random', 'a_naive', 6)} % on 28 nm ({ch(a7, 'random', 'a_naive', 7)} %) and {ch(u16, 'random', 'a_naive', 6)} % on
   16 nm ({ch(u16, 'random', 'a_naive', 7)} %). Uniform kappa g: {ch(a7, 'random', 'b_kappa_g', 6)} % / {ch(u16, 'random', 'b_kappa_g', 6)} %.
2. Worst LUT pin instead of the output net: {ch(a7, 'random', 'e_worst_pin', 6)} % ({ch(a7, 'random', 'e_worst_pin', 7)} %) on 28 nm,
   {ch(u16, 'random', 'e_worst_pin', 6)} % ({ch(u16, 'random', 'e_worst_pin', 7)} %) on 16 nm (random workload); always at or below the bound
   by construction (D of any net is at most D_max).
3. Routing ratio by stress state (Stott, 65 nm): r_DC0 {ch(a7, 'random', 'f_r_dc0', 6)} %, r_DC1 {ch(a7, 'random', 'f_r_dc1', 6)} %,
   r_state {ch(a7, 'random', 'f_r_state', 6)} % on 28 nm; {ch(u16, 'random', 'f_r_dc0', 6)} / {ch(u16, 'random', 'f_r_dc1', 6)} /
   {ch(u16, 'random', 'f_r_state', 6)} % on 16 nm.
4. Quasi-static threshold 0.02 / 0.10 instead of 0.05 (median, range over designs): {ch(a7, 'random', 'g_sp_thr_0.02', 6)} %
   ({ch(a7, 'random', 'g_sp_thr_0.02', 7)}) / {ch(a7, 'random', 'g_sp_thr_0.10', 6)} % ({ch(a7, 'random', 'g_sp_thr_0.10', 7)}) on 28 nm,
   {ch(u16, 'random', 'g_sp_thr_0.02', 6)} % ({ch(u16, 'random', 'g_sp_thr_0.02', 7)}) / {ch(u16, 'random', 'g_sp_thr_0.10', 6)} %
   ({ch(u16, 'random', 'g_sp_thr_0.10', 7)}) on 16 nm, where D falls steeply next to SP 0 and 1.
5. {inside_text}

## Limitations
- Stott's routing ratios are 65 nm Cyclone III measurements (1000 h, accelerated); used only as a sensitivity.
- The worst-pin variant takes the largest D over a LUT's inputs and output; which transistors of a LUT a given input
  stresses is not modelled (Cook FPL 2024 measured 22-34 % path-dependent differences).
- One implementation per design (the activity-study netlist).
"""
    st.finish(rep, command="s25_model_variants.py <runs>")
    print(rep[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
