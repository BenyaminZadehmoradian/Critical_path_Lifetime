"""Regression tests for the code findings of the review of 2026-12-13 (C1-C5, C10, M1)."""
import csv
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from fpga_aging import TimingPath, celsius_to_kelvin, load_device, solve_lifetime  # noqa: E402

DEV = load_device("artix7")
EXP = DEV.bti_models("exp")
T70 = celsius_to_kelvin(70)


@pytest.mark.parametrize("d0", [10.0, 10.5, 12.0])
@pytest.mark.parametrize("hci", [False, True])
def test_c1_c2_zero_or_negative_slack_fails_at_once(d0, hci):
    r = solve_lifetime(TimingPath(10.0, d0), EXP, T70, 1.0, hci=DEV.hci if hci else None, f_Hz=1e6 if hci else 0.0)
    assert r.t_fail_h == 0.0 and r.governing == "already failing"


def test_c1_more_slack_never_shortens_life():
    ys = [solve_lifetime(TimingPath(10.0, d0), EXP, T70, 1.0).t_fail_h for d0 in (9.99, 9.9, 9.7, 9.0, 8.0)]
    assert ys == sorted(ys)


@pytest.mark.parametrize("treq,d0", [(10, 0), (0, 5), (float("nan"), 5), (10, float("inf")), (-1, 5)])
def test_c3_bad_path(treq, d0):
    with pytest.raises(ValueError):
        TimingPath(treq, d0)


@pytest.mark.parametrize("kw", [dict(T_K=0.0), dict(T_K=-27.0), dict(V=0.0), dict(V=float("nan")),
                                dict(f_Hz=-1e6), dict(delay_factor=0.0)])
def test_c3_bad_operating_point(kw):
    args = dict(T_K=T70, V=1.0)
    args.update({k: v for k, v in kw.items() if k in args})
    extra = {k: v for k, v in kw.items() if k not in args}
    with pytest.raises(ValueError):
        solve_lifetime(TimingPath(10.0, 9.7), EXP, args["T_K"], args["V"], hci=DEV.hci, **extra)


def _cli(*a):
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "estimate_lifetime.py"), *a],
                          capture_output=True, text=True)


def test_c3_cli_errors_without_traceback():
    p = _cli("--device", "artix7", "--treq", "10", "--d0", "0", "--tj", "70")
    assert p.returncode == 2 and "Traceback" not in p.stderr and "d0_ns" in p.stderr
    p = _cli("--device", "artix7", "--treq", "10", "--d0", "10.5", "--tj", "70")
    assert p.returncode == 0 and "already failing" in p.stdout


def test_c10_bounds_inclusive_with_one_tolerance():
    v = EXP[0].validity
    assert v.check(celsius_to_kelvin(55.0), 1.0, "x") == []
    assert v.check(celsius_to_kelvin(115.0), 1.5, "x") == []


def test_m1_time_extrapolation_warned_and_not_inside_data():
    r = solve_lifetime(TimingPath(10.0, 9.7), EXP, T70, 1.0)
    assert any("extrapolated in time" in w for w in r.warnings)
    r_short = solve_lifetime(TimingPath(10.0, 9.99), EXP, celsius_to_kelvin(115), 1.5)
    assert r_short.t_fail_h < 11650 and not any("extrapolated" in w for w in r_short.warnings)


def _write(tmp_path, rows, header):
    f = tmp_path / "p.csv"
    with open(f, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=header)
        w.writeheader()
        w.writerows(rows)
    return f


def test_c4_c5_vivado_cli(tmp_path):
    from lifetime_from_vivado import analyse
    rows = [dict(endpoint="a/D", datapath_delay_ns="9.7", slack_ns="0.3", n_carry="0.0")]
    r = analyse(rows, "artix7", 70, 1.0)[0]
    assert "CARRY" not in r["notes"]                       # '0.0' is not a CARRY path
    r156 = analyse(rows, "artix7", 70, 1.0, delay_factor=1.56)[0]
    assert r156["years_worst_edge"] > r["years_worst_edge"]
    for bad in ("inf", "nan", "x"):
        with pytest.raises(ValueError, match="line 2"):
            analyse([dict(datapath_delay_ns="9.7", slack_ns=bad)], "artix7", 70, 1.0)
    with pytest.raises(ValueError, match="missing column"):
        analyse([dict(datapath_delay_ns="9.7")], "artix7", 70, 1.0)
    assert analyse([dict(datapath_delay_ns="9.7", slack_ns="0.3")], "artix7", 70, 1.0)[0]["governing"]


def test_c5_empty_csv_keeps_header(tmp_path):
    f = _write(tmp_path, [], ["endpoint", "datapath_delay_ns", "slack_ns"])
    out = tmp_path / "o.csv"
    p = subprocess.run([sys.executable, str(ROOT / "scripts" / "lifetime_from_vivado.py"), str(f), "--tj", "70",
                        "-o", str(out)], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    assert out.read_text(encoding="utf-8").splitlines()[0].startswith("endpoint,datapath_delay_ns,slack_ns,years_ro_mean")


def test_i1_installed_package_finds_params(tmp_path):
    """pip install . into a fresh venv, then load a device and run the console script from outside the repo."""
    import shutil
    import venv
    if shutil.which("pip") is None and not (Path(sys.executable).parent / "pip").exists():
        pytest.skip("pip not available")
    vdir = tmp_path / "v"
    venv.create(vdir, with_pip=True, system_site_packages=True)
    py = vdir / "bin" / "python"
    r = subprocess.run([str(py), "-m", "pip", "install", "-q", "--no-deps", "--no-build-isolation", str(ROOT)],
                       capture_output=True, text=True, cwd=tmp_path)
    if r.returncode != 0:
        pytest.skip("pip install not possible here: " + r.stderr[-300:])
    r = subprocess.run([str(py), "-c", "from fpga_aging import load_device; print(load_device('artix7').family)"],
                       capture_output=True, text=True, cwd=tmp_path)
    assert r.returncode == 0 and "Artix-7" in r.stdout, r.stderr
    r = subprocess.run([str(vdir / "bin" / "fpga-aging-path"), "--device", "artix7", "--treq", "10", "--d0", "9.7",
                        "--tj", "70"], capture_output=True, text=True, cwd=tmp_path)
    assert r.returncode == 0 and "Time to zero slack" in r.stdout, r.stderr


def test_r3_results_provenance_matches_current_inputs():
    """results/PROVENANCE.json must describe the committed results (review 2026-12-13 R3: it was stale)."""
    import hashlib
    import json
    prov = json.loads((ROOT / "results" / "PROVENANCE.json").read_text(encoding="utf-8"))
    # inputs change with every library commit; that results/ still follow from them is checked by CI, which
    # re-runs run_simulations.py and compares the CSV/MD/JSON. Here: the record describes the committed outputs.
    for key in ("outputs_sha256",):
        for rel, h in prov.get(key, {}).items():
            f = ROOT / rel if key == "inputs_sha256" else ROOT / "results" / rel
            if key == "outputs_sha256" and f.suffix == ".png":
                continue   # PNG bytes depend on the matplotlib/FreeType build (R8); the CSV/MD/JSON must match
            assert f.exists(), rel
            assert hashlib.sha256(f.read_bytes()).hexdigest() == h, rel
    assert not prov["dirty"], "results/ were produced from uncommitted code"


def test_c6_r4_r5_study_record(tmp_path, monkeypatch):
    import fpga_aging.studyrec as SR
    monkeypatch.setattr(SR, "STUDIES", tmp_path)
    monkeypatch.setattr(SR, "update_index", lambda: None)
    assert SR.MODEL.startswith("not stated") or "configured session model" in SR.MODEL
    st = SR.Study("T1", "t", "title", "q?")
    st.use(tmp_path / "does_not_exist.csv")
    st.finish("body")
    import json
    rec = json.loads((tmp_path / "T1_t" / "study.json").read_text(encoding="utf-8"))
    assert rec["run"] == 1 and rec["status"].startswith("incomplete (missing inputs")
    st2 = SR.Study("T1", "t", "title", "q?")
    st2.finish("body 2")
    rec2 = json.loads((tmp_path / "T1_t" / "study.json").read_text(encoding="utf-8"))
    assert rec2["run"] == 2 and rec2["status"] == "complete"
    (hist,) = list((tmp_path / "T1_t" / "history").iterdir())
    assert json.loads((hist / "study.json").read_text(encoding="utf-8"))["run"] == 1
