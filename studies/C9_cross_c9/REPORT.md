# C9: Cross-study comparison C9 Workload sensitivity

| | |
|---|---|
| Study | C9 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-22T12:03:31+00:00 to 2026-10-22T13:44:35+00:00 |
| Original code commit(s) | `db668cab45` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (14 commits), Claude Fable 5.1 (1 commits) |
| Status | complete |

**Question.** Named cross-study comparison C9 of the 2026-10 campaign (scripts/cross_study_2026_10.py).

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261022T120331Z_activity_wl_a35t | 2026-10-22T12:03:31+00:00 | 2026-10-22T13:20:46+00:00 | db668cab45 | 2025.2.1 | complete | yes | 20261022T120331Z_activity_wl_a35t.json |
| 20261022T120331Z_activity_wl_zu3eg | 2026-10-22T12:03:31+00:00 | 2026-10-22T13:44:35+00:00 | db668cab45 | 2025.2.1 | complete | yes | 20261022T120331Z_activity_wl_zu3eg.json |

## Question, method and results (as documented at the time)
From `results/cross/2026-10/CROSS_2026-10.md`, section 'C9 Workload sensitivity':

| part | design | static (bound) | random | constant | idle | random vs constant | idle - random | random = C4 study |
|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | 4.15 % | 1.17 % | 0.86 % | 4.15 % | 0.31 pp | 2.98 pp | yes |
| xc7a35tcpg236-1 | picorv32 | 4.14 % | 2.76 % | 2.86 % | 4.14 % | 0.1 pp | 1.38 pp | yes |
| xc7a35tcpg236-1 | sha256 | 4.82 % | 0.48 % | 0.48 % | 4.82 % | 0.0 pp | 4.33 pp | yes |
| xczu3eg-sbva484-1-i | aes | 1.23 % | 0.27 % | 0.43 % | 1.23 % | 0.16 pp | 0.96 pp | yes |
| xczu3eg-sbva484-1-i | picorv32 | 1.17 % | 0.23 % | 0.23 % | 0.6 % | 0.0 pp | 0.37 pp | yes |
| xczu3eg-sbva484-1-i | sha256 | 1.59 % | 0.16 % | 0.16 % | 1.59 % | 0.0 pp | 1.43 pp | yes |

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_activity.tcl`, `vivado/local_run/analyze_activity.py`, `vivado/local_run/analyze_aged.py`, `scripts/cross_study_2026_10.py` up to the commit that ran (db668cab45). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- results/cross/2026-10/CROSS_2026-10.md: 'C9 Workload sensitivity'

Inputs (SHA-256):

- `results/cross/2026-10/C9_workload.csv` 7a8f04a71b82eba6
- `results/cross/2026-10/CROSS_2026-10.md` 971b1f269e0d6fd0
- `results/manifests/20261022T120331Z_activity_wl_a35t.json` e5006f6de58fb9fc
- `results/manifests/20261022T120331Z_activity_wl_zu3eg.json` 223457fe2e724880
- `scripts/cross_study_2026_10.py` 8262dc8a22820a73
- `vivado/local_run/analyze_activity.py` 5fd8f7231a4cdc42
- `vivado/local_run/analyze_aged.py` 456a67dfca1c1e48
- `vivado/local_run/run_activity.tcl` 2567490fce757c77

Outputs: listed with SHA-256 in `study.json`.
