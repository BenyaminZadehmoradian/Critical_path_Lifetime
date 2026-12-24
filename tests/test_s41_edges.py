"""Edge rules and dynamic programme of study S41."""
import itertools
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import s41_edge_resolved as X  # noqa: E402


def test_lut_polarity_from_init():
    assert X.lut_arc("4'h8", 0) == X.POS          # AND2
    assert X.lut_arc("4'h7", 1) == X.NEG          # NAND2
    assert X.lut_arc("4'h6", 0) == X.BOTH         # XOR2
    assert X.lut_arc("2'h1", 0) == X.NEG          # inverter
    assert X.lut_arc("8'hCA", 0) == X.POS and X.lut_arc("8'hCA", 2) == X.BOTH   # mux: data positive, select both


def test_static_levels_degrade_opposite_edges():
    for _, rise, fall in X.edge_tables().values():
        assert fall[0] > rise[0] and rise[-1] > fall[-1]


@pytest.mark.parametrize("fam", ["7s", "usp"])
def test_programme_equals_enumeration(fam):
    rnd = random.Random(3)
    inits = {"a": "4'h8", "b": "4'h7", "c": "4'h6", "d": "2'h1"}
    els = [dict(kind="cell", ref="FDRE", delay=.4, out_pin="s/Q", in_pin=None), dict(kind="net", net="n0", delay=.5)]
    for k, c in enumerate("abcd"):
        els += [dict(kind="cell", ref="LUT2", delay=.1, out_pin=f"{c}/O", in_pin=f"{c}/I0"), dict(kind="net", net=f"n{k + 1}", delay=rnd.random())]
    val = {(f"n{k}", p): rnd.random() * 2 - .3 for k in range(5) for p in (0, 1)}
    w = lambda k, p: val[(k, p)]
    aL, aR = .04, .02
    best = -9.0
    for seq in itertools.product((0, 1), repeat=5):
        if all((seq[k], seq[k + 1]) in X.arc(els[2 + 2 * k], inits) for k in range(4)):
            best = max(best, sum(w(f"n{k}", seq[k]) * (aL * els[2 * k]["delay"] + aR * els[2 * k + 1]["delay"]) for k in range(5)))
    assert X.path_ageing(els, w, (aL, aR), fam, {}, inits) == pytest.approx(best)
