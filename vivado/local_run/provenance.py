"""Provenance and isolation of Vivado studies.

Every study (a run of run_vivado.tcl or run_sweep.tcl) lives in its own directory and
carries a MANIFEST.json that records:

* run_id, kind (local / sweep), purpose, status, dates, machine, Vivado version, part(s);
* the code that produced it: git commit of the repository and the SHA-256 of every
  input file (Tcl driver, shared Tcl, Verilog, vendored designs, export script);
* the command line / Tcl arguments;
* the SHA-256 and size of every output file, so any later change is detected;
* which paper sections and params keys use it (filled in when results are adopted).

Studies are never written into an existing directory and analyses read exactly one study
directory, so results of different studies cannot mix. tests/test_provenance.py verifies
every committed manifest against the files on disk.
"""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST = "MANIFEST.json"

# Inputs of each kind of study, relative to the repository root.
INPUTS = {
    "local": ["vivado/local_run/run_vivado.tcl", "vivado/local_run/ro_chain.v",
              "vivado/export_timing_paths.tcl"],
    "sweep": ["vivado/local_run/run_sweep.tcl", "vivado/local_run/lib.tcl",
              "vivado/local_run/ro_chain.v", "vivado/export_timing_paths.tcl"],
    "resources": ["vivado/local_run/run_resources.tcl", "vivado/local_run/lib_log.tcl", "vivado/local_run/lib.tcl",
                  "vivado/local_run/ro_chain.v", "vivado/export_timing_paths.tcl"],
    "activity": ["vivado/local_run/run_activity.tcl", "vivado/local_run/lib_log.tcl", "vivado/local_run/lib.tcl",
                 "vivado/export_timing_paths.tcl", "vivado/local_run/tb/tb_bus_activity.v",
                 "vivado/local_run/tb/tb_picorv32_activity.v",
                 "vivado/local_run/tb/firmware.hex", "vivado/local_run/tb/firmware_const.hex",
                 "vivado/local_run/tb/firmware_idle.hex", "vivado/local_run/tb/make_picorv32_firmware.py"],
    "impl": ["vivado/local_run/run_impl.tcl", "vivado/local_run/lib_log.tcl", "vivado/local_run/lib.tcl", "vivado/local_run/lib_paths.tcl",
             "vivado/local_run/ro_chain.v", "vivado/export_timing_paths.tcl"],
    "ulmro": ["vivado/local_run/run_ulmro.tcl", "vivado/local_run/lib_log.tcl", "vivado/local_run/lib.tcl", "vivado/local_run/lib_paths.tcl",
              "vivado/local_run/ulm_ro4.v", "vivado/export_timing_paths.tcl"],
    "lutctx": ["vivado/local_run/run_lutctx.tcl", "vivado/local_run/lib_log.tcl", "vivado/local_run/lib.tcl",
               "vivado/local_run/lib_paths.tcl", "vivado/export_timing_paths.tcl"],
    "lutarc": ["vivado/local_run/run_lutarc.tcl", "vivado/local_run/lib_log.tcl", "vivado/local_run/lib.tcl",
               "vivado/local_run/lib_paths.tcl", "vivado/export_timing_paths.tcl"],
    "incontext": ["vivado/local_run/run_incontext.tcl", "vivado/local_run/lib_log.tcl", "vivado/local_run/lib.tcl",
                  "vivado/local_run/lib_paths.tcl", "vivado/local_run/lib_incontext.tcl", "vivado/local_run/designs_incontext/ic_aes.v",
                  "vivado/local_run/designs_incontext/ic_sha256.v"],
    "xdomain": ["vivado/local_run/run_xdomain.tcl", "vivado/local_run/lib_log.tcl", "vivado/local_run/lib.tcl",
                "vivado/local_run/lib_paths.tcl", "vivado/local_run/lib_incontext.tcl",
                "vivado/local_run/designs_incontext/ic_xdomain.v"],
    "nworst": ["vivado/local_run/run_nworst.tcl", "vivado/local_run/lib_log.tcl", "vivado/local_run/lib.tcl",
               "vivado/local_run/lib_paths.tcl"],
}
DESIGN_GLOBS = ("vivado/local_run/designs/**/*.v", "vivado/local_run/designs/**/*.vhd")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def git_info(commit: str | None = None) -> dict:
    """Commit, branch and dirty flag of the working tree (or of a given commit)."""
    if commit:
        return {"commit": _git("rev-parse", commit) or commit, "dirty": False, "source": "git history"}
    return {
        "commit": _git("rev-parse", "HEAD"),
        "branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
        "dirty": bool(_git("status", "--porcelain", "--", "vivado")),
        "source": "working tree",
    }


def input_files(kind: str) -> list[str]:
    files = list(INPUTS[kind])
    files += sorted(str(p.relative_to(ROOT)) for g in DESIGN_GLOBS for p in ROOT.glob(g))
    return files


def hash_inputs(kind: str, commit: str | None = None) -> dict[str, str]:
    """SHA-256 of each input, from the working tree or from a git commit."""
    out = {}
    for rel in input_files(kind):
        if commit:
            try:
                data = subprocess.run(["git", "show", f"{commit}:{rel}"], cwd=ROOT,
                                      capture_output=True, check=True).stdout
            except subprocess.CalledProcessError:
                continue                       # file did not exist at that commit
            out[rel] = sha256_bytes(data)
        elif (ROOT / rel).exists():
            out[rel] = sha256_file(ROOT / rel)
    return out


def hash_outputs(run_dir: Path) -> dict[str, dict]:
    out = {}
    for p in sorted(run_dir.rglob("*")):
        if p.is_file() and p.name != MANIFEST and "__pycache__" not in p.parts:
            out[str(p.relative_to(run_dir))] = {"sha256": sha256_file(p), "bytes": p.stat().st_size}
    return out


def new_manifest(run_id: str, kind: str, purpose: str, args: list[str],
                 commit: str | None = None) -> dict:
    return {
        "schema": 1,
        "run_id": run_id,
        "kind": kind,
        "purpose": purpose,
        "status": "created",
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "machine": {"node": platform.node(), "system": platform.system()},
        "code": git_info(commit),
        "inputs_sha256": hash_inputs(kind, commit),
        "command_args": args,
        "tool": {},
        "outputs": {},
        "used_by": [],
        "notes": [],
    }


def read_manifest(run_dir: Path) -> dict:
    return json.loads((run_dir / MANIFEST).read_text(encoding="utf-8"))


def write_manifest(run_dir: Path, m: dict) -> None:
    (run_dir / MANIFEST).write_text(json.dumps(m, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def tool_info_from_run_info(run_dir: Path) -> dict:
    """Vivado version, part(s), script version and errors, as logged by the Tcl driver."""
    p = run_dir / "run_info.txt"
    info = {}
    if not p.exists():
        return info
    text = p.read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        for key in ("vivado_version", "part", "parts", "script_version", "tier"):
            if line.startswith(key + ":"):
                info[key] = line.split(":", 1)[1].strip()
    info["finished"] = text.rstrip().endswith("done")
    info["error_lines"] = sum(1 for l in text.splitlines() if "ERROR" in l)
    return info


def seal(run_dir: Path, status: str | None = None) -> dict:
    """Record output hashes and tool info (call after the run or after a sync)."""
    m = read_manifest(run_dir)
    m["tool"] = tool_info_from_run_info(run_dir)
    m["outputs"] = hash_outputs(run_dir)
    m["sealed_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if status:
        m["status"] = status
    elif m["tool"].get("finished"):
        m["status"] = "complete" if m["tool"].get("error_lines", 0) == 0 else "complete_with_errors"
    else:
        m["status"] = "in_progress"
    write_manifest(run_dir, m)
    return m


def verify(run_dir: Path) -> list[str]:
    """List of problems: missing, changed or unrecorded output files."""
    m = read_manifest(run_dir)
    problems = []
    recorded = m.get("outputs", {})
    actual = hash_outputs(run_dir)
    for rel, rec in recorded.items():
        if rel not in actual:
            problems.append(f"missing: {rel}")
        elif actual[rel]["sha256"] != rec["sha256"]:
            problems.append(f"changed: {rel}")
    for rel in actual:
        if rel not in recorded:
            problems.append(f"unrecorded: {rel}")
    return problems


def analysis_target(run_dir: Path, name: str) -> Path:
    """Where an analysis of run_dir writes `name`: inside the study while Vivado is still
    writing it (never sealed), otherwise results/studies/<run_id>/ so that a sealed study is
    never modified. A study sealed as in_progress or crashed counts as sealed (its outputs are
    hashed): impl_a35t of the 2026-10 campaign got SUMMARY_impl.md and impl_table.csv written
    into it after sealing, which verify() then reported as unrecorded."""
    mp = run_dir / MANIFEST
    if mp.exists():
        m = read_manifest(run_dir)
        st = m.get("status", "")
        if (st.startswith(("complete", "crashed")) or st == "failed_at_start"
                or (m.get("sealed_utc") and m.get("outputs"))):
            out = ROOT / "results" / "studies" / m["run_id"]
            out.mkdir(parents=True, exist_ok=True)
            return out / name
    return run_dir / name


def stamp(run_dir: Path) -> str:
    """One-line provenance header for an analysis output."""
    mp = run_dir / MANIFEST
    if not mp.exists():
        return f"<!-- study: {run_dir.name} (no manifest: not traceable) -->"
    m = read_manifest(run_dir)
    return (f"<!-- study: {m['run_id']} | code {m['code']['commit'][:7]} | "
            f"manifest sha256 {sha256_file(mp)[:12]} | status {m.get('status')} | "
            f"analysis code {git_info()['commit'][:7]} -->")
