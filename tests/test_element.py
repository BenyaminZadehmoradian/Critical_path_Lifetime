"""Library version of the element model v2 against the study code (S15) on excerpts of two real Vivado runs."""
import csv
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import make_element_tables  # noqa: E402
import s26_checks_v2 as S26  # noqa: E402

from fpga_aging import ElementModel, parse_timing_report, read_saif  # noqa: E402
from fpga_aging.cli import margin_main  # noqa: E402

D = ROOT / "tests" / "data"
CASES = [("7s", "xc7a35tcpg236-1", "tb_xgmii_tx/dut"), ("usp", "xczu3eg-sbva484-1-i", "tb_aes/dut")]


def load(fam, strip):
    txt = (D / f"element_{fam}_timing.txt").read_text(encoding="utf-8")
    pins = {r["pin"]: r["bel_pin"] for r in csv.DictReader(open(D / f"element_{fam}_pins.csv", encoding="utf-8"))}
    with open(D / f"element_{fam}.saif", encoding="utf-8") as fh:
        return txt, pins, read_saif(fh, strip)


@pytest.mark.parametrize("fam,part,strip", CASES)
def test_same_ageing_as_study_code(fam, part, strip):
    txt, pins, act = load(fam, strip)
    paths, model, c = parse_timing_report(txt), ElementModel(part), S26.cfg_v2()[fam]
    sps, rts = {k: v[0] for k, v in act.items()}, {k: v[1] for k, v in act.items()}
    chunks = S26.R.split_reports(txt)
    assert len(paths) == len(chunks) == 4
    for p, (_, t) in zip(paths, chunks, strict=True):
        els = S26.AG.elements(t)
        assert [(e.kind, e.delay, e.in_pin) for e in p.elements] == [(e["kind"], e["delay"], e.get("in_pin")) for e in els]
        for case, a in (("act", act), ("bound", None)):
            ref = S26.M.ageing_v2(els, sps, rts, pins, fam, *c[case], c["g"], c["f_ro"], c["r"])[0]
            assert model.path_ageing(p.elements, a, pins)[0] == pytest.approx(ref, rel=1e-12)


@pytest.mark.parametrize("fam,part,strip", CASES)
def test_saif_reader_matches_study_reader(fam, part, strip):
    _, _, act = load(fam, strip)
    nets, dur = S26.A.parse_saif(D / f"element_{fam}.saif", strip=strip)
    assert set(act) == set(nets) and act
    for k, (t0, t1, tc) in nets.items():
        assert act[k] == pytest.approx((t1 / (t0 + t1), tc / dur / 1e6))


@pytest.mark.parametrize("fam,part,strip", CASES)
def test_cli(fam, part, strip, capsys):
    out = margin_main([str(D / f"element_{fam}_timing.txt"), "--part", part, "--lut-pins", str(D / f"element_{fam}_pins.csv"),
                       "--saif", str(D / f"element_{fam}.saif"), "--strip", strip])
    assert 0 < out["activity"].margin_pct < out["bound"].margin_pct < 6
    assert out["activity"].matched_share == 1.0
    assert "WARNING" not in capsys.readouterr().out


def test_missing_information_is_conservative():
    txt, pins, act = load("7s", "tb_xgmii_tx/dut")
    paths, m = parse_timing_report(txt), ElementModel("xc7a35tcpg236-1")
    full = m.margin(paths, act, pins).margin_pct
    assert m.margin(paths, act, None).margin_pct > full
    assert m.margin(paths, {}, pins).margin_pct > full


def test_clock_cells_are_not_aged():
    """full_clock_expanded prints the clock buffer above the data path in the same table."""
    txt = (D / "element_7s_timing.txt").read_text(encoding="utf-8")
    line = "    BUFGCTRL_X0Y0        BUFG (Prop_bufg_I_O)         0.096     0.096 r  clk_BUFG_inst/O\n"
    i = txt.index("  ----", txt.index("(clock clk rise edge)"))
    a, b = parse_timing_report(txt)[0], parse_timing_report(txt[:i] + line + txt[i:])[0]
    assert a.elements == b.elements


def test_errors():
    with pytest.raises(ValueError, match="no ageing data"):
        ElementModel("xcvm1802")
    with pytest.raises(ValueError, match="no timing path"):
        parse_timing_report("nothing here")
    txt = (D / "element_7s_timing.txt").read_text(encoding="utf-8")
    with pytest.raises(ValueError, match="only setup"):
        parse_timing_report(txt.replace("Setup (Max", "Hold (Min"))
    with open(D / "element_7s.saif", encoding="utf-8") as fh, pytest.raises(ValueError, match="no net below"):
        read_saif(fh, "tb/wrong")


def test_table_file_equals_s13():
    assert make_element_tables.OUT.read_text(encoding="utf-8") == make_element_tables.text()
