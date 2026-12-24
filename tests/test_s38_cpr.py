"""split_cpr (study S38): CPR is taken out along the shared prefix, later elements keep their full delay."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import s38_xdomain_spread as X  # noqa: E402


def net(n, d):
    return dict(kind="net", net=n, delay=d)


def total(parts, name):
    return sum(d for e, d in parts if e["net"] == name)


def test_crossing_path_keeps_both_branches():
    a = [net("in", 0.171), net("fclk", 0.557)]
    c = [net("in", 0.360), net("gclk", 0.825)]
    parts, left = X.split_cpr(a, c, 0.189)
    assert left == pytest.approx(0.0)
    assert total(parts, "in") == pytest.approx(0.0)
    assert total(parts, "gclk") == pytest.approx(0.825)
    assert total(parts, "fclk") == pytest.approx(-0.557)


@pytest.mark.parametrize("sign", [1, -1])                    # hold: capture longer; setup: launch longer
def test_same_domain_path_keeps_the_real_skew(sign):
    short, long_ = [net("in", 0.171), net("gclk", 0.554)], [net("in", 0.360), net("gclk", 0.823)]
    a, c = (short, long_) if sign > 0 else (long_, short)
    parts, left = X.split_cpr(a, c, sign * 0.260)
    assert left == pytest.approx(0.0)
    assert total(parts, "in") == pytest.approx(0.0)
    assert total(parts, "gclk") == pytest.approx(sign * (0.269 - 0.071))
