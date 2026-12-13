"""Study S12: exposure of the aged worst paths to elements no published ageing model characterises.

    python3 scripts/exposure_elements.py <activity study dir> [<activity study dir> ...]

For the K reported worst setup paths of each design (reports/des_<design>_Slow.txt), the share of
the path delay in each element class: LUT, CARRY (CARRY4 / CARRY8), FF clock-to-Q, MUXF, DSP, RAMB,
other cells, routing. Then the all-static aged margin of analyze_aged.py twice: every logic element
ageing like a LUT (the paper's assumption) and CARRY / DSP / RAMB not ageing at all (the other
bound, since no source gives their ageing).

Writes results/cross/2026-10/S12_exposure.csv and prints a table.
"""
from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "vivado" / "local_run"))
import analyze_aged as G  # noqa: E402
import analyze_resources as R  # noqa: E402

OUT = ROOT / "results" / "cross" / "2026-10" / "S12_exposure.csv"
UNCHARACTERISED = ("CARRY", "DSP", "RAMB")


def cls(ref: str) -> str:
    for k in ("LUT", "CARRY", "MUXF", "DSP", "RAMB"):
        if ref.startswith(k):
            return k
    if re.match(r"^FD[A-Z]{2}$", ref):
        return "FF"
    return "other"


def study_rows(study: Path) -> list[dict]:
    _, belpin, slack, part, period = G.load(study)
    rows = []
    for f in sorted((study / "reports").glob("des_*_Slow.txt")):
        d = f.name[len("des_"):-len("_Slow.txt")]
        if d not in part:
            continue
        fam = G.family(part[d])
        aL = G.a_logic(fam)
        share = defaultdict(float)
        total = 0.0
        res = []
        for idx, txt in R.split_reports(f.read_text(encoding="utf-8")):
            if (d, idx) not in slack:
                continue
            els = G.elements(txt)
            if not els:
                continue
            dly = defaultdict(float)
            for e in els:
                dly["net" if e["kind"] == "net" else cls(e["ref"])] += e["delay"]
            for k, v in dly.items():
                share[k] += v
            total += sum(dly.values())
            bp = {k[2]: v for k, v in belpin.items() if k[0] == d and k[1] == idx}
            full = G.path_ageing(els, {}, bp, fam, G.WEIGHT_MODELS["static"])[0]
            excl = full - aL * sum(dly[k] for k in UNCHARACTERISED)
            res.append((slack[(d, idx)], full, excl))
        if not res:
            continue
        wns = min(r[0] for r in res)
        P = period[d]
        rows.append(dict(study=study.name, design=d, part=part[d], paths=len(res),
                         **{f"share_{k}": round(share[k] / total, 4) for k in ("LUT", "CARRY", "FF", "MUXF", "DSP", "RAMB", "other", "net")},
                         margin_all_static=round((wns - min(r[0] - r[1] for r in res)) / P, 5),
                         margin_uncharacterised_not_ageing=round((wns - min(r[0] - r[2] for r in res)) / P, 5)))
    return rows


def main(argv) -> int:
    rows = [r for s in argv[1:] for r in study_rows(Path(s))]
    if not rows:
        print(__doc__)
        return 2
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['part']:22s} {r['design']:18s} LUT {r['share_LUT']:.3f} CARRY {r['share_CARRY']:.3f} DSP {r['share_DSP']:.3f} "
              f"RAMB {r['share_RAMB']:.3f} net {r['share_net']:.3f} | margin {100 * r['margin_all_static']:.2f} % -> "
              f"{100 * r['margin_uncharacterised_not_ageing']:.2f} % without CARRY/DSP/RAMB ageing")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
