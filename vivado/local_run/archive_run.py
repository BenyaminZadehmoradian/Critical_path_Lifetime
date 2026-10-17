"""Archive (or re-sync) one study into the repository and seal its manifest.

    python3 vivado/local_run/archive_run.py <source_dir> <results_dir> --kind sweep \
        --purpose "..." [--commit <git commit that produced it>] [--log <vivado log>]

Used for studies that were not started with start_run.py (runs 1, 3, 4) and for the
periodic backup of a study in progress. Copies files from <source_dir> into
<results_dir> (only this study's directory is ever written), creates MANIFEST.json if it
does not exist, and seals it: output SHA-256, Vivado version and part(s) from
run_info.txt, status (in_progress / complete / complete_with_errors). A study whose
manifest says complete is never overwritten.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance as P  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("source", type=Path)
    ap.add_argument("results", type=Path)
    ap.add_argument("--kind", choices=sorted(P.INPUTS), required=True)
    ap.add_argument("--purpose", default="")
    ap.add_argument("--commit", default=None, help="git commit whose scripts produced the run")
    ap.add_argument("--log", type=Path, default=None)
    ap.add_argument("--note", action="append", default=[])
    a = ap.parse_args(argv)

    a.results.mkdir(parents=True, exist_ok=True)
    if (a.results / P.MANIFEST).exists():
        m = P.read_manifest(a.results)
        if m.get("status", "").startswith("complete"):
            print(f"refusing: {a.results} is sealed as {m['status']}")
            return 3
    else:
        m = P.new_manifest(a.results.name.removeprefix("results_"), a.kind, a.purpose, [], a.commit)
        P.write_manifest(a.results, m)
    if a.source.resolve() != a.results.resolve():
        for p in a.source.rglob("*"):
            if p.is_file():
                dst = a.results / p.relative_to(a.source)
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dst)
    if a.log:
        shutil.copy2(a.log, a.results / a.log.name)
    if a.note:
        m = P.read_manifest(a.results)
        m["notes"] = list(dict.fromkeys(m.get("notes", []) + a.note))
        P.write_manifest(a.results, m)
    m = P.seal(a.results)
    print(f"{m['run_id']}: {m['status']}, {len(m['outputs'])} files, code {m['code']['commit'][:7]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
