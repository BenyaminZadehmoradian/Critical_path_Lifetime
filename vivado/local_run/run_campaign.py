"""Campaign 2026-10: every Vivado study of docs/RELATED_CODE_REVIEW_2026-10.md sec. 3 in one
command, each as its own isolated study (own directory and MANIFEST.json via start_run.py,
own Vivado process, fresh in-memory project per job; nothing is shared between studies).

    source <Vivado>/settings64.sh
    python3 vivado/local_run/run_campaign.py --jobs 3          # everything
    python3 vivado/local_run/run_campaign.py --list            # show the plan only
    python3 vivado/local_run/run_campaign.py --only impl_a35t ulm_z7010
    python3 vivado/local_run/run_campaign.py --tier quick      # smoke test of every study

Steps
 1. pre-flight: Vivado on the PATH, clean working tree under vivado/, which parts are
    installed (check_parts.tcl); parts that are not installed are dropped from a study, a
    study without its main part is skipped (recorded, not an error);
 2. the studies run through start_run.py, at most --jobs at a time, longest first;
 3. each finished study is analysed by its own analysis script (one study per call);
 4. runs/CAMPAIGN_<UTC>.json and .md list every study: run id, status, parts, analysis.
A failed study does not stop the others.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import provenance as PV  # noqa: E402

# label, kind, parts (first = main), ordering weight (studies with a larger weight start first;
# not a duration - measured durations are in runs/CAMPAIGN_*.json and results/db/studies.csv), purpose
STUDIES = [
    ("impl_a35t", "impl", ["xc7a35tcpg236-1", "xc7a35tcpg236-2", "xc7a35tcpg236-3", "xc7a35ticsg324-1L"], 24,
     "Implementation settings (synth/opt/place/phys_opt/route directives, period, density, temperature grade, "
     "speed grade, package, -1L) on 11 designs: f_path, rho, aged slack, flat vs ageing-aware guard band; 28 nm"),
    ("impl_zu3eg", "impl", ["xczu3eg-sbva484-1-i", "xczu3eg-sbva484-2-e", "xczu3eg-sbva484-1-e", "xczu3eg-sfvc784-1-e"], 24,
     "Same as impl_a35t on the 16 nm part of Sobas (ZU3EG)"),
    ("res_artix7_big", "resources", ["xc7a100tcsg324-1", "xc7a200tsbg484-1"], 6,
     "Pin booking, f_RO, f_path, rho on larger Artix-7 dies (run-5 driver unchanged)"),
    ("res_spartan7", "resources", ["xc7s50csga324-1", "xc7s25csga225-1"], 5, "Run-5 measurement on Spartan-7 (28 nm)"),
    ("res_kintex7", "resources", ["xc7k70tfbg484-1", "xc7k160tfbg484-1"], 6, "Run-5 measurement on Kintex-7 (28 nm HPL)"),
    ("res_zynq7", "resources", ["xc7z010clg400-1", "xc7z020clg400-1"], 5,
     "Run-5 measurement on Zynq-7000 (the Ulm device and the UG116 HTOL device)"),
    ("res_artixusp", "resources", ["xcau10p-sbvb484-1-e", "xcau15p-sbvb484-1-e"], 5, "Run-5 measurement on Artix UltraScale+ (16 nm)"),
    ("res_kintexusp", "resources", ["xcku3p-ffva676-1-e", "xcku5p-ffvb676-1-e"], 6, "Run-5 measurement on Kintex UltraScale+ (16 nm)"),
    ("res_zynqusp", "resources", ["xczu2cg-sbva484-1-e", "xczu7ev-ffvc1156-2-e"], 6, "Run-5 measurement on other Zynq UltraScale+ dies"),
    ("ulm_z7010", "ulmro", ["xc7z010clg400-1"], 2,
     "Vivado delay of the Ulm RO at every slice of the measured device (silicon/Vivado ratio, within-die pattern)"),
    ("ulm_z7020", "ulmro", ["xc7z020clg400-1"], 3, "Ulm RO per slice on XC7Z020 (UG116 HTOL device)"),
    ("ulm_a35t", "ulmro", ["xc7a35tcpg236-1"], 2, "Ulm RO per slice on the paper's device (Fraunhofer sites)"),
    ("act_zu3eg", "activity", ["xczu3eg-sbva484-1-i"], 2,
     "Critical-path switching activity on 16 nm (run-6 driver unchanged); input of analyze_aged.py"),
]

# Plan of 2026-10-24 (docs/STUDY_PLAN_2026-10-24.md): label, kind, parts, ordering weight, purpose,
# tier, analysis scripts. A part with '*' is expanded by the driver (get_parts).
A7, ZU = "xc7a35tcpg236-1", "xczu3eg-sbva484-1-i"
ACT = ["analyze_activity.py", "analyze_aged.py"]
PLAN_2026_10_24 = [
    ("lutgrid", "lutarc", [A7, ZU], 3, "S1 LUT arc over the whole die, LOCK_PINS vs router pins", "grid", ["analyze_lutarc.py"]),
    ("mix_a35t", "activity", [A7], 6, "S3 mixed active/idle profiles 28 nm", "mix", ACT),
    ("mix_zu3eg", "activity", [ZU], 6, "S3 mixed active/idle profiles 16 nm", "mix", ACT),
    ("mit_a35t", "activity", [A7], 6, "S4 idle-time mitigation 28 nm", "mitigate", ACT),
    ("mit_zu3eg", "activity", [ZU], 6, "S4 idle-time mitigation 16 nm", "mitigate", ACT),
    ("act6_a35t", "activity", [A7], 7, "S5 activity of sha512, chacha, blake2s 28 nm", "workload:sha512,chacha,blake2s", ACT),
    ("act6_zu3eg", "activity", [ZU], 7, "S5 activity of sha512, chacha, blake2s 16 nm", "workload:sha512,chacha,blake2s", ACT),
    ("seeds_a35t", "activity", [A7], 6, "S6 LFSR seed spread 28 nm", "seeds", ACT),
    ("seeds_zu3eg", "activity", [ZU], 6, "S6 LFSR seed spread 16 nm", "seeds", ACT),
    ("simlen_a35t", "activity", [A7], 8, "S6 simulated length 50-800 us 28 nm", "simlen", ACT),
    ("simlen_zu3eg", "activity", [ZU], 8, "S6 simulated length 50-800 us 16 nm", "simlen", ACT),
    ("power_a35t", "activity", [A7], 4, "S7/S8 vectorless activity, power and Tj 28 nm", "power", ACT + ["analyze_power.py"]),
    ("power_zu3eg", "activity", [ZU], 4, "S7/S8 vectorless activity, power and Tj 16 nm", "power", ACT + ["analyze_power.py"]),
    ("volt_lut", "lutarc", ["xczu3eg-sbva484-*", "xc7a35tcpg236-*"], 2,
     "S9 LUT arcs on every speed grade / VCCINT option (-2LE 0.85 V, -2LV 0.72 V)", "full", ["analyze_lutarc.py"]),
    ("volt_ulm", "ulmro", ["xczu3eg-sbva484-*"], 2, "S9 Ulm RO delay per site on every ZU3EG speed grade / VCCINT option",
     "quick", ["analyze_ulmro.py"]),
    ("clock_a35t", "activity", [A7], 4, "S10 clock tree (HD.CLK_SRC) and aged hold 28 nm", "clock", ACT + ["analyze_clock.py"]),
    ("clock_zu3eg", "activity", [ZU], 4, "S10 clock tree (HD.CLK_SRC) and aged hold 16 nm", "clock", ACT + ["analyze_clock.py"]),
    ("kpaths_a35t", "activity", [A7], 5, "S11 aged worst path among 1000 reported paths 28 nm", "kpaths", ACT),
    ("kpaths_zu3eg", "activity", [ZU], 5, "S11 aged worst path among 1000 reported paths 16 nm", "kpaths", ACT),
]

ANALYSES = {
    "impl": ["analyze_impl.py"],
    "resources": ["analyze_resources.py"],
    "ulmro": ["analyze_ulmro.py"],
    "activity": ["analyze_activity.py", "analyze_aged.py"],
    "lutarc": ["analyze_lutarc.py"],
    "lutctx": ["analyze_lutctx.py"],
}


def installed_parts(parts: list[str], log) -> dict[str, bool]:
    out = HERE / "runs" / f"parts_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["vivado", "-mode", "batch", "-nojournal", "-nolog", "-source", str(HERE / "check_parts.tcl"),
           "-tclargs", str(out), *parts]
    subprocess.run(cmd, cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    res = {p: False for p in parts}
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            t = line.split()
            if len(t) == 2 and t[0] in res:
                res[t[0]] = t[1] == "1"
        log(f"installed parts ({out.name}): " + ", ".join(f"{p}={'yes' if v else 'NO'}" for p, v in res.items()))
    else:
        log("WARNING part check failed; every part is tried (unavailable parts are skipped by the drivers)")
        res = {p: True for p in parts}
    return res


def measured_hours() -> dict[str, float]:
    """Wall time of the last complete run of each label, from the campaign records."""
    out = {}
    for f in sorted((HERE / "runs").glob("CAMPAIGN_*.json")):
        try:
            rec = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for s in rec.get("studies", []):
            if str(s.get("status", "")).startswith("complete") and s.get("hours") is not None:
                out[s["label"]] = float(s["hours"])
    return out


def analysis_deps_missing() -> list[str]:
    """Modules the analysis scripts import (pyproject.toml dependencies)."""
    import importlib.util
    return [m for m in ("numpy", "scipy", "yaml") if importlib.util.find_spec(m) is None]


def run_study(label, kind, parts, purpose, tier, log, analyses=None, tag="campaign 2026-10"):
    cmd = [sys.executable, str(HERE / "start_run.py"), kind, "--tier", tier, "--label", label,
           "--purpose", f"[{tag}] {purpose}", "--parts", *parts]
    logf = HERE / "runs" / f"campaign_{label}_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.out"
    log(f"start {label}: {' '.join(parts)}")
    t0 = time.time()
    with open(logf, "w", encoding="utf-8") as fh:
        rc = subprocess.run(cmd, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT).returncode
    text = logf.read_text(errors="replace")
    m = re.search(r"^run id: (\S+)", text, re.M)
    run_id = m.group(1) if m else None
    status = None
    ana = []
    if run_id:
        sd = HERE / "runs" / run_id
        try:
            status = PV.read_manifest(sd).get("status")
        except Exception:  # noqa: BLE001
            status = "no manifest"
        for script in (analyses or ANALYSES[kind]):
            r = subprocess.run([sys.executable, str(HERE / script), str(sd)], cwd=ROOT, capture_output=True, text=True)
            ana.append({"script": script, "rc": r.returncode, "tail": (r.stdout + r.stderr)[-600:]})
            (sd.parent / f"{run_id}.{script}.log").write_text(r.stdout + r.stderr, encoding="utf-8")
    h = (time.time() - t0) / 3600
    log(f"end   {label}: run {run_id} status {status} rc {rc} {h:.1f} h; analyses "
        + ", ".join(f"{a['script']} rc {a['rc']}" for a in ana))
    return dict(label=label, kind=kind, parts=parts, run_id=run_id, status=status, rc=rc, hours=round(h, 2),
                analyses=ana, console=str(logf.relative_to(ROOT)))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=3, help="studies running at the same time (one Vivado each; Vivado logged peaks up to 9.1 GB per process in the 2026-10 campaign, impl_zu3eg)")
    ap.add_argument("--tier", default="full", choices=["quick", "full"])
    ap.add_argument("--plan", choices=["2026-10", "2026-10-24"], default="2026-10",
                    help="2026-10: the campaign of C1-C8; 2026-10-24: studies S1-S11 of docs/STUDY_PLAN_2026-10-24.md "
                         "(each with its own tier; --tier and the smoke stage do not apply)")
    ap.add_argument("--only", nargs="*", help="labels to run")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--no-smoke", action="store_true",
                    help="skip the smoke stage (quick tier of every new driver before the full studies)")
    a = ap.parse_args(argv)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    (HERE / "runs").mkdir(exist_ok=True)
    camp_log = HERE / "runs" / f"CAMPAIGN_{stamp}.log"

    def log(msg):
        line = f"{datetime.now().strftime('%H:%M:%S')} {msg}"
        print(line, flush=True)
        with open(camp_log, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")

    if a.plan == "2026-10-24":
        return run_plan(a)
    plan = [s for s in STUDIES if not a.only or s[0] in a.only]
    if a.list:
        meas = measured_hours()
        for s in plan:
            h = meas.get(s[0])
            ht = f"last measured {h:.1f} h" if h is not None else "not measured yet"
            print(f"{s[0]:16s} {s[1]:10s} {ht:22s} {' '.join(s[2])}\n                 {s[4]}")
        return 0
    if shutil.which("vivado") is None:
        print("vivado not on PATH: source <Vivado install>/settings64.sh first")
        return 4
    missing = analysis_deps_missing()
    if missing:
        print(f"refusing: the analyses need {', '.join(missing)} in {sys.executable}; e.g.\n"
              f"  python3 -m venv ~/.venvs/cpl && ~/.venvs/cpl/bin/pip install numpy scipy matplotlib pyyaml\n"
              f"  ~/.venvs/cpl/bin/python vivado/local_run/run_campaign.py ...")
        return 5
    if PV.git_info()["dirty"]:
        print("refusing: uncommitted changes under vivado/ (git status), the manifests would not describe the code")
        return 2
    log(f"campaign {stamp}, tier {a.tier}, jobs {a.jobs}, code {PV.git_info()['commit'][:7]}")
    avail = installed_parts(sorted({p for s in plan for p in s[2]}), log)
    jobs = []
    record = {"campaign": stamp, "tier": a.tier, "code": PV.git_info(), "studies": [], "skipped": []}
    for label, kind, parts, cost, purpose in sorted(plan, key=lambda s: -s[3]):
        ps = [p for p in parts if avail.get(p)]
        if not ps or ps[0] != parts[0]:
            log(f"skip  {label}: main part {parts[0]} not installed")
            record["skipped"].append({"label": label, "parts": parts, "reason": "main part not installed"})
            continue
        jobs.append((label, kind, ps, purpose))
    # smoke stage: the drivers that have never run on real Vivado (impl, ulmro) first run their
    # quick tier on the main part; a kind whose smoke study is not complete is not run in full
    NEW_KINDS = ("impl", "ulmro")
    if a.tier == "full" and not a.no_smoke:
        smoke = {}
        for k in NEW_KINDS:
            first = next((j for j in jobs if j[1] == k), None)
            if first:
                smoke[k] = (f"smoke_{k}", k, first[2][:1], f"smoke test of the {k} driver (quick tier)")
        with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
            res = list(ex.map(lambda j: run_study(*j, "quick", log), smoke.values()))
        record["smoke"] = res
        for r in res:
            if not (r["status"] or "").startswith("complete") or any(x["rc"] for x in r["analyses"]):
                log(f"SMOKE FAILED {r['label']} (status {r['status']}): its full studies are not run; "
                    f"send vivado/local_run/runs/{r['run_id']}/run_info.txt and vivado.log")
                jobs = [j for j in jobs if j[1] != r["kind"]]
                record["skipped"].append({"label": r["label"], "parts": r["parts"], "reason": "smoke test failed"})
            elif "ERROR" in (HERE / "runs" / str(r["run_id"]) / "run_info.txt").read_text(errors="replace"):
                log(f"SMOKE {r['label']} completed with ERROR lines - full studies still run, check run_info.txt")
    with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
        futs = [ex.submit(run_study, l, k, p, pu, a.tier, log) for l, k, p, pu in jobs]
        for f in as_completed(futs):
            try:
                record["studies"].append(f.result())
            except Exception as e:  # noqa: BLE001
                log(f"ERROR {e}")
            (HERE / "runs" / f"CAMPAIGN_{stamp}.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    md = [f"# Campaign {stamp} ({a.tier})", "", "| study | kind | run id | status | hours | analyses |", "|---|---|---|---|---|---|"]
    for s in record.get("smoke", []) + sorted(record["studies"], key=lambda s: s["label"]):
        md.append(f"| {s['label']} | {s['kind']} | {s['run_id']} | {s['status']} | {s['hours']} | "
                  + ", ".join(f"{x['script']}:{x['rc']}" for x in s["analyses"]) + " |")
    for s in record["skipped"]:
        md.append(f"| {s['label']} | – | – | skipped: {s['reason']} | – | – |")
    (HERE / "runs" / f"CAMPAIGN_{stamp}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    log(f"campaign done: runs/CAMPAIGN_{stamp}.md")
    print("\n".join(md))
    return 0


def run_plan(a) -> int:
    """Studies S1-S11 of docs/STUDY_PLAN_2026-10-24.md, at most --jobs at a time."""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    camp_log = HERE / "runs" / f"PLAN_{stamp}.log"

    def log(msg):
        line = f"{datetime.now().strftime('%H:%M:%S')} {msg}"
        print(line, flush=True)
        with open(camp_log, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")

    plan = [s for s in PLAN_2026_10_24 if not a.only or s[0] in a.only]
    if a.list:
        meas = measured_hours()
        for s in plan:
            h = meas.get(s[0])
            ht = f"last measured {h:.1f} h" if h is not None else "not measured yet"
            print(f"{s[0]:14s} {s[1]:9s} tier {s[5]:32s} {ht:22s} {' '.join(s[2])}\n               {s[4]}")
        return 0
    if shutil.which("vivado") is None:
        print("vivado not on PATH: source <Vivado install>/settings64.sh first")
        return 4
    missing = analysis_deps_missing()
    if missing:
        print(f"refusing: the analyses need {', '.join(missing)} in {sys.executable} (use ~/.venvs/cpl/bin/python)")
        return 5
    if PV.git_info()["dirty"]:
        print("refusing: uncommitted changes under vivado/ (git status), the manifests would not describe the code")
        return 2
    log(f"plan 2026-10-24 {stamp}, jobs {a.jobs}, code {PV.git_info()['commit'][:7]}")
    concrete = sorted({p for s in plan for p in s[2] if "*" not in p})
    avail = installed_parts(concrete, log)
    record = {"plan": "2026-10-24", "campaign": stamp, "code": PV.git_info(), "studies": [], "skipped": []}
    jobs = []
    for label, kind, parts, weight, purpose, tier, analyses in sorted(plan, key=lambda s: -s[3]):
        ps = [p for p in parts if "*" in p or avail.get(p)]
        if not ps or ps[0] != parts[0]:
            log(f"skip  {label}: main part {parts[0]} not installed")
            record["skipped"].append({"label": label, "parts": parts, "reason": "main part not installed"})
            continue
        jobs.append((label, kind, ps, purpose, tier, analyses))
    with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
        futs = [ex.submit(run_study, l, k, p, pu, t, log, an, "plan 2026-10-24") for l, k, p, pu, t, an in jobs]
        for f in as_completed(futs):
            try:
                record["studies"].append(f.result())
            except Exception as e:  # noqa: BLE001
                log(f"ERROR {e}")
            (HERE / "runs" / f"PLAN_{stamp}.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    md = [f"# Plan 2026-10-24, run {stamp}", "", "| study | kind | run id | status | hours | analyses |", "|---|---|---|---|---|---|"]
    for s in sorted(record["studies"], key=lambda s: s["label"]):
        md.append(f"| {s['label']} | {s['kind']} | {s['run_id']} | {s['status']} | {s['hours']} | "
                  + ", ".join(f"{x['script']}:{x['rc']}" for x in s["analyses"]) + " |")
    for s in record["skipped"]:
        md.append(f"| {s['label']} | – | – | skipped: {s['reason']} | – | – |")
    (HERE / "runs" / f"PLAN_{stamp}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    log(f"plan done: runs/PLAN_{stamp}.md")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
