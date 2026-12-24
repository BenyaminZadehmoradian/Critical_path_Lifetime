"""Check the studies recorded with uncommitted code (review item R1).

    python3 scripts/check_study_code.py

study.json stores the SHA-256 of the input files that the study declared. For every study with "dirty": true this compares
the hash of each declared file under src/, scripts/, params/ and vivado/ with every version of that file in the git history.
A match means that the file as used is in the repository, although the recorded commit is not the one that contains it.
Modules that a script imports without declaring them are not covered. Result: studies/CODE_CHECK.csv."""
import csv
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE = ("src/", "scripts/", "params/", "vivado/")


def git(*a, text=True):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=text, check=True).stdout


def versions(path):
    """{sha256: oldest commit that contains this content}"""
    out = {}
    for c in git("log", "--format=%H", "--", path).split():
        r = subprocess.run(["git", "show", f"{c}:{path}"], cwd=ROOT, capture_output=True)
        if r.returncode == 0:
            out[hashlib.sha256(r.stdout).hexdigest()] = c
    return out


def main():
    rows, cache = [], {}
    for f in sorted((ROOT / "studies").glob("*/study.json")):
        j = json.loads(f.read_text(encoding="utf-8"))
        if not j["code"].get("dirty"):
            continue
        for p, h in j["inputs"].items():
            if not p.startswith(CODE) or p.startswith("vivado/local_run/runs/"):
                continue
            if p not in cache:
                cache[p] = versions(p)
            c = cache[p].get(h)
            rows.append([f.parent.name, p, h, c[:10] if c else "", "in history" if c else "NOT FOUND"])
    with open(ROOT / "studies" / "CODE_CHECK.csv", "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows([["study", "file", "sha256", "commit", "status"], *rows])
    bad = [r for r in rows if r[4] != "in history"]
    print(f"{len({r[0] for r in rows})} studies, {len(rows)} declared code files, {len(bad)} not found")
    for r in bad:
        print("  ", r[0], r[1])
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
