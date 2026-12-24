"""skew_change (study S37): shared clock path cancels, unshared branches of one clock net do not."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import s37_clock_tree_activity as X  # noqa: E402

AR = 0.02


def net(d, n="u/ck"):
    return dict(kind="net", net=n, delay=d)


def age(els):
    return AR * sum(e["delay"] for e in els)


def test_derate_of_the_shared_path_is_not_ageing():
    # same leaf: launch 1.05, capture 0.95 by derating only, CPR gives the 0.10 back
    ds, _ = X.skew_change([net(1.05)], [net(0.95)], 0.10, age, AR)
    assert ds == pytest.approx(0.0)


def test_unshared_branches_with_one_net_name():
    ds, by_name = X.skew_change([net(1.0)], [net(1.3)], 0.0, age, AR)
    assert ds == pytest.approx(AR * 0.3)
    assert by_name == 0.0


def test_clock_port_net_is_read():
    els = X.clock_elements(["                         net (fo=0)                   0.973     0.973    clk"])
    assert [e["delay"] for e in els] == [0.973]
