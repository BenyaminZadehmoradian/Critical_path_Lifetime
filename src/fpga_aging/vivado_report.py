"""Readers for Vivado's report_timing text and for SAIF files (used by the element model v2 tool)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_CELL = re.compile(r"(\S+) \((Prop_[^)]*)\)\s+(-?[0-9.]+)\s+-?[0-9.]+\s+[rf]\s+(\S+)")
_NET = re.compile(r"net \(fo=\d+, routed\)\s+(-?[0-9.]+)\s+-?[0-9.]+\s+(\S+)")
_WRAPPED = re.compile(r"\(Prop_[^)]*\)\s*$")
_CONT = re.compile(r"^\s+-?[0-9.]+\s+-?[0-9.]+\s+[rf]\s")
_RULE = re.compile(r"^\s+-{10,}\s+-{10,}\s*$", re.M)
_SLACK = re.compile(r"^Slack\s*(?:\([A-Z]+\))?\s*:\s*(-?[0-9.]+)ns", re.M)
_REQ = re.compile(r"^\s*Requirement:\s*(-?[0-9.]+)ns", re.M)
_DEST = re.compile(r"^\s*Destination:\s*(\S+)", re.M)
_TYPE = re.compile(r"^\s*Path Type:\s*(\w+)", re.M)


def norm(name: str) -> str:
    """Net name without the escapes and spaces in which Vivado and SAIF names differ."""
    return name.replace("\\", "").replace(" ", "")


@dataclass
class Element:
    kind: str                       # "cell" or "net"
    delay: float                    # ns
    net: str = ""                   # nets: name
    ref: str = ""                   # cells: LUT6, CARRY4, FDRE ...
    in_pin: str | None = None
    out_pin: str = ""


@dataclass
class ReportedPath:
    slack: float
    requirement: float
    destination: str
    elements: list[Element] = field(default_factory=list)


def _unwrap(text: str) -> list[str]:
    """UltraScale+ reports print the delays of a cell on the line after its name; join the two lines."""
    lines, out, i = text.splitlines(), [], 0
    while i < len(lines):
        if _WRAPPED.search(lines[i]) and i + 1 < len(lines) and _CONT.match(lines[i + 1]):
            out.append(lines[i].rstrip() + "  " + lines[i + 1].strip())
            i += 2
        else:
            out.append(lines[i])
            i += 1
    return out


def _data_path(text: str) -> str:
    """The data path section: between the second and the third rule of the path table (launch clock | data | capture)."""
    rule = [m for m in _RULE.finditer(text)]
    if len(rule) < 3:
        raise ValueError("path table with fewer than three rules; expected report_timing with -path_type full or longer")
    return text[rule[1].end():rule[2].start()]


def _elements(text: str) -> list[Element]:
    out: list[Element] = []
    pin = None
    text = _data_path(text)
    for line in _unwrap(text):
        m = _CELL.search(line)
        if m:
            out.append(Element("cell", float(m.group(3)), ref=m.group(1), in_pin=pin, out_pin=m.group(4)))
            pin = None
            continue
        if not out:
            continue
        m = _NET.search(line)
        if m:
            out.append(Element("net", float(m.group(1)), net=m.group(2)))
            continue
        tok = line.split()
        if 2 <= len(tok) <= 3 and tok[-2] in ("r", "f") and "(" not in line:
            pin = tok[-1]
    return out


def parse_timing_report(text: str) -> list[ReportedPath]:
    """Setup paths of a report_timing text (-path_type full, full_clock or full_clock_expanded, any number of paths).

    Only the data path is read; the clock network is not aged (study S37: at most 0.07 points of the margin)."""
    starts = [m.start() for m in _SLACK.finditer(text)]
    if not starts:
        raise ValueError("no timing path found")
    paths = []
    for a, b in zip(starts, [*starts[1:], len(text)], strict=True):
        t = text[a:b]
        s, r, d, k = _SLACK.search(t), _REQ.search(t), _DEST.search(t), _TYPE.search(t)
        if not s or not r:
            raise ValueError("path without a slack or requirement line; expected the text of report_timing")
        if k and k.group(1) != "Setup":
            raise ValueError(f"path type {k.group(1)}: only setup paths are supported")
        els = _elements(t)
        if els:
            paths.append(ReportedPath(float(s.group(1)), float(r.group(1)), d.group(1) if d else "", els))
    if not paths:
        raise ValueError("no timing path found")
    return paths


_ENTRY = re.compile(r"\(((?:\\.|[^\s()\\])+)\s*\(T0 (\d+)\)\s*\(T1 (\d+)\)(.*)")
_INST = re.compile(r"^\s*\(INSTANCE\s+(?:\"[^\"]*\"\s+)?((?:\\.|[^\s()\\])+)")


def read_saif(lines, strip: str) -> dict[str, tuple[float, float]]:
    """{net name: (static probability, toggle rate in Mt/s)} of an xsim SAIF, one net per line.

    strip: instance path of the design in the testbench, e.g. "tb/dut"; names are relative to it."""
    unit, dur = 1e-9, 0.0
    stack: list[str] = []
    depth_of: list[int] = []
    depth = 0
    out: dict[str, tuple[float, float, float]] = {}
    pre = strip.rstrip("/") + "/"
    for line in lines:
        m = _INST.match(line)
        if m:
            stack.append(re.sub(r"\(.*\)$", "", norm(m.group(1))))
            depth_of.append(depth)
        elif "(TIMESCALE" in line:
            v = re.search(r"TIMESCALE\s+(\d+)\s*([a-z]+)", line)
            if v:
                unit = float(v.group(1)) * {"s": 1.0, "ms": 1e-3, "us": 1e-6, "ns": 1e-9, "ps": 1e-12, "fs": 1e-15}[v.group(2)]
        elif "(DURATION" in line:
            v = re.search(r"DURATION\s+([0-9.]+)", line)
            dur = float(v.group(1)) if v else 0.0
        else:
            m = _ENTRY.search(line)
            if m:
                full = "/".join([*stack, norm(m.group(1))])
                tc = re.search(r"\(TC (\d+)\)", m.group(4))
                if full.startswith(pre):
                    out[full[len(pre):]] = (float(m.group(2)), float(m.group(3)), float(tc.group(1)) if tc else 0.0)
        bare = re.sub(r"\\.", "", line)
        depth += bare.count("(") - bare.count(")")
        while depth_of and depth <= depth_of[-1]:
            depth_of.pop()
            stack.pop()
    if not out:
        raise ValueError(f"no net below {strip!r} in the SAIF file")
    if dur <= 0:
        raise ValueError("SAIF without a duration")
    return {n: (t1 / (t0 + t1), tc / (dur * unit) / 1e6) for n, (t0, t1, tc) in out.items() if t0 + t1 > 0}
