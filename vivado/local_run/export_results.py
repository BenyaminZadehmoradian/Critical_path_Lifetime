"""Results store: CSV index of every study and of every CSV table it produced.

    python3 vivado/local_run/export_results.py            # writes results/db/
    python3 vivado/local_run/export_results.py --check    # also verifies every sealed study

Writes (overwritten on every call; they are an index, the data stays where it was produced):

  results/db/studies.csv        one row per study (runs/<run id>/ and the archived
                                vivado/local_run/results_run*/): kind, label, purpose, manifest
                                status, the registry decision (use yes/no/partial, scope, reason
                                from study_registry.csv; "unreviewed" if absent), code commit,
                                Vivado and script version, tier, parts, start/seal time,
                                Vivado wall time and peak memory (events.jsonl), planned and
                                finished units, ERROR/WARNING lines, Vivado message totals,
                                number of outputs and the SHA-256 of the manifest
  results/db/tables_index.csv   one row per CSV table that belongs to one study: run id, table
                                name, role (raw = written by the Vivado driver, analysis =
                                written by an analysis of that study into
                                results/studies/<run id>/), path, rows, columns, header,
                                bytes, SHA-256, and the study's registry decision

Nothing from two studies is merged or averaged here: every row names exactly one run id, and a
table is only ever listed under the study that wrote it. Cross-study comparisons are separate,
named steps that read the tables listed here.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import provenance as P  # noqa: E402
import runlog as L  # noqa: E402

DB = P.ROOT / "results" / "db"
REGISTRY = HERE / "study_registry.csv"

STUDY_FIELDS = ["run_id", "kind", "label", "purpose", "manifest_status", "use", "scope", "registry_reason",
                "registry_reference", "commit", "dirty", "vivado_version", "script_version", "tier", "parts",
                "created_utc", "sealed_utc", "vivado_rc", "vivado_wall_h", "peak_tree_rss_GB",
                "min_mem_available_GB", "units_planned", "units_done", "units_ok", "units_error", "units_skipped",
                "run_info_error_lines", "run_info_warning_lines", "vivado_errors", "vivado_critical_warnings",
                "vivado_warnings", "n_outputs", "manifest_sha256", "location", "verify"]
TABLE_FIELDS = ["run_id", "use", "table", "role", "path", "rows", "columns", "header", "bytes", "sha256"]


def registry() -> dict[str, dict]:
    if not REGISTRY.exists():
        return {}
    with open(REGISTRY, newline="", encoding="utf-8") as fh:
        return {r["run_id"]: r for r in csv.DictReader(fh)}


def study_dirs() -> list[Path]:
    out = []
    for base in [HERE / "runs"] + sorted(HERE.glob("results_run*")):
        if base.name.startswith("results_run"):
            if (base / P.MANIFEST).exists():
                out.append(base)
            continue
        if base.exists():
            out += [d for d in sorted(base.iterdir()) if d.is_dir() and (d / P.MANIFEST).exists()]
    return out


def csv_shape(path: Path) -> tuple[int, int, str]:
    with open(path, newline="", encoding="utf-8", errors="replace") as fh:
        r = csv.reader(fh)
        try:
            header = next(r)
        except StopIteration:
            return 0, 0, ""
        n = sum(1 for _ in r)
    return n, len(header), "|".join(header)[:500]


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def study_row(d: Path, reg: dict, check: bool) -> dict:
    m = P.read_manifest(d)
    run_id = m.get("run_id", d.name)
    r = {k: "" for k in STUDY_FIELDS}
    rg = reg.get(run_id, {})
    tool = m.get("tool") or P.tool_info_from_run_info(d)
    r.update(run_id=run_id, kind=m.get("kind", ""), purpose=m.get("purpose", ""),
             manifest_status=m.get("status", ""), use=rg.get("use", "unreviewed"), scope=rg.get("scope", ""),
             registry_reason=rg.get("reason", ""), registry_reference=rg.get("reference", ""),
             commit=m.get("code", {}).get("commit", "")[:12], dirty=m.get("code", {}).get("dirty", ""),
             vivado_version=tool.get("vivado_version", ""), script_version=tool.get("script_version", ""),
             tier=tool.get("tier", ""), parts=tool.get("parts", tool.get("part", "")),
             created_utc=m.get("created_utc", ""), sealed_utc=m.get("sealed_utc", ""),
             n_outputs=len(m.get("outputs", {})), manifest_sha256=P.sha256_file(d / P.MANIFEST)[:16],
             location=str(d.relative_to(P.ROOT)))
    info = (d / "run_info.txt").read_text(errors="replace") if (d / "run_info.txt").exists() else ""
    r["run_info_error_lines"] = sum("ERROR" in l for l in info.splitlines())
    r["run_info_warning_lines"] = sum("WARNING" in l for l in info.splitlines())
    planned = done = ok = er = sk = 0
    for e in L.read_events(d):
        t = e.get("type")
        if t == "launcher_start":
            r["label"] = e.get("label", "")
        elif t == "plan":
            planned += int(e.get("units", 0) or 0)
        elif t == "unit_end":
            done += 1
            ok += e.get("status") == "ok"
            er += e.get("status") == "error"
            sk += e.get("status") == "skipped"
        elif t == "vivado_end":
            r["vivado_rc"] = e.get("rc", "")
            if e.get("wall_s") is not None:
                r["vivado_wall_h"] = round(e["wall_s"] / 3600, 3)
            if e.get("peak_tree_rss_kB"):
                r["peak_tree_rss_GB"] = round(e["peak_tree_rss_kB"] / 1048576, 2)
            if e.get("min_mem_available_kB"):
                r["min_mem_available_GB"] = round(e["min_mem_available_kB"] / 1048576, 2)
    if planned or done:
        r.update(units_planned=planned, units_done=done, units_ok=ok, units_error=er, units_skipped=sk)
    if not r["label"]:
        parts = run_id.split("_", 2)
        r["label"] = parts[2] if len(parts) == 3 else ""
    mp = d / L.MESSAGES
    if mp.exists():
        with open(mp, newline="", encoding="utf-8") as fh:
            tot = {}
            for row in csv.DictReader(fh):
                tot[row["severity"]] = tot.get(row["severity"], 0) + int(row["count"])
        r.update(vivado_errors=tot.get("ERROR", 0), vivado_critical_warnings=tot.get("CRITICAL WARNING", 0),
                 vivado_warnings=tot.get("WARNING", 0))
    if check and m.get("outputs"):
        probs = P.verify(d)
        r["verify"] = "ok" if not probs else f"{len(probs)} problems: " + "; ".join(probs[:3])
    return r


def table_rows(d: Path, run_id: str, use: str) -> list[dict]:
    out = []
    srcs = [("raw", p) for p in sorted(d.glob("*.csv"))]
    ana = P.ROOT / "results" / "studies" / run_id
    if ana.exists():
        srcs += [("analysis", p) for p in sorted(ana.glob("*.csv"))]
    for role, p in srcs:
        n, ncol, header = csv_shape(p)
        out.append(dict(run_id=run_id, use=use, table=p.stem, role=role, path=str(p.relative_to(P.ROOT)),
                        rows=n, columns=ncol, header=header, bytes=p.stat().st_size, sha256=sha(p)[:16]))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="verify every sealed study against its manifest")
    ap.add_argument("--out", default=str(DB))
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    reg = registry()
    # a study archived into results_runN/ (archive_run.py) may still be in runs/ as well: the
    # same study twice is listed once (the archived copy) if both copies have the same outputs
    by_id: dict[str, list[Path]] = {}
    for d in study_dirs():
        try:
            by_id.setdefault(P.read_manifest(d).get("run_id", d.name), []).append(d)
        except (OSError, ValueError) as e:
            print(f"skip {d}: {e}")
    studies, tables, conflict = [], [], []
    for run_id, dirs in by_id.items():
        if len(dirs) > 1:
            outs = [{k: v["sha256"] for k, v in P.read_manifest(x).get("outputs", {}).items()} for x in dirs]
            if any(o != outs[0] for o in outs[1:]):
                conflict.append(run_id)
                continue
            dirs = sorted(dirs, key=lambda x: not x.name.startswith("results_run"))
        try:
            r = study_row(dirs[0], reg, a.check)
        except (OSError, ValueError, KeyError) as e:
            print(f"skip {dirs[0]}: {e}")
            continue
        if len(dirs) > 1:
            r["location"] += " (identical copy: " + ", ".join(str(x.relative_to(P.ROOT)) for x in dirs[1:]) + ")"
        studies.append(r)
        tables += table_rows(dirs[0], r["run_id"], r["use"])
    if conflict:
        print(f"ERROR the same run id with different outputs in two places: {sorted(conflict)}")
        return 1
    ids = [s["run_id"] for s in studies]
    unknown = sorted(set(reg) - set(ids))
    with open(out / "studies.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=STUDY_FIELDS)
        w.writeheader()
        w.writerows(studies)
    with open(out / "tables_index.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=TABLE_FIELDS)
        w.writeheader()
        w.writerows(tables)
    by_use = {}
    for s in studies:
        by_use[s["use"]] = by_use.get(s["use"], 0) + 1
    print(f"wrote {out / 'studies.csv'} ({len(studies)} studies: "
          + ", ".join(f"{k} {v}" for k, v in sorted(by_use.items())) + ")")
    print(f"wrote {out / 'tables_index.csv'} ({len(tables)} tables)")
    if unknown:
        print(f"note: {len(unknown)} registry entries have no study directory here: {', '.join(unknown[:5])}"
              + (" ..." if len(unknown) > 5 else ""))
    if a.check:
        bad = [s for s in studies if s["verify"] not in ("", "ok")]
        for s in bad:
            print(f"VERIFY {s['run_id']}: {s['verify']}")
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
