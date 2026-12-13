"""xvlog rejects an identifier used before its declaration (VRFC 10-3380); Icarus accepts it.

Found on 2026-12-08: activity-15 picorv32 testbench used n_stores above its declaration, so every
picorv32 simulation of the deep, tightx, clktree and dhry runs failed in xvlog.
"""
import re
from pathlib import Path

import pytest

TB = Path(__file__).resolve().parents[1] / "vivado" / "local_run" / "tb"
DECL = re.compile(r"^\s*(?:integer|reg|wire|logic|genvar)\s+(?:signed\s+)?(?:\[[^\]]*\]\s*)?([A-Za-z_]\w*)", re.M)


def _strip_comments(s: str) -> str:
    s = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), s, flags=re.S)
    return re.sub(r"//[^\n]*", "", s)


@pytest.mark.parametrize("path", sorted(TB.glob("*.v")), ids=lambda p: p.name)
def test_declared_before_use(path):
    bad = []
    for mod in re.findall(r"\bmodule\b.*?\bendmodule\b", _strip_comments(path.read_text(encoding="utf-8")), flags=re.S):
        bad += _check_module(mod)
    assert not bad, f"{path.name}: " + "; ".join(bad)


def _check_module(src: str) -> list:
    bad = []
    for m in DECL.finditer(src):
        name = m.group(1)
        first = re.search(r"\b%s\b" % re.escape(name), src)
        if first and first.start() < m.start(1):
            line_use = src.count("\n", 0, first.start()) + 1
            line_decl = src.count("\n", 0, m.start(1)) + 1
            # a port list mention before the body declaration is legal Verilog-2001
            header_end = src.find(");")
            if first.start() > header_end:
                bad.append(f"{name}: used line {line_use}, declared line {line_decl} (lines within its module)")
    return bad
