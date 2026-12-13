"""scripts/cross_study_2026_10.py: C7 (guard-band spread over placer directives) on synthetic data."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def test_c7_spread(tmp_path, monkeypatch):
    import cross_study_2026_10 as X

    run_id = "20261020T150000Z_impl_spread_a35t"
    d = tmp_path / run_id
    d.mkdir()
    hdr = ["design", "condition", "part", "period_ns", "aged_wns_ns"]
    rows = []
    # base aged period 10.0 / 10.2 (spread 2 %); flat always 1 % shorter; aware always 3 % longer
    for v, base in (("", 10.0), ("pl_explore", 10.2)):
        sfx = f".{v}" if v else ""
        rows += [["aes", f"base{sfx}", "xc7a35t", "9.0", f"{9.0 - base}"],
                 ["aes", f"guard_flat{sfx}", "xc7a35t", "9.0", f"{9.0 - 0.99 * base}"],
                 ["aes", f"guard_aware{sfx}", "xc7a35t", "9.0", f"{9.0 - 1.03 * base}"]]
    with open(d / "impl_table.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(hdr)
        w.writerows(rows)
    monkeypatch.setattr(X, "STUDIES", tmp_path)
    monkeypatch.setattr(X, "OUT", tmp_path / "out")
    md = X.c7({run_id: "yes"})
    assert "2 of 2" in md and "0 of 2" in md                 # flat better in both pairs, aware in none
    assert "-1.00 %" in md and "+3.00 %" in md
    assert "1.98 %" in md                                    # base spread (10.2-10.0)/10.1
    out = list(csv.DictReader(open(tmp_path / "out" / "C7_guard_spread.csv", encoding="utf-8")))
    assert {r["strategy"] for r in out} == {"base", "guard_flat", "guard_aware"}
    assert X.c7({}).endswith("No spread study registered as usable yet.")


def test_c9_workload():
    """C9 on the committed tables: random rows reproduce the C4 studies; idle never below random."""
    import importlib, sys as _s
    from pathlib import Path as _P
    _s.path.insert(0, str(_P(__file__).resolve().parents[1] / "scripts"))
    X = importlib.import_module("cross_study_2026_10")
    md = X.c9(X.registry())
    rows = list(__import__("csv").DictReader(open(X.OUT / "C9_workload.csv", encoding="utf-8")))
    assert len(rows) == 6 and all(r["random_equals_c4"] == "True" for r in rows)
    for r in rows:
        assert float(r["margin_random_pct"]) <= float(r["margin_idle_pct"]) <= float(r["margin_static_pct"])
    assert "| xczu3eg-sbva484-1-i | picorv32 | 1.17 % | 0.23 % | 0.23 % | 0.6 % |" in md


def test_c10_lut_arcs():
    import importlib, sys as _s
    from pathlib import Path as _P
    _s.path.insert(0, str(_P(__file__).resolve().parents[1] / "scripts"))
    X = importlib.import_module("cross_study_2026_10")
    md = X.c10(X.registry())
    assert "| xc7a35tcpg236-1 | controlled cases (min-max) | 6LUT | 0.124 | 0.124 | 0.124 | 0.124 | 0.124 | 0.124 |" in md
    assert "| xczu3eg-sbva484-1-i | controlled cases (min-max) | 6LUT | 0.174-0.179 |" in md


def test_c11_timesim():
    import importlib, sys as _s
    from pathlib import Path as _P
    _s.path.insert(0, str(_P(__file__).resolve().parents[1] / "scripts"))
    X = importlib.import_module("cross_study_2026_10")
    md = X.c11(X.registry())
    rows = list(__import__("csv").DictReader(open(X.OUT / "C11_timesim.csv", encoding="utf-8")))
    assert len(rows) == 6 and sum(r["usable"] == "1" for r in rows) == 5
    assert "| xc7a35tcpg236-1 | sha256 | NO |" in md
