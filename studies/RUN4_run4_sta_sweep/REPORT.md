# RUN4: Run 4: sensitivity sweep of f_RO / f_path (part, grade, corner, pin, packing, placement, directives)

| | |
|---|---|
| Study | RUN4 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-16T08:43:41+00:00 to 2026-10-16T17:39:05+00:00 |
| Original code commit(s) | `2169838393` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Fable 5.1 (1 commits) |
| Status | complete |

**Question.** How sensitive are f_RO and f_path to the part, speed grade, corner, LUT pin, packing, placement and tool directives?

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| run4 | 2026-10-16T08:43:41+00:00 | 2026-10-16T17:39:05+00:00 | 2169838393 | 2025.2.1 | complete | yes | vivado/local_run/results_run4/MANIFEST.json |

## Question, method and results (as documented at the time)
From `vivado/local_run/RUNS.md` (study table):

| run4 | sweep | `2169838` | 2025.2.1 | xc7a35tcpg236-1 xc7a35tcpg236-2 xc7a35tcpg236-3 xc7a100tcsg324-1 | complete | Sensitivity sweep of f_RO / f_path to part, grade, corner, LUT pin, packing, placement and tool directives | paper §13.5 (sec:sta-sweep), params `vivado_sta_run4`, tests/test_run4_sweep.py; analysis results/studies/run4/ |

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_sweep.tcl`, `vivado/local_run/analyze_sweep.py` up to the commit that ran (2169838393). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- vivado/local_run/RUNS.md: 'table row run4'

Inputs (SHA-256):

- `results/studies/run4/SUMMARY_sweep.md` caef2e121f4f1c7e
- `results/studies/run4/sweep_table.csv` 52370c859e67cf82
- `vivado/local_run/RUNS.md` 6ff2438f4ad2944e
- `vivado/local_run/analyze_sweep.py` 64049f74fc1e4698
- `vivado/local_run/run_sweep.tcl` 2b217fb58cfb30e3

Outputs: listed with SHA-256 in `study.json`.
