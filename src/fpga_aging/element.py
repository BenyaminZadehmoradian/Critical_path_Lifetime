"""Element ageing model v2: every cell and net delay of a routed path ages with its own duty (study S15).

    ageing = a x D(SP) x F(f) x delay        a = a_L (cells) or r a_L (routing),  a_L = g / (1 - f_RO (1 - r))

Conditions are those of params/element_model_v2.yaml: 20 years, Tj 100 degC, data-sheet supply (1.05 V at 28 nm, 0.876 V at 16 nm).
A cell takes the duty of its output net. Nets within 5 % of duty 0 or 1 are static. Nets without activity take the largest factor.
"""

from __future__ import annotations

import math
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

import numpy as np

from .constants import KB_EV_PER_K
from .params import load_yaml
from .vivado_report import Element, ReportedPath, norm

# Part of the LUT input delay that Vivado books on the net, ns, slow corner, 7 series (UG906; study LUTARC1), per physical pin.
PIN_7S = {"A1": 0.528, "A2": 0.533, "A3": 0.303, "A4": 0.282, "A5": 0.061, "A6": 0.0}
Activity = Mapping[str, tuple[float, float]]


def family(part: str) -> str:
    """'f28' (7 series) or 'f16' (UltraScale+); other families have no data."""
    p = part.lower()
    if re.match(r"xc(zu|au|ku\d+p|vu\d+p)", p):
        return "f16"
    if re.match(r"xc7[aksvz]", p):
        return "f28"
    raise ValueError(f"no ageing data for part {part!r}: 7 series (28 nm) and UltraScale+ (16 nm) only")


def _duty16(p: dict) -> tuple[np.ndarray, np.ndarray]:
    """Worst edge / static RO-mean drift against the duty: Sobas & Marc, MR 150 (2023) 115065, Eqs. (3), (7)-(10)."""
    m, ev = p["duty_model"], p["evaluate"]
    tk, v, t = ev["Tj_C"] + 273.15, ev["V"], ev["years"] * 8766.0
    dg, im, rc = m["degradation"], m["improvement"], m["recovery"]

    def amp(b, k):
        return b[k]["A"] * b[k]["tau0_ps"] * math.exp(b["gamma"] * (v - m["V_op"])) * math.exp(b["Ea"] / KB_EV_PER_K * (1 / m["T_op_K"] - 1 / tk))

    grid = np.linspace(0.0, 1.0, 21)
    edges = []
    for al in grid:
        if al <= 0 or al >= 1:
            r0, r1 = (1.0, 0.0) if al <= 0 else (0.0, 1.0)
        else:
            r0 = 1 / (1 + rc["B0"] * (al / (1 - al)) ** rc["beta0"])
            r1 = 1 / (1 + rc["B1"] * ((1 - al) / al) ** rc["beta1"])
        fall = amp(dg, "DC0_fall") * ((1 - al) * t) ** dg["b"] * r0 + amp(im, "DC1_fall") * (al * t) ** im["b"] * r1
        rise = amp(dg, "DC1_rise") * (al * t) ** dg["b"] * r1 + amp(im, "DC0_rise") * ((1 - al) * t) ** im["b"] * r0
        edges.append((fall, rise))
    nrm = max(sum(edges[0]) / 2, sum(edges[-1]) / 2)
    return grid, np.array([max(e) / nrm for e in edges])


@dataclass(frozen=True)
class MarginResult:
    margin_pct: float               # (WNS - aged WNS) / critical delay
    wns: float
    aged_wns: float
    critical_delay: float
    worst_index: int                # path with the aged WNS
    matched_share: float            # share of the path nets with activity


class ElementModel:
    def __init__(self, part: str):
        self.family = family(part)
        p = load_yaml("element_model_v2.yaml")
        q = p[self.family]
        self.sp_static = float(p["common"]["sp_static"])
        self.r = float(q["r"])
        self.a_logic = float(q["g_delay"]) / (1 - float(q["f_RO"]) * (1 - self.r))
        if self.family == "f28":
            t = load_yaml("element_tables_v2.yaml")["f28"]
            self._x, self._d = np.array(t["duty"]["sp"]), np.array(t["duty"]["D"])
            self._f, self._fr = np.array(t["frequency"]["f_Hz"]), np.array(t["frequency"]["F"])
            self._fmax = float(max(self._fr[self._f <= 50e6]))
        else:
            self._x, self._d = _duty16(q)
            self._f = self._fr = np.array([])
            self._fmax = 1.0

    @property
    def largest_factor(self) -> float:
        return float(max(self._d)) * self._fmax

    def static(self, sp: float) -> bool:
        return sp <= self.sp_static or sp >= 1 - self.sp_static

    def factor(self, sp: float | None, rate: float | None) -> float:
        """D(SP) x F(f); rate = transitions in Mt/s. None: the largest value."""
        d = float(max(self._d)) if sp is None else float(np.interp(0.0 if sp <= self.sp_static else 1.0 if sp >= 1 - self.sp_static else sp, self._x, self._d))
        if self.family != "f28":
            return d
        if sp is not None and self.static(sp):
            return d
        f = (rate or 0.0) * 1e6 / 2
        if sp is None or f <= self._f[0]:
            return d * float(self._fr[0])
        return d * float(np.interp(math.log(f), np.log(self._f), self._fr))

    def path_ageing(self, els: list[Element], activity: Activity | None, pins: Mapping[str, str] | None = None) -> tuple[float, int, int]:
        """(delay increase in ns, nets with activity, nets). activity None: every element at the largest factor.

        pins: physical LUT pin (A1..A6) of each input pin name, 7 series only. An unknown pin takes the largest booked delay."""
        def w(net: str | None) -> tuple[float, bool]:
            if activity is None:
                return self.largest_factor, False
            v = activity.get(norm(net)) if net is not None else None
            return (self.factor(None, None), False) if v is None else (self.factor(*v), True)

        tot, hit, n = 0.0, 0, 0
        for i, e in enumerate(els):
            if e.kind == "net":
                nxt = els[i + 1] if i + 1 < len(els) else None
                pin = 0.0
                if self.family == "f28" and nxt and nxt.kind == "cell" and nxt.ref.startswith("LUT"):
                    pin = min(PIN_7S.get((pins or {}).get(nxt.in_pin or "", ""), max(PIN_7S.values())), e.delay)
                k, ok = w(e.net)
                n += 1
                hit += ok
                tot += self.a_logic * k * (self.r * (e.delay - pin) + pin)
            else:
                nx = next((x.net for x in els[i + 1:] if x.kind == "net"), None)
                tot += self.a_logic * w(nx)[0] * e.delay
        return tot, hit, n

    def margin(self, paths: Iterable[ReportedPath], activity: Activity | None = None, pins: Mapping[str, str] | None = None) -> MarginResult:
        paths = list(paths)
        aged, hit, n = [], 0, 0
        for p in paths:
            t, h, m = self.path_ageing(p.elements, activity, pins)
            aged.append(p.slack - t)
            hit, n = hit + h, n + m
        wns = min(p.slack for p in paths)
        crit = max(p.requirement for p in paths) - wns
        i = min(range(len(aged)), key=aged.__getitem__)
        return MarginResult(100 * (wns - aged[i]) / crit, wns, aged[i], crit, i, hit / n if n else float("nan"))
