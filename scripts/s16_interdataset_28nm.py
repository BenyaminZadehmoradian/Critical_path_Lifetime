"""Study S16: drift amplitude of the 28 nm datasets against the Coutet model at their own conditions.

    python3 scripts/s16_interdataset_28nm.py

For every published 28 nm (7 series) ring-oscillator ageing result with stated conditions, the Coutet 2020
DC0 / DC1 model (params/coutet2020_artix7_28nm.yaml, the model of the paper) is evaluated at the same
temperature, voltage and time, and the ratio measured / model is formed. Measured values are the numbers
printed in the text or tables of the sources; conditions a source does not state are marked as assumed.
Coutet's own Fig. 99 static references (study S13) are included as a self-check of the fit.
"""
from __future__ import annotations

import csv
import statistics as stt
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
from fpga_aging.params import load_device  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

SRC = ROOT / "sources"
K = 273.15

# (dataset, part, quantity, Tj_C, V, t_h, measured |drift| %, quote / location, assumptions)
DATA = [
    ("Slimani 2017", "Artix-7 on Basys3 (XC7A35T)", "largest stress (DC0, text)", 125, 1.0, 312, 1.8,
     "MR 76-77 (2017) p. 170: 'we observe 1.8% of the degradation at 125 C versa 0.3% at 35 C'; DC0 is the "
     "largest stress at every temperature (same page)",
     "voltage not stated (nominal 1.0 V assumed); stress time = end of the Fig. 6 axis (312 h); 125 C is the "
     "plate temperature (junction at least this)"),
    ("Slimani 2017", "Artix-7 on Basys3 (XC7A35T)", "largest stress (DC0, text)", 35, 1.0, 312, 0.3,
     "same sentence", "as above"),
    ("Li 2022", "7 series 28 nm (part not named)", "largest stress (text)", 100, 1.1, 1000, 1.8,
     "Sensors 22 (2022) 4439, Sec. 4.2.1 (p. 8): 'After 1000 h ... the degradation was 1.8% at a working temperature "
     "of 100 C and 0.9% at ... 25 C'; stress voltage 1.1 V (Table 1)", "working (core) temperature taken as Tj"),
    ("Li 2022", "7 series 28 nm (part not named)", "largest stress (text)", 25, 1.1, 1000, 0.9, "same sentence",
     "as above; 25 C is below the model range (55-115 C)"),
    ("Gehrer 2015", "XC7Z020", "median of all ROs and stress types (text)", 125, 1.1, 2880, 1.0,
     "ReConFig 2015 p. 4 of the PDF: 'frequency under high V/T stress dropped to around 99% after 4 months'",
     "'around 99%' = 1.0 %; 4 months = 120 d x 24 h; 125 C is the stress temperature; measured at 25 C after "
     "cool-down every 6 h (part of the drift recovers)"),
    ("Gehrer 2015", "XC7Z020", "median of all ROs and stress types (text)", 85, 1.0, 2880, 0.5,
     "same page: 'the low V/T stress conditions only led to a decrease to 99.5%'", "as above"),
    ("Cook 2022", "XC7A35T-1L (Arty A7)", "Mid RO, short-circuit heating (Table 1)", 177.7, 0.9523, 840, 5.1,
     "ACM TRETS 15(4) 41, Table 1: Mid RO -5.1 % after 35 days, VCCINT 952.3 mV; on-chip sensor 177.7 C (p. 41:16)",
     "35 days x 24 h (daily burns); outside the model range (Tj > 115 C, V < 1.0 V); BTI not separable from EM/HCI"),
]


def main() -> int:
    st = Study("S16", "interdataset_28nm", "Drift amplitude of the 28 nm datasets against the Coutet model",
               "At each dataset's own temperature, voltage and stress time, how far is the measured 28 nm RO drift "
               "from the Coutet 2020 model used in the paper, and how wide is the band of the in-range datasets?")
    st.use(ROOT / "params" / "coutet2020_artix7_28nm.yaml", Path(__file__),
           ROOT / "studies" / "S13_coutet_dynamic_stress" / "fig99_duty.csv")
    for f, s in (("slimani2017_mr_artix7-ageing.pdf", "Slimani, Benkalaia, Naviner, Microelectron. Reliab. 76-77 (2017) 168-173"),
                 ("li2022_sensors_7series-aging.pdf", "Li et al., Sensors 22 (2022) 4439"),
                 ("gehrer2015_reconfig_ro-puf-aging-zynq.pdf", "Gehrer, Leger, Sigl, ReConFig 2015"),
                 ("cook2022_trets_nonuniform-aging-short-circuits.pdf", "Cook et al., ACM TRETS 15(4) (2022) 41"),
                 ("coutet2020_thesis.pdf", "Coutet 2020 thesis, Tables 26-27 (model), Fig. 99 via S13")):
        st.use(SRC / f, source=s)
    dev = load_device("artix7")
    m0, m1, m0p = dev.bti["DC0_exp"], dev.bti["DC1_exp"], dev.bti["DC0_pow"]

    def model(Tc, V, t):
        d0 = abs(float(m0.drift_percent(t, Tc + K, V)))
        d1 = abs(float(m1.drift_percent(t, Tc + K, V)))
        dp = abs(float(m0p.drift_percent(t, Tc + K, V)))
        return d0, d1, dp

    def in_range(Tc, V):
        return 55 <= Tc <= 115 and 1.0 <= V <= 1.5

    rows = []
    for ds, part, q, Tc, V, t, meas, quote, assume in DATA:
        d0, d1, dp = model(Tc, V, t)
        rows.append([ds, part, q, Tc, V, t, meas, round(d0, 4), round(d1, 4), round(dp, 4), round(d0, 4), round(meas / d0, 3),
                     round(meas / max(d0, d1), 3), "yes" if in_range(Tc, V) else "no", quote, assume])
    # Coutet's own static references (Fig. 99, S13): larger of DC0/DC1 at 12,000 h
    for r in csv.DictReader(open(ROOT / "studies" / "S13_coutet_dynamic_stress" / "fig99_duty.csv", encoding="utf-8")):
        if r["t_h"] != "12000" or r["duty"] not in ("0.00", "1.00") or not r["drift_pct"]:
            continue
        Tc, V, t, meas = float(r["Tj_C"]), float(r["VCCINT_V"]), 12000.0, abs(float(r["drift_pct"]))
        d0, d1, dp = model(Tc, V, t)
        ref = d0 if r["duty"] == "0.00" else d1
        rows.append(["Coutet 2020 (own data)", "XC7A15T", f"{'DC0' if r['duty'] == '0.00' else 'DC1'} RO (Fig. 99, S13)", Tc, V, t,
                     round(meas, 3), round(d0, 4), round(d1, 4), round(dp, 4), round(ref, 4), round(meas / ref, 3),
                     round(meas / max(d0, d1), 3), "yes" if in_range(Tc, V) else "no",
                     "thesis Fig. 99 digitised (S13 fig99_duty.csv)", "ratio to the model of the same stress"])
    hdr = ["dataset", "part", "quantity", "Tj_C", "V", "t_h", "measured_pct", "model_DC0_exp_pct", "model_DC1_exp_pct",
           "model_DC0_pow_pct", "model_compared_pct", "ratio_measured_over_model", "ratio_to_envelope", "in_model_range", "quote_or_location", "assumptions"]
    st.write_csv("ratios.csv", hdr, rows)

    ext = [r for r in rows if not r[0].startswith("Coutet")]
    inr = [r for r in ext if r[13] == "yes"]
    allx = [r[11] for r in ext if not r[0].startswith("Cook")]
    own = [r[11] for r in rows if r[0].startswith("Coutet")]
    summ = [["external, inside the model range (Tj 55-115 C, V 1.0-1.5 V)", len(inr), min(r[11] for r in inr), max(r[11] for r in inr), round(stt.median([r[11] for r in inr]), 3)],
            ["external, all except Cook (incl. 25/35 C)", len(allx), min(allx), max(allx), round(stt.median(allx), 3)],
            ["Coutet own Fig. 99 (fit self-check)", len(own), min(own), max(own), round(stt.median(own), 3)]]
    st.write_csv("summary.csv", ["group", "n", "min_ratio", "max_ratio", "median_ratio"], summ)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rr)
    rep = f"""
## Method
The Coutet 2020 BTI model of the paper (Eq. 103, Tables 26-27: DC0_exp, DC1_exp; DC0_pow for the form
spread) is evaluated at each dataset's junction temperature, voltage and stress time. Measured values are
those printed in the text or tables (quotes in ratios.csv); unstated conditions are assumptions listed per
row. ratio = measured / model DC0_exp (DC0 is the largest stress in every source that separates stresses).
Coutet's own Fig. 99 static references (S13, 12,000 h) check the fit itself.

## Results
{md(["dataset", "quantity", "Tj C", "V", "t h", "measured %", "model (same stress) %", "ratio", "in range"], [[r[0], r[2], r[3], r[4], r[5], r[6], r[10], r[11], r[13]] for r in rows])}

{md(["group", "n", "min", "max", "median"], summ)}

## Findings
1. Inside the model range, the external datasets drift {summ[0][2]:.2f}-{summ[0][3]:.2f} times the Coutet DC0 model
   at their own conditions (median {summ[0][4]:.2f}); with the 25/35 C points {summ[1][2]:.2f}-{summ[1][3]:.2f}.
2. The fit reproduces Coutet's own 12,000 h static references to {summ[2][2]:.2f}-{summ[2][3]:.2f}.
3. {sum(1 for x in allx if x > 1)} of {len(allx)} external points lie above the model. The spread between laboratories is
   larger than the misfit of the model to its own data; S18 propagates it as an uncertainty of g, not as a
   correction (the sources differ in part, RO design and measurement protocol).
4. Cook 2022 (short-circuit heating, 177.7 C, 0.95 V) is {[r[11] for r in rows if r[0] == 'Cook 2022'][0]:.1f} times the model: outside the model range and
   not BTI alone; it is reported, not used.

## Limitations
- Text values are rounded (0.3 %, 1.8 %, 'around 99 %'); the ratio inherits that rounding.
- Slimani: voltage and stress time not stated; Gehrer: medians over all stress types and recovery during the
  6-hourly cool-down; Li: part not named. Junction temperatures are taken equal to the stated stress
  temperature, which underestimates Tj (self-heating) and so overestimates the ratio slightly.
"""
    st.finish(rep)
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
