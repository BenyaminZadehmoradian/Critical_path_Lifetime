# C11: Cross-study comparison C11 Functional vs timing

| | |
|---|---|
| Study | C11 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-24T12:24:27+00:00 to 2026-10-24T13:58:11+00:00 |
| Original code commit(s) | `f6c35a00c1` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (16 commits), Claude Fable 5.1 (1 commits) |
| Status | complete |

**Question.** Named cross-study comparison C11 of the 2026-10 campaign (scripts/cross_study_2026_10.py).

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261024T122427Z_activity_tim_a35t | 2026-10-24T12:24:27+00:00 | 2026-10-24T13:28:12+00:00 | f6c35a00c1 | 2025.2.1 | complete | partial | 20261024T122427Z_activity_tim_a35t.json |
| 20261024T122427Z_activity_tim_zu3eg | 2026-10-24T12:24:27+00:00 | 2026-10-24T13:58:11+00:00 | f6c35a00c1 | 2025.2.1 | complete | yes | 20261024T122427Z_activity_tim_zu3eg.json |

## Question, method and results (as documented at the time)
From `results/cross/2026-10/CROSS_2026-10.md`, section 'C11 Functional vs timing':

| part | design | usable | max abs dSP | toggles timing/func (all / path nets) | margin with activity func -> timing | static share of path nets | path-net rate median / max, Mt/s, func -> timing |
|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | yes | 0.01249 | 4.427 / 4.286 | 1.17 -> 1.17 % | 0.223 -> 0.223 | 10.08 / 32.38 -> 30.04 / 174.58 |
| xc7a35tcpg236-1 | picorv32 | yes | 0.03785 | 1.335 / 1.635 | 2.76 -> 2.76 % | 0.356 -> 0.356 | 13.72 / 102.96 -> 20.61 / 102.96 |
| xc7a35tcpg236-1 | sha256 | NO | 0.18984 | 12.127 / 37.07 | 0.48 -> 0.48 % | 0.038 -> 0.038 | 31.99 / 44.70 -> 370.28 / 7042.51 |
| xczu3eg-sbva484-1-i | aes | yes | 0.00657 | 3.414 / 3.921 | 0.27 -> 0.17 % | 0.217 -> 0.137 | 16.64 / 49.30 -> 43.96 / 317.42 |
| xczu3eg-sbva484-1-i | picorv32 | yes | 0.03106 | 1.313 / 1.307 | 0.23 -> 0.23 % | 0.208 -> 0.207 | 148.62 / 229.69 -> 133.36 / 222.29 |
| xczu3eg-sbva484-1-i | sha256 | yes | 0.00899 | 9.873 / 28.755 | 0.16 -> 0.16 % | 0.066 -> 0.066 | 62.13 / 87.97 -> 415.52 / 9390.67 |

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_activity.tcl`, `vivado/local_run/analyze_activity.py`, `vivado/local_run/analyze_aged.py`, `vivado/local_run/compare_timesim.py`, `scripts/cross_study_2026_10.py` up to the commit that ran (f6c35a00c1). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- results/cross/2026-10/CROSS_2026-10.md: 'C11 Functional vs timing'

Inputs (SHA-256):

- `results/cross/2026-10/C11_timesim.csv` 5b201016cc3ff62f
- `results/cross/2026-10/CROSS_2026-10.md` 971b1f269e0d6fd0
- `results/manifests/20261024T122427Z_activity_tim_a35t.json` a42f9884a539530f
- `results/manifests/20261024T122427Z_activity_tim_zu3eg.json` 8caa5359214df327
- `scripts/cross_study_2026_10.py` 8262dc8a22820a73
- `vivado/local_run/analyze_activity.py` 5fd8f7231a4cdc42
- `vivado/local_run/analyze_aged.py` 456a67dfca1c1e48
- `vivado/local_run/compare_timesim.py` 2062d59b37c0cafe
- `vivado/local_run/run_activity.tcl` 2567490fce757c77

Outputs: listed with SHA-256 in `study.json`.
