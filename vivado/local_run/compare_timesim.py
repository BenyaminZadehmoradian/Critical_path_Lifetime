"""Functional vs timing simulation of the same netlist (tier timing, activity-11).

    python3 vivado/local_run/compare_timesim.py <activity study dir of tier timing>

For every design with sim_<d>.func and sim_<d>.timing:
  * functional equivalence, two independent checks:
      - the testbench's own results printed by xsim ("aes op N result ...", "sha256 op N digest
        ...") must be identical in both logs (picorv32 prints none: n/a);
      - the static probability of every net present in both SAIFs: a timing simulation that
        computes the same thing differs only by sub-cycle shifts, so no net may move by more
        than 0.05 (the quasi-static threshold of analyze_activity.py);
  * glitch activity: toggle count of the timing simulation / toggle count of the functional one,
    over all common nets and over the nets of the K worst paths (net_activity.csv);
  * the number of timing-check messages xsim printed (setup/hold/recovery/width).
A design is usable for the comparison only if both checks pass. The SDF delays are the slow-corner
maxima and no pulse is rejected (xelab -transport_int_delays -pulse_*r 0, as Vivado's own
post-implementation timing simulation), so the glitch count is the largest the SDF allows.

Writes timesim_check.csv and SUMMARY_timesim.md (results/studies/<run id>/ once sealed).
"""
from __future__ import annotations

import csv
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_activity as A  # noqa: E402
import provenance as P  # noqa: E402

SP_TOL = 0.05
RESULT_RE = re.compile(r"^((?:aes|sha256) op \d+ (?:result|digest) [0-9a-fx]+)", re.M)


def results(log: Path) -> list[str]:
    return RESULT_RE.findall(log.read_text(encoding="utf-8", errors="replace")) if log.exists() else []


def compare(study: Path, design: str) -> dict:
    fdir, tdir = study / f"sim_{design}.func", study / f"sim_{design}.timing"
    strip = f"{A._tb_module(design)}/dut"
    f, dur_f = A.parse_saif(fdir / "activity.saif", strip=strip)
    t, dur_t = A.parse_saif(tdir / "activity.saif", strip=strip)
    common = [k for k in f if k in t and f[k][0] + f[k][1] > 0 and t[k][0] + t[k][1] > 0]
    dsp = [abs(f[k][1] / (f[k][0] + f[k][1]) - t[k][1] / (t[k][0] + t[k][1])) for k in common]
    tc_f = sum(f[k][2] for k in common)
    tc_t = sum(t[k][2] for k in common)
    path_nets = set()
    if (study / "net_activity.csv").exists():
        for r in csv.DictReader(open(study / "net_activity.csv", encoding="utf-8")):
            if r["design"] == f"{design}.func" and r["path_index"] != "ALL" and r["type"] != "clock":
                path_nets.add(A._norm(r["net"]))
    pn = [k for k in common if k in path_nets]
    ptc_f = sum(f[k][2] for k in pn)
    ptc_t = sum(t[k][2] for k in pn)
    rf, rt = results(fdir / "step3_xsim.log"), results(tdir / "step3_xsim.log")
    log_eq = "n/a" if not rf and not rt else ("yes" if rf == rt else "no")
    xlog = (tdir / "step3_xsim.log").read_text(errors="replace") if (tdir / "step3_xsim.log").exists() else ""
    viol = len(re.findall(r"timing violation", xlog, re.I))
    kinds = {}
    for k in re.findall(r"\$(setuphold|recrem|setup|hold|width|period|recovery|removal)\b", xlog):
        kinds[k] = kinds.get(k, 0) + 1
    moved = sum(1 for x in dsp if x > SP_TOL)
    usable = log_eq in ("yes", "n/a") and moved == 0 and bool(common)
    return dict(design=design, nets_common=len(common), duration_us=round(dur_t * 1e6, 3),
                median_abs_dsp=round(statistics.median(dsp), 5) if dsp else "",
                max_abs_dsp=round(max(dsp), 5) if dsp else "", nets_dsp_gt_tol=moved,
                testbench_results=len(rf), testbench_results_equal=log_eq,
                toggles_ratio_all=round(tc_t / tc_f, 3) if tc_f else "",
                path_nets=len(pn), toggles_ratio_path=round(ptc_t / ptc_f, 3) if ptc_f else "",
                timing_check_messages=viol, timing_check_kinds=" ".join(f"{k}:{v}" for k, v in sorted(kinds.items())),
                usable=int(usable))


def analyse(study: Path) -> tuple[str, list[dict]]:
    designs = sorted({p.name[4:-5] for p in study.glob("sim_*.func")})
    rows = [compare(study, d) for d in designs if (study / f"sim_{d}.timing").exists()]
    lines = [f"# Functional vs timing simulation ({study.name})", "",
             "| design | common nets | testbench results equal | nets with |dSP| > 0.05 | max |dSP| | "
             "toggles timing/func, all nets | path nets | toggles timing/func, path nets | timing-check messages | usable |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['design']} | {r['nets_common']} | {r['testbench_results_equal']} ({r['testbench_results']}) | "
                     f"{r['nets_dsp_gt_tol']} | {r['max_abs_dsp']} | {r['toggles_ratio_all']} | {r['path_nets']} | "
                     f"{r['toggles_ratio_path']} | {r['timing_check_messages']} ({r['timing_check_kinds']}) | "
                     f"{'yes' if r['usable'] else 'NO'} |")
    lines += ["", "usable = the testbench results are identical (or not printed) and no net's static probability",
              "moves by more than 0.05: the timing simulation computes the same as the functional one, and its",
              "extra toggles are glitches. SDF slow-corner maxima, no pulse rejection: the glitch count is an upper",
              "bound for the SDF delays.", ""]
    return "\n".join(lines), rows


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    study = Path(argv[0]).resolve()
    md, rows = analyse(study)
    out_md = P.analysis_target(study, "SUMMARY_timesim.md")
    out_csv = P.analysis_target(study, "timesim_check.csv")
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(md, encoding="utf-8")
    with open(out_csv, "w", encoding="utf-8", newline="") as fh:
        if rows:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    print(md)
    print(f"written: {out_md}\n         {out_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
