"""Retroactive study records (REPORT.md + CSV + study.json) for the studies run before 2026-10-27.

    python3 scripts/retro_records.py [results/manifests]

The studies of 2026-10-15 to 2026-10-26 (Vivado runs 1-6, the 2026-10 campaign and its cross-study
comparisons C1-C11, the LUT arc studies, plan 2026-10-24 S1-S12) were documented in RUNS.md, the plan
document and CROSS_2026-10.md, with their analysis tables in results/. This script writes, for each, a
record in studies/<ID>_<slug>/ in the format of the new studies:
  * header: the original run ids with their manifest dates (created / sealed, UTC), the code commit(s)
    that ran, the Vivado version, the registry decision, and who implemented the code: the AI model named
    in the Co-Authored-By trailers of the git commits that changed the study's driver and analysis files up
    to the commit that ran (commits without a trailer are counted as such);
  * the study's question, method and results text, copied from the document where it was written at the
    time (file and section named);
  * its result tables as CSV (copies of the analysis outputs; several sources with one header are joined
    with a 'source' column);
  * study.json with the SHA-256 of every input and output.
Nothing is recomputed here; S15 recomputed model v1 on the same files and reproduced it (0.00 pp).
"""
from __future__ import annotations

import csv
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
from fpga_aging.studyrec import MODEL, Study  # noqa: E402

LR = ROOT / "vivado" / "local_run"
RS = ROOT / "results" / "studies"
RC = ROOT / "results" / "cross" / "2026-10"
RUNS_MD = LR / "RUNS.md"
PLAN_MD = ROOT / "docs" / "STUDY_PLAN_2026-10-24.md"
CROSS_MD = RC / "CROSS_2026-10.md"


def section(md: Path, heading: str) -> str:
    """Text of the section whose heading line starts with `heading` (up to the next heading of the same
    or a higher level)."""
    lines = md.read_text(encoding="utf-8").splitlines()
    start = next((i for i, l in enumerate(lines) if l.lstrip("#").strip().startswith(heading) and l.startswith("#")), None)
    if start is None:
        return f"(section '{heading}' not found in {md.relative_to(ROOT)})"
    lvl = len(lines[start]) - len(lines[start].lstrip("#"))
    out = []
    for l in lines[start + 1:]:
        if l.startswith("#") and len(l) - len(l.lstrip("#")) <= lvl:
            break
        out.append(l)
    return "\n".join(out).strip()


def bullet(md: Path, prefix: str) -> str:
    """One '* <prefix>...' bullet (with its continuation lines) of a markdown list."""
    lines = md.read_text(encoding="utf-8").splitlines()
    for i, l in enumerate(lines):
        if l.startswith("* " + prefix):
            out = [l]
            for m in lines[i + 1:]:
                if m.startswith("* ") or m.startswith("#") or not m.strip():
                    break
                out.append(m)
            return "\n".join(out)
    return f"(bullet '{prefix}' not found in {md.relative_to(ROOT)})"


def manifest(run_id: str, mdir: Path | None):
    for p in ([mdir / f"{run_id}.json"] if mdir else []) + [LR / f"results_{run_id}" / "MANIFEST.json"] + \
             [LR / d / "MANIFEST.json" for d in ("results_run1", "results_run2", "results_run3", "results_run4", "results_run5", "results_run6")]:
        if p.exists():
            m = json.loads(p.read_text(encoding="utf-8"))
            if m.get("run_id") == run_id:
                return m, p
    return None, None


def registry() -> dict:
    reg = {}
    for p in (LR / "study_registry.csv",):
        if p.exists():
            for r in csv.DictReader(open(p, encoding="utf-8")):
                reg[r["run_id"]] = r
    return reg


def attribution(files: list[str], until: str) -> str:
    cmd = ["git", "log", "--format=%H%x09%(trailers:key=Co-Authored-By,valueonly,separator=;)"]
    if until:
        cmd.append(until)
    cmd += ["--", *files]
    try:
        out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=60).stdout
    except Exception:  # noqa: BLE001
        return "git not available"
    cnt = Counter()
    for line in out.splitlines():
        if not line.strip():
            continue
        tr = line.split("\t", 1)[1].strip() if "\t" in line else ""
        names = [re.sub(r"\s*<.*?>", "", t).strip() for t in tr.split(";") if t.strip()]
        for n in names or ["no Co-Authored-By trailer"]:
            cnt[n] += 1
    if not cnt:
        return "no commit found for these files"
    return ", ".join(f"{n} ({c} commits)" for n, c in cnt.most_common())


def copy_tables(st: Study, srcs: list[tuple[str, Path]], name: str):
    """Join CSVs with one header into `name` (column 'source'); CSVs with other headers keep their own name."""
    groups: dict[tuple, list] = {}
    for tag, p in srcs:
        if not p.exists():
            continue
        st.use(p)
        if p.suffix != ".csv":
            dst = st.dir / f"{tag}_{p.name}" if tag else st.dir / p.name
            shutil.copyfile(p, dst)
            st.add_output(dst)
            continue
        rows = list(csv.reader(open(p, encoding="utf-8")))
        if not rows:
            continue
        groups.setdefault(tuple(rows[0]), []).append((tag, rows[1:], p))
    for k, (hdr, parts) in enumerate(groups.items()):
        out = name if k == 0 else name.replace(".csv", f"_{k + 1}.csv")
        if len(parts) == 1 and not parts[0][0]:
            st.write_csv(out, list(hdr), parts[0][1])
        else:
            st.write_csv(out, ["source", *hdr], [[tag or pp.parent.name, *r] for tag, rows, pp in parts for r in rows])


def R(p):
    return RS / p


ACT = ["20261017T125327Z_activity", "20261020T015618Z_activity_act_zu3eg", "20261022T120331Z_activity_wl_a35t",
       "20261022T120331Z_activity_wl_zu3eg", "20261024T122427Z_activity_tim_a35t", "20261024T122427Z_activity_tim_zu3eg"]
PLAN = {k: v for k, v in {
    "S3": ["20261025T112929Z_activity_mix_a35t", "20261025T130833Z_activity_mix_zu3eg"],
    "S4": ["20261025T132459Z_activity_mit_a35t", "20261025T145557Z_activity_mit_zu3eg"],
    "S5": ["20261025T095925Z_activity_act6_a35t", "20261025T105903Z_activity_act6_zu3eg"],
    "S6": ["20261025T081618Z_activity_simlen_a35t", "20261025T081618Z_activity_simlen_zu3eg",
           "20261025T152603Z_activity_seeds_a35t", "20261025T173038Z_activity_seeds_zu3eg"],
    "S7S8": ["20261025T211312Z_activity_power_a35t", "20261025T212007Z_activity_power_zu3eg"],
    "S9": ["20261026T002640Z_lutarc_volt_lut", "20261026T013819Z_ulmro_volt_ulm"],
    "S10": ["20261025T225130Z_activity_clock_a35t", "20261025T232843Z_activity_clock_zu3eg"],
    "S11": ["20261025T174449Z_activity_kpaths_a35t", "20261025T184856Z_activity_kpaths_zu3eg"],
}.items()}
ACT_FILES = ["vivado/local_run/run_activity.tcl", "vivado/local_run/analyze_activity.py", "vivado/local_run/analyze_aged.py"]

RECORDS = [
    dict(id="RUN1", slug="run1_local_sta", title="Run 1: first static-timing estimate of f_RO and f_path (superseded)",
         question="What routing shares f_RO (ring oscillators) and f_path (design paths) does Vivado give on xc7a35t?",
         runs=["run1"], files=["vivado/local_run/run_vivado.tcl", "vivado/local_run/analyze_local.py"],
         text=[(RUNS_MD, "table row run1")], tables=[("", LR / "results_run1" / "NOTE.md")]),
    dict(id="RUN2", slug="run2_failed", title="Run 2: second local attempt (failed at start, no data)",
         question="Repeat of run 1 with script v2.", runs=["run2"], files=["vivado/local_run/run_vivado.tcl"],
         text=[(RUNS_MD, "table row run2")], tables=[]),
    dict(id="RUN3", slug="run3_routing_shares", title="Run 3: static-timing estimate of f_RO (4 placements) and f_path",
         question="Routing share of the delay of the Coutet-style ROs (4 placements) and of the critical paths of picorv32, AES, SHA-256 on xc7a35t.",
         runs=["run3"], files=["vivado/local_run/run_vivado.tcl", "vivado/local_run/analyze_local.py"],
         text=[(RUNS_MD, "table row run3")], tables=[("", R("run3") / "SUMMARY_local.md"), ("", ROOT / "results" / "vivado_routing_shares.csv")]),
    dict(id="RUN4", slug="run4_sta_sweep", title="Run 4: sensitivity sweep of f_RO / f_path (part, grade, corner, pin, packing, placement, directives)",
         question="How sensitive are f_RO and f_path to the part, speed grade, corner, LUT pin, packing, placement and tool directives?",
         runs=["run4"], files=["vivado/local_run/run_sweep.tcl", "vivado/local_run/analyze_sweep.py"],
         text=[(RUNS_MD, "table row run4")], tables=[("", R("run4") / "sweep_table.csv"), ("", R("run4") / "SUMMARY_sweep.md")]),
    dict(id="RUN5", slug="run5_pin_vs_routing", title="Run 5: LUT input pin vs routing (get_bel_pins, get_nodes), 10 designs, two parts",
         question="How much of Vivado's net delay is LUT input-pin delay, and what is the pin-corrected routing share of RO chains and designs on xc7a35t and xczu3eg?",
         runs=["20261017T134926Z_resources"], files=["vivado/local_run/run_resources.tcl", "vivado/local_run/analyze_resources.py"],
         text=[(RUNS_MD, "run 5 (complete_with_errors")], tables=[("", R("20261017T134926Z_resources") / "resources_table.csv")]),
    dict(id="RUN6", slug="run6_activity", title="Run 6: switching activity of the critical-path nets and LUT arc classes (xc7a35t)",
         question="Are the nets of the 100 worst paths quasi-static under a realistic workload (xsim SAIF), and which LUT arc classes occur?",
         runs=["20261017T125327Z_activity"], files=ACT_FILES,
         text=[(RUNS_MD, "run 6 (complete")], tables=[("", R("20261017T125327Z_activity") / f) for f in ("activity_table.csv", "aged_table.csv", "aged_weights.csv")]),
]
for cid, heading, csvs, runs, files in [
    ("C1", "C1 Implementation settings", ["C1_impl_settings.csv"], ["20261018T091231Z_impl_impl_a35t", "20261019T223902Z_impl_impl_a35t_rest", "20261018T091231Z_impl_impl_zu3eg", "20261019T090641Z_impl_impl_zu3eg_rest"], ["vivado/local_run/run_impl.tcl", "vivado/local_run/analyze_impl.py"]),
    ("C2", "C2 Guard band", ["C2_guard_band.csv"], ["20261020T070949Z_impl_guard_a35t_v5", "20261020T083602Z_impl_guard_zu3eg_v5"], ["vivado/local_run/run_impl.tcl", "vivado/local_run/analyze_impl.py"]),
    ("C3", "C3 FPGA families", ["C3_families.csv"], ["20261017T134926Z_resources", "20261018T091231Z_resources_res_artix7_big", "20261018T153535Z_resources_res_kintex7", "20261018T212926Z_resources_res_kintexusp", "20261019T090645Z_resources_res_spartan7", "20261019T090645Z_resources_res_zynqusp", "20261019T133746Z_resources_res_zynq7", "20261019T170706Z_resources_res_artixusp"], ["vivado/local_run/run_resources.tcl", "vivado/local_run/analyze_resources.py"]),
    ("C4", "C4 Switching activity", ["C4_activity.csv"], ["20261017T125327Z_activity", "20261020T015618Z_activity_act_zu3eg"], ACT_FILES),
    ("C5", "C5 Ulm RO", ["C5_ulm_vivado.csv"], ["20261019T223048Z_ulmro_ulm_z7020", "20261020T010918Z_ulmro_ulm_z7010", "20261020T014023Z_ulmro_ulm_a35t"], ["vivado/local_run/run_ulmro.tcl", "vivado/local_run/analyze_ulmro.py"]),
    ("C6", "C6 Reproducibility", ["C6_reproducibility.csv"], [], ["vivado/local_run/run_impl.tcl", "vivado/local_run/run_activity.tcl"]),
    ("C7", "C7 Guard-band strategies", ["C7_guard_spread.csv", "C7_guard_spread_per_design.csv"], ["20261020T130758Z_impl_spread_a35t", "20261020T130758Z_impl_spread_zu3eg"], ["vivado/local_run/run_impl.tcl", "vivado/local_run/analyze_impl.py"]),
    ("C8", "C8 Ulm boards", ["C8_ulm_barycentric.csv"], ["20261020T010918Z_ulmro_ulm_z7010"], ["scripts/ulm_barycentric.py"]),
    ("C9", "C9 Workload sensitivity", ["C9_workload.csv"], ["20261022T120331Z_activity_wl_a35t", "20261022T120331Z_activity_wl_zu3eg"], ACT_FILES),
    ("C10", "C10 LUT arc delay", ["C10_lut_arcs.csv"], ["20261024T122427Z_lutarc_lutarc"], ["vivado/local_run/run_lutarc.tcl", "vivado/local_run/analyze_lutarc.py", "vivado/local_run/analyze_activity.py"]),
    ("C11", "C11 Functional vs timing", ["C11_timesim.csv"], ["20261024T122427Z_activity_tim_a35t", "20261024T122427Z_activity_tim_zu3eg"], ACT_FILES + ["vivado/local_run/compare_timesim.py"]),
]:
    RECORDS.append(dict(id=cid, slug=f"cross_{cid.lower()}", title=f"Cross-study comparison {heading}",
                        question=f"Named cross-study comparison {cid} of the 2026-10 campaign (scripts/cross_study_2026_10.py).",
                        runs=runs, files=files + ["scripts/cross_study_2026_10.py"],
                        text=[(CROSS_MD, heading)], tables=[("", RC / c) for c in csvs]))
RECORDS += [
    dict(id="LUTARC1", slug="lutarc_controlled", title="LUT arc experiment lutarc-1: isolated LUTs, both parts",
         question="Does any controlled single-LUT configuration (pin, lock, fracturing, site type) give the 7-series 0.30 ns arc class?",
         runs=["20261024T122427Z_lutarc_lutarc"], files=["vivado/local_run/run_lutarc.tcl", "vivado/local_run/analyze_lutarc.py"],
         text=[(RUNS_MD, "Timing simulation, LUT arc experiment")], tables=[("", R("20261024T122427Z_lutarc_lutarc") / "lutarc_table.csv")]),
    dict(id="LUTCTX1", slug="lutctx_context", title="LUT arc context lutctx-1: which property of the routed context selects the 0.30 ns class",
         question="Which readable property of a LUT arc's context in the routed designs selects the 7-series 0.30 ns class?",
         runs=["20261024T162409Z_lutctx_lutctx"], files=["vivado/local_run/run_lutctx.tcl", "vivado/local_run/analyze_lutctx.py"],
         text=[(RUNS_MD, "LUT arc context")], tables=[("", R("20261024T162409Z_lutctx_lutctx") / "lutctx_selectors.csv")]),
    dict(id="S1", slug="lutgrid", title="S1: LUT arc over the whole die, pin lock vs router pins (not run)",
         question="Does the 0.30 ns class follow the location or the pin lock?", runs=[], files=["vivado/local_run/run_lutarc.tcl"],
         text=[(PLAN_MD, "S1 LUT arc"), (PLAN_MD, "Results of plan run")], tables=[], status="not run (refused at start: tier check; fixed in 6bc0199)"),
    dict(id="S2", slug="dynamic_weight", title="S2: dynamic-stress weight models (WP224, Sobas, Naouss) on the activity studies",
         question="How much of the activity-aware margin depends on the dynamic-stress weight model?", runs=ACT, files=["vivado/local_run/analyze_aged.py"],
         text=[(PLAN_MD, "S2 Dynamic-stress weight"), (PLAN_MD, "S2 first result")], tables=[("", R(r) / "aged_weights.csv") for r in ACT]),
    dict(id="S3", slug="mixed_profiles", title="S3: mixed active/idle profiles, simulated", question="", runs=PLAN["S3"], files=ACT_FILES,
         text=[(PLAN_MD, "S3 Mixed"), (PLAN_MD, "Results of plan run")], tables=[("", R(r) / "aged_weights.csv") for r in PLAN["S3"]], bullet="S3 ("),
    dict(id="S4", slug="idle_mitigation", title="S4: idle-time mitigation (input toggling, keep-alive)", question="", runs=PLAN["S4"], files=ACT_FILES,
         text=[(PLAN_MD, "S4 Idle-time"), (PLAN_MD, "Results of plan run")], tables=[("", R(r) / "aged_weights.csv") for r in PLAN["S4"]], bullet="S4 ("),
    dict(id="S5", slug="six_designs", title="S5: activity on sha512, chacha, blake2s", question="", runs=PLAN["S5"], files=ACT_FILES,
         text=[(PLAN_MD, "S5 Activity"), (PLAN_MD, "Results of plan run")], tables=[("", R(r) / "aged_weights.csv") for r in PLAN["S5"]], bullet="S5 ("),
    dict(id="S6", slug="saif_validity", title="S6: statistical validity of the SAIF (length, seed)", question="", runs=PLAN["S6"], files=ACT_FILES,
         text=[(PLAN_MD, "S6 Statistical"), (PLAN_MD, "Results of plan run")], tables=[("", R(r) / "aged_weights.csv") for r in PLAN["S6"]], bullet="S6 "),
    dict(id="S7S8", slug="vectorless_power", title="S7 and S8: vectorless activity and self-heating (Vivado power)", question="", runs=PLAN["S7S8"],
         files=ACT_FILES + ["vivado/local_run/analyze_power.py"], text=[(PLAN_MD, "S7 Vectorless"), (PLAN_MD, "S8 Self-heating"), (PLAN_MD, "Results of plan run")],
         tables=[("", R(r) / f) for r in PLAN["S7S8"] for f in ("power_table.csv", "vectorless_table.csv")], bullet="S8 ("),
    dict(id="S9", slug="voltage_delay", title="S9: voltage dependence of Vivado's delay model (0.85 V vs 0.72 V)", question="", runs=PLAN["S9"],
         files=["vivado/local_run/run_lutarc.tcl", "vivado/local_run/run_ulmro.tcl", "vivado/local_run/analyze_lutarc.py", "vivado/local_run/analyze_ulmro.py"],
         text=[(PLAN_MD, "S9 Voltage"), (PLAN_MD, "Results of plan run")],
         tables=[("", R("20261026T002640Z_lutarc_volt_lut") / "lutarc_table.csv"), ("", R("20261026T013819Z_ulmro_volt_ulm") / "ulmro_table.csv")], bullet="S9 ("),
    dict(id="S10", slug="clock_hold", title="S10: aged hold and clock-network ageing (out of context)", question="", runs=PLAN["S10"],
         files=ACT_FILES + ["vivado/local_run/analyze_clock.py"], text=[(PLAN_MD, "S10 Aged hold"), (PLAN_MD, "Results of plan run")],
         tables=[("", R(r) / "clock_table.csv") for r in PLAN["S10"]], bullet="S10 ("),
    dict(id="S11", slug="kpaths", title="S11: aged worst path beyond the 100 reported paths (K = 1000)", question="", runs=PLAN["S11"], files=ACT_FILES,
         text=[(PLAN_MD, "S11 Aged worst path"), (PLAN_MD, "Results of plan run")], tables=[("", R(r) / "aged_table.csv") for r in PLAN["S11"]], bullet="S11 ("),
    dict(id="S12", slug="exposure", title="S12: exposure to elements no source characterises (CARRY, DSP, BRAM)", question="", runs=[],
         files=["scripts/exposure_elements.py"], text=[(PLAN_MD, "S12 Exposure"), (PLAN_MD, "S2 first result")], tables=[("", RC / "S12_exposure.csv")]),
]


PLAN_RUNS = {r for v in PLAN.values() for r in v}


def run_row(run_id: str, mdir: Path | None, reg: dict) -> list:
    m, p = manifest(run_id, mdir)
    if run_id not in reg and run_id in PLAN_RUNS:
        reg = {**reg, run_id: {"use": "plan PLAN_20261025T081610Z: complete"}}
    if m is None:
        return [run_id, "", "", "", "", "", reg.get(run_id, {}).get("use", ""), "manifest not available here"]
    return [run_id, m.get("created_utc", ""), m.get("sealed_utc", ""), m.get("code", {}).get("commit", "")[:10],
            m.get("tool", {}).get("vivado_version", ""), m.get("status", ""), reg.get(run_id, {}).get("use", ""),
            str(p.relative_to(ROOT)) if str(p).startswith(str(ROOT)) else p.name]


def table_row_text(md: Path, key: str) -> str:
    for l in md.read_text(encoding="utf-8").splitlines():
        if l.startswith(f"| {key} |"):
            return l
    return ""


def main(argv=None) -> int:
    argv = argv or sys.argv
    mdir = Path(argv[1]) if len(argv) > 1 else None
    reg = registry()
    for rec in RECORDS:
        rows = [run_row(r, mdir, reg) for r in rec["runs"]]
        commits = sorted({r[3] for r in rows if r[3]})
        until = commits[-1] if len(commits) == 1 else ""
        if len(commits) > 1:                                    # newest of the commits that ran
            dates = {c: subprocess.run(["git", "log", "-1", "--format=%ct", c], cwd=ROOT, capture_output=True, text=True).stdout.strip() for c in commits}
            until = max(commits, key=lambda c: dates[c] or "0")
        files = [f for f in rec["files"] if (ROOT / f).exists()]
        attr = attribution(files, until) if files else "no driver/analysis file in this repository"
        dates = [r[1] for r in rows if r[1]] + [r[2] for r in rows if r[2]]
        hdr = [("Record type", f"retroactive record, written 2026-10-27 by {MODEL}; nothing recomputed"),
               ("Original runs (UTC)", f"{min(dates)} to {max(dates)}" if dates else "no Vivado run"),
               ("Original code commit(s)", ", ".join(f"`{c}`" for c in commits) or "-"),
               ("Original implementation (git trailers of the driver/analysis commits up to the run)", attr),
               ("Status", rec.get("status", "complete"))]
        title = re.sub(rf"^{re.escape(rec['id'])}:\s*", "", rec["title"])
        q = rec["question"]
        if not q:                                           # the plan's own question bullet
            sec = section(rec["text"][0][0], rec["text"][0][1])
            m_ = re.search(r"^\* Question:\s*(.+?)(?=^\* |\Z)", sec, flags=re.M | re.S)
            q = " ".join(m_.group(1).split()) if m_ else title
        st = Study(rec["id"], rec["slug"], title, q, extra_header=hdr)
        for mdp, key in rec["text"]:
            st.cite(f"{mdp.relative_to(ROOT)}: '{key}'")
        st.use(*[ROOT / f for f in files])
        if rows:
            st.write_csv("runs.csv", ["run_id", "created_utc", "sealed_utc", "code_commit", "vivado", "status", "registry_use", "manifest"], rows)
        for mdp in {t[0] for t in rec["text"]}:
            st.use(mdp)
        if mdir:
            for r in rec["runs"]:
                if (mdir / f"{r}.json").exists():
                    st.use(mdir / f"{r}.json")
        copy_tables(st, rec["tables"], "results.csv")
        parts = []
        for md, key in rec["text"]:
            if key.startswith("table row "):
                t = table_row_text(md, key[len("table row "):])
                parts.append(f"From `{md.relative_to(ROOT)}` (study table):\n\n{t}")
            elif key.startswith("Results of plan run") and rec.get("bullet"):
                parts.append(f"From `{md.relative_to(ROOT)}`, section '{key}':\n\n{bullet(md, rec['bullet'])}")
            elif key.startswith("Results of plan run"):
                continue
            else:
                parts.append(f"From `{md.relative_to(ROOT)}`, section '{key}':\n\n{section(md, key)}")
        runs_md = ("| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |\n|---|---|---|---|---|---|---|---|\n" +
                   "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rows)) if rows else "No Vivado run."
        rep = f"""
## Runs
{runs_md}

## Question, method and results (as documented at the time)
{chr(10).join(parts)}

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
{', '.join('`' + f + '`' for f in files) or 'the files named'} up to the commit that ran ({until or 'HEAD'}). The record itself was
written on 2026-10-27 by {MODEL}.
"""
        st.finish(rep, status=rec.get("status", "complete"), command="retro_records.py")
        print(rec["id"], "->", st.dir.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
