"""Event log (lib_log.tcl, runlog.py), launcher integration (start_run.py), monitor.py,
export_results.py, the study registry and the command audit extractor."""

import csv
import json
import os
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "vivado" / "local_run"
FIX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(LOCAL))

tcl = pytest.mark.skipif(shutil.which("tclsh") is None, reason="tclsh not installed")
BASE = [FIX / "vivado_mock.tcl", FIX / "vivado_mock_resources.tcl"]
MOCKS = {
    "run_impl.tcl": BASE + [FIX / "vivado_mock_campaign.tcl"],
    "run_ulmro.tcl": BASE + [FIX / "vivado_mock_campaign.tcl"],
    "run_resources.tcl": BASE,
    "run_activity.tcl": BASE + [FIX / "vivado_mock_activity.tcl"],
}


def run_driver(driver, args):
    script = "".join(f"source {{{m}}}\n" for m in MOCKS[driver])
    script += "set argv [list " + " ".join(f"{{{a}}}" for a in args) + "]\n"
    script += f"source {{{LOCAL / driver}}}\n"
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=900)
    assert r.returncode == 0, r.stderr[-3000:]


def check_event_log(out: Path, version: str):
    import runlog as L

    lines = (out / "events.jsonl").read_text(encoding="utf-8").splitlines()
    ev = [json.loads(l) for l in lines]                       # every line is valid JSON
    assert len(ev) == len(lines)
    assert ev[0]["type"] == "driver_start" and ev[0]["script_version"] == version
    assert ev[-1]["type"] == "driver_end"
    planned = sum(e["units"] for e in ev if e["type"] == "plan")
    ends = [e for e in ev if e["type"] == "unit_end"]
    starts = [e for e in ev if e["type"] == "unit_start"]
    assert planned > 0 and len(ends) == planned, (planned, len(ends))
    assert {e["unit"] for e in ends} >= {e["unit"] for e in starts}
    assert all(e["status"] in ("ok", "error", "skipped") for e in ends)
    assert all(e["t"].endswith("Z") and len(e["t"]) == 24 for e in ev)
    tsv = (out / "run_log.tsv").read_text(encoding="utf-8").splitlines()
    info = (out / "run_info.txt").read_text(encoding="utf-8").splitlines()
    assert len(tsv) == len(info)                               # every log line, with its time
    assert all(len(l.split("\t")) == 3 for l in tsv)
    assert [l.split("\t")[2] for l in tsv] == [l.replace("\t", " ") for l in info]
    assert L.read_events(out) == ev
    return ev


@tcl
def test_impl_events(tmp_path):
    run_driver("run_impl.tcl", ["guard:xgmii_tx,serv", str(tmp_path), "xc7a35tcpg236-1"])
    ev = check_event_log(tmp_path, "impl-7")
    plans = {e["phase"]: e["units"] for e in ev if e["type"] == "plan"}
    assert plans["designs"] == 2 * 3                           # 2 designs x base/guard_flat/guard_aware
    meas = [e for e in ev if e["type"] == "measured"]
    assert len(meas) == 6 and all(isinstance(e["period_ns"], (int, float)) for e in meas)
    assert all(e["status"] == "ok" for e in ev if e["type"] == "unit_end")


@tcl
def test_resources_ulmro_activity_events(tmp_path):
    for drv, args, ver in (("run_resources.tcl", ["quick"], "resources-4"),
                           ("run_ulmro.tcl", ["quick"], "ulmro-3"),
                           ("run_activity.tcl", ["quick"], "activity-16")):
        out = tmp_path / drv
        out.mkdir()
        part = {"run_ulmro.tcl": "xc7z010clg400-1"}.get(drv, "xc7a35tcpg236-1")
        run_driver(drv, [args[0], str(out), part])
        check_event_log(out, ver)


def test_tcl_json_escaping(tmp_path):
    if shutil.which("tclsh") is None:
        pytest.skip("tclsh not installed")
    script = (f"source {{{LOCAL / 'lib_log.tcl'}}}\nlog_open {{{tmp_path}}}\n"
              'ev x message "a \\"quoted\\" \\\\ back\\tslash\\nnew" n 3 f -1.5e-3 s 1.2.3 nan NaN\n'
              'log "ERROR something"\nlog "WARNING w"\nlog_close\n')
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True)
    assert r.returncode == 0, r.stderr
    ev = [json.loads(l) for l in (tmp_path / "events.jsonl").read_text(encoding="utf-8").splitlines()]
    assert ev[0]["message"] == 'a "quoted" \\ back\tslash\nnew'
    assert ev[0]["n"] == 3 and ev[0]["f"] == -1.5e-3 and ev[0]["s"] == "1.2.3" and ev[0]["nan"] == "NaN"
    assert [e["type"] for e in ev[1:]] == ["error", "warning", "driver_end"]


# ------------------------------------------------------------------ runlog.py
def test_vivado_messages(tmp_path):
    import runlog as L

    (tmp_path / "vivado.log").write_text(
        "INFO: [Common 17-206] Exiting\nWARNING: [Synth 8-3917] port x driven by constant 0\n"
        "WARNING: [Synth 8-3917] port y driven by constant 0\nCRITICAL WARNING: [Timing 38-282] fail\n"
        "ERROR: [Place 30-640] boom\nnot a message\n")
    rows = L.vivado_messages(tmp_path / "vivado.log")
    assert [r["severity"] for r in rows] == ["ERROR", "CRITICAL WARNING", "WARNING", "INFO"]
    w = [r for r in rows if r["id"] == "Synth 8-3917"][0]
    assert w["count"] == 2 and w["first_line"] == 2
    tot = L.write_vivado_messages(tmp_path)
    assert tot == {"ERROR": 1, "CRITICAL WARNING": 1, "WARNING": 2, "INFO": 1}
    assert len(list(csv.DictReader(open(tmp_path / L.MESSAGES, encoding="utf-8")))) == 4


@pytest.mark.skipif(not Path("/proc/meminfo").exists(), reason="Linux /proc needed")
def test_sampler(tmp_path):
    import runlog as L

    p = subprocess.Popen([sys.executable, "-c", "import time; x = bytearray(20_000_000); time.sleep(3)"])
    s = L.Sampler(tmp_path, p.pid, interval=0.3, low_fraction=1.01)   # threshold above 100 %: alarm fires
    s.start()
    time.sleep(1.5)
    s.stop()
    s.join(5)
    p.kill()
    rows = list(csv.DictReader(open(tmp_path / L.RESOURCES, encoding="utf-8")))
    assert len(rows) >= 3 and rows[0].keys() == set(L.Sampler.FIELDS)
    assert max(int(r["vivado_tree_rss_kB"]) for r in rows) > 15_000       # the 20 MB buffer
    assert int(rows[0]["mem_available_kB"]) > 0
    assert [e["type"] for e in L.read_events(tmp_path)] == ["low_memory"]
    assert s.peak_rss_kB > 15_000


# ------------------------------------------------------------------ start_run.py with a fake vivado
FAKE = """#!/usr/bin/env python3
import sys, time, pathlib
a = sys.argv
out = pathlib.Path(a[a.index("-tclargs") + 2])
(out / "run_info.txt").write_text("vivado_version: v2025.2.1\\ntier: quick\\nparts: p\\nscript_version: x-1\\n"
                                  + ("done\\n" if "{mode}" == "ok" else ""))
pathlib.Path(a[a.index("-log") + 1]).write_text("WARNING: [Synth 8-1] w\\nINFO: [Common 17-1] i\\n")
time.sleep(1.0)
sys.exit({rc})
"""


@pytest.mark.parametrize("mode,rc,status", [("ok", 0, "complete"), ("crash", 139, "crashed_rc139")])
def test_start_run_logging(tmp_path, monkeypatch, mode, rc, status):
    import start_run as S
    import runlog as L

    bindir = tmp_path / "bin"
    bindir.mkdir()
    fake = bindir / "vivado"
    fake.write_text(FAKE.format(mode=mode, rc=rc))
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{bindir}{os.pathsep}{os.environ['PATH']}")
    runs = tmp_path / "runs"
    code = S.main(["impl", "--tier", "quick", "--purpose", "test", "--label", "t", "--allow-dirty",
                   "--runs-dir", str(runs), "--parts", "p", "--sample-s", "0.2"])
    assert code == rc
    d = next(runs.iterdir())
    m = json.loads((d / "MANIFEST.json").read_text(encoding="utf-8"))
    assert m["status"] == status
    types = [e["type"] for e in L.read_events(d)]
    assert types[:2] == ["launcher_start", "vivado_start"]
    assert types[-3:] == ["vivado_end", "messages", "sealing"]
    end = [e for e in L.read_events(d) if e["type"] == "vivado_end"][0]
    assert end["rc"] == rc and end["wall_s"] >= 0.9 and end["samples"] >= 2
    assert (d / L.MESSAGES).exists() and (d / L.RESOURCES).exists()
    assert "events.jsonl" in m["outputs"] and "vivado_messages.csv" in m["outputs"]
    import provenance as P
    assert P.verify(d) == []                                    # nothing written after sealing


# ------------------------------------------------------------------ monitor.py
def _study(runs: Path, run_id: str, status: str, events: list[dict] | None = None, info: str = ""):
    d = runs / run_id
    d.mkdir(parents=True)
    (d / "MANIFEST.json").write_text(json.dumps({"run_id": run_id, "kind": "impl", "status": status,
                                                 "created_utc": "2026-10-20T08:00:00+00:00", "outputs": {}}))
    if info:
        (d / "run_info.txt").write_text(info)
    if events is not None:
        (d / "events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events))
    return d


def test_monitor_states(tmp_path, monkeypatch):
    import monitor as M

    runs = tmp_path / "runs"
    live = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)", "vivado"])
    for _ in range(100):                     # until exec has replaced the forked command line
        if M.pid_alive(live.pid):
            break
        time.sleep(0.05)
    try:
        ev = [{"t": "2026-10-20T08:00:00.000Z", "type": "launcher_start", "label": "a"},
              {"t": "2026-10-20T08:00:01.000Z", "type": "vivado_start", "pid": live.pid},
              {"t": "2026-10-20T08:00:02.000Z", "type": "plan", "phase": "designs", "units": 4},
              {"t": "2026-10-20T08:00:03.000Z", "type": "unit_start", "unit": "aes/base"},
              {"t": "2026-10-20T08:00:04.000Z", "type": "unit_end", "unit": "aes/base", "status": "ok"},
              {"t": "2026-10-20T08:00:05.000Z", "type": "unit_start", "unit": "aes/syn_perf"},
              {"t": "2026-10-20T08:00:06.000Z", "type": "unit_end", "unit": "aes/syn_perf", "status": "error"},
              {"t": "2026-10-20T08:00:07.000Z", "type": "unit_start", "unit": "aes/syn_area"}]
        _study(runs, "R1_impl_live", "created", ev, "script_version: impl-6\nERROR x\n")
        dead_ev = ev[:2] + [{"t": "x", "type": "vivado_start", "pid": 999999}]
        _study(runs, "R2_impl_dead", "created", dead_ev, "tier: full\n")
        _study(runs, "R3_impl_done", "complete", [], "done\n")
        _study(runs, "R4_impl_crash", "crashed_rc139", [], "x\n")
        _study(runs, "R5_impl_legacy", "created", None, "design aes\n")
        stale = _study(runs, "R6_impl_stalled", "created", ev, "x\n")
        old = time.time() - 3 * 3600
        for f in stale.iterdir():
            os.utime(f, (old, old))
        monkeypatch.setattr(M, "RUNS", runs)
        rows = {r["run_id"]: r for r in M.collect(True, 30.0)}
        assert rows["R1_impl_live"]["state"] == "RUNNING"
        r = rows["R1_impl_live"]
        assert (r["units_done"], r["units_planned"], r["ok"], r["error"]) == (2, 4, 1, 1)
        assert r["current_unit"] == "aes/syn_area" and r["error_lines"] == 1 and r["label"] == "a"
        assert rows["R2_impl_dead"]["state"] == "DEAD"
        assert rows["R3_impl_done"]["state"] == "DONE"
        assert rows["R4_impl_crash"]["state"] == "CRASHED"
        assert rows["R5_impl_legacy"]["state"] == "DEAD"          # no pid, no live Vivado naming it
        assert rows["R6_impl_stalled"]["state"] == "STALLED"
        M.write_status(list(rows.values()))
        st = list(csv.DictReader(open(runs / "STATUS.csv", encoding="utf-8")))
        assert len(st) == 6
        hist = list(csv.DictReader(open(runs / "status_history.csv", encoding="utf-8")))
        assert {h["run_id"] for h in hist} == {"R1_impl_live", "R6_impl_stalled"}
        assert "RUNNING" in M.table(list(rows.values()))
        assert "aes/syn_area" in M.detail("R1_impl_live", 30.0)
    finally:
        live.kill()


# ------------------------------------------------------------------ export_results.py
def test_export(tmp_path, monkeypatch):
    import export_results as E
    import provenance as P

    here = tmp_path / "local"
    runs = here / "runs"
    d = _study(runs, "20261020T000000Z_impl_x", "complete", [
        {"t": "a", "type": "launcher_start", "label": "x"}, {"t": "b", "type": "plan", "units": 2},
        {"t": "c", "type": "unit_end", "status": "ok"}, {"t": "d", "type": "unit_end", "status": "skipped"},
        {"t": "e", "type": "vivado_end", "rc": 0, "wall_s": 7200, "peak_tree_rss_kB": 2097152}],
        "vivado_version: v2025.2.1\nscript_version: impl-6\ntier: full\nparts: p\nWARNING w\ndone\n")
    (d / "conditions.csv").write_text("design,condition\naes,base\naes,syn_perf\n")
    _study(runs, "20261020T000001Z_impl_y", "crashed_rc139", [], "x\n")
    ana = tmp_path / "results" / "studies" / "20261020T000000Z_impl_x"
    ana.mkdir(parents=True)
    (ana / "impl_table.csv").write_text("a,b\n1,2\n")
    reg = here / "study_registry.csv"
    reg.write_text("run_id,use,scope,reason,reference\n20261020T000001Z_impl_y,no,all,crashed,RUNS.md\n")
    monkeypatch.setattr(E, "HERE", here)
    monkeypatch.setattr(E, "REGISTRY", reg)
    monkeypatch.setattr(P, "ROOT", tmp_path)
    assert E.main(["--out", str(tmp_path / "db")]) == 0
    st = {r["run_id"]: r for r in csv.DictReader(open(tmp_path / "db" / "studies.csv", encoding="utf-8"))}
    x = st["20261020T000000Z_impl_x"]
    assert x["use"] == "unreviewed" and x["units_planned"] == "2" and x["units_skipped"] == "1"
    assert x["vivado_wall_h"] == "2.0" and x["peak_tree_rss_GB"] == "2.0" and x["run_info_warning_lines"] == "1"
    assert st["20261020T000001Z_impl_y"]["use"] == "no"
    tabs = list(csv.DictReader(open(tmp_path / "db" / "tables_index.csv", encoding="utf-8")))
    assert {(t["run_id"], t["table"], t["role"], t["rows"]) for t in tabs} == {
        ("20261020T000000Z_impl_x", "conditions", "raw", "2"),
        ("20261020T000000Z_impl_x", "impl_table", "analysis", "1")}


def test_registry_is_well_formed():
    rows = list(csv.DictReader(open(LOCAL / "study_registry.csv", encoding="utf-8")))
    assert rows and all(set(r) == {"run_id", "use", "scope", "reason", "reference"} for r in rows)
    assert all(r["use"] in ("yes", "no", "partial") and r["reason"] for r in rows)
    ids = [r["run_id"] for r in rows]
    assert len(ids) == len(set(ids))


# ------------------------------------------------------------------ audit_commands.py
def test_audit_extraction():
    import audit_commands as A

    uses, procs = A.extract()
    by = {}
    for u in uses:
        by.setdefault((u["context"], u["command"]), set()).update(u["options"])
    assert {"-top", "-part", "-mode"} <= by[("tcl", "synth_design")]
    assert {"-setup", "-max_paths", "-nworst"} <= by[("tcl", "get_timing_paths")]
    assert {"-debug", "-generic_top", "-s", "-L"} <= by[("cli", "xelab")]
    assert {"-tclbatch", "-onfinish", "-onerror"} <= by[("cli", "xsim")]
    assert ("xsim batch", "log_saif") in by and ("xsim batch", "open_saif") in by
    assert {"log", "ev", "fresh", "implement", "timing_path_row"} <= procs
    # every scanned file exists
    assert all(f.exists() for f in A.FILES)


def test_audit_checker_tcl(tmp_path):
    """The checker run inside Vivado/xsim, here with a mocked `help`."""
    if shutil.which("tclsh") is None:
        pytest.skip("tclsh not installed")
    import audit_commands as A

    (tmp_path / "in.tsv").write_text("synth_design\t-top -bogus\nfoo_missing\t\nnohelp_cmd\t-x\n")
    script = ("proc synth_design {args} {}\nproc nohelp_cmd {args} {}\n"
              'proc help {args} { set c [lindex $args end]; if {$c eq "synth_design"} '
              '{ return "synth_design \\[-top <arg>\\] \\[-part <arg>\\]" }; error "no such help $c" }\n'
              + A.CHECKER + f"\naudit {{{tmp_path / 'in.tsv'}}} {{{tmp_path / 'out.tsv'}}}\n")
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True)
    assert r.returncode == 0, r.stderr
    res = A._run_checker(["true"], tmp_path / "in.tsv", tmp_path / "out.tsv", tmp_path, tmp_path)
    assert res["synth_design"]["cls"] == "help" and res["synth_design"]["bad"] == ["-bogus"]
    assert res["foo_missing"]["cls"] == "not_a_command"
    assert res["nohelp_cmd"]["cls"] == "no_help" and "no such help" in res["nohelp_cmd"]["text"]


def test_audit_nested_options():
    import audit_commands as A

    uses, _ = A.extract()
    gp = [u for u in uses if u["command"] == "get_property"]
    assert not any("-max_paths" in u["options"] for u in gp)          # belongs to get_timing_paths
    assert not any("-to" in u["options"] for u in gp)                  # belongs to get_net_delays
    sd = set().union(*(u["options"] for u in uses if u["command"] == "synth_design"))
    assert {"-top", "-part", "-mode", "-include_dirs", "-generic"} <= sd


def test_export_archived_duplicate(tmp_path, monkeypatch):
    import export_results as E
    import provenance as P

    here = tmp_path / "local"
    m = {"run_id": "R_act", "kind": "activity", "status": "complete", "outputs": {"a.csv": {"sha256": "x", "bytes": 1}}}
    for d in (here / "runs" / "R_act", here / "results_run6"):
        d.mkdir(parents=True)
        (d / "MANIFEST.json").write_text(json.dumps(m))
    monkeypatch.setattr(E, "HERE", here)
    monkeypatch.setattr(E, "REGISTRY", here / "none.csv")
    monkeypatch.setattr(P, "ROOT", tmp_path)
    assert E.main(["--out", str(tmp_path / "db")]) == 0
    st = list(csv.DictReader(open(tmp_path / "db" / "studies.csv", encoding="utf-8")))
    assert len(st) == 1 and st[0]["location"].startswith("local/results_run6") and "identical copy" in st[0]["location"]
    m2 = dict(m, outputs={"a.csv": {"sha256": "y", "bytes": 1}})
    (here / "runs" / "R_act" / "MANIFEST.json").write_text(json.dumps(m2))
    assert E.main(["--out", str(tmp_path / "db")]) == 1
