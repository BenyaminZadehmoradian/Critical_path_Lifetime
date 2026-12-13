"""run_xdomain.tcl (review 2026-10-28, gated + free clock domains with crossing paths) and the incontext-3
path-property export under tclsh with mocked Vivado commands."""

import csv
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "vivado" / "local_run"
sys.path.insert(0, str(ROOT / "tests"))
pytestmark = pytest.mark.skipif(shutil.which("tclsh") is None, reason="tclsh not installed")

from test_incontext import MOCK, SAMPLE  # noqa: E402

PROPS = r'''
rename get_property _gp
proc get_property {name obj} {
    if {$name eq "CLOCK_PESSIMISM"} { return -0.042 }
    if {$name eq "CORNER"} { return Fast }
    return [_gp $name $obj]
}
proc report_property {args} { return "PIN_FUNC IO_L12P_T1_MRCC_16" }
proc get_cells {args} {
    if {[string match "*REF_NAME =~ FD\**" $args]} { return [list u/fa1_reg u/gb0_reg] }
    return {}
}
'''


def _run(out, driver, parts, tier="full"):
    rep = SAMPLE.read_text(encoding="utf-8").split("#### path 1")[0].split("#### path 0\n", 1)[1]
    script = (MOCK + PROPS + "set ::REPORT {" + rep.replace("{", "(").replace("}", ")") + "}\n"
              f"set argv [list {tier} {{{out}}} {parts}]\nset argc 3\nsource {{{LOCAL / driver}}}\n")
    r = subprocess.run(["tclsh"], input=script, text=True, capture_output=True, timeout=120, cwd=ROOT)
    assert r.returncode == 0, r.stderr[-2000:]
    assert (out / "run_info.txt").read_text(encoding="utf-8").rstrip().endswith("done")
    return out


def test_xdomain_driver(tmp_path):
    out = _run(tmp_path / "xd", "run_xdomain.tcl", "xc7a35tcpg236-1 xczu3eg-sbva484-1-i")
    summ = list(csv.DictReader(open(out / "timing_summary.csv", encoding="utf-8")))
    assert [r["part"] for r in summ] == ["xc7a35tcpg236-1", "xczu3eg-sbva484-1-i"]
    for part in ("xc7a35tcpg236-1", "xczu3eg-sbva484-1-i"):
        for g in ("fa_fa", "fa_gb", "gb_gb", "gb_fa"):
            for k in ("setup", "hold"):
                assert (out / "reports" / f"xd_{k}_{g}.{part}.txt").exists()
    props = list(csv.DictReader(open(out / "path_props.csv", encoding="utf-8")))
    assert len(props) == 2 * 4 * 2 * 2 and all(r["clock_pessimism"] == "-0.042" for r in props)
    assert "clock-capable pin" in (out / "run_info.txt").read_text(encoding="utf-8")


def test_incontext_exports_path_props(tmp_path):
    out = _run(tmp_path / "ic", "run_incontext.tcl", "xc7a35tcpg236-1")
    props = list(csv.DictReader(open(out / "path_props.csv", encoding="utf-8")))
    assert len(props) == 4 * 2 * 2                           # 4 labels x setup/hold x 2 mocked paths
    assert {r["check"] for r in props} == {"setup", "hold"} and props[0]["clock_pessimism"] == "-0.042"


def test_xdomain_fixes_of_run_20261029():
    """xdomain-1 failed: no registers on xc7a35t (PRIMITIVE_GROUP filter) and DRC PLIO-9 on xczu3eg (N-side GC pin)."""
    drv = (LOCAL / "run_xdomain.tcl").read_text(encoding="utf-8")
    assert 'REF_NAME =~ FD* && NAME =~ *${prefix}*_reg*' in drv and "PRIMITIVE_GROUP == REGISTER" not in drv
    lib = (LOCAL / "lib_incontext.tcl").read_text(encoding="utf-8")
    assert "IS_MASTER == 1 && PIN_FUNC =~ *_GC_*" in lib and "IS_MASTER == 1 && PIN_FUNC =~ *HDGC*" in lib
