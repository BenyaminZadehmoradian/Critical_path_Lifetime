# C8: Cross-study comparison C8 Ulm boards

| | |
|---|---|
| Study | C8 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-20T01:09:18+00:00 to 2026-10-20T01:40:23+00:00 |
| Original code commit(s) | `6be4327592` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | no commit found for these files |
| Status | complete |

**Question.** Named cross-study comparison C8 of the 2026-10 campaign (scripts/cross_study_2026_10.py).

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261020T010918Z_ulmro_ulm_z7010 | 2026-10-20T01:09:18+00:00 | 2026-10-20T01:40:23+00:00 | 6be4327592 | 2025.2.1 | complete | yes | 20261020T010918Z_ulmro_ulm_z7010.json |

## Question, method and results (as documented at the time)
From `results/cross/2026-10/CROSS_2026-10.md`, section 'C8 Ulm boards':

alpha = (T_meas - T_Slow,medium) / (T_Fast,medium - T_Slow,medium) per site and board; 19 boards x 3800 sites; per-board median alpha 0.608-0.834, median of boards 0.747 (Sobas, 16 nm: 0.5-0.7). Source: C8_ulm_barycentric.csv.

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`scripts/ulm_barycentric.py`, `scripts/cross_study_2026_10.py` up to the commit that ran (6be4327592). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- results/cross/2026-10/CROSS_2026-10.md: 'C8 Ulm boards'

Inputs (SHA-256):

- `results/cross/2026-10/C8_ulm_barycentric.csv` 049f04c34970ef17
- `results/cross/2026-10/CROSS_2026-10.md` 971b1f269e0d6fd0
- `results/manifests/20261020T010918Z_ulmro_ulm_z7010.json` a46ce53734c44688
- `scripts/cross_study_2026_10.py` 8262dc8a22820a73
- `scripts/ulm_barycentric.py` fae593a2346f1b25

Outputs: listed with SHA-256 in `study.json`.
