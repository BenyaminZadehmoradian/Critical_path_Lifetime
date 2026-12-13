"""The Vivado CSV consumer. Fixture rows are synthetic test data, not a real design."""

import csv
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from lifetime_from_vivado import analyse  # noqa: E402

FIX = Path(__file__).parent / "fixtures" / "paths_example.csv"


def rows():
    with open(FIX, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def test_report_path_reproduced_through_csv():
    res = {r["endpoint"]: r for r in analyse(rows(), "artix7", 70, 1.0)}
    # d0 = 9.70, slack = 0.30 -> budget 10.0 ns: the report's example, 47.94 y
    assert res["b_reg/D"]["years_ro_mean"] == pytest.approx(47.94, abs=0.01)
    assert res["b_reg/D"]["years_worst_edge"] == pytest.approx(3.60, abs=0.01)
    assert "outside" not in res["b_reg/D"]["notes"] and "extrapolated in time" in res["b_reg/D"]["notes"]


def test_budget_uses_datapath_plus_slack():
    res = {r["endpoint"]: r for r in analyse(rows(), "artix7", 70, 1.0)}
    r = res["d_reg/D"]
    assert r["criterion_percent"] == pytest.approx(-100 * 0.80 / (9.00 + 0.80))
    assert "CARRY" in r["notes"]


def test_negative_slack_flagged_and_sorted_first():
    res = analyse(rows(), "artix7", 70, 1.0)
    assert res[0]["endpoint"] == "f_reg/D" and res[0]["years_worst_edge"] == 0.0
    assert "negative" in res[0]["notes"]
    assert all(not math.isnan(r["years_worst_edge"]) for r in res)
    assert [r["years_worst_edge"] for r in res] == sorted(r["years_worst_edge"] for r in res)
