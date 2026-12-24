"""Study S40: self-heating of the eight designs at their shortest period (plan item V11).

    python3 scripts/s40_power_tj.py <tightx a35t> <tightx picorv32 a35t> <tightx zu3eg>

power.csv: Vivado report_power (default board, heat sink and airflow) at 25, 50 and 85 degC ambient, activity from the SAIF of the random
and idle workload, or vectorless. The margins assume Tj = 100 degC. Question: how far is Tj above ambient, and what is that worth in
drift? Drift against Tj: the BTI models of the paper (28 nm Coutet Eq. (103), 16 nm Sobas thesis; larger of DC0 and DC1; 20 years; 1.05 V and
0.876 V). Nothing is extrapolated in the power data: the largest ambient reported is 85 degC.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
from fpga_aging.params import load_device  # noqa: E402
from fpga_aging.studyrec import Study  # noqa: E402

DEV = {"xc7a35tcpg236-1": ("artix7", 1.05), "xczu3eg-sbva484-1-i": ("zynq_usp", 0.876)}
T20 = 20 * 8766.0


def drift(part: str, tj: float) -> float:
    d, v = DEV[part]
    b = load_device(d).bti
    return max(abs(float(b[k].drift_percent(T20, tj + 273.15, v))) for k in ("DC0_exp", "DC1_exp"))


def main(argv=None) -> int:
    argv = argv or sys.argv
    st = Study("S40", "power_tj", "Junction temperature rise of the eight designs at their shortest period",
               "Does self-heating at the shortest period change the assumed 100 degC junction temperature or the margin?")
    st.use(Path(__file__), ROOT / "params" / "coutet2020_artix7_28nm.yaml", ROOT / "params" / "sobas2023_zynqusp_16nm.yaml")
    st.cite("AMD UG907 (report_power, junction temperature); study S8 (two-pass periods); Coutet 2020 Eq. (103); Sobas thesis")
    data, per = {}, {}
    for a in argv[1:]:
        run = Path(a)
        st.use(run / "power.csv", run / "periods.csv")
        for r in csv.DictReader(open(run / "periods.csv", encoding="utf-8")):
            per[(r["part"], r["design"])] = float(r["period_ns"])
        for r in csv.DictReader(open(run / "power.csv", encoding="utf-8")):
            d, _, wl, part = r["design"].split(".")
            data[(part, d, wl, r["mode"], int(r["ambient_C"]))] = r                      # later run replaces (picorv32)
    rows = []
    for (part, d, wl, mode, ta), r in sorted(data.items()):
        tj = float(r["tj_C"])
        rows.append([part, d, wl, mode, per[(part, d)], ta, float(r["total_W"]), float(r["dynamic_W"]), float(r["static_W"]), tj, round(tj - ta, 1)])
    H = ["part", "design", "workload", "activity", "period_ns", "ambient_C", "total_W", "dynamic_W", "static_W", "tj_C", "rise_C"]
    st.write_csv("power.csv", H, rows)
    summ, sens = [], []
    for part in DEV:
        for ta in (25, 50, 85):
            q = [r for r in rows if r[0] == part and r[5] == ta and r[3] == "saif"]
            w = max(q, key=lambda r: r[10])
            summ.append([part, ta, len(q), min(r[10] for r in q), max(r[10] for r in q), f"{w[1]} {w[2]}", max(r[7] for r in q), max(r[6] for r in q)])
        rise = max(r[10] for r in rows if r[0] == part and r[3] == "saif")
        base = drift(part, 100)
        sens.append([part, round(base, 3), round(100 * (drift(part, 101) / base - 1), 2), rise, round(100 * (drift(part, 100 + rise) / base - 1), 1),
                     round(100 * (drift(part, 85) / base - 1), 1)])
    HS = ["part", "ambient_C", "cases", "min_rise_C", "max_rise_C", "largest_in", "largest_dynamic_W", "largest_total_W"]
    HT = ["part", "drift_20y_100C_pct", "drift_change_per_degC_pct", "largest_rise_C", "drift_change_if_Tj_is_100_plus_rise_pct", "drift_change_at_Tj_85C_pct"]
    st.write_csv("summary.csv", HS, summ)
    st.write_csv("drift_sensitivity.csv", HT, sens)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rr)

    v = [(r, data[(r[0], r[1], r[2], "saif", r[5])]) for r in rows if r[3] == "vectorless" and r[5] == 85 and (r[0], r[1], r[2], "saif", r[5]) in data]
    ratio = [r[7] / float(q["dynamic_W"]) for r, q in v]
    rep = f"""## Rise of Tj above ambient (activity from the SAIF, eight designs, random and idle)

{md(HS, summ)}

## Worth in drift (relative; the margin is proportional to the drift)

{md(HT, sens)}

A design at an ambient of 100 degC minus its rise sits at the assumed Tj. The last column shows a junction at 85 degC.
Vectorless dynamic power against SAIF at 85 degC: factor {min(ratio):.2f}-{max(ratio):.2f}.

## Limits

One design alone in the device, core power of small designs (at most {max(r[6] for r in rows):.2f} W); Vivado's default board and cooling. A full device or other logic in the same package
heats these paths as well: Tj must come from the report_power of the complete design.
"""
    st.finish(rep, command="python3 scripts/s40_power_tj.py " + " ".join(f"<{Path(a).name}>" for a in argv[1:]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
