"""Monitor of every Vivado study in runs/ (read-only: it never changes a study).

    python3 vivado/local_run/monitor.py                 # studies active or changed in the last 48 h
    python3 vivado/local_run/monitor.py --all           # every study
    python3 vivado/local_run/monitor.py --watch 60      # refresh every 60 s (Ctrl+C to stop)
    python3 vivado/local_run/monitor.py --detail <run id or unique part of it>

For each study, from its own files only (MANIFEST.json, events.jsonl, run_info.txt,
resources.csv, vivado.log), never from another study:

  state     RUNNING   Vivado process alive and a log written within --stall-min minutes
            STALLED   Vivado process alive but no log written for --stall-min minutes
            DEAD      sealed as in_progress, or the launcher's Vivado pid no longer exists,
                      without the driver having logged "done"
            DONE / DONE_ERR / CRASHED / NOT_STARTED   from the manifest status
            EMPTY     no driver output at all (Vivado never started)
            (studies from before the event log have no recorded pid: their Vivado process is
            found by its command line, which names the study directory)
  progress  finished units / planned units, from the driver's "plan" and "unit_end" events
            (exact counts; no time-to-completion is extrapolated)
  ok/err/skip, current unit and how long it has been running, last write, error and warning
  lines, Vivado tree memory (last sample) and the system's available memory.

Every call also writes runs/STATUS.csv (one row per listed study, overwritten) and appends one
row per running study to runs/status_history.csv.
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import provenance as P  # noqa: E402
import runlog as L  # noqa: E402

RUNS = HERE / "runs"
FIELDS = ["run_id", "kind", "label", "state", "use", "manifest_status", "script_version", "parts",
          "units_done", "units_planned", "ok", "error", "skipped", "current_unit", "current_unit_s",
          "last_write_utc", "last_write_age_min", "error_lines", "warning_lines", "vivado_pid",
          "vivado_tree_rss_GB", "elapsed_h", "created_utc"]


def registry() -> dict[str, str]:
    """use decision per study (study_registry.csv); studies not listed are 'unreviewed'."""
    p = HERE / "study_registry.csv"
    if not p.exists():
        return {}
    with open(p, newline="", encoding="utf-8") as fh:
        return {r["run_id"]: r["use"] for r in csv.DictReader(fh)}


def _parse_t(s: str) -> float | None:
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except (ValueError, AttributeError):
        return None


def pid_alive(pid) -> bool:
    if not pid:
        return False
    try:
        cmd = Path(f"/proc/{int(pid)}/cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
    except (OSError, ValueError):
        return False
    return "vivado" in cmd or "loader" in cmd


def vivado_pid_for(run_dir: Path) -> int | None:
    """pid of a live Vivado whose command line names this study directory (studies started
    before the event log have no recorded pid)."""
    key = str(run_dir)
    try:
        entries = list(Path("/proc").iterdir())
    except OSError:
        return None
    for d in entries:
        if not d.name.isdigit():
            continue
        try:
            cmd = (d / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
        except OSError:
            continue
        if key in cmd and "unwrapped" in cmd and "vivado" in cmd:
            return int(d.name)
    return None


def last_resource_row(run_dir: Path) -> dict:
    p = run_dir / L.RESOURCES
    if not p.exists():
        return {}
    last = {}
    with open(p, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            last = row
    return last


def study_status(run_dir: Path, now: float, stall_min: float) -> dict:
    r = {k: "" for k in FIELDS}
    r["run_id"] = run_dir.name
    try:
        m = P.read_manifest(run_dir)
    except (OSError, ValueError):
        m = {}
    r["kind"] = m.get("kind", "")
    r["manifest_status"] = m.get("status", "no manifest")
    r["created_utc"] = m.get("created_utc", "")
    info_p = run_dir / "run_info.txt"
    info = info_p.read_text(errors="replace") if info_p.exists() else ""
    tool = P.tool_info_from_run_info(run_dir) if info else {}
    r["script_version"] = tool.get("script_version", "")
    r["parts"] = tool.get("parts", tool.get("part", ""))
    r["error_lines"] = sum(1 for l in info.splitlines() if "ERROR" in l)
    r["warning_lines"] = sum(1 for l in info.splitlines() if "WARNING" in l)
    finished = tool.get("finished", False)

    ev = L.read_events(run_dir)
    planned = done = ok = err = skip = 0
    pid = None
    open_units: dict[str, float] = {}
    for e in ev:
        t = e.get("type")
        if t == "launcher_start":
            r["label"] = e.get("label", "")
        elif t == "vivado_start":
            pid = e.get("pid")
        elif t == "plan":
            planned += int(e.get("units", 0) or 0)
        elif t == "unit_start":
            open_units[str(e.get("unit"))] = _parse_t(e.get("t", "")) or now
        elif t == "unit_end":
            done += 1
            s = e.get("status")
            ok += s == "ok"
            err += s == "error"
            skip += s == "skipped"
            open_units.pop(str(e.get("unit")), None)
    if ev:
        r.update(units_done=done, units_planned=planned or "", ok=ok, error=err, skipped=skip)
    if open_units:
        u, t0 = max(open_units.items(), key=lambda kv: kv[1])
        r["current_unit"], r["current_unit_s"] = u, int(now - t0)
    r["vivado_pid"] = pid or ""

    writes = [p.stat().st_mtime for p in (run_dir / "vivado.log", info_p, run_dir / L.EVENTS) if p.exists()]
    if writes:
        lw = max(writes)
        r["last_write_utc"] = datetime.fromtimestamp(lw, timezone.utc).isoformat(timespec="seconds")
        r["last_write_age_min"] = round((now - lw) / 60, 1)
    t_created = _parse_t(r["created_utc"].replace("+00:00", "Z")) if r["created_utc"] else None
    if t_created:
        r["elapsed_h"] = round((now - t_created) / 3600, 2)
    res = last_resource_row(run_dir)
    if res.get("vivado_tree_rss_kB"):
        try:
            r["vivado_tree_rss_GB"] = round(int(res["vivado_tree_rss_kB"]) / 1048576, 2)
        except ValueError:
            pass

    st = r["manifest_status"]
    age = r["last_write_age_min"] if r["last_write_age_min"] != "" else 1e9
    if st.startswith("complete"):
        r["state"] = "DONE" if st == "complete" else "DONE_ERR"
    elif st.startswith("crashed"):
        r["state"] = "CRASHED"
    elif st in ("not_started", "failed_at_start"):
        r["state"] = "NOT_STARTED"
    elif pid is not None:
        if pid_alive(pid):
            r["state"] = "RUNNING" if age < stall_min else "STALLED"
        else:
            r["state"] = "DEAD" if not finished else "DONE?"
    else:
        # study from before the event log: no pid recorded, look for its Vivado process
        live = vivado_pid_for(run_dir)
        if live:
            r["vivado_pid"] = live
            r["state"] = "RUNNING" if age < stall_min else "STALLED"
        elif not info:
            r["state"] = "EMPTY"
        elif finished:
            r["state"] = "DONE?"
        else:
            r["state"] = "DEAD"
    return r


def system_line() -> str:
    m = L.meminfo()
    if not m:
        return "system: /proc/meminfo not available"
    gb = lambda k: m.get(k, 0) / 1048576  # noqa: E731
    return (f"system: memory available {gb('MemAvailable'):.1f} of {gb('MemTotal'):.1f} GB, "
            f"swap free {gb('SwapFree'):.1f} of {gb('SwapTotal'):.1f} GB, load {L.loadavg()}")


def collect(show_all: bool, stall_min: float, recent_h: float = 48) -> list[dict]:
    now = time.time()
    rows = []
    if not RUNS.exists():
        return rows
    reg = registry()
    for d in sorted(RUNS.iterdir()):
        if not d.is_dir() or not (d / P.MANIFEST).exists():
            continue
        r = study_status(d, now, stall_min)
        r["use"] = reg.get(r["run_id"], "unreviewed")
        active = r["state"] in ("RUNNING", "STALLED")
        recent = r["last_write_age_min"] != "" and r["last_write_age_min"] < recent_h * 60
        if show_all or active or recent:
            rows.append(r)
    return rows


def write_status(rows: list[dict]) -> None:
    RUNS.mkdir(exist_ok=True)
    with open(RUNS / "STATUS.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["snapshot_utc"] + FIELDS)
        w.writeheader()
        snap = L.utc_now()
        for r in rows:
            w.writerow({"snapshot_utc": snap, **r})
    hist = RUNS / "status_history.csv"
    new = not hist.exists()
    with open(hist, "a", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["snapshot_utc"] + FIELDS)
        if new:
            w.writeheader()
        snap = L.utc_now()
        for r in rows:
            if r["state"] in ("RUNNING", "STALLED"):
                w.writerow({"snapshot_utc": snap, **r})


def table(rows: list[dict]) -> str:
    out = [system_line(), ""]
    hdr = f"{'state':9s} {'use':10s} {'run id':52s} {'progress':>14s} {'ok/err/skip':>11s} {'last write':>10s} {'RSS GB':>6s}  current unit"
    out.append(hdr)
    out.append("-" * len(hdr))
    for r in rows:
        if r["units_planned"] != "":
            prog = f"{r['units_done']}/{r['units_planned']} ({100 * int(r['units_done']) / max(1, int(r['units_planned'])):.0f}%)"
        else:
            prog = "(no plan)"
        oes = f"{r['ok']}/{r['error']}/{r['skipped']}" if r["ok"] != "" else "-"
        lw = f"{r['last_write_age_min']} min" if r["last_write_age_min"] != "" else "-"
        cu = f"{r['current_unit']} ({r['current_unit_s'] // 60} min)" if r["current_unit"] else ""
        flag = f"  ERROR lines {r['error_lines']}" if r["error_lines"] else ""
        out.append(f"{r['state']:9s} {r['use']:10s} {r['run_id'][:52]:52s} {prog:>14s} {oes:>11s} {lw:>10s} "
                   f"{str(r['vivado_tree_rss_GB']):>6s}  {cu}{flag}")
    return "\n".join(out)


def detail(key: str, stall_min: float) -> str:
    cands = [d for d in RUNS.iterdir() if d.is_dir() and key in d.name] if RUNS.exists() else []
    if len(cands) != 1:
        return f"{len(cands)} studies match {key!r}: " + ", ".join(sorted(d.name for d in cands))
    d = cands[0]
    r = study_status(d, time.time(), stall_min)
    out = [f"# {d.name}", ""] + [f"{k}: {r[k]}" for k in FIELDS if r[k] != ""]
    tsv = d / "run_log.tsv"
    src = tsv if tsv.exists() else d / "run_info.txt"
    if src.exists():
        lines = src.read_text(errors="replace").splitlines()
        out += ["", f"## last 25 lines of {src.name}"] + lines[-25:]
    ev = L.read_events(d)
    errs = [e for e in ev if e.get("type") in ("error", "low_memory") or e.get("status") == "error"]
    if errs:
        out += ["", "## errors and alarms (events.jsonl)"] + [f"{e.get('t')} {e.get('type')} {e.get('unit', '')} "
                                                             f"{e.get('message', '')}".rstrip() for e in errs[-30:]]
    msgs = L.vivado_messages(d / "vivado.log")
    bad = [m for m in msgs if m["severity"] != "INFO"]
    if bad:
        out += ["", "## Vivado warnings and errors by message ID (count, first line)"]
        out += [f"{m['severity']:16s} {m['id']:18s} {m['count']:6d}  l.{m['first_line']}: {m['first_text'][:110]}"
                for m in bad[:30]]
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--watch", type=float, default=0, help="refresh interval in seconds")
    ap.add_argument("--stall-min", type=float, default=30.0,
                    help="minutes without any log write before a live study is flagged STALLED (operational flag)")
    ap.add_argument("--detail", default="")
    a = ap.parse_args(argv)
    if a.detail:
        print(detail(a.detail, a.stall_min))
        return 0
    while True:
        rows = collect(a.all, a.stall_min)
        write_status(rows)
        text = table(rows)
        if a.watch:
            os.system("clear")
            print(datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "(Ctrl+C to stop)")
        print(text)
        if not a.watch:
            return 0
        try:
            time.sleep(a.watch)
        except KeyboardInterrupt:
            return 0


if __name__ == "__main__":
    sys.exit(main())
