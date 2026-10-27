# RUN2: Run 2: second local attempt (failed at start, no data)

| | |
|---|---|
| Study | RUN2 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:15+00:00 |
| Finished (UTC) | 2026-10-27T11:08:15+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-16T08:44:11+00:00 to 2026-10-16T08:44:11+00:00 |
| Original code commit(s) | `8e58cf1ebb` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (2 commits) |
| Status | complete |

**Question.** Repeat of run 1 with script v2.

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| run2 | 2026-10-16T08:44:11+00:00 | 2026-10-16T08:44:11+00:00 | 8e58cf1ebb | 2025.2.1 | failed_at_start | no | vivado/local_run/results_run2/MANIFEST.json |

## Question, method and results (as documented at the time)
From `vivado/local_run/RUNS.md` (study table):

| run2 | local | `8e58cf1` | 2025.2.1 | xc7a35tcpg236-1 | failed_at_start | Second attempt (script v2); stopped at once with 'No open project', no data | nothing |

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_vivado.tcl` up to the commit that ran (8e58cf1ebb). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- vivado/local_run/RUNS.md: 'table row run2'

Inputs (SHA-256):

- `vivado/local_run/RUNS.md` 6ff2438f4ad2944e
- `vivado/local_run/run_vivado.tcl` d73f0797cecf6843

Outputs: listed with SHA-256 in `study.json`.
