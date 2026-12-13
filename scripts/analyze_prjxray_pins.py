"""LUT input-pin delays as stored in Vivado's own device timing model, read from the Project
X-Ray database (github.com/f4pga/prjxray-db @ 0a0added, CC0; exported from Vivado 2017.2,
-1 speed grade; fetched by scripts/fetch_external.sh). The site pins A1..A6 of every SLICE
carry a delay of their own (FAST_MIN, FAST_MAX, SLOW_MIN, SLOW_MAX, ns); the SDF cell model
gives one LUT6 arc for all six inputs. Together this is the mechanism behind the run-5
observation that Vivado books the pin-dependent delay on the net, not on the LUT.

Prints, per family and tile type, the SLOW_MAX site-pin delay of A1..A5 relative to A6 per
LUT letter, the LUT6 arc from the SDF, and the run-5 values for comparison.

Usage: python3 scripts/analyze_prjxray_pins.py [path to prjxray-db]
"""
import json
import re
import sys
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[1] / "external" / "repos" / "prjxray-db"
RUN5_XC7A_SLOW = {"A1": 0.528, "A2": 0.533, "A3": 0.303, "A4": 0.282, "A5": 0.061}  # ns, results_run5


def pin_table(db, fam, tile):
    d = json.load(open(db / fam / f"tile_type_{tile}.json", encoding="utf-8"))
    rows = []
    for s in d["sites"]:
        sp = s["site_pins"]
        for L in "ABCD":
            a6 = float(sp[L + "6"]["delay"][3])
            rows.append((s["type"], L, [float(sp[f"{L}{k}"]["delay"][3]) - a6 for k in range(1, 6)]))
    return rows


def lut6_arc(db, fam):
    t = open(db / fam / "timings" / "slicel.sdf", encoding="utf-8").read()
    m = re.search(r'CELLTYPE "LUT6"\)\s*\(INSTANCE [^)]*\)\s*\(DELAY\s*\(ABSOLUTE\s*\(IOPATH A1 O6 \(([^)]*)\)\s*\(([^)]*)\)', t)
    return m.group(1), m.group(2)


def main(argv):
    db = Path(argv[1]) if len(argv) > 1 else DEFAULT
    print("pin delay relative to A6, SLOW_MAX, ns (A1 A2 A3 A4 A5)")
    for fam in ("artix7", "zynq7"):
        for tile in ("CLBLL_L", "CLBLM_L"):
            for typ, L, v in pin_table(db, fam, tile):
                print(f"{fam:7s} {tile:8s} {typ:6s} {L}6LUT  " + "  ".join(f"{x:.3f}" for x in v))
        fast, slow = lut6_arc(db, fam)
        print(f"{fam} LUT6 A1->O6 arc (min::max)  fast {fast}  slow {slow}  (same value for A1..A6)")
    print("run 5 (Vivado 2025.2, xc7a35t, Slow corner, median over 10 designs): " +
          "  ".join(f"{RUN5_XC7A_SLOW[p]:.3f}" for p in ("A1", "A2", "A3", "A4", "A5")))


if __name__ == "__main__":
    main(sys.argv)
