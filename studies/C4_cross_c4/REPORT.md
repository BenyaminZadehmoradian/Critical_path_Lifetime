# C4: Cross-study comparison C4 Switching activity

| | |
|---|---|
| Study | C4 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-17T12:53:27+00:00 to 2026-10-20T02:23:20+00:00 |
| Original code commit(s) | `5fb431ef20`, `6be4327592` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (6 commits), Claude Fable 5.1 (1 commits) |
| Status | complete |

**Question.** Named cross-study comparison C4 of the 2026-10 campaign (scripts/cross_study_2026_10.py).

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261017T125327Z_activity | 2026-10-17T12:53:27+00:00 | 2026-10-17T13:13:15+00:00 | 5fb431ef20 | 2025.2.1 | complete | yes | 20261017T125327Z_activity.json |
| 20261020T015618Z_activity_act_zu3eg | 2026-10-20T01:56:18+00:00 | 2026-10-20T02:23:20+00:00 | 6be4327592 | 2025.2.1 | complete | yes | 20261020T015618Z_activity_act_zu3eg.json |

## Question, method and results (as documented at the time)
From `results/cross/2026-10/CROSS_2026-10.md`, section 'C4 Switching activity':

| part | design | margin static | margin with activity | share of ageing removed | static share of path nets | study |
|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | 4.15 % | 1.17 % | 72 % | 0.223 | 20261017T125327Z_activity |
| xc7a35tcpg236-1 | picorv32 | 4.14 % | 2.76 % | 33 % | 0.356 | 20261017T125327Z_activity |
| xc7a35tcpg236-1 | sha256 | 4.82 % | 0.48 % | 90 % | 0.038 | 20261017T125327Z_activity |
| xczu3eg-sbva484-1-i | aes | 1.23 % | 0.27 % | 78 % | 0.217 | 20261020T015618Z_activity_act_zu3eg |
| xczu3eg-sbva484-1-i | picorv32 | 1.17 % | 0.23 % | 81 % | 0.209 | 20261020T015618Z_activity_act_zu3eg |
| xczu3eg-sbva484-1-i | sha256 | 1.59 % | 0.16 % | 90 % | 0.066 | 20261020T015618Z_activity_act_zu3eg |

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_activity.tcl`, `vivado/local_run/analyze_activity.py`, `vivado/local_run/analyze_aged.py`, `scripts/cross_study_2026_10.py` up to the commit that ran (6be4327592). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- results/cross/2026-10/CROSS_2026-10.md: 'C4 Switching activity'

Inputs (SHA-256):

- `results/cross/2026-10/C4_activity.csv` ad6afe59056813fb
- `results/cross/2026-10/CROSS_2026-10.md` 971b1f269e0d6fd0
- `results/manifests/20261017T125327Z_activity.json` 8282bfff0f1c3a0b
- `results/manifests/20261020T015618Z_activity_act_zu3eg.json` 227dc39126a7c94b
- `scripts/cross_study_2026_10.py` 8262dc8a22820a73
- `vivado/local_run/analyze_activity.py` 5fd8f7231a4cdc42
- `vivado/local_run/analyze_aged.py` 456a67dfca1c1e48
- `vivado/local_run/run_activity.tcl` 2567490fce757c77

Outputs: listed with SHA-256 in `study.json`.
