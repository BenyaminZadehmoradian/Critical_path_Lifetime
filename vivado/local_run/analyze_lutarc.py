"""Summary of a lutarc study (run_lutarc.tcl): Vivado's LUT arc delay per controlled case.

    python3 vivado/local_run/analyze_lutarc.py <lutarc study dir>

Per part, one row per case (kind x site type x LUT letter) with the booked arc delay of every
physical LUT input A1..A6. The delay is the slow-corner maximum of the timing arc (max of
DELAY_SLOW_MAX_RISE / _FALL, UG912) and, beside it, the LUT delay report_timing prints on the
worst path through that input. A case whose cell Vivado did not put on the requested site/BEL is
flagged. Then the delay per kind and physical pin over all site types and letters (min-max), which
answers whether the 7-series 0.30 ns class follows the kind (fractured site, LUT size), the
physical pin, the logical pin (L6 vs L6R) or the site type.

Writes SUMMARY_lutarc.md and lutarc_table.csv (results/studies/<run id>/ once sealed).
"""
from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance as P  # noqa: E402

PINS = ("A1", "A2", "A3", "A4", "A5", "A6")


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def arc_ns(r: dict) -> float | None:
    v = [x for x in (_f(r["slow_max_rise_ns"]), _f(r["slow_max_fall_ns"])) if x is not None]
    return max(v) if v else None


def load(study: Path) -> list[dict]:
    rows = list(csv.DictReader(open(study / "lutarc.csv", encoding="utf-8", newline="")))
    for r in rows:
        r["arc"] = arc_ns(r)
        r["rep"] = _f(r["report_delay_ns"])
        r["placed_ok"] = r["site"] == r["site_req"] and r["bel"] == r["bel_req"]
    return rows


def analyse(study: Path) -> tuple[str, list[list]]:
    rows = load(study)
    info = (study / "run_info.txt").read_text(encoding="utf-8") if (study / "run_info.txt").exists() else ""
    errs = [l.strip() for l in info.splitlines() if "ERROR" in l or "WARNING" in l]
    lines = [f"# LUT arc experiment ({study.name})", ""]
    if errs:
        lines += ["Logged errors / warnings:", *[f"- {e}" for e in errs], ""]
    table = [["part", "case", "kind", "site_type", "letter", "bel", "sibling_used", "placed_ok",
              *[f"{p}_arc_ns" for p in PINS], *[f"{p}_report_ns" for p in PINS]]]
    for part in sorted({r["part"] for r in rows}):
        pr = [r for r in rows if r["part"] == part]
        lines += [f"## {part}", "",
                  "Arc delay in ns, timing-arc property (report_timing), per physical input.", "",
                  "| case | BEL | sibling | placed | " + " | ".join(PINS) + " |",
                  "|---|---|---|---|" + "---|" * len(PINS)]
        cases = []
        for r in pr:
            if r["case"] not in cases:
                cases.append(r["case"])
        many = len(cases) > 60          # tier grid: the per-case table goes to the CSV only
        for c in cases:
            cr = [r for r in pr if r["case"] == c]
            by = {r["bel_pin"]: r for r in cr}
            r0 = cr[0]
            ok = all(r["placed_ok"] for r in cr)
            cells = []
            for p in PINS:
                r = by.get(p)
                if r is None:
                    cells.append("-")
                else:
                    a = "?" if r["arc"] is None else f"{r['arc']:.3f}"
                    b = "?" if r["rep"] is None else f"{r['rep']:.3f}"
                    cells.append(f"{a} ({b})")
            if not many:
                lines.append(f"| {c} | {r0['bel']} | {r0['sibling_used']} | {'yes' if ok else 'NO'} | " + " | ".join(cells) + " |")
            table.append([part, c, r0["kind"], r0["site_type"], r0["letter"], r0["bel"], r0["sibling_used"], int(ok),
                          *[("" if by.get(p) is None or by[p]["arc"] is None else f"{by[p]['arc']:.3f}") for p in PINS],
                          *[("" if by.get(p) is None or by[p]["rep"] is None else f"{by[p]['rep']:.3f}") for p in PINS]])
        # per kind and physical pin over site types and letters (correctly placed cases only)
        agg = defaultdict(list)
        for r in pr:
            if r["placed_ok"] and r["arc"] is not None:
                agg[(r["kind"], r["bel_pin"])].append(r["arc"])
        lines += ["", f"Per kind and physical input, over site types and LUT letters (min-max, ns), {part}:", "",
                  "| kind | " + " | ".join(PINS) + " |", "|---|" + "---|" * len(PINS)]
        for k in sorted({k for k, _ in agg}):
            cells = []
            for p in PINS:
                v = agg.get((k, p))
                cells.append("-" if not v else (f"{min(v):.3f}" if min(v) == max(v) else f"{min(v):.3f}-{max(v):.3f}"))
            lines.append(f"| {k} | " + " | ".join(cells) + " |")
        lines.append("")
        if many:
            lines[lines.index(f"## {part}") + 4:lines.index(f"## {part}") + 6] = [f"({len(cases)} cases; per-case rows in lutarc_table.csv)", ""]
        # location and pin lock: share of arcs at >= 0.25 ns (the 7-series slow class)
        lines += [f"Arcs at >= 0.25 ns by kind and slice column bin, {part}:", "",
                  "| kind | arcs | slow | share | X bins with slow arcs (slow/arcs) |", "|---|---|---|---|---|"]
        for k in sorted({r["kind"] for r in pr}):
            kr = [r for r in pr if r["kind"] == k and r["arc"] is not None]
            if not kr:
                continue
            ns = sum(1 for r in kr if r["arc"] >= 0.25)
            bins = defaultdict(lambda: [0, 0])
            for r in kr:
                m = re.match(r"SLICE_X(\d+)Y", r["site"])
                if m:
                    b = bins[int(m.group(1)) // 10 * 10]
                    b[0] += 1
                    b[1] += r["arc"] >= 0.25
            desc = " ".join(f"X{x}-{x + 9}:{s}/{n}" for x, (n, s) in sorted(bins.items()) if s)
            lines.append(f"| {k} | {len(kr)} | {ns} | {ns / len(kr):.3f} | {desc or '-'} |")
        lines.append("")
    lines += ["Kinds: L6 LUT6 alone (I0:A1..I5:A6); L6R reversed lock (I0:A6..I5:A1); L5 LUT5 alone on the 6LUT;",
              "L5S LUT5 on the 6LUT with a LUT2 on the 5LUT of the same site (fractured); S5 LUT5 on the 5LUT with a",
              "LUT2 on the 6LUT; *_sib the LUT2; L6N LUT6 with no pin lock (tier grid). Same delay in L6 and L6R at the same physical pin = the booking",
              "follows the physical, not the logical, pin.", ""]
    return "\n".join(lines), table


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    study = Path(argv[0]).resolve()
    md, table = analyse(study)
    out_md = P.analysis_target(study, "SUMMARY_lutarc.md")
    out_csv = P.analysis_target(study, "lutarc_table.csv")
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(md, encoding="utf-8")
    with open(out_csv, "w", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerows(table)
    print(md)
    print(f"written: {out_md}\n         {out_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
