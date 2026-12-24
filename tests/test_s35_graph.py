"""graph_wns (study S35): block-based longest path equals the enumeration of all recombined paths."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import s26_checks_v2 as S26  # noqa: E402
import s35_nworst_ageing as X  # noqa: E402


def cell(o, i, d):
    return dict(kind="cell", ref="LUT6", delay=d, out_pin=o, in_pin=i)


def net(n, d):
    return dict(kind="net", net=n, delay=d)


def path(src, dsrc, dst, ddst):
    """src FF -> net -> shared LUT m -> net -> endpoint dst."""
    return [cell(f"{src}/Q", None, 0.4), net(f"n_{src}", dsrc), cell("m/O", f"m/{src}", 0.1), net("n_m", ddst)], dst


@pytest.mark.parametrize("fam", ["7s", "usp"])
def test_graph_covers_recombinations(fam):
    c = S26.cfg_v2()[fam]
    sps, rts = {"n_a": 0.5, "n_b": 0.02, "n_m": 0.5}, {"n_a": 10.0, "n_b": 0.0, "n_m": 10.0}
    K = 5.0
    age = lambda els: X.M.ageing_v2(els, sps, rts, {}, fam, *c["act"], c["g"], c["f_ro"], c["r"])[0]
    full = [path(s, ds, e, de) for s, ds in (("a", 1.00), ("b", 0.99)) for e, de in (("x/D", 1.0), ("y/D", 1.2))]
    listed = [full[0], full[1], full[2]]                      # b -> y is not listed
    pe = [(els, K - sum(q["delay"] for q in els), ep) for els, ep in listed]
    fresh, aged = X.graph_wns(pe, sps, rts, {}, fam, c, "act")
    assert fresh == pytest.approx(min(K - sum(q["delay"] for q in els) for els, _ in full))
    assert aged == pytest.approx(min(K - sum(q["delay"] for q in els) - age(els) for els, _ in full))
