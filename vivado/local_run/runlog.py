"""Launcher side of the study log (the driver side is lib_log.tcl).

Written into the study directory by start_run.py:

* events.jsonl   (shared with the Tcl driver, one JSON object per line, src "launcher"):
  launcher_start, vivado_start (pid), low_memory / memory_ok, vivado_end (rc, wall time,
  peak RSS), messages (Vivado message counts), sealing.
* resources.csv  one row every SAMPLE_S seconds while Vivado runs: system memory and swap
  (/proc/meminfo), load average (/proc/loadavg), and the summed RSS and CPU time of the
  Vivado process tree (/proc/<pid>/status, /proc/<pid>/stat). Linux only; on other systems
  the file is not written.
* vivado_messages.csv  every Vivado message ID found in vivado.log with its severity, count
  and the first line it appeared on (lines of the form "WARNING: [Synth 8-3917] text" as Vivado
  writes them; the bracketed ID is the one set_msg_config takes, UG835), so new warnings are
  visible without reading the log.

Every value is read from the operating system or from Vivado's own log; nothing is estimated.
The low-memory alarm is an operational flag only (default: available memory below 10 % of
MemTotal; the machine froze on 2026-10-19 at 1.1 GB of 91 GB, see RUNS.md).
"""

from __future__ import annotations

import csv
import json
import os
import re
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

EVENTS = "events.jsonl"
RESOURCES = "resources.csv"
MESSAGES = "vivado_messages.csv"
SAMPLE_S = 30.0
LOW_MEM_FRACTION = 0.10
_CLK_TCK = os.sysconf("SC_CLK_TCK") if hasattr(os, "sysconf") else 100


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def event(run_dir: Path, type_: str, **kw) -> None:
    rec = {"t": utc_now(), "src": "launcher", "type": type_}
    rec.update(kw)
    with open(run_dir / EVENTS, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def read_events(run_dir: Path) -> list[dict]:
    """All events of a study; a torn last line (study still writing) is skipped."""
    p = run_dir / EVENTS
    out = []
    if not p.exists():
        return out
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


# ------------------------------------------------------------------ /proc readers
def meminfo() -> dict[str, int]:
    out = {}
    try:
        for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            k, v = line.split(":", 1)
            out[k] = int(v.split()[0])          # kB
    except (OSError, ValueError):
        pass
    return out


def loadavg() -> float | None:
    try:
        return float(Path("/proc/loadavg").read_text(encoding="utf-8").split()[0])
    except (OSError, ValueError, IndexError):
        return None


def _children() -> dict[int, list[int]]:
    kids: dict[int, list[int]] = {}
    for d in Path("/proc").iterdir():
        if not d.name.isdigit():
            continue
        try:
            stat = (d / "stat").read_text(encoding="utf-8")
            ppid = int(stat[stat.rindex(")") + 2:].split()[1])
        except (OSError, ValueError):
            continue
        kids.setdefault(ppid, []).append(int(d.name))
    return kids


def process_tree(pid: int) -> list[int]:
    kids = _children()
    out, todo = [], [pid]
    while todo:
        p = todo.pop()
        out.append(p)
        todo.extend(kids.get(p, []))
    return out


def tree_usage(pid: int) -> tuple[int, float, int]:
    """(summed VmRSS kB, summed utime+stime s, number of processes) of pid and descendants."""
    rss, cpu, n = 0, 0.0, 0
    for p in process_tree(pid):
        try:
            for line in Path(f"/proc/{p}/status").read_text(encoding="utf-8").splitlines():
                if line.startswith("VmRSS:"):
                    rss += int(line.split()[1])
            stat = Path(f"/proc/{p}/stat").read_text(encoding="utf-8")
            f = stat[stat.rindex(")") + 2:].split()
            cpu += (int(f[11]) + int(f[12])) / _CLK_TCK
            n += 1
        except (OSError, ValueError, IndexError):
            continue
    return rss, cpu, n


class Sampler(threading.Thread):
    """Samples memory and the Vivado process tree into resources.csv until stop()."""

    FIELDS = ["utc", "elapsed_s", "mem_total_kB", "mem_available_kB", "swap_total_kB", "swap_free_kB",
              "load1", "vivado_tree_rss_kB", "vivado_tree_cpu_s", "vivado_tree_cores", "vivado_procs"]

    def __init__(self, run_dir: Path, pid: int, interval: float = SAMPLE_S,
                 low_fraction: float = LOW_MEM_FRACTION):
        super().__init__(daemon=True)
        self.run_dir, self.pid, self.interval, self.low_fraction = run_dir, pid, interval, low_fraction
        self._halt = threading.Event()
        self.peak_rss_kB = 0
        self.min_available_kB: int | None = None
        self.samples = 0

    def stop(self) -> None:
        self._halt.set()

    def run(self) -> None:
        if not Path("/proc/meminfo").exists():
            return
        t0 = time.monotonic()
        last_cpu, last_t = None, None
        low = False
        path = self.run_dir / RESOURCES
        new = not path.exists()
        with open(path, "a", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            if new:
                w.writerow(self.FIELDS)
            while True:
                now = time.monotonic()
                m = meminfo()
                rss, cpu, n = tree_usage(self.pid)
                cores = ""
                if last_cpu is not None and now > last_t:
                    cores = f"{(cpu - last_cpu) / (now - last_t):.2f}"
                last_cpu, last_t = cpu, now
                avail, total = m.get("MemAvailable"), m.get("MemTotal")
                w.writerow([utc_now(), f"{now - t0:.1f}", total, avail, m.get("SwapTotal"), m.get("SwapFree"),
                            loadavg(), rss, f"{cpu:.1f}", cores, n])
                fh.flush()
                self.samples += 1
                self.peak_rss_kB = max(self.peak_rss_kB, rss)
                if avail is not None:
                    self.min_available_kB = avail if self.min_available_kB is None else min(self.min_available_kB, avail)
                    if total and avail < self.low_fraction * total and not low:
                        low = True
                        event(self.run_dir, "low_memory", mem_available_kB=avail, mem_total_kB=total,
                              vivado_tree_rss_kB=rss, threshold_fraction=self.low_fraction)
                    elif total and avail >= self.low_fraction * total and low:
                        low = False
                        event(self.run_dir, "memory_ok", mem_available_kB=avail, mem_total_kB=total)
                if self._halt.wait(self.interval):
                    break


# ------------------------------------------------------------------ Vivado messages
_MSG = re.compile(r"^(INFO|WARNING|CRITICAL WARNING|ERROR): \[([^\]]+)\]\s*(.*)$")


def vivado_messages(log: Path) -> list[dict]:
    """Every message ID of a Vivado log: severity, id, count, first line number and text."""
    seen: dict[tuple[str, str], dict] = {}
    if not log.exists():
        return []
    with open(log, encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh, 1):
            m = _MSG.match(line.rstrip("\n"))
            if not m:
                continue
            key = (m.group(1), m.group(2))
            if key not in seen:
                seen[key] = {"severity": m.group(1), "id": m.group(2), "count": 0,
                             "first_line": i, "first_text": m.group(3)[:300]}
            seen[key]["count"] += 1
    order = {"ERROR": 0, "CRITICAL WARNING": 1, "WARNING": 2, "INFO": 3}
    return sorted(seen.values(), key=lambda r: (order[r["severity"]], -r["count"], r["id"]))


def write_vivado_messages(run_dir: Path) -> dict[str, int]:
    rows = vivado_messages(run_dir / "vivado.log")
    with open(run_dir / MESSAGES, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["severity", "id", "count", "first_line", "first_text"])
        w.writeheader()
        w.writerows(rows)
    totals: dict[str, int] = {}
    for r in rows:
        totals[r["severity"]] = totals.get(r["severity"], 0) + r["count"]
    return totals
