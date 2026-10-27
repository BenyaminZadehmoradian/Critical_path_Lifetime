# RUN1: Run 1: first static-timing estimate of f_RO and f_path (superseded)

| | |
|---|---|
| Study | RUN1 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:15+00:00 |
| Finished (UTC) | 2026-10-27T11:08:15+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-16T08:43:41+00:00 to 2026-10-16T08:43:41+00:00 |
| Original code commit(s) | `b1f98209eb` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (1 commits) |
| Status | complete |

**Question.** What routing shares f_RO (ring oscillators) and f_path (design paths) does Vivado give on xc7a35t?

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| run1 | 2026-10-16T08:43:41+00:00 | 2026-10-16T08:43:41+00:00 | b1f98209eb | 2025.2.1 | complete | no | vivado/local_run/results_run1/MANIFEST.json |

## Question, method and results (as documented at the time)
From `vivado/local_run/RUNS.md` (study table):

| run1 | local | `b1f9820` | 2025.2.1 | xc7a35tcpg236-1 | complete | First static-timing estimate of f_RO and f_path (superseded; see NOTE.md) | nothing (superseded, see NOTE.md) |

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_vivado.tcl`, `vivado/local_run/analyze_local.py` up to the commit that ran (b1f98209eb). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- vivado/local_run/RUNS.md: 'table row run1'

Inputs (SHA-256):

- `vivado/local_run/RUNS.md` 6ff2438f4ad2944e
- `vivado/local_run/analyze_local.py` 4421d703a0627bb5
- `vivado/local_run/results_run1/NOTE.md` 3966372245288068
- `vivado/local_run/run_vivado.tcl` d73f0797cecf6843

Outputs: listed with SHA-256 in `study.json`.
