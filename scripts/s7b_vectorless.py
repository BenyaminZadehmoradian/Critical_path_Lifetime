"""Study S7b: Vivado vectorless static probability against the SAIF, re-run into a record (review 2026-10-28).

    python3 scripts/s7b_vectorless.py <power run dir> [<power run dir> ...]

Why: the S7S8 record (retroactive) copied vectorless_table.csv files from the user's machine that were
written before analyze_power.py was fixed (2026-10-26): every row has 0 matched path nets, while the paper
quoted matched values from the study plan (reviewer R9). The Vivado runs themselves are fine: their
reports/swact_<design>_<mode>.txt (report_switching_activity -static_probability -signal_rate on the nets of
the K worst paths, once with Vivado's vectorless propagation, once after read_saif; UG907, UG835) are read
here with the current analyze_power.py, so no new Vivado run is needed.

Per design: nets matched between the SAIF parse (analyze_activity.py) and each Vivado report, median
|SP_vivado - SP_saif|, quasi-static share (SP <= 0.05 or >= 0.95) by each, Vivado's source letters
(S simulated, P propagated, D default), and the end-of-life margin of model v2 (S15) with the SAIF static
probabilities and with the vectorless ones substituted for every matched net (unmatched nets keep the SAIF
value; their share is listed).
"""
from __future__ import annotations

import statistics as stt
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import s15_element_model_v2 as M  # noqa: E402
import analyze_power as PW  # noqa: E402  (vivado/local_run on sys.path through s15)
from fpga_aging.studyrec import Study  # noqa: E402

A = M.A


def cfg_v2():
    x28, y28 = M.duty28(M.P["f28"]["duty_table"]["condition"])
    x16, y16, _ = M.duty16()
    d28, d28max = M.make_dfun(x28, y28)
    d16, d16max = M.make_dfun(x16, y16)
    fmax28 = float(np.max(M.FREQ28_R[M.FREQ28_F <= 50e6]))
    one = lambda f, v: 1.0
    return {"7s": {"g": M.P["f28"]["g_delay"], "f_ro": M.P["f28"]["f_RO"], "r": M.P["f28"]["r"],
                   "cases": {"v2_bound": (lambda v: d28max, lambda f, v: fmax28), "v2_activity": (d28, M.ffac28)}},
            "usp": {"g": M.P["f16"]["g_delay"], "f_ro": M.P["f16"]["f_RO"], "r": M.P["f16"]["r"],
                    "cases": {"v2_bound": (lambda v: d16max, one), "v2_activity": (d16, one)}}}


def margins(run: Path, override: dict | None):
    """S15 analyse_run with the static probabilities of the matched nets replaced (override: {design: {net: sp}})."""
    orig = M.load_run

    def patched(r):
        sp, rate, belpin, slack, part, period, info = orig(r)
        if override:
            for (d, idx), nets in sp.items():
                for n in list(nets):
                    if n in override.get(d, {}):
                        nets[n] = override[d][n]
        return sp, rate, belpin, slack, part, period, info
    M.load_run = patched
    try:
        return {r["design"]: r for r in M.analyse_run(run, cfg_v2())}
    finally:
        M.load_run = orig


def analyse(run: Path):
    paths, _ = A.load_activity(run)
    A.apply_saif(run, paths)
    saif = {}
    for r in paths:
        v = A._f(r.get("static_probability"))
        if v is not None and r.get("saif") == "1":
            saif.setdefault(r["design"], {})[A._norm(r["net"])] = v
    stat = lambda x: x <= A.SP_STATIC or x >= 1 - A.SP_STATIC  # noqa: E731
    rows, vec = [], {}
    for d in sorted(saif):
        for mode in ("vectorless", "saif"):
            f = run / "reports" / f"swact_{d}_{mode}.txt"
            v = PW.parse_swact(f)
            src = " ".join(f"{k}:{n}" for k, n in sorted(PW.swact_sources(f).items()))
            common = [n for n in saif[d] if n in v]
            if mode == "vectorless":
                vec[d] = {n: v[n] for n in common}
            rows.append([run.name, d, mode, len(saif[d]), len(common),
                         round(stt.median(abs(v[n] - saif[d][n]) for n in common), 4) if common else "",
                         round(sum(stat(v[n]) for n in common) / len(common), 4) if common else "",
                         round(sum(stat(saif[d][n]) for n in common) / len(common), 4) if common else "", src])
    m_saif = margins(run, None)
    m_vec = margins(run, vec)
    mrows = []
    for d in sorted(m_saif):
        a, b = m_saif[d], m_vec.get(d)
        if b is None:
            continue
        mrows.append([run.name, d, a["part"], round(100 * a["margin_v2_bound"], 3), round(100 * a["margin_v2_activity"], 3),
                      round(100 * b["margin_v2_activity"], 3), len(vec.get(d, {})), len(saif.get(d, {}))])
    return rows, mrows


def main(argv=None) -> int:
    argv = argv or sys.argv
    runs = [Path(x) for x in argv[1:]]
    st = Study("S7b", "vectorless_rerun", "Vectorless against simulated activity, re-analysed from the Vivado reports",
               "How far is the static probability that Vivado's vectorless propagation assigns to the critical-path nets "
               "from the simulated (SAIF) value, and what does it do to the model-v2 end-of-life margin?")
    st.use(Path(__file__), HERE / "s15_element_model_v2.py", ROOT / "vivado" / "local_run" / "analyze_power.py",
           ROOT / "vivado" / "local_run" / "analyze_activity.py", ROOT / "params" / "element_model_v2.yaml")
    st.cite("AMD UG907 v2026.1 (vectorless propagation, report_switching_activity source letters S/P/D)")
    st.cite("Study S7S8 (runs 20261025T211312Z_activity_power_a35t, 20261025T212007Z_activity_power_zu3eg); reviewer R9 of 2026-10-28")
    rows, mrows = [], []
    for run in runs:
        st.use(run / "net_activity.csv", run / "design_paths.csv", run / "arcs.csv")
        for f in sorted((run / "reports").glob("swact_*.txt")) + sorted((run / "reports").glob("des_*_Slow.txt")):
            st.use(f)
        for f in sorted(run.glob("sim_*/activity.saif")):
            st.use(f)
        if (run / "MANIFEST.json").exists():
            st.use(run / "MANIFEST.json")
        a, b = analyse(run)
        rows += a
        mrows += b
    st.write_csv("sp_comparison.csv", ["run", "design", "vivado_mode", "path_nets_saif", "matched", "median_abs_diff",
                                       "quasi_static_share_vivado", "quasi_static_share_saif", "vivado_sources"], rows)
    st.write_csv("margins.csv", ["run", "design", "part", "v2_bound_pct", "v2_activity_saif_pct", "v2_activity_vectorless_pct",
                                 "nets_vectorless", "nets_saif"], mrows)

    def md(h, rr):
        return "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rr)
    vec = [r for r in rows if r[2] == "vectorless" and r[4]]
    sim = [r for r in rows if r[2] == "saif" and r[4]]
    shift = [r[5] - r[4] for r in mrows]
    to_bound = [(r[5] - r[4]) / (r[3] - r[4]) for r in mrows if r[3] > r[4]]
    rep = f"""
## Method
See the module docstring. Runs: {", ".join(f"`{r.name}`" for r in runs)}.

## Results
Static probability of the path nets (sp_comparison.csv):

{md(["run", "design", "Vivado mode", "path nets (SAIF)", "matched", "median abs diff", "quasi-static, Vivado", "quasi-static, SAIF", "Vivado sources"], [[r[0].split("_")[0], *r[1:]] for r in rows])}

End-of-life margin, model v2, 20 y at 100 degC (margins.csv, % of the period):

{md(["run", "design", "part", "v2 bound", "v2 activity, SAIF", "v2 activity, vectorless", "nets substituted", "path nets"], [[r[0].split("_")[0], *r[1:]] for r in mrows])}

## Findings
1. With read_saif, Vivado reproduces the SAIF parse on the matched nets (median |difference| at most
   {max((r[5] for r in sim), default=float('nan'))}); the comparison method is therefore sound.
2. Vectorless propagation puts {min((r[6] for r in vec), default=float('nan')):.2f}-{max((r[6] for r in vec), default=float('nan')):.2f} of the matched path nets in the quasi-static
   band, against {min((r[7] for r in vec), default=float('nan')):.2f}-{max((r[7] for r in vec), default=float('nan')):.2f} with the simulated activity (median |difference| per design
   {min((r[5] for r in vec), default=float('nan'))}-{max((r[5] for r in vec), default=float('nan'))}).
3. Substituting the vectorless values moves the v2 activity-aware margin by {min(shift, default=float('nan')):+.3f} to {max(shift, default=float('nan')):+.3f}
   percentage points, i.e. {min(to_bound, default=float('nan')):.0%}-{max(to_bound, default=float('nan')):.0%} of the way from the simulated value to the bound.

## Limitations
- Only the nets that report_switching_activity listed for the K worst paths are substituted; the others keep the
  SAIF value (columns nets substituted / path nets).
- Vectorless results depend on Vivado's default input activity (UG907); no user activity was set.
- Replaces the S7 part of the retroactive record S7S8, whose vectorless_table.csv predates the analyze_power.py fix.
"""
    st.finish(rep, command="s7b_vectorless.py " + " ".join(r.name for r in runs))
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
