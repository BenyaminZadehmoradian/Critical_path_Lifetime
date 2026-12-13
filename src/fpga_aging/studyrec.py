"""Record of an analysis study: studies/<ID>_<slug>/ with REPORT.md, CSV results and study.json.

Every study (new from 2026-10-27, and retroactive records of the earlier ones) carries:
  * id, title, question, status, dates (UTC) of start and finish;
  * who implemented it: the Claude model of the session (MODEL below) and the git commit of the code;
  * every input file with its SHA-256 (sources, params, study data), every output file with its SHA-256;
  * the software versions (Python, numpy) and the command that produced it.
REPORT.md is written by the study script from the same record, so numbers in the report and in the CSV
come from one run. tests/test_studies.py re-hashes the outputs listed in every study.json.
"""

from __future__ import annotations

import os
import csv
import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDIES = ROOT / "studies"
# Configured model of the session that implements the studies. The serving model of a turn can
# differ from the configured one; the record states the configured identifier only.
# Studies up to S28 were implemented under claude-opus-5-5; the session model was changed to claude-fable-5-2 on
# 2026-11-16 (studies S29 onwards). CPL_MODEL overrides it when an older study is re-run for comparison.
# review 2026-12-13 C6: no default any more; a re-run by a person (or by a session that does not set it) is
# recorded as such instead of being attributed to a model.
MODEL = (os.environ["CPL_MODEL"] + " (configured session model; Claude Code, Anthropic)"
         if os.environ.get("CPL_MODEL") else "not stated (CPL_MODEL not set when the study was run)")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_commit() -> dict:
    def run(*a):
        try:
            return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip()
        except Exception:  # noqa: BLE001
            return ""
    return {"commit": run("rev-parse", "HEAD"), "dirty": bool(run("status", "--porcelain", "--", "src", "scripts", "params"))}


def rel(p: Path) -> str:
    p = Path(p).resolve()
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        pass
    # Vivado run data live outside the repository (vivado/local_run/runs/ on the machine that ran Vivado, or a copy
    # staged elsewhere). Record them by the run-relative path, the same on every machine (review 2026-12-13 R2).
    parts = p.parts
    for i in range(len(parts) - 2, -1, -1):
        if parts[i] == "runs" and i >= 1 and parts[i - 1] == "local_run":
            return "vivado/local_run/runs/" + "/".join(parts[i + 1:])
    return str(p)


class Study:
    def __init__(self, sid: str, slug: str, title: str, question: str, extra_header: list | None = None):
        """extra_header: additional (label, value) rows of the REPORT.md header table (used by the
        retroactive records: original run dates, code commits and implementation attribution)."""
        self.sid, self.title, self.question = sid, title, question
        self.extra_header = list(extra_header or [])
        self.dir = STUDIES / f"{sid}_{slug}"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.started = datetime.now(timezone.utc).isoformat(timespec="seconds")
        self.inputs: dict[str, str] = {}
        self.outputs: dict[str, str] = {}
        self.sources: list[str] = []
        self.notes: list[str] = []

    # ---- inputs / sources
    def use(self, *paths, source: str | None = None):
        for p in paths:
            p = Path(p)
            if p.exists():
                self.inputs[rel(p)] = sha256(p)
            else:
                self.inputs[rel(p)] = "MISSING"
        if source:
            self.sources.append(source)
        return paths[0] if len(paths) == 1 else paths

    def cite(self, source: str):
        self.sources.append(source)

    # ---- outputs
    def write_csv(self, name: str, header: list, rows: list) -> Path:
        out = self.dir / name
        with open(out, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(header)
            w.writerows(rows)
        self.outputs[rel(out)] = sha256(out)
        return out

    def add_output(self, path: Path):
        self.outputs[rel(path)] = sha256(path)

    # ---- finish
    def finish(self, report_md: str, status: str = "complete", command: str | None = None):
        import numpy
        # review 2026-12-13 R4: a study with a missing input cannot be complete
        missing = sorted(k for k, v in self.inputs.items() if v == "MISSING")
        if missing and status == "complete":
            status = "incomplete (missing inputs: " + ", ".join(missing) + ")"
        # review 2026-12-13 R5: keep the previous record of a re-run study instead of overwriting it
        prev_json = self.dir / "study.json"
        run_no = 1
        if prev_json.exists():
            try:
                prev = json.loads(prev_json.read_text(encoding="utf-8"))
            except ValueError:
                prev = {}
            run_no = int(prev.get("run", 1)) + 1
            hist = self.dir / "history" / f"run{run_no - 1}_{str(prev.get('finished_utc', 'unknown')).replace(':', '')}"
            hist.mkdir(parents=True, exist_ok=True)
            for name in ("study.json", "REPORT.md"):
                if (self.dir / name).exists():
                    (hist / name).write_bytes((self.dir / name).read_bytes())
        code = git_commit()
        rec: dict = {
            "id": self.sid, "run": run_no, "title": self.title, "question": self.question, "status": status,
            "started_utc": self.started, "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "implemented_by": MODEL, "code": code,
            "command": command or " ".join([Path(sys.argv[0]).name] + sys.argv[1:]),
            "software": {"python": platform.python_version(), "numpy": numpy.__version__, "platform": platform.platform()},
            "sources": self.sources, "inputs": self.inputs, "outputs": {},
        }
        if self.extra_header:
            rec["record_header"] = {k: v for k, v in self.extra_header}
        report = self.dir / "REPORT.md"
        header = (f"# {self.sid}: {self.title}\n\n"
                  f"| | |\n|---|---|\n| Study | {self.sid} (run {run_no}) |\n| Status | {status} |\n"
                  f"| Started (UTC) | {rec['started_utc']} |\n| Finished (UTC) | {rec['finished_utc']} |\n"
                  f"| Implemented by | {MODEL} |\n| Code commit | `{rec['code']['commit'][:10]}`"
                  f"{' (uncommitted changes in src/scripts/params)' if rec['code']['dirty'] else ''} |\n"
                  f"| Command | `{rec['command']}` |\n| Python / numpy | {rec['software']['python']} / {rec['software']['numpy']} |\n"
                  + "".join(f"| {k} | {v} |\n" for k, v in self.extra_header) + "\n"
                  f"**Question.** {self.question}\n\n")
        tail = "\n\n## Provenance\n\nSources:\n\n" + "\n".join(f"- {s}" for s in self.sources) + \
               "\n\nInputs (SHA-256):\n\n" + "\n".join(f"- `{k}` {v[:16]}" for k, v in sorted(self.inputs.items())) + \
               "\n\nOutputs: listed with SHA-256 in `study.json`.\n"
        report.write_text(header + report_md.strip() + tail, encoding="utf-8")
        self.add_output(report)
        rec["outputs"] = self.outputs
        (self.dir / "study.json").write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
        update_index()
        return report


def update_index():
    rows = []
    for j in sorted(STUDIES.glob("*/study.json")):
        r = json.loads(j.read_text(encoding="utf-8"))
        rows.append([r["id"], r["title"], r["status"], r.get("finished_utc", ""), r.get("implemented_by", ""),
                     r.get("code", {}).get("commit", "")[:10], rel(j.parent / "REPORT.md")])
    with open(STUDIES / "INDEX.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "title", "status", "finished_utc", "implemented_by", "code_commit", "report"])
        w.writerows(rows)
