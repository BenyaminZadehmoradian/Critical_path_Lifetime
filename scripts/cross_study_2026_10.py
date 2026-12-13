"""Named cross-study comparisons of the 2026-10 campaign.

    python3 scripts/cross_study_2026_10.py        # writes results/cross/2026-10/

Every comparison reads only the per-study analysis tables in results/studies/<run id>/
(written by analyze_*.py, one study each), uses only studies whose registry decision is
yes/partial (vivado/local_run/study_registry.csv) and, for a partial study, only the rows in
its scope. Each output row carries the run id it came from; nothing is averaged across studies
except where a comparison says so in its name and header (median / min / max over designs).

Comparisons (one CSV each, plus CROSS_2026-10.md):
  C1_impl_settings     per node (28 nm A35T, 16 nm ZU3EG) and condition: change of the static
                       aged margin and of the fresh WNS relative to "base" of the same design,
                       median / min / max over designs. The impl studies of a node are one plan
                       resumed after a crash (impl_*_rest); each design comes from exactly one study.
  C2_guard_band        guard studies v5: per design base / guard_flat / guard_aware: fresh WNS,
                       aged WNS (static), aged period P - aged WNS, slices; and how often a guard
                       strategy gives a shorter aged period than base.
  C3_families          resources studies: rho (pin-corrected, Coutet packing, Slow) per part
  C4_activity          activity studies (28 nm run 6, 16 nm act_zu3eg): static vs activity margin
  C5_ulm               Ulm RO studies: Vivado per-site classes, and the OPARU comparison of
                       ulm_z7010 (read from its SUMMARY_ulmro.md)
"""

from __future__ import annotations

import csv
import re
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDIES = ROOT / "results" / "studies"
OUT = ROOT / "results" / "cross" / "2026-10"
REG = ROOT / "vivado" / "local_run" / "study_registry.csv"

IMPL = {
    "28nm xc7a35t": [("20261018T091231Z_impl_impl_a35t", {"picorv32", "aes", "sha256", "sha512", "chacha", "blake2s", "fpu_add"}),
                     ("20261019T223902Z_impl_impl_a35t_rest", {"xgmii_tx", "biriscv", "neorv32", "serv"})],
    "16nm xczu3eg": [("20261018T091231Z_impl_impl_zu3eg", {"picorv32", "aes", "sha256", "sha512", "chacha", "blake2s", "fpu_add"}),
                     ("20261019T090641Z_impl_impl_zu3eg_rest", {"xgmii_tx", "biriscv", "neorv32", "serv"})],
}
# guard_aware rows of the first impl studies have the impl-2 endpoint defect (registry scope)
EXCLUDED_CONDITIONS = {"20261018T091231Z_impl_impl_a35t": {"guard_aware"}, "20261018T091231Z_impl_impl_zu3eg": {"guard_aware"}}
GUARD = {"28nm xc7a35t": "20261020T070949Z_impl_guard_a35t_v5", "16nm xczu3eg": "20261020T083602Z_impl_guard_zu3eg_v5"}
RESOURCES = ["20261017T134926Z_resources", "20261018T091231Z_resources_res_artix7_big", "20261019T090645Z_resources_res_spartan7",
             "20261018T153535Z_resources_res_kintex7", "20261019T133746Z_resources_res_zynq7",
             "20261019T170706Z_resources_res_artixusp", "20261018T212926Z_resources_res_kintexusp",
             "20261019T090645Z_resources_res_zynqusp"]
ACTIVITY = ["20261017T125327Z_activity", "20261020T015618Z_activity_act_zu3eg"]
LUTARC = "20261024T122427Z_lutarc_lutarc"
TIMESIM = ["20261024T122427Z_activity_tim_a35t", "20261024T122427Z_activity_tim_zu3eg"]
PIN_STUDIES = ["20261017T125327Z_activity", "20261020T015618Z_activity_act_zu3eg",
               "20261022T120331Z_activity_wl_a35t", "20261022T120331Z_activity_wl_zu3eg"]
WORKLOAD = ["20261022T120331Z_activity_wl_a35t", "20261022T120331Z_activity_wl_zu3eg"]
ULM = ["20261020T010918Z_ulmro_ulm_z7010", "20261019T223048Z_ulmro_ulm_z7020", "20261020T014023Z_ulmro_ulm_a35t"]


def registry() -> dict[str, str]:
    with open(REG, encoding="utf-8", newline="") as fh:
        return {r["run_id"]: r["use"] for r in csv.DictReader(fh)}


def table(run_id: str, name: str) -> list[dict]:
    with open(STUDIES / run_id / name, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def sign_test_p(k: int, n: int) -> float:
    """Two-sided exact sign test: probability of a split at least as uneven as k of n under p = 0.5."""
    import math
    tail = sum(math.comb(n, i) for i in range(0, min(k, n - k) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def write(name: str, rows: list[dict]) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.csv"
    with open(p, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return p


def check_use(ids, reg):
    bad = [i for i in ids if reg.get(i) not in ("yes", "partial")]
    if bad:
        raise SystemExit(f"studies not usable per registry: {bad}")


# ------------------------------------------------------------------ C1
def c1(reg):
    rows, md = [], []
    for node, parts in IMPL.items():
        check_use([s for s, _ in parts], reg)
        per = {}                         # design -> condition -> row (main part rows only for non-part conditions)
        src = {}
        for run_id, designs in parts:
            for r in table(run_id, "impl_table.csv"):
                if r["design"] not in designs or r["condition"] in EXCLUDED_CONDITIONS.get(run_id, set()):
                    continue
                per.setdefault(r["design"], {})[r["condition"]] = r
                src[r["design"]] = run_id
        conds = sorted({c for d in per.values() for c in d if c != "base"})
        for c in conds:
            dm, dw, dslices, n_meet_base, n_meet = [], [], [], 0, 0
            for d, cs in per.items():
                if c not in cs or "base" not in cs:
                    continue
                b, x = cs["base"], cs[c]
                if f(x["aged_margin"]) is None or f(b["aged_margin"]) is None:
                    continue
                dm.append(100 * (f(x["aged_margin"]) - f(b["aged_margin"])))
                dw.append(f(x["wns_ns"]) - f(b["wns_ns"]))
                dslices.append(100 * (f(x["slices"]) / f(b["slices"]) - 1))
            if not dm:
                continue
            rows.append(dict(node=node, condition=c, designs=len(dm),
                             d_aged_margin_pp_median=round(st.median(dm), 3), d_aged_margin_pp_min=round(min(dm), 3),
                             d_aged_margin_pp_max=round(max(dm), 3), d_wns_ns_median=round(st.median(dw), 3),
                             d_slices_pct_median=round(st.median(dslices), 2),
                             studies=" + ".join(s for s, _ in parts)))
        base_m = [100 * f(cs["base"]["aged_margin"]) for cs in per.values() if "base" in cs]
        rows.append(dict(node=node, condition="(base level)", designs=len(base_m),
                         d_aged_margin_pp_median=round(st.median(base_m), 3), d_aged_margin_pp_min=round(min(base_m), 3),
                         d_aged_margin_pp_max=round(max(base_m), 3), d_wns_ns_median="", d_slices_pct_median="",
                         studies=" + ".join(s for s, _ in parts)))
    write("C1_impl_settings", rows)
    md.append("## C1 Implementation settings: change of the static aged margin vs base (percentage points)\n")
    md.append("Aged margin = (WNS - aged WNS) / period, static stress (every node DC), per design; "
              "\"(base level)\" is the margin itself. Median / min / max over designs; each design from one study.\n")
    for node in IMPL:
        md.append(f"\n### {node}\n\n| condition | designs | Δ margin median | min | max | Δ WNS median (ns) | Δ slices median |\n|---|---|---|---|---|---|---|")
        for r in rows:
            if r["node"] == node:
                md.append(f"| {r['condition']} | {r['designs']} | {r['d_aged_margin_pp_median']} | {r['d_aged_margin_pp_min']} | "
                          f"{r['d_aged_margin_pp_max']} | {r['d_wns_ns_median']} | {r['d_slices_pct_median']} |")
    return "\n".join(md)


# ------------------------------------------------------------------ C2
def c2(reg):
    check_use(list(GUARD.values()), reg)
    rows, md = [], ["## C2 Guard band: base vs flat (κ·g·P uncertainty) vs ageing-aware (set_max_delay on 300 endpoints)\n",
                    "Aged period = P - aged WNS (static stress): the clock period at which the design still meets timing "
                    "after 20 years. Lower is better. Same P for all three strategies of a design.\n"]
    summ = []
    for node, run_id in GUARD.items():
        per = {}
        for r in table(run_id, "impl_table.csv"):
            per.setdefault(r["design"], {})[r["condition"]] = r
        wins = {"guard_flat": 0, "guard_aware": 0}
        meet = {"base": 0, "guard_flat": 0, "guard_aware": 0}
        d_aged = {"guard_flat": [], "guard_aware": []}
        d_sl = {"guard_flat": [], "guard_aware": []}
        for d, cs in per.items():
            P = f(cs["base"]["period_ns"])
            ap = {c: P - f(cs[c]["aged_wns_ns"]) for c in ("base", "guard_flat", "guard_aware")}
            for c in meet:
                meet[c] += f(cs[c]["aged_wns_ns"]) >= 0
            for c in wins:
                wins[c] += ap[c] < ap["base"]
                d_aged[c].append(100 * (ap[c] / ap["base"] - 1))
                d_sl[c].append(100 * (f(cs[c]["slices"]) / f(cs["base"]["slices"]) - 1))
            rows.append(dict(node=node, run_id=run_id, design=d, period_ns=P,
                             wns_base=cs["base"]["wns_ns"], wns_flat=cs["guard_flat"]["wns_ns"], wns_aware=cs["guard_aware"]["wns_ns"],
                             aged_period_base=round(ap["base"], 3), aged_period_flat=round(ap["guard_flat"], 3),
                             aged_period_aware=round(ap["guard_aware"], 3),
                             slices_base=cs["base"]["slices"], slices_flat=cs["guard_flat"]["slices"], slices_aware=cs["guard_aware"]["slices"],
                             flat_guard_ns=cs["guard_flat"]["guard_value_ns"], aware_mean_extra_ns=cs["guard_aware"]["guard_value_ns"]))
        n = len(per)
        summ.append((node, n, wins, meet, d_aged, d_sl))
    write("C2_guard_band", rows)
    md.append("| node | designs | aged timing met at P: base / flat / aware | flat shorter aged period than base | aware shorter | Δ aged period flat median (min..max) | Δ aged period aware median (min..max) | Δ slices flat / aware (median) |")
    md.append("|---|---|---|---|---|---|---|---|")
    for node, n, wins, meet, d_aged, d_sl in summ:
        fl, aw = d_aged["guard_flat"], d_aged["guard_aware"]
        md.append(f"| {node} | {n} | {meet['base']} / {meet['guard_flat']} / {meet['guard_aware']} | {wins['guard_flat']} of {n} | "
                  f"{wins['guard_aware']} of {n} | {st.median(fl):+.2f} % ({min(fl):+.2f}..{max(fl):+.2f}) | "
                  f"{st.median(aw):+.2f} % ({min(aw):+.2f}..{max(aw):+.2f}) | "
                  f"{st.median(d_sl['guard_flat']):+.1f} % / {st.median(d_sl['guard_aware']):+.1f} % |")
    return "\n".join(md)


# ------------------------------------------------------------------ C3
def c3(reg):
    check_use(RESOURCES, reg)
    rows = []
    for run_id in RESOURCES:
        for r in table(run_id, "resources_table.csv"):
            if r["corner"] == "Slow" and r["chain"].startswith("dual"):
                rows.append(dict(run_id=run_id, part=r["part"], f_ro_corr_min=round(f(r["f_ro_corr_min"]), 3),
                                 f_ro_corr_max=round(f(r["f_ro_corr_max"]), 3), f_path_corr_min=round(f(r["f_path_corr_min"]), 3),
                                 f_path_corr_max=round(f(r["f_path_corr_max"]), 3), rho_corr_min=round(f(r["rho_corr_min"]), 3),
                                 rho_corr_max=round(f(r["rho_corr_max"]), 3)))
    write("C3_families", rows)
    md = ["## C3 FPGA families: pin-corrected ρ (Coutet packing, Slow corner), range over the designs of each part\n",
          "| part | study | f_RO corr. | f_path corr. | ρ corr. |", "|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['part']} | {r['run_id']} | {r['f_ro_corr_min']}–{r['f_ro_corr_max']} | "
                  f"{r['f_path_corr_min']}–{r['f_path_corr_max']} | {r['rho_corr_min']}–{r['rho_corr_max']} |")
    return "\n".join(md)


# ------------------------------------------------------------------ C4
def c4(reg):
    check_use(ACTIVITY, reg)
    rows = []
    for run_id in ACTIVITY:
        for r in table(run_id, "aged_table.csv"):
            rows.append(dict(run_id=run_id, design=r["design"], part=r["part"], period_ns=r["period_ns"],
                             margin_static_pct=round(100 * f(r["margin_static"]), 2),
                             margin_activity_pct=round(100 * f(r["margin_activity"]), 2),
                             removed_share=round(f(r["removed_share"]), 3), static_share_path_nets=round(f(r["static_share"]), 3)))
    write("C4_activity", rows)
    md = ["## C4 Switching activity: static vs activity-aware aged margin (100 worst paths)\n",
          "| part | design | margin static | margin with activity | share of ageing removed | static share of path nets | study |",
          "|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['part']} | {r['design']} | {r['margin_static_pct']} % | {r['margin_activity_pct']} % | "
                  f"{100 * r['removed_share']:.0f} % | {r['static_share_path_nets']} | {r['run_id']} |")
    return "\n".join(md)


# ------------------------------------------------------------------ C5
def c5(reg):
    check_use(ULM, reg)
    rows = []
    for run_id in ULM:
        for r in table(run_id, "ulmro_table.csv"):
            rows.append(dict(run_id=run_id, part=r["part"], group=r["group"], sites=r["sites"],
                             f_slow_max_MHz=round(f(r["f_slow_max_MHz"]), 1), f_fast_max_MHz=round(f(r["f_fast_max_MHz"]), 1)))
    write("C5_ulm_vivado", rows)
    md = ["## C5 Ulm RO in Vivado vs the 19 measured Zybo boards (OPARU)\n"]
    s = (STUDIES / ULM[0] / "SUMMARY_ulmro.md").read_text(encoding="utf-8")
    lines = [l for l in s.splitlines() if re.match(r"- (slow|fast)_(max|min):", l)]
    md += [f"From {ULM[0]} (SUMMARY_ulmro.md):", ""] + lines
    groups = {}
    for r in rows:
        if not r["group"].startswith("all"):
            groups.setdefault(r["run_id"], set()).add(r["f_slow_max_MHz"])
    md.append("")
    md += [f"- {k}: {len(v)} distinct slow-max frequencies over all sites: {sorted(v)} MHz" for k, v in groups.items()]
    return "\n".join(md)


# ------------------------------------------------------------------ C6
def c6(reg):
    """Same design, same condition, same part and same code path in two studies: identical WNS
    means the result is reproducible (Vivado is deterministic for identical inputs)."""
    rows = []
    for node, parts in IMPL.items():
        gid = GUARD[node]
        g = {(r["design"], r["condition"]): r for r in table(gid, "impl_table.csv")}
        for run_id, designs in parts:
            for r in table(run_id, "impl_table.csv"):
                k = (r["design"], r["condition"])
                if r["design"] in designs and r["condition"] in ("base", "guard_flat") and k in g:
                    rows.append(dict(node=node, design=k[0], condition=k[1], impl_study=run_id, guard_study=gid,
                                     wns_impl=r["wns_ns"], wns_guard=g[k]["wns_ns"], slices_impl=r["slices"],
                                     slices_guard=g[k]["slices"], identical=r["wns_ns"] == g[k]["wns_ns"] and r["slices"] == g[k]["slices"]))
    write("C6_reproducibility", rows)
    n = len(rows)
    same = sum(r["identical"] for r in rows)
    md = ["## C6 Reproducibility: the same design and condition in two separate studies\n",
          f"{same} of {n} (design, condition, part) results are identical in WNS and slices between the impl "
          "studies and the guard studies (base and guard_flat use the same code path in impl-5/impl-6)."]
    diff = [r for r in rows if not r["identical"]]
    if diff:
        md.append("\nDifferent: " + "; ".join(f"{r['node']} {r['design']}/{r['condition']}: {r['wns_impl']} vs {r['wns_guard']} ns"
                                             for r in diff))
    return "\n".join(md)


# ------------------------------------------------------------------ C7
def c7(reg):
    """Spread studies (impl tier "spread", impl-7): every guard strategy under the default and
    four placer directives. Per design: the aged period of each strategy over the five
    directives; the paired change against base with the same directive; and the spread of base
    alone over the directives (how much the implementation moves without any guard)."""
    ids = sorted(d.name for d in STUDIES.iterdir() if "_impl_spread_" in d.name and reg.get(d.name) == "yes")
    if not ids:
        return "## C7 Guard-band spread over placer directives\n\nNo spread study registered as usable yet."
    rows, summ, drows = [], [], []
    for run_id in ids:
        per = {}
        for r in table(run_id, "impl_table.csv"):
            strat, _, var = r["condition"].partition(".")
            per.setdefault(r["design"], {}).setdefault(strat, {})[var or "default"] = r
        node = next(iter(next(iter(per.values())).values()))["default"]["part"] if per else ""
        pairs = {"guard_flat": [], "guard_aware": []}
        base_spread = []
        for d, st_ in per.items():
            P = f(st_["base"]["default"]["period_ns"])
            ap = {s: {v: P - f(x["aged_wns_ns"]) for v, x in vs.items() if f(x["aged_wns_ns"]) is not None}
                  for s, vs in st_.items()}
            b = ap.get("base", {})
            if len(b) > 1:
                base_spread.append(100 * (max(b.values()) - min(b.values())) / st.median(list(b.values())))
            for s in pairs:
                ch = [100 * (val / b[v] - 1) for v, val in ap.get(s, {}).items() if v in b]
                pairs[s] += ch
                if ch:
                    drows.append(dict(run_id=run_id, part=node, design=d, strategy=s, pairs=len(ch),
                                      paired_change_median_pct=round(st.median(ch), 2),
                                      paired_change_min_pct=round(min(ch), 2), paired_change_max_pct=round(max(ch), 2)))
            for s, vs in ap.items():
                vals = list(vs.values())
                rows.append(dict(run_id=run_id, part=node, design=d, strategy=s, variants=len(vals),
                                 aged_period_median=round(st.median(vals), 3), aged_period_min=round(min(vals), 3),
                                 aged_period_max=round(max(vals), 3),
                                 spread_pct=round(100 * (max(vals) - min(vals)) / st.median(vals), 2)))
        summ.append((run_id, node, len(per), base_spread, pairs))
    write("C7_guard_spread", rows)
    if drows:
        write("C7_guard_spread_per_design", drows)
    md = ["## C7 Guard-band strategies over five placer directives (Default, Explore, ExtraTimingOpt, ExtraNetDelay_high, WLDrivenBlockPlacement)\n",
          "Paired change = aged period of the strategy / aged period of base with the same directive - 1. "
          "Base spread = (max - min) / median of the base aged period over the five directives, per design.\n",
          "| study | part | designs | base spread, median (max) | flat: pairs better than base | flat paired change, median (min..max) | aware: pairs better | aware paired change, median (min..max) |",
          "|---|---|---|---|---|---|---|---|"]
    for run_id, node, n, bs, pairs in summ:
        fl, aw = pairs["guard_flat"], pairs["guard_aware"]
        cell = lambda x: f"{st.median(x):+.2f} % ({min(x):+.2f}..{max(x):+.2f})" if x else "-"  # noqa: E731
        md.append(f"| {run_id} | {node} | {n} | {st.median(bs):.2f} % ({max(bs):.2f} %) | "
                  f"{sum(x < 0 for x in fl)} of {len(fl)} | {cell(fl)} | {sum(x < 0 for x in aw)} of {len(aw)} | {cell(aw)} |")
    md += ["", "Per design (median of the five paired changes); the designs are the independent units, so the "
           "sign test is taken over designs (the five pairs of one design share its netlist):", "",
           "| study | strategy | designs with a shorter aged period than base | sign test p (two-sided) | median of the design medians | per-design medians |",
           "|---|---|---|---|---|---|"]
    for run_id in ids:
        for s in ("guard_flat", "guard_aware"):
            dm = [r for r in drows if r["run_id"] == run_id and r["strategy"] == s]
            if not dm:
                continue
            k = sum(r["paired_change_median_pct"] < 0 for r in dm)
            md.append(f"| {run_id} | {s} | {k} of {len(dm)} | {sign_test_p(k, len(dm)):.3f} | "
                      f"{st.median(r['paired_change_median_pct'] for r in dm):+.2f} % | "
                      + ", ".join(f"{r['design']} {r['paired_change_median_pct']:+.2f}" for r in dm) + " |")
    return "\n".join(md)


def c8(reg):
    """Ulm boards between Vivado's corners (scripts/ulm_barycentric.py writes the CSV; it needs the
    OPARU raw data and the ulm_z7010 study directory, so it is run separately)."""
    p = OUT / "C8_ulm_barycentric.csv"
    if not p.exists():
        return "## C8 Ulm boards between Vivado's corners\n\nRun scripts/ulm_barycentric.py first."
    rows = list(csv.DictReader(open(p, encoding="utf-8")))
    med = [float(r["alpha_median"]) for r in rows]
    return ("## C8 Ulm boards between Vivado's corners (Sobas 2023, Eqs. 3.1-3.3)\n\n"
            f"alpha = (T_meas - T_Slow,medium) / (T_Fast,medium - T_Slow,medium) per site and board; "
            f"{len(rows)} boards x {rows[0]['sites']} sites; per-board median alpha {min(med):.3f}-{max(med):.3f}, "
            f"median of boards {st.median(med):.3f} (Sobas, 16 nm: 0.5-0.7). Source: C8_ulm_barycentric.csv.")


# ------------------------------------------------------------------ C9
def c9(reg):
    """Workload sensitivity (activity-10): one implementation per design and part, simulated with
    the run-6 workload (random), the same operations on fixed data (constant) and no operation
    (idle). The random rows are compared with the C4 studies (same driver path, same netlist)."""
    check_use(WORKLOAD + ACTIVITY, reg)
    c4rows = {(r["part"], r["design"]): r for run_id in ACTIVITY for r in table(run_id, "aged_table.csv")}
    by = {}
    for run_id in WORKLOAD:
        for r in table(run_id, "aged_table.csv"):
            d, wl = r["design"].split(".")
            by.setdefault((r["part"], d), {"run_id": run_id, "period_ns": r["period_ns"],
                                           "static": 100 * f(r["margin_static"])})[wl] = r
    rows = []
    for (part, d), v in sorted(by.items()):
        m = {wl: 100 * f(v[wl]["margin_activity"]) for wl in ("random", "constant", "idle")}
        ref = c4rows.get((part, d))
        same = ref is not None and all(ref[k] == v["random"][k] for k in ("wns", "aged_wns_static", "aged_wns_activity"))
        rows.append(dict(run_id=v["run_id"], part=part, design=d, period_ns=v["period_ns"],
                         margin_static_pct=round(v["static"], 2), margin_random_pct=round(m["random"], 2),
                         margin_constant_pct=round(m["constant"], 2), margin_idle_pct=round(m["idle"], 2),
                         spread_running_pp=round(abs(m["random"] - m["constant"]), 2),
                         idle_minus_random_pp=round(m["idle"] - m["random"], 2),
                         static_share_random=round(f(v["random"]["static_share"]), 3),
                         static_share_idle=round(f(v["idle"]["static_share"]), 3),
                         random_equals_c4=same))
    write("C9_workload", rows)
    md = ["## C9 Workload sensitivity of the activity-aware aged margin (100 worst paths)\n",
          "| part | design | static (bound) | random | constant | idle | random vs constant | idle - random | random = C4 study |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['part']} | {r['design']} | {r['margin_static_pct']} % | {r['margin_random_pct']} % | "
                  f"{r['margin_constant_pct']} % | {r['margin_idle_pct']} % | {r['spread_running_pp']} pp | "
                  f"{r['idle_minus_random_pp']} pp | {'yes' if r['random_equals_c4'] else 'NO'} |")
    return "\n".join(md)


# ------------------------------------------------------------------ C10
def c10(reg):
    """LUT arc booking: controlled single-LUT cases (lutarc) next to the arcs of the worst paths
    of the activity studies, per part, LUT BEL and physical input."""
    check_use([LUTARC] + PIN_STUDIES, reg)
    pins = ("A1", "A2", "A3", "A4", "A5", "A6")
    rows = []
    for r in table(LUTARC, "lutarc_table.csv"):
        if r["placed_ok"] != "1":
            continue
        bel = "5LUT" if r["bel"][1:] == "5LUT" else "6LUT"
        for p in pins:
            if r[f"{p}_arc_ns"]:
                rows.append(dict(source=LUTARC, part=r["part"], case=r["case"], kind=r["kind"], lut_bel=bel,
                                 physical_pin=p, delay_ns=f(r[f"{p}_arc_ns"]), arcs=1))
    for run_id in PIN_STUDIES:
        part = table(run_id, "aged_table.csv")[0]["part"]
        for r in table(run_id, "lut_arcs_by_pin.csv"):
            if r["physical_pin"] in pins and r["lut_bel"] in ("5LUT", "6LUT"):
                rows.append(dict(source=run_id, part=part, case=r["design"], kind="design paths (median)",
                                 lut_bel=r["lut_bel"], physical_pin=r["physical_pin"], delay_ns=f(r["delay_median_ns"]),
                                 arcs=int(r["arcs"])))
    write("C10_lut_arcs", rows)
    md = ["## C10 LUT arc delay by physical input: controlled cases vs design paths (slow corner, ns)\n",
          "| part | source | BEL | " + " | ".join(pins) + " |", "|---|---|---|" + "---|" * len(pins)]
    for part in sorted({r["part"] for r in rows}):
        for src, label in ((LUTARC, "controlled cases (min-max)"), ("paths", "design paths (min-max of medians)")):
            for bel in ("6LUT", "5LUT"):
                sel = [r for r in rows if r["part"] == part and r["lut_bel"] == bel and r["delay_ns"] is not None
                       and ((r["source"] == LUTARC) == (src == LUTARC))]
                if not sel:
                    continue
                cells = []
                for p in pins:
                    v = [r["delay_ns"] for r in sel if r["physical_pin"] == p]
                    cells.append("-" if not v else (f"{min(v):.3f}" if min(v) == max(v) else f"{min(v):.3f}-{max(v):.3f}"))
                md.append(f"| {part} | {label} | {bel} | " + " | ".join(cells) + " |")
    return "\n".join(md)


# ------------------------------------------------------------------ C11
def c11(reg):
    """Functional vs timing (SDF) simulation of the same netlist: equivalence, glitch toggles,
    and what they do to the activity-aware margin and to the toggle rate (HCI input)."""
    check_use(TIMESIM, reg)
    rows = []
    for run_id in TIMESIM:
        aged = {r["design"]: r for r in table(run_id, "aged_table.csv")}
        act = {r["design"]: r for r in table(run_id, "activity_table.csv")}
        for c in table(run_id, "timesim_check.csv"):
            d = c["design"]
            fa, ta = aged[f"{d}.func"], aged[f"{d}.timing"]
            fr, tr = act[f"{d}.func"], act[f"{d}.timing"]
            rows.append(dict(run_id=run_id, part=fa["part"], design=d, usable=c["usable"],
                             testbench_results_equal=c["testbench_results_equal"], max_abs_dsp=c["max_abs_dsp"],
                             toggles_ratio_all=c["toggles_ratio_all"], toggles_ratio_path=c["toggles_ratio_path"],
                             margin_activity_func_pct=round(100 * f(fa["margin_activity"]), 2),
                             margin_activity_timing_pct=round(100 * f(ta["margin_activity"]), 2),
                             static_share_func=fr["static_share"], static_share_timing=tr["static_share"],
                             rate_median_func_mts=fr["rate_median_mts"], rate_median_timing_mts=tr["rate_median_mts"],
                             rate_max_func_mts=fr["rate_max_mts"], rate_max_timing_mts=tr["rate_max_mts"],
                             timing_check_messages=c["timing_check_messages"]))
    write("C11_timesim", rows)
    md = ["## C11 Functional vs timing (slow-corner SDF, no pulse rejection) simulation, run-6 workload\n",
          "| part | design | usable | max abs dSP | toggles timing/func (all / path nets) | margin with activity func -> timing | "
          "static share of path nets | path-net rate median / max, Mt/s, func -> timing |",
          "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['part']} | {r['design']} | {'yes' if r['usable'] == '1' else 'NO'} | {r['max_abs_dsp']} | "
                  f"{r['toggles_ratio_all']} / {r['toggles_ratio_path']} | {r['margin_activity_func_pct']} -> "
                  f"{r['margin_activity_timing_pct']} % | {r['static_share_func']} -> {r['static_share_timing']} | "
                  f"{r['rate_median_func_mts']} / {r['rate_max_func_mts']} -> {r['rate_median_timing_mts']} / {r['rate_max_timing_mts']} |")
    return "\n".join(md)


def main() -> int:
    reg = registry()
    parts = ["# Cross-study comparisons, campaign 2026-10", "",
             "Generated by scripts/cross_study_2026_10.py from results/studies/<run id>/ tables; "
             "registry decisions from vivado/local_run/study_registry.csv.", ""]
    for fn in (c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11):
        parts += [fn(reg), ""]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "CROSS_2026-10.md").write_text("\n".join(parts) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
