# LUTCTX1: LUT arc context lutctx-1: which property of the routed context selects the 0.30 ns class

| | |
|---|---|
| Study | LUTCTX1 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-24T16:24:09+00:00 to 2026-10-24T17:20:45+00:00 |
| Original code commit(s) | `a34d94814b` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (1 commits) |
| Status | complete |

**Question.** Which readable property of a LUT arc's context in the routed designs selects the 7-series 0.30 ns class?

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261024T162409Z_lutctx_lutctx | 2026-10-24T16:24:09+00:00 | 2026-10-24T17:20:45+00:00 | a34d94814b | 2025.2.1 | complete | yes | 20261024T162409Z_lutctx_lutctx.json |

## Question, method and results (as documented at the time)
From `vivado/local_run/RUNS.md`, section 'LUT arc context':

**Result (2026-10-24, 20261024T162409Z_lutctx_lutctx, Vivado rc 0, 57 min).** xc7a35t: 310 distinct LUT
arcs on the 100 worst paths of aes, picorv32, sha256 (same implementations as run 6: periods and WNS
identical), 116 at 0.295-0.348 ns. The timing-arc property of the cell instance equals the
report_timing value in 310 of 310: the class belongs to the instance's arc, not to the path. No
recorded property separates it (best single property INIT, purity 0.37 over groups of >= 5 arcs;
best pair 0.42), and 5 of 153 configurations (REF, INIT, logical pin, physical pin, sibling, O5/O6)
occur both slow and fast. xczu3eg: no arc >= 0.25 ns (control). Next: tier grid of run_lutarc.tcl
(lutarc-2) varies location over the whole die and the pin lock, and records the input-net ROUTE.

Question: which readable property of a LUT arc's context selects the 7-series 0.30 ns class, now
that no isolated LUT reproduces it (lutarc-1)? run_lutctx.tcl implements aes, picorv32, sha256 as
run 6 and records for every LUT arc of the 100 worst paths the cell (REF, INIT, BEL, site type,
sibling, O5/O6), the arc (timing-arc properties incl. SENSE, report_timing delay and edge), the
input side (physical pin, driver cell/pin, same site, fan-out) and the output side (fan-out, slice
output pin, route head, next cell/pin, same site). analyze_lutctx.py tests every property and pair
as a selector (purity over groups of >= 5 arcs). Parts xc7a35tcpg236-1 and xczu3eg (control).
Not simulated, because no simulation can give them: the 28 nm dynamic-stress factor and the
combination of active and idle phases over the lifetime (physical properties of the silicon;
Vivado has no ageing model).

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_lutctx.tcl`, `vivado/local_run/analyze_lutctx.py` up to the commit that ran (a34d94814b). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- vivado/local_run/RUNS.md: 'LUT arc context'

Inputs (SHA-256):

- `results/manifests/20261024T162409Z_lutctx_lutctx.json` f801aae6714baa20
- `results/studies/20261024T162409Z_lutctx_lutctx/lutctx_selectors.csv` c2ce48feb2beef39
- `vivado/local_run/RUNS.md` 6ff2438f4ad2944e
- `vivado/local_run/analyze_lutctx.py` 5b86e09be0119db8
- `vivado/local_run/run_lutctx.tcl` dd623822373705ec

Outputs: listed with SHA-256 in `study.json`.
