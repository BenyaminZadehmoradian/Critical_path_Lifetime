"""Study S17: lifetime horizon and temperature mission profiles.

    python3 scripts/s17_horizon_profiles.py

The paper's g is the drift of 20 years at a constant junction temperature of 100 degC. Vendors and the
automotive standards state other horizons and profiles. For each profile the BTI drift is computed with the
models of the paper, and the end-of-life margin of S15 (v2 activity, median) is scaled with it (the margin
is linear in g in model v1 and v2).

Profiles with several temperature bins use the equivalent-time superposition of a power law in time
(d = A AF(T, V) t^n): time t_i at T_i is worth t_i (AF_i / AF_ref)^(1/n) at T_ref; the drift is that of the
summed equivalent time. It assumes the rate depends on the degradation reached, not on the history (no
recovery between bins), which is conservative for BTI.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
from fpga_aging.constants import KB_EV_PER_K  # noqa: E402
from fpga_aging.params import load_device  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

K = 273.15
HY = 8760.0      # hours per year as in AMD WP517 (1 % of 10 years = 876 h, Table 1)
SRC = ROOT / "sources"

PROFILES = [
    ("paper: 20 y at 100 degC", [(20 * HY, 100.0)], "assumption of the paper (Sec. Method)"),
    ("AMD: 10 y at 100 degC", [(10 * HY, 100.0)],
     "AMD WP517 v1.0 p. 2: industrial grade '-40 C to 100 C continuous operation over a ten-year lifetime'; Table 1: 1 % of lifetime = 876 h"),
    ("Altera: 11.4 y at 100 degC", [(11.4 * HY, 100.0)],
     "Altera AN 950 (2026-02-03) p. 3: '-40 C to 100 C supports continuous operation over 11.4 years' (Stratix 10 / Agilex 7)"),
    ("AEC-Q100: 12,000 h at 87 degC (15 y)", [(12000.0, 87.0)],
     "AEC-Q100 Rev J Table A7.1 (PDF p. 48-49, example mission profile): tu = 12,000 h average operating time over 15 years, Tu = 87 C average junction temperature"),
    ("ZVEI: binned profile (Table F1)", [(1000.0, 48.0), (1600.0, 71.0), (6500.0, 108.0), (890.0, 150.0)],
     "ZVEI Robustness Validation Handbook 3rd ed. (2015) Appendix F, Table F1 p. 64: 1000 h 48 C, 1600 h 71 C, 6500 h 108 C, 890 h 150 C"),
]


def g_profile(m, bins, V):
    """Delay drift (fraction) of a profile with model m (BTIDrift, exp form)."""
    n = m.n
    af = lambda Tc: abs(float(m.drift_percent(1.0, Tc + K, V)))          # drift at 1 h ~ A AF(T, V)
    Tref = max(T for _, T in bins)
    teq = sum(t * (af(T) / af(Tref)) ** (1.0 / n) for t, T in bins)
    f = abs(float(m.drift_percent(teq, Tref + K, V))) / 100.0
    return 1.0 / (1.0 - f) - 1.0, teq, Tref


def esref_long(V, Tc, t):
    A, g, Ea, b = -0.097, 2.05, 0.22, 0.23           # ESREF 2025 Table 1, HT long (S14)
    return abs(A) * __import__("math").exp(g * V) * __import__("math").exp(-Ea / (KB_EV_PER_K * (Tc + K))) * t ** b


def main() -> int:
    st = Study("S17", "horizon_profiles", "Lifetime horizon and temperature mission profiles",
               "How does the end-of-life drift and margin change if the 20 y / 100 degC assumption is replaced by the "
               "vendor lifetimes (AMD 10 y, Altera 11.4 y) or by the automotive mission profiles (AEC-Q100, ZVEI)?")
    st.use(ROOT / "params" / "coutet2020_artix7_28nm.yaml", ROOT / "params" / "sobas2023_zynqusp_16nm.yaml",
           ROOT / "studies" / "S15_element_model_v2" / "aggregate.csv", Path(__file__))
    for f, s in (("amd-wp517-v1.0_excursion-temperatures.pdf", "AMD WP517 v1.0 (2019-10-23)"),
                 ("altera-an950-2026.02.03_temperature-excursions.pdf", "Altera AN 950 (2026-02-03)"),
                 ("aec2023_q100-revj.pdf", "AEC-Q100 Rev J (2023-08-11), Appendix 7, Table A7.1"),
                 ("zvei2015_robustness-validation-handbook.pdf", "ZVEI Robustness Validation Handbook, 3rd ed. 2015, Appendix F")):
        st.use(SRC / f, source=s)
    a7 = load_device("artix7")
    us = load_device("zynq_usp")
    fam = {
        "28 nm xc7a35t, 1.05 V": [(k, a7.bti[k], 1.05) for k in ("DC0_exp", "DC1_exp")],
        "16 nm xczu3eg, 0.876 V": [(k, us.bti[k], 0.876) for k in ("DC0_exp", "DC1_exp")],
    }
    agg = {(r["family"], r["case"]): r for r in csv.DictReader(open(ROOT / "studies" / "S15_element_model_v2" / "aggregate.csv", encoding="utf-8"))}
    fkey = {"28 nm xc7a35t, 1.05 V": "7s", "16 nm xczu3eg, 0.876 V": "usp"}
    rows, ref = [], {}
    for fname, models in fam.items():
        for pname, bins, quote in PROFILES:
            vals = []
            for k, m, V in models:
                g, teq, Tref = g_profile(m, bins, V)
                vals.append((g, k, teq, Tref))
            g, k, teq, Tref = max(vals)
            if pname.startswith("paper"):
                ref[fname] = g
            lo = 55.0 if fname.startswith("28") else 25.0          # model ranges: Coutet 55-115 C, Sobas 25-115 C
            out = [T for _, T in bins if not lo <= T <= 115]
            rng = "yes" if not out else f"no (bins at {', '.join(f'{T:.0f}' for T in out)} C outside {lo:.0f}-115 C)"
            rows.append([fname, pname, round(sum(t for t, _ in bins)), round(teq), Tref, k, round(100 * g, 4), None, None, None, rng, quote])
        if fname.startswith("16"):
            for pname, bins, quote in PROFILES:
                if len(bins) != 1:
                    continue
                t, T = bins[0]
                f = esref_long(0.876, T, t)
                rows.append([fname, pname + " [ESREF long-window DC0]", round(t), round(t), T, "ESREF2025_HT_long",
                             round(100 * (1 / (1 - f) - 1), 4), None, None, None, "yes", quote])
    for r in rows:
        base = ref[r[0]] if "ESREF" not in r[1] else next(x[6] for x in rows if x[0] == r[0] and x[1] == "paper: 20 y at 100 degC [ESREF long-window DC0]") / 100
        r[7] = round(r[6] / 100 / base, 4)
        scale = r[6] / 100 / ref[r[0]]              # margins scale with g relative to the g used in S15
        a = agg.get((fkey[r[0]], "v2_activity"))
        b = agg.get((fkey[r[0]], "v2_bound"))
        r[8] = round(float(a["median_pct"]) * scale, 3) if a else None
        r[9] = round(float(b["median_pct"]) * scale, 3) if b else None
    hdr = ["device", "profile", "operating_h", "equivalent_h_at_Tref", "Tref_C", "envelope_model", "g_delay_pct",
           "ratio_to_20y_100C", "margin_v2_activity_median_pct", "margin_v2_bound_median_pct", "in_model_range", "source"]
    st.write_csv("profiles.csv", hdr, rows)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rr)
    tab = [[r[0], r[1], r[2], r[4], r[5], r[6], r[7], r[8], r[9], r[10]] for r in rows]
    get = lambda d, p: next(r for r in rows if r[0].startswith(d) and r[1].startswith(p))
    rep = f"""
## Method
g = delay drift of the DC0/DC1 envelope of the paper's models (28 nm Coutet, 1.05 V; 16 nm Sobas thesis, 0.876 V
from S14; 16 nm also ESREF 2025 long-window DC0 for the single-temperature profiles, its margins scaled to the thesis g used in S15). Multi-bin profiles:
equivalent-time superposition of the power law (module docstring). Hours per year {HY:.0f} (AMD WP517
convention). Margins = S15 median margins (v2 activity, v2 bound) times the ratio of g to the paper's
20 y / 100 degC value.

## Results
{md(["device", "profile", "operating h", "Tref C", "model", "g %", "ratio", "margin v2 activity %", "margin v2 bound %", "in range"], tab)}

## Findings
1. A 10-year horizon (AMD) reduces g to {get('28', 'AMD')[7]:.2f} (28 nm) and {get('16', 'AMD')[7]:.2f} (16 nm) of the 20-year value;
   11.4 years (Altera) to {get('28', 'Altera')[7]:.2f} / {get('16', 'Altera')[7]:.2f}. The time exponent n ~ 0.25-0.26 makes the
   horizon a weak lever: halving the lifetime (20 to 10 y) removes {100 * (1 - get('28', 'AMD')[7]):.0f} % (28 nm) of the drift.
2. The AEC-Q100 example profile (12,000 h at 87 degC) gives {get('28', 'AEC')[7]:.2f} (28 nm) and {get('16', 'AEC')[7]:.2f} (16 nm) of the
   paper's value: operating hours, not calendar years, set the drift.
3. The ZVEI binned profile gives {get('28', 'ZVEI')[7]:.2f} (28 nm) and {get('16', 'ZVEI')[7]:.2f} (16 nm); its 150 degC bin lies above the
   model range and above the junction limit of both parts (and 48 degC is below the 28 nm range), so this row
   is an extrapolation.
4. The 20 y / 100 degC assumption of the paper is therefore the conservative end of the stated horizons; the
   vendor horizons lower the margins by the factors above, uniformly for all designs.

## Limitations
- Equivalent-time superposition ignores recovery between bins and the temperature dependence of n.
- The AEC-Q100 and ZVEI profiles are examples in those documents ('for reference only'), not requirements.
- AMD WP517's excursion allowance (Table 1) does not list the -1I grade of the xczu3eg; it is not applied.
"""
    st.finish(rep)
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
