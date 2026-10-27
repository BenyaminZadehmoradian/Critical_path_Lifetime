# RUN3: Run 3: static-timing estimate of f_RO (4 placements) and f_path

| | |
|---|---|
| Study | RUN3 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:15+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-16T08:43:41+00:00 to 2026-10-16T08:43:41+00:00 |
| Original code commit(s) | `1cc875ef29` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (3 commits) |
| Status | complete |

**Question.** Routing share of the delay of the Coutet-style ROs (4 placements) and of the critical paths of picorv32, AES, SHA-256 on xc7a35t.

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| run3 | 2026-10-16T08:43:41+00:00 | 2026-10-16T08:43:41+00:00 | 1cc875ef29 | 2025.2.1 | complete | yes | vivado/local_run/results_run3/MANIFEST.json |

## Question, method and results (as documented at the time)
From `vivado/local_run/RUNS.md` (study table):

| run3 | local | `1cc875e` | 2025.2.1 | xc7a35tcpg236-1 | complete | Static-timing estimate of f_RO (4 placements) and f_path (picorv32, AES, SHA-256) | paper §13.4; params `vivado_sta_run3`; results/vivado_routing_shares.* |

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_vivado.tcl`, `vivado/local_run/analyze_local.py` up to the commit that ran (1cc875ef29). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- vivado/local_run/RUNS.md: 'table row run3'

Inputs (SHA-256):

- `results/studies/run3/SUMMARY_local.md` 9cb7e0583134b6d6
- `results/vivado_routing_shares.csv` 1d37f36081e1d5f7
- `vivado/local_run/RUNS.md` 6ff2438f4ad2944e
- `vivado/local_run/analyze_local.py` 4421d703a0627bb5
- `vivado/local_run/run_vivado.tcl` d73f0797cecf6843

Outputs: listed with SHA-256 in `study.json`.
