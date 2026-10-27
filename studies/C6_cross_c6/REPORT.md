# C6: Cross-study comparison C6 Reproducibility

| | |
|---|---|
| Study | C6 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | no Vivado run |
| Original code commit(s) | - |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (24 commits), Claude Fable 5.1 (1 commits) |
| Status | complete |

**Question.** Named cross-study comparison C6 of the 2026-10 campaign (scripts/cross_study_2026_10.py).

## Runs
No Vivado run.

## Question, method and results (as documented at the time)
From `results/cross/2026-10/CROSS_2026-10.md`, section 'C6 Reproducibility':

44 of 44 (design, condition, part) results are identical in WNS and slices between the impl studies and the guard studies (base and guard_flat use the same code path in impl-5/impl-6).

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_impl.tcl`, `vivado/local_run/run_activity.tcl`, `scripts/cross_study_2026_10.py` up to the commit that ran (HEAD). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- results/cross/2026-10/CROSS_2026-10.md: 'C6 Reproducibility'

Inputs (SHA-256):

- `results/cross/2026-10/C6_reproducibility.csv` 9082bf6a4281d85d
- `results/cross/2026-10/CROSS_2026-10.md` 971b1f269e0d6fd0
- `scripts/cross_study_2026_10.py` 8262dc8a22820a73
- `vivado/local_run/run_activity.tcl` 2567490fce757c77
- `vivado/local_run/run_impl.tcl` 4b69ce02e2c242ab

Outputs: listed with SHA-256 in `study.json`.
