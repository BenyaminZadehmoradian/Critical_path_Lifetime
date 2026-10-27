# S11: aged worst path beyond the 100 reported paths (K = 1000)

| | |
|---|---|
| Study | S11 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-25T17:44:49+00:00 to 2026-10-25T21:12:53+00:00 |
| Original code commit(s) | `56f2c25d0f` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (12 commits), Claude Fable 5.1 (1 commits) |
| Status | complete |

**Question.** the aged analysis uses the 100 worst fresh paths; with activity the aged worst path changed in aes on 28 nm. Could a path ranked 100-2000 become the aged worst?

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261025T174449Z_activity_kpaths_a35t | 2026-10-25T17:44:49+00:00 | 2026-10-25T18:48:27+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T174449Z_activity_kpaths_a35t.json |
| 20261025T184856Z_activity_kpaths_zu3eg | 2026-10-25T18:48:56+00:00 | 2026-10-25T21:12:53+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T184856Z_activity_kpaths_zu3eg.json |

## Question, method and results (as documented at the time)
From `docs/STUDY_PLAN_2026-10-24.md`, section 'S11 Aged worst path':

* Question: the aged analysis uses the 100 worst fresh paths; with activity the aged worst path
  changed in aes on 28 nm. Could a path ranked 100-2000 become the aged worst?
* Method: activity study with reports for 2000 paths (driver parameter K_REPORT).
* Output: rank of the aged worst path; required K.
From `docs/STUDY_PLAN_2026-10-24.md`, section 'Results of plan run':

* S11 (`kpaths`, 1000 paths; 20261025T174449Z / 20261025T184856Z): same aged WNS and margin as with 100
  paths in all 6 design/part cases; the aged worst path is inside the 100 worst fresh paths.

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_activity.tcl`, `vivado/local_run/analyze_activity.py`, `vivado/local_run/analyze_aged.py` up to the commit that ran (56f2c25d0f). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- docs/STUDY_PLAN_2026-10-24.md: 'S11 Aged worst path'
- docs/STUDY_PLAN_2026-10-24.md: 'Results of plan run'

Inputs (SHA-256):

- `docs/STUDY_PLAN_2026-10-24.md` 371fa33433758af3
- `results/manifests/20261025T174449Z_activity_kpaths_a35t.json` 74e8f614f9f4a679
- `results/manifests/20261025T184856Z_activity_kpaths_zu3eg.json` 443052e0596bb05c
- `results/studies/20261025T174449Z_activity_kpaths_a35t/aged_table.csv` 4bf471837dafa24d
- `results/studies/20261025T184856Z_activity_kpaths_zu3eg/aged_table.csv` 5a774d29f6f60af5
- `vivado/local_run/analyze_activity.py` 5fd8f7231a4cdc42
- `vivado/local_run/analyze_aged.py` 456a67dfca1c1e48
- `vivado/local_run/run_activity.tcl` 2567490fce757c77

Outputs: listed with SHA-256 in `study.json`.
