# C10: Cross-study comparison C10 LUT arc delay

| | |
|---|---|
| Study | C10 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-24T12:24:27+00:00 to 2026-10-24T12:27:37+00:00 |
| Original code commit(s) | `f6c35a00c1` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (9 commits), Claude Fable 5.1 (1 commits) |
| Status | complete |

**Question.** Named cross-study comparison C10 of the 2026-10 campaign (scripts/cross_study_2026_10.py).

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261024T122427Z_lutarc_lutarc | 2026-10-24T12:24:27+00:00 | 2026-10-24T12:27:37+00:00 | f6c35a00c1 | 2025.2.1 | complete | yes | 20261024T122427Z_lutarc_lutarc.json |

## Question, method and results (as documented at the time)
From `results/cross/2026-10/CROSS_2026-10.md`, section 'C10 LUT arc delay':

| part | source | BEL | A1 | A2 | A3 | A4 | A5 | A6 |
|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | controlled cases (min-max) | 6LUT | 0.124 | 0.124 | 0.124 | 0.124 | 0.124 | 0.124 |
| xc7a35tcpg236-1 | controlled cases (min-max) | 5LUT | 0.149-0.156 | 0.146-0.157 | 0.148-0.150 | 0.149-0.150 | 0.116-0.119 | - |
| xc7a35tcpg236-1 | design paths (min-max of medians) | 6LUT | 0.124 | 0.124-0.299 | 0.124-0.295 | 0.124-0.306 | 0.124-0.330 | 0.124 |
| xc7a35tcpg236-1 | design paths (min-max of medians) | 5LUT | 0.152 | 0.150-0.152 | 0.150-0.152 | 0.150-0.332 | 0.117-0.328 | - |
| xczu3eg-sbva484-1-i | controlled cases (min-max) | 6LUT | 0.174-0.179 | 0.147-0.150 | 0.114-0.116 | 0.098-0.100 | 0.062-0.064 | 0.038-0.040 |
| xczu3eg-sbva484-1-i | controlled cases (min-max) | 5LUT | 0.193-0.200 | 0.164-0.171 | 0.136-0.139 | 0.118-0.123 | 0.080-0.085 | - |
| xczu3eg-sbva484-1-i | design paths (min-max of medians) | 6LUT | 0.177-0.182 | 0.148-0.149 | 0.114-0.116 | 0.098-0.100 | 0.063-0.064 | 0.038-0.039 |
| xczu3eg-sbva484-1-i | design paths (min-max of medians) | 5LUT | 0.194-0.200 | 0.164-0.176 | 0.136-0.142 | 0.122-0.126 | 0.080-0.085 | - |

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_lutarc.tcl`, `vivado/local_run/analyze_lutarc.py`, `vivado/local_run/analyze_activity.py`, `scripts/cross_study_2026_10.py` up to the commit that ran (f6c35a00c1). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- results/cross/2026-10/CROSS_2026-10.md: 'C10 LUT arc delay'

Inputs (SHA-256):

- `results/cross/2026-10/C10_lut_arcs.csv` 2a9906e300b74306
- `results/cross/2026-10/CROSS_2026-10.md` 971b1f269e0d6fd0
- `results/manifests/20261024T122427Z_lutarc_lutarc.json` 0e4907f809cb3ccc
- `scripts/cross_study_2026_10.py` 8262dc8a22820a73
- `vivado/local_run/analyze_activity.py` 5fd8f7231a4cdc42
- `vivado/local_run/analyze_lutarc.py` 2eb3ab7b4765474a
- `vivado/local_run/run_lutarc.tcl` 8a18780d264aca85

Outputs: listed with SHA-256 in `study.json`.
