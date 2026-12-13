"""Parsers against real Vivado 2025.2.1 report text (tests/data/, taken from studies
20261025T225130Z_activity_clock_a35t and 20261025T211312Z_activity_power_a35t)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "vivado" / "local_run"))
DATA = ROOT / "tests" / "data"


def test_swact_line_format():
    import analyze_power as P

    v = P.parse_swact(DATA / "swact_sample.txt")
    assert len(v) == 5 and abs(v["core/sbox_inst/block_w2_reg[6]_i_3__0_0"] - 0.852945) < 1e-9
    assert P.swact_sources(DATA / "swact_sample.txt") == {"S": 5}


def test_clock_report_segments():
    import analyze_clock as C
    import analyze_resources as R

    txt = (DATA / "clk_hold_7s_sample.txt").read_text(encoding="utf-8")
    reps = R.split_reports(txt)
    assert len(reps) == 2
    a, b, c = C.segments(reps[0][1])
    ea, eb, ec = (C.seg_elements(s) for s in (a, b, c))
    # out of context the clock path is one estimated 'net (unset)': no routed clock element
    assert ea == [] and ec == []
    assert [e["kind"] for e in eb] == ["cell", "net", "cell", "net"]
    assert eb[0]["ref"] == "FDCE" and abs(eb[1]["delay"] - 0.227) < 1e-9 and eb[2]["ref"] == "LUT3"
