# C2: Cross-study comparison C2 Guard band

| | |
|---|---|
| Study | C2 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-20T07:09:49+00:00 to 2026-10-20T11:32:37+00:00 |
| Original code commit(s) | `6be4327592` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (5 commits) |
| Status | complete |

**Question.** Named cross-study comparison C2 of the 2026-10 campaign (scripts/cross_study_2026_10.py).

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261020T070949Z_impl_guard_a35t_v5 | 2026-10-20T07:09:49+00:00 | 2026-10-20T09:33:42+00:00 | 6be4327592 | 2025.2.1 | complete | yes | 20261020T070949Z_impl_guard_a35t_v5.json |
| 20261020T083602Z_impl_guard_zu3eg_v5 | 2026-10-20T08:36:02+00:00 | 2026-10-20T11:32:37+00:00 | 6be4327592 | 2025.2.1 | complete | yes | 20261020T083602Z_impl_guard_zu3eg_v5.json |

## Question, method and results (as documented at the time)
From `results/cross/2026-10/CROSS_2026-10.md`, section 'C2 Guard band':

Aged period = P - aged WNS (static stress): the clock period at which the design still meets timing after 20 years. Lower is better. Same P for all three strategies of a design.

| node | designs | aged timing met at P: base / flat / aware | flat shorter aged period than base | aware shorter | Δ aged period flat median (min..max) | Δ aged period aware median (min..max) | Δ slices flat / aware (median) |
|---|---|---|---|---|---|---|---|
| 28nm xc7a35t | 11 | 4 / 5 / 3 | 7 of 11 | 1 of 11 | -1.19 % (-5.20..+3.32) | +3.66 % (-1.74..+10.80) | -0.1 % / +4.4 % |
| 16nm xczu3eg | 11 | 11 / 11 / 11 | 5 of 11 | 4 of 11 | +0.73 % (-6.61..+11.24) | +2.61 % (-2.62..+9.94) | -0.2 % / -0.1 % |

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_impl.tcl`, `vivado/local_run/analyze_impl.py`, `scripts/cross_study_2026_10.py` up to the commit that ran (6be4327592). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- results/cross/2026-10/CROSS_2026-10.md: 'C2 Guard band'

Inputs (SHA-256):

- `results/cross/2026-10/C2_guard_band.csv` fdb4356be122388e
- `results/cross/2026-10/CROSS_2026-10.md` 971b1f269e0d6fd0
- `results/manifests/20261020T070949Z_impl_guard_a35t_v5.json` c9c47f62e3405c25
- `results/manifests/20261020T083602Z_impl_guard_zu3eg_v5.json` 393e7a4135fbcb25
- `scripts/cross_study_2026_10.py` 8262dc8a22820a73
- `vivado/local_run/analyze_impl.py` 2e856d0f62957498
- `vivado/local_run/run_impl.tcl` 4b69ce02e2c242ab

Outputs: listed with SHA-256 in `study.json`.
