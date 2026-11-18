"""Start a Vivado study in its own new directory, with a manifest written before and sealed
after the run. Use this instead of calling vivado directly.

    python3 vivado/local_run/start_run.py sweep --tier full --purpose "sensitivity sweep"
    python3 vivado/local_run/start_run.py local --part xc7a35tcpg236-1 --purpose "baseline"
    python3 vivado/local_run/start_run.py resources --tier full --purpose "pin vs routing"
    python3 vivado/local_run/start_run.py activity --tier full --purpose "critical-path activity"
    python3 vivado/local_run/start_run.py impl --tier full --parts xc7a35tcpg236-1 xc7a35tcpg236-2 --purpose "..."
    python3 vivado/local_run/start_run.py ulmro --tier full --parts xc7z010clg400-1 --purpose "..."

Creates vivado/local_run/runs/<UTC date-time>_<kind>[_<label>]/ and refuses to reuse an
existing directory, so no study can overwrite or mix with another. The Vivado log, all
outputs and MANIFEST.json (git commit, dirty flag, SHA-256 of every input, command line;
after the run: Vivado version, parts, error count, SHA-256 of every output) stay together.
A working tree with uncommitted changes under vivado/ is refused unless --allow-dirty is
given, because the commit would then not describe the code that ran.

Logging and monitoring (runlog.py, lib_log.tcl): events.jsonl (launcher and driver events),
run_log.tsv (every driver log line with its UTC time), resources.csv (memory, swap, load and
the Vivado process tree's RSS and CPU every 30 s) and vivado_messages.csv (message-ID counts)
are written into the study directory; monitor.py shows all studies from these files.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance as P  # noqa: E402
import runlog as L  # noqa: E402

DRIVER = {"local": "vivado/local_run/run_vivado.tcl", "sweep": "vivado/local_run/run_sweep.tcl",
          "resources": "vivado/local_run/run_resources.tcl", "activity": "vivado/local_run/run_activity.tcl",
          "impl": "vivado/local_run/run_impl.tcl", "ulmro": "vivado/local_run/run_ulmro.tcl",
          "lutarc": "vivado/local_run/run_lutarc.tcl",
          "lutctx": "vivado/local_run/run_lutctx.tcl",
          "incontext": "vivado/local_run/run_incontext.tcl",
          "nworst": "vivado/local_run/run_nworst.tcl",
          "xdomain": "vivado/local_run/run_xdomain.tcl"}


def _tier(v: str) -> str:
    import re
    if not re.fullmatch(r"(quick|full|grid|guard|spread|spreadwl|tightb|deep|deepq|tightx|clktree|dhry|workload|timing|mix|mitigate|seeds|simlen|kpaths|power|clock)(:[a-z0-9_]+(,[a-z0-9_]+)*)?", v):
        raise argparse.ArgumentTypeError(f"bad tier {v!r}")
    return v


def build(kind: str, args: argparse.Namespace, run_dir: Path) -> list[str]:
    rel_out = str(run_dir)
    if kind == "local":
        tcl_args = [args.part, rel_out]
    else:
        tcl_args = [args.tier, rel_out] + (args.parts or [])
    return ["vivado", "-mode", "batch", "-nojournal", "-log", str(run_dir / "vivado.log"),
            "-source", str(P.ROOT / DRIVER[kind]), "-tclargs", *tcl_args]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=sorted(DRIVER))
    ap.add_argument("--purpose", required=True, help="one line: what this study is for")
    ap.add_argument("--label", default="", help="optional short tag added to the run id")
    ap.add_argument("--part", default="xc7a35tcpg236-1", help="local runs")
    ap.add_argument("--tier", default="quick", type=_tier,
                    help="quick | full | guard | spread (impl) | workload, timing, mix, mitigate, seeds, simlen, kpaths, power, clock, spreadwl, tightb (activity); impl also accepts <tier>:<design>,<design> to run only those designs")
    ap.add_argument("--parts", nargs="*", help="sweep and resources runs: part list")
    ap.add_argument("--runs-dir", default=str(P.HERE / "runs"))
    ap.add_argument("--allow-dirty", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="create the directory and manifest, do not run Vivado")
    ap.add_argument("--sample-s", type=float, default=L.SAMPLE_S, help="resource sampling interval (s)")
    a = ap.parse_args(argv)

    git = P.git_info()
    if git["dirty"] and not a.allow_dirty:
        print("refusing: uncommitted changes under vivado/ (commit them, or pass --allow-dirty)")
        return 2
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_id = "_".join(x for x in (stamp, a.kind, a.label) if x)
    run_dir = Path(a.runs_dir) / run_id
    if run_dir.exists():
        print(f"refusing: {run_dir} already exists")
        return 3
    run_dir.mkdir(parents=True)
    cmd = build(a.kind, a, run_dir)
    m = P.new_manifest(run_id, a.kind, a.purpose, cmd)
    P.write_manifest(run_dir, m)
    print(f"run id: {run_id}\ndirectory: {run_dir}")
    L.event(run_dir, "launcher_start", run_id=run_id, kind=a.kind, label=a.label, purpose=a.purpose,
            tier=getattr(a, "tier", ""), parts=a.parts or [a.part], launcher_pid=os.getpid(),
            commit=git.get("commit", ""), command=cmd)
    if a.dry_run:
        L.event(run_dir, "dry_run")
        return 0
    if shutil.which("vivado") is None:
        print("vivado not on PATH (source settings64.sh first)")
        L.event(run_dir, "not_started", reason="vivado not on PATH")
        P.seal(run_dir, status="not_started")
        return 4
    rc = None
    t0 = time.monotonic()
    sampler = None
    try:
        proc = subprocess.Popen(cmd, cwd=P.ROOT)
        L.event(run_dir, "vivado_start", pid=proc.pid)
        sampler = L.Sampler(run_dir, proc.pid, interval=a.sample_s)
        sampler.start()
        rc = proc.wait()
    finally:
        if sampler is not None:
            sampler.stop()
            sampler.join(timeout=10)
        L.event(run_dir, "vivado_end", rc=rc, wall_s=round(time.monotonic() - t0, 1),
                peak_tree_rss_kB=sampler.peak_rss_kB if sampler else None,
                min_mem_available_kB=sampler.min_available_kB if sampler else None,
                samples=sampler.samples if sampler else 0)
        totals = L.write_vivado_messages(run_dir)
        L.event(run_dir, "messages", **{k.lower().replace(" ", "_"): v for k, v in totals.items()})
        L.event(run_dir, "sealing")
        # a driver that did not reach "done" with a non-zero Vivado exit code crashed (impl_a35t of
        # the 2026-10 campaign: rc 139 after 17 h was sealed "in_progress")
        finished = P.tool_info_from_run_info(run_dir).get("finished", False)
        m = P.seal(run_dir, status=f"crashed_rc{rc}" if rc not in (0, None) and not finished else None)
    print(f"status: {m['status']}  outputs: {len(m['outputs'])} files")
    return rc


if __name__ == "__main__":
    sys.exit(main())
