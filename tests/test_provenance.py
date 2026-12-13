"""Isolation and traceability of the Vivado studies and of results/.

* every committed study has a manifest whose recorded outputs match the files exactly;
* the manifest's input hashes equal the files at the recorded git commit;
* params that adopt a study name it and pin the hash of its manifest;
* start_run.py creates a new directory per study and refuses to reuse one;
* archive_run.py never modifies a study sealed as complete;
* analyses of a sealed study write outside it.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "vivado" / "local_run"
sys.path.insert(0, str(LOCAL))

import provenance as P  # noqa: E402

STUDIES = sorted(LOCAL.glob("results_run*"))


def test_every_study_has_a_manifest():
    assert [s.name for s in STUDIES] == ["results_run1", "results_run2", "results_run3", "results_run4", "results_run5", "results_run6"]
    for s in STUDIES:
        assert (s / P.MANIFEST).exists(), s


@pytest.mark.parametrize("study", STUDIES, ids=lambda p: p.name)
def test_study_outputs_match_manifest(study):
    assert P.verify(study) == []


def _has_commit(commit: str) -> bool:
    r = subprocess.run(["git", "cat-file", "-e", f"{commit}^{{commit}}"], cwd=ROOT, capture_output=True)
    return r.returncode == 0


@pytest.mark.parametrize("study", STUDIES, ids=lambda p: p.name)
def test_study_inputs_match_recorded_commit(study):
    m = P.read_manifest(study)
    commit = m["code"]["commit"]
    # review 2026-12-13 R6: a ZIP download or a shallow clone has no history; the check needs it
    if not _has_commit(commit):
        pytest.skip(f"git history with commit {commit[:10]} not available (ZIP download or shallow clone)")
    assert len(commit) == 40
    assert m["inputs_sha256"], "no input hashes recorded"
    for rel, h in m["inputs_sha256"].items():
        data = subprocess.run(["git", "show", f"{commit}:{rel}"], cwd=ROOT, capture_output=True, check=True).stdout
        assert P.sha256_bytes(data) == h, rel


def test_tool_info_recorded():
    for s in STUDIES:
        t = P.read_manifest(s)["tool"]
        assert t.get("vivado_version") == "2025.2.1", s


def test_adopted_study_is_pinned_in_params():
    from fpga_aging.params import load_yaml

    block = load_yaml("path_mapping_factors.yaml")["vivado_sta_run3"]
    study = LOCAL / f"results_{block['source_run']}"
    assert P.sha256_file(study / P.MANIFEST) == block["source_manifest_sha256"]
    assert P.read_manifest(study)["status"] == "complete"


def test_start_run_isolates_and_refuses_reuse(tmp_path, monkeypatch):
    import start_run

    runs = tmp_path / "runs"
    args = ["sweep", "--purpose", "test", "--runs-dir", str(runs), "--dry-run", "--allow-dirty", "--label", "t"]
    assert start_run.main(args) == 0
    (d,) = list(runs.iterdir())
    m = P.read_manifest(d)
    assert m["kind"] == "sweep" and m["status"] == "created" and m["purpose"] == "test"
    assert "vivado/local_run/run_sweep.tcl" in m["inputs_sha256"]
    assert str(d) in " ".join(m["command_args"])           # outputs go to this study only

    class Frozen:                                           # same timestamp -> same id
        @staticmethod
        def now(tz=None):
            from datetime import datetime
            return datetime.strptime(d.name.split("_")[0], "%Y%m%dT%H%M%SZ").replace(tzinfo=tz)

    monkeypatch.setattr(start_run, "datetime", Frozen)
    assert start_run.main(args) == 3                         # refuses the existing directory


def test_start_run_resources_kind(tmp_path):
    import start_run

    assert start_run.main(["resources", "--tier", "full", "--purpose", "t", "--runs-dir", str(tmp_path),
                           "--dry-run", "--allow-dirty"]) == 0
    (d,) = list(tmp_path.iterdir())
    m = P.read_manifest(d)
    assert any(a.endswith("vivado/local_run/run_resources.tcl") for a in m["command_args"])
    assert "vivado/local_run/designs/neorv32/neorv32_top.vhd" in m["inputs_sha256"]
    assert m["command_args"][-2:] == ["full", str(d)]


def test_start_run_refuses_dirty_tree(tmp_path, monkeypatch):
    import start_run

    monkeypatch.setattr(P, "git_info", lambda commit=None: {"commit": "x", "dirty": True})
    assert start_run.main(["local", "--purpose", "t", "--runs-dir", str(tmp_path), "--dry-run"]) == 2
    assert not any(tmp_path.iterdir())


def test_archive_refuses_sealed_complete_study(tmp_path):
    import archive_run

    src = tmp_path / "src"
    src.mkdir()
    (src / "run_info.txt").write_text("vivado_version: 2025.2.1\npart: p\ndone\n", encoding="utf-8")
    dst = tmp_path / "results_runX"
    assert archive_run.main([str(src), str(dst), "--kind", "local", "--purpose", "t", "--commit", "HEAD"]) == 0
    assert P.read_manifest(dst)["status"] == "complete"
    (src / "late.txt").write_text("x", encoding="utf-8")
    assert archive_run.main([str(src), str(dst), "--kind", "local"]) == 3
    assert not (dst / "late.txt").exists()


def test_analysis_of_sealed_study_writes_outside_it(tmp_path):
    for run in ("run3", "run4"):
        target = P.analysis_target(LOCAL / f"results_{run}", "SUMMARY.md")
        assert LOCAL / f"results_{run}" not in target.parents
        assert target.parent == ROOT / "results" / "studies" / run
    live = tmp_path / "live"                                 # a study still in progress
    live.mkdir()
    P.write_manifest(live, {"run_id": "live", "status": "in_progress"})
    assert P.analysis_target(live, "x.md").parent == live


def test_results_provenance_recorded():
    prov = json.loads((ROOT / "results" / "PROVENANCE.json").read_text(encoding="utf-8"))
    assert prov["producer"] == "scripts/run_simulations.py"
    for name, h in prov["outputs_sha256"].items():
        if name.endswith((".csv", ".json", ".md")):
            assert P.sha256_file(ROOT / "results" / name) == h, name
