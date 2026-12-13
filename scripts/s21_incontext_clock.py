"""Study S21: aged setup, hold and skew with an in-context (routed) clock tree, plain BUFG and gated BUFGCE.

    python3 scripts/s21_incontext_clock.py <run directory of start_run.py incontext> [more run directories]

Input: the outputs of vivado/local_run/run_incontext.tcl (timing_summary.csv, reports/clk_setup_<label>.txt,
reports/clk_hold_<label>.txt; label <design>.<variant>.<part>, variant bufg or bufgce). Runs of driver
version incontext-1 named the reports <design>.<variant> only, so the second part overwrote the first; for
those, a report is used only if its 'Device' header line matches the part of the summary row. Each full_clock_expanded report is
split into source clock path (A), data path (B) and destination clock path (C) (analyze_clock.segments);
elements present in both clock paths (the common clock path) are removed from both, as Vivado's clock
pessimism removal does. Ageing per element with model v2 (S15): data elements at the largest duty and
frequency factor (activity-independent bound; the in-context netlist has no SAIF), clock elements at duty
0.5 and the clock's own stress frequency. Model v1 (static, kappa) for comparison.
    aged setup slack = slack - dA - dB + dC        aged hold slack = slack + dA + dB - dC
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import s15_element_model_v2 as M  # noqa: E402
import analyze_clock as C  # noqa: E402  (vivado/local_run on sys.path through s15)
from fpga_aging.studyrec import Study  # noqa: E402

AG, A, R = M.AG, M.A, M.R
CLKCELL = re.compile(r"\b(BUFG\w*|BUFGCE\w*|BUFGCTRL|BUFG_PS|BUFH\w*|IBUF\w*|MMCM\w*|PLL\w*)\b")


def ageing(els, fam, cfg, sp, rt):
    dfun, ffun, g, f_ro, r = cfg
    return M.ageing_v2(els, sp, rt, {}, fam, dfun, ffun, g, f_ro, r)[0] if els else 0.0


DEVICE = re.compile(r"^\|?\s*Device\s*:\s*(\S+)", re.M)


def report_for(run: Path, kind: str, s: dict):
    """Report file of one summary row, or None (missing, or a legacy name holding another part's report)."""
    new = run / "reports" / f"clk_{kind}_{s['design']}.{s['variant']}.{s['part']}.txt"
    if new.exists():
        return new
    old = run / "reports" / f"clk_{kind}_{s['design']}.{s['variant']}.txt"
    if not old.exists():
        return None
    m = DEVICE.search(old.read_text(errors="replace")[:4000])
    dev = m.group(1).lower() if m else ""
    part = s["part"].lower()
    return old if dev and (part.startswith(dev) or dev.split("-")[0] in part) else None


def analyse(run: Path):
    x28, y28 = M.duty28(M.P["f28"]["duty_table"]["condition"])
    x16, y16, _ = M.duty16()
    d28, d28max = M.make_dfun(x28, y28)
    d16, d16max = M.make_dfun(x16, y16)
    one = lambda f, v: 1.0
    cfgs = {
        "7s": {"v2": (d28, M.ffac28, M.P["f28"]["g_delay"], M.P["f28"]["f_RO"], M.P["f28"]["r"]),
               "v1_static": (lambda v: AG.KAPPA, one, AG.G["7s"], AG.F_RO["7s"], AG.R_MID)},
        "usp": {"v2": (d16, one, M.P["f16"]["g_delay"], M.P["f16"]["f_RO"], M.P["f16"]["r"]),
                "v1_static": (lambda v: AG.KAPPA, one, AG.G["usp"], AG.F_RO["usp"], AG.R_MID)},
    }
    rows = []
    for s in csv.DictReader(open(run / "timing_summary.csv", encoding="utf-8")):
        fam = AG.family(s["part"])
        fclk_mt = 2.0 * 1000.0 / float(s["period_ns"])        # clock toggle rate in Mt/s
        for kind in ("setup", "hold"):
            f = report_for(run, kind, s)
            if f is None:
                continue
            res = []
            for idx, txt in R.split_reports(f.read_text(encoding="utf-8")):
                m = C.SLACK.search(txt)
                seg = C.segments(txt)
                if not m or not seg:
                    continue
                slack = float(m.group(1))
                ea, eb, ec = (C.seg_elements(x) for x in seg)
                n_clk_cells = sum(1 for e in ea + ec if e["kind"] == "cell" and CLKCELL.search(e["ref"]))
                common = {C._key(e) for e in ea} & {C._key(e) for e in ec}
                ea = [e for e in ea if C._key(e) not in common]
                ec = [e for e in ec if C._key(e) not in common]
                csp = {A._norm(e["net"]): 0.5 for e in ea + ec if e["kind"] == "net"}
                crt = {k: fclk_mt for k in csp}
                out = {}
                for mname, cfg in cfgs[fam].items():
                    da = ageing(ea, fam, cfg, csp, crt)
                    db = ageing(eb, fam, cfg, {}, {})
                    dc = ageing(ec, fam, cfg, csp, crt)
                    out[mname] = ((slack - da - db + dc) if kind == "setup" else (slack + da + db - dc), dc - da)
                res.append((idx, slack, out, len(common), len(ea) + len(ec), n_clk_cells))
            if not res:
                continue
            fresh = min(x[1] for x in res)
            row = [s["design"], s["variant"], s["part"], s["period_ns"], s.get("clock_buffers", ""), kind, len(res), round(fresh, 4)]
            for mname in cfgs[fam]:
                worst = min(res, key=lambda x: x[2][mname][0])
                row += [round(worst[2][mname][0], 4), round(worst[2][mname][1], 5)]
            row += [sorted(x[3] for x in res)[len(res) // 2], sorted(x[4] for x in res)[len(res) // 2],
                    sorted(x[5] for x in res)[len(res) // 2]]
            rows.append(row)
    return rows


def main(argv=None) -> int:
    argv = argv or sys.argv
    runs = [Path(x) for x in argv[1:]]
    st = Study("S21", "incontext_clock", "Aged setup, hold and skew with an in-context clock tree (BUFG, gated BUFGCE)",
               "With a routed global clock tree (in context) and with a gated clock, how much do the clock paths age, does "
               "the skew change shift setup or hold, and can ageing cause a hold violation?")
    st.use(Path(__file__), HERE / "s15_element_model_v2.py", ROOT / "vivado" / "local_run" / "analyze_clock.py",
           ROOT / "vivado" / "local_run" / "run_incontext.tcl", ROOT / "params" / "element_model_v2.yaml")
    rows, summ, notes, seen = [], [], [], {}
    for run in runs:
        st.use(run / "timing_summary.csv", run / "run_info.txt")
        for f in sorted((run / "reports").glob("clk_*.txt")):
            st.use(f)
        if (run / "MANIFEST.json").exists():
            st.use(run / "MANIFEST.json")
        info = (run / "run_info.txt").read_text(errors="replace")
        ver = re.search(r"script_version: (\S+)", info)
        log = (run / "run_log.tsv").read_text(errors="replace") if (run / "run_log.tsv").exists() else ""
        notes.append([run.name, ver.group(1) if ver else "?", log.count("no clock-capable pin found"),
                      " ".join(sorted(set(re.findall(r"on clock-capable pin (\S+)", log))))])
        for r in analyse(run):
            k = (r[0], r[1], r[2], r[5])
            if k in seen:                      # same unit in an earlier run: keep the first, record agreement
                continue
            seen[k] = run.name
            rows.append(r + [run.name])
        summ += [dict(x, run=run.name) for x in csv.DictReader(open(run / "timing_summary.csv", encoding="utf-8"))]
    hdr = ["design", "variant", "part", "period_ns", "clock_buffers", "check", "paths", "fresh_worst_ns",
           "aged_worst_v2_ns", "skew_change_v2_ns", "aged_worst_v1_static_ns", "skew_change_v1_static_ns",
           "common_clock_elements_median", "aged_clock_elements_median", "clock_buffer_cells_median", "run"]
    st.write_csv("clock_ageing.csv", hdr, rows)
    st.write_csv("runs.csv", ["run", "script_version", "passes_without_clock_pin", "clock_pins"], notes)
    # repeatability: the same unit implemented in two runs (same Vivado version, same inputs)
    rep_rows = []
    by = {}
    for x in summ:
        by.setdefault((x["design"], x["variant"], x["part"]), []).append(x)
    for k, xs in sorted(by.items()):
        if len(xs) > 1:
            same = all((y["period_ns"], y["wns_ns"], y["whs_ns"]) == (xs[0]["period_ns"], xs[0]["wns_ns"], xs[0]["whs_ns"]) for y in xs)
            rep_rows.append([*k, len(xs), " ".join(y["run"] for y in xs), xs[0]["period_ns"], xs[0]["wns_ns"], xs[0]["whs_ns"], same])
    st.write_csv("repeatability.csv", ["design", "variant", "part", "runs", "run_names", "period_ns", "wns_ns", "whs_ns",
                                       "identical"], rep_rows)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rr)
    hold = [r for r in rows if r[5] == "hold"]
    neg = [r for r in hold if r[8] < 0 or r[10] < 0]
    routed = [r for r in rows if r[14] > 0]
    done = {(r[0], r[1], r[2]) for r in rows}
    missing = sorted({f"{x['design']}.{x['variant']} ({x['part']})" for x in summ if (x["design"], x["variant"], x["part"]) not in done})
    setup = [r for r in rows if r[5] == "setup"]
    fam_ratio = {}
    for r in setup:
        if r[7] > r[8]:
            f = AG.family(r[2])
            fam_ratio[f] = max(fam_ratio.get(f, 0.0), abs(r[9]) / (r[7] - r[8]))
    loss = {f: (min(r[7] - r[8] for r in setup if AG.family(r[2]) == f), max(r[7] - r[8] for r in setup if AG.family(r[2]) == f))
            for f in fam_ratio}
    hold_gain = [round(r[8] - r[7], 4) for r in hold]
    nclk = (min(r[13] for r in rows), max(r[13] for r in rows)) if rows else (0, 0)
    ident = sum(1 for r in rep_rows if r[-1])
    rep = f"""
## Method
See the module docstring. Run directories: {", ".join(f"`{r.name}`" for r in runs)} (runs.csv). Clock elements
at duty 0.5 and stress frequency 1 / period; data elements at the v2 bound (largest duty and frequency factor).
When a unit appears in several runs, the first run with a usable report is analysed.

## Results
{md(["design", "variant", "part", "period", "buffers", "check", "paths", "fresh", "aged v2", "skew change v2", "aged v1", "skew change v1", "common", "aged clock el.", "buffer cells", "run"], [[*r[:-1], r[-1].split("_")[0]] for r in rows])}

Runs (runs.csv):

{md(["run", "driver", "passes without clock-capable pin", "clock pins"], notes)}

## Findings
1. Clock buffers appear in the reported clock paths of {len(routed)} of {len(rows)} report sets (the clock tree is
   routed in context, unlike S10).
2. Hold: {len(neg)} of {len(hold)} hold report sets have a negative aged hold slack (v2 or v1). The aged worst hold
   slack changes by {min(hold_gain) if hold_gain else "n/a"} to {max(hold_gain) if hold_gain else "n/a"} ns (v2).
3. Setup: the largest skew change |dC - dA| (v2) is {", ".join(f"{v:.1%} ({k})" for k, v in sorted(fam_ratio.items()))} of the
   loss of worst setup slack (fresh worst minus aged worst; loss {", ".join(f"{a:.3f}-{b:.3f} ns ({k})" for k, (a, b) in sorted(loss.items()))}).
   Clock elements shared by launch and capture paths (column common) are removed by clock pessimism removal;
   {nclk[0]} to {nclk[1]} clock elements (median) per path remain and age differentially.
4. Repeatability: {ident} of {len(rep_rows)} units implemented in two runs gave identical period, WNS and WHS
   (repeatability.csv).
5. Summary rows without a usable report in any run: {", ".join(missing) if missing else "none"}.

## Limitations
- Data paths at the activity-independent bound (no SAIF of the in-context netlist).
- Hold paths are reported at the fast corner; the slow-corner coefficients are applied to them unchanged.
- One clock domain; I/O paths are not constrained (register-to-register paths only).
- Passes without a clock-capable pin (runs.csv) used CLOCK_DEDICATED_ROUTE FALSE; this affects the zu3eg units of
  run 20261027T113555Z (driver incontext-1). The IBUF-BUFGCTRL route is then general routing, so its delay is not
  that of the dedicated path; it lies in the common clock path and is removed by pessimism removal.
"""
    st.finish(rep, command="s21_incontext_clock.py " + " ".join(r.name for r in runs))
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
