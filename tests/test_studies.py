"""Every study record (studies/<ID>_<slug>/study.json) still matches its files: each output exists with
the recorded SHA-256, REPORT.md names the implementing model and the code commit, INDEX.csv lists it."""
import csv
import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RECS = sorted((ROOT / "studies").glob("*/study.json"))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


@pytest.mark.parametrize("rec", RECS, ids=[r.parent.name for r in RECS])
def test_outputs_unchanged(rec):
    r = json.loads(rec.read_text(encoding="utf-8"))
    assert r["outputs"], "no outputs recorded"
    for rel, h in r["outputs"].items():
        p = ROOT / rel
        assert p.exists(), f"missing output {rel}"
        assert sha(p) == h, f"changed output {rel}"
    rep = (rec.parent / "REPORT.md").read_text(encoding="utf-8")
    assert "Implemented by" in rep and r["implemented_by"] in rep and r["code"]["commit"][:10] in rep


def test_index_lists_every_record():
    ids = {row["id"] for row in csv.DictReader(open(ROOT / "studies" / "INDEX.csv", encoding="utf-8"))}
    assert ids == {json.loads(r.read_text(encoding="utf-8"))["id"] for r in RECS}
