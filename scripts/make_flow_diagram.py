"""Draw the methodology flow as SVG and PNG.

    python scripts/make_flow_diagram.py   ->  docs/figures/methodology_flow.{svg,png}
"""

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "figures"

W, H = 1100, 1040
FONT = "Inter, 'DejaVu Sans', Arial, sans-serif"
MONO = "'DejaVu Sans Mono', Menlo, Consolas, monospace"

C = {
    "ink": "#0b0b0b", "ink2": "#52514e", "muted": "#8a8984", "bg": "#fcfcfb",
    "in_f": "#eaf2fb", "in_s": "#2a78d6",
    "par_f": "#fdf0ea", "par_s": "#eb6834",
    "pro_f": "#f3f3f1", "pro_s": "#8a8984",
    "out_f": "#e6f6f0", "out_s": "#1baf7a",
    "warn_f": "#fff8e6", "warn_s": "#c98500",
}

parts: list[str] = []


def box(x, y, w, h, fill, stroke, title=None, lines=(), dashed=False, mono_from=None, num=None, size=12.5, mono=()):
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    parts.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="1.6"{dash}/>'
    )
    ty = y + 24
    if title:
        label = f"{num}  {title}" if num else title
        parts.append(
            f'<text x="{x + 14}" y="{ty}" font-family="{FONT}" font-size="14" '
            f'font-weight="600" fill="{C["ink"]}">{escape(label)}</text>'
        )
        ty += 22
    for i, ln in enumerate(lines):
        fam = MONO if ((mono_from is not None and i >= mono_from) or i in mono) else FONT
        fs = size - 0.5 if fam == MONO else size
        parts.append(
            f'<text x="{x + 14}" y="{ty}" font-family="{fam}" font-size="{fs}" '
            f'fill="{C["ink2"]}">{escape(ln)}</text>'
        )
        ty += 18


def arrow(x1, y1, x2, y2, color=None, dashed=False):
    color = color or C["muted"]
    dash = ' stroke-dasharray="5 4"' if dashed else ""
    parts.append(
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
        f'stroke-width="1.8"{dash} marker-end="url(#ah)"/>'
    )


def poly(points, color=None, dashed=False):
    color = color or C["muted"]
    dash = ' stroke-dasharray="5 4"' if dashed else ""
    pts = " ".join(f"{x},{y}" for x, y in points)
    parts.append(
        f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="1.8"{dash} '
        f'marker-end="url(#ah)"/>'
    )


def text(x, y, s, size=12, weight="400", color=None, anchor="start"):
    parts.append(
        f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
        f'fill="{color or C["ink2"]}" text-anchor="{anchor}">{escape(s)}</text>'
    )


# ---------------------------------------------------------------- layout
text(30, 40, "Critical-path lifetime by simulation only — method flow", 20, "700", C["ink"])
text(30, 64, "Every model parameter comes from a page-cited published source; "
     "your own design supplies only the operating point and the timing path.", 12.5)

# legend
lx = 30
for label, f, s in (("Design input", "in_f", "in_s"), ("Published parameters", "par_f", "par_s"),
                    ("Computation", "pro_f", "pro_s"), ("Caution / limited validity", "warn_f", "warn_s"),
                    ("Output", "out_f", "out_s")):
    parts.append(f'<rect x="{lx}" y="80" width="14" height="14" rx="3" fill="{C[f]}" stroke="{C[s]}" stroke-width="1.4"/>')
    text(lx + 20, 92, label, 11.5)
    lx += 44 + len(label) * 6.1

# Left column: published parameters
PX, PW = 30, 270
text(PX, 132, "PUBLISHED PARAMETERS  (params/*.yaml)", 11, "700", C["par_s"])
box(PX, 142, PW, 150, C["par_f"], C["par_s"], "Coutet 2020 — Artix-7",
    ["28 nm planar HKMG, Vnom = 1.0 V", "BTI DC0/DC1: Tables 26–27", "  Eq. 103 (exp) / Eq. 104 (power)",
     "HCI: Table 31, Eq. 115", "Fit: Tj 55–115 °C, V 1.0–1.5 V"])
box(PX, 306, PW, 132, C["par_f"], C["par_s"], "Sobas 2023 — Zynq US+",
    ["ZU3EG, 16 nm FinFET, Vnom = 0.85 V", "BTI DC0/DC1: Table 4.4, Eq. 4.16",
     "Fit: Tj 25–115 °C, Vnom–1.3 Vnom", "Dynamic stress ≈ 3× lower (p.156)"])
box(PX, 452, PW, 114, C["warn_f"], C["warn_s"], "Naouss 2016 — Cyclone III",
    ["65 nm, per-LUT rise/fall", "Eqs. 4.8 and 4.11", "No V or T terms: research only,", "not for 28/16 nm lifetime"],
    dashed=True)
box(PX, 580, PW, 132, C["warn_f"], C["warn_s"], "Not used for path lifetime",
    ["Eq. 116 HCI statistics:", "  Table 35 not reproducible", "Eq. 108 BTI statistics: valid only", "  for the 10 % criterion",
     ], dashed=True)
# bus from parameter column into the flow
parts.append(f'<line x1="{PX + PW}" y1="217" x2="320" y2="217" stroke="{C["par_s"]}" stroke-width="1.8"/>')
parts.append(f'<line x1="{PX + PW}" y1="372" x2="320" y2="372" stroke="{C["par_s"]}" stroke-width="1.8"/>')
parts.append(f'<line x1="320" y1="217" x2="320" y2="452" stroke="{C["par_s"]}" stroke-width="1.8"/>')

# Main flow
MX = 340
text(MX, 132, "1  DESIGN INPUTS  (your own design flow)", 11, "700", C["in_s"])
bw, gap = 167, 21
xs = [MX + i * (bw + gap) for i in range(4)]
box(xs[0], 142, bw, 100, C["in_f"], C["in_s"], "Junction temp.",
    ["Vivado report_power", "or thermal model", "Tj = Ta + P·θJA"])
box(xs[1], 142, bw, 100, C["in_f"], C["in_s"], "Core voltage",
    ["VCCINT actually applied", "in volts (absolute,", "not V/Vnom)"])
box(xs[2], 142, bw, 100, C["in_f"], C["in_s"], "Activity",
    ["SAIF from simulation", "toggle rate f (Hz)", "used for HCI only"])
box(xs[3], 142, bw, 100, C["in_f"], C["in_s"], "Timing path",
    ["Vivado report_timing", "T_req, d0", "s0 = T_req − d0"])

FW = xs[2] + bw - MX  # width of the drift column (under the first three inputs)
# 2 operating point + validity
box(MX, 290, FW, 74, C["pro_f"], C["pro_s"], "Operating point and validity check", [
    "Warn when Tj or V lies outside the fitted range of the chosen source (code: ValidityRange)"],
    num="2", size=12)
for i in range(3):
    arrow(xs[i] + bw / 2, 242, xs[i] + bw / 2, 288)
arrow(320, 327, MX - 2, 327, C["par_s"])

# 3a BTI / 3b HCI
hw = (FW - 20) / 2
box(MX, 412, hw, 126, C["pro_f"], C["pro_s"], "BTI drift", [
    "ν(t) = A·e^(γV)·e^(−Ea/kTj)·tⁿ",
    "evaluate DC0 and DC1,",
    "keep the more negative",
    "(static stress = worst case)"], num="3a", mono_from=0, size=12)
box(MX + hw + 20, 412, hw, 126, C["warn_f"], C["warn_s"], "HCI drift (optional)", [
    "ν = A·e^(−α/V)·e^(−Ea/kTj)·(f·t)ⁿ",
    "f in Hz, t in seconds",
    "author: trend only (p.177)",
    "fitted only for Tj < 60 °C"], num="3b", mono_from=0, size=12, dashed=True)
arrow(MX + hw / 2, 364, MX + hw / 2, 410)
arrow(MX + hw + 20 + hw / 2, 364, MX + hw + 20 + hw / 2, 410, C["warn_s"], dashed=True)
arrow(320, 452, MX - 2, 452, C["par_s"])

# 4 total drift
box(MX, 586, FW, 74, C["pro_f"], C["pro_s"], "Total drift  (Coutet Eq. 118)", [
    "ν_total(t) = ν_BTI(t) + ν_HCI(t)   — sum drifts, never failure rates"],
    num="4", size=12, mono=(0,))
arrow(MX + hw / 2, 538, MX + hw / 2, 584)
arrow(MX + hw + 20 + hw / 2, 538, MX + hw + 20 + hw / 2, 584, C["warn_s"], dashed=True)

# 5 criterion (under timing input)
box(xs[3], 412, bw, 248, C["pro_f"], C["pro_s"], "Criterion", [
    "RO → path mapping,", "Coutet Eq. 105:", "d(t) = d0/(1+ν)", "", "zero slack when", "ν_fail = −s0/T_req", "",
    "Applying the RO ratio", "to a whole path is the", "author's assumption", "(p.168)"], num="5", size=11.5, mono=(2, 5))
arrow(xs[3] + bw / 2, 242, xs[3] + bw / 2, 410)

# 6 solve
box(MX, 708, xs[3] + bw - MX, 74, C["pro_f"], C["pro_s"], "Solve for the failure time  (Coutet Eq. 119)", [
    "find T_fail such that ν_total(T_fail) = ν_fail   (closed form when HCI is off)"],
    num="6", size=12, mono=(0,))
arrow(MX + FW / 2, 660, MX + FW / 2, 706)
arrow(xs[3] + bw / 2, 660, xs[3] + bw / 2, 706)

# 7 outputs
ow = (xs[3] + bw - MX - 2 * 20) / 3
outs = [("Lifetime", ["T_fail in years", "per operating point"]),
        ("Residual slack", ["s(t) = T_req − d0/(1+ν)", "over the mission"]),
        ("Diagnostics", ["governing mechanism", "+ every validity warning"])]
for i, (t, ls) in enumerate(outs):
    x = MX + i * (ow + 20)
    box(x, 830, ow, 82, C["out_f"], C["out_s"], t, ls, num="7" if i == 0 else None, size=12)
    arrow(x + ow / 2, 782, x + ow / 2, 828, C["out_s"])

# Verification band
box(30, 940, W - 60, 76, "#f6f6f4", C["muted"], "Verification  (tests/, 50 checks)", [
    "Reproduces Coutet Table 30 quantiles and Sobas Table 4.4 amplitudes from the transcribed parameters; "
    "checks the HCI time unit against the stated 0.7 % maximum drift;",
    "reproduces every number in the report; flags the published-MTTF discrepancy (Eq. 112)."],
    dashed=True, size=11.5)

svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
    f'<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
    f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{C["muted"]}"/></marker></defs>'
    f'<rect width="{W}" height="{H}" fill="{C["bg"]}"/>' + "".join(parts) + "</svg>"
)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "methodology_flow.svg").write_text(svg, encoding="utf-8")
    import cairosvg

    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(OUT / "methodology_flow.png"), scale=2.0)
    print("wrote", OUT / "methodology_flow.svg", OUT / "methodology_flow.png")
