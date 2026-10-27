# S6: statistical validity of the SAIF (length, seed)

| | |
|---|---|
| Study | S6 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-25T08:16:18+00:00 to 2026-10-25T21:19:56+00:00 |
| Original code commit(s) | `56f2c25d0f` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (12 commits), Claude Fable 5.1 (1 commits) |
| Status | complete |

**Question.** is 200 us enough, and how much does the LFSR seed move the margin?

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261025T081618Z_activity_simlen_a35t | 2026-10-25T08:16:18+00:00 | 2026-10-25T09:58:58+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T081618Z_activity_simlen_a35t.json |
| 20261025T081618Z_activity_simlen_zu3eg | 2026-10-25T08:16:18+00:00 | 2026-10-25T10:58:31+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T081618Z_activity_simlen_zu3eg.json |
| 20261025T152603Z_activity_seeds_a35t | 2026-10-25T15:26:03+00:00 | 2026-10-25T17:44:41+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T152603Z_activity_seeds_a35t.json |
| 20261025T173038Z_activity_seeds_zu3eg | 2026-10-25T17:30:38+00:00 | 2026-10-25T21:19:56+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T173038Z_activity_seeds_zu3eg.json |

## Question, method and results (as documented at the time)
From `docs/STUDY_PLAN_2026-10-24.md`, section 'S6 Statistical':

* Question: is 200 us enough, and how much does the LFSR seed move the margin?
* Method: tier `simlen` (same netlist, 50/100/200/400/800 us) and tier `seeds` (five LFSR seeds,
  generic SEED) for aes, sha256, picorv32 (firmware has no seed: simlen only).
* Output: convergence of the path-net static probabilities and of the margin; seed spread as the
  statistical error of the activity margin.
From `docs/STUDY_PLAN_2026-10-24.md`, section 'Results of plan run':

* S6 length (`simlen`, 50/100/200/400/800 us; 20261025T081618Z_activity_simlen_*): margins identical to
  0.01 pp at every length for static/wp224/sobas; naouss_worst moves at most 0.07 pp (sha256 28 nm
  1.75 -> 1.68 %). 50 us is already converged.

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_activity.tcl`, `vivado/local_run/analyze_activity.py`, `vivado/local_run/analyze_aged.py` up to the commit that ran (56f2c25d0f). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- docs/STUDY_PLAN_2026-10-24.md: 'S6 Statistical'
- docs/STUDY_PLAN_2026-10-24.md: 'Results of plan run'

Inputs (SHA-256):

- `docs/STUDY_PLAN_2026-10-24.md` 371fa33433758af3
- `results/manifests/20261025T081618Z_activity_simlen_a35t.json` 42fdf42296569c08
- `results/manifests/20261025T081618Z_activity_simlen_zu3eg.json` 2e7f55cc6cc09a29
- `results/manifests/20261025T152603Z_activity_seeds_a35t.json` a90aeb83931e35bf
- `results/manifests/20261025T173038Z_activity_seeds_zu3eg.json` 519dba955e4d664b
- `results/studies/20261025T081618Z_activity_simlen_a35t/aged_weights.csv` 91cf5c7cfe066294
- `results/studies/20261025T081618Z_activity_simlen_zu3eg/aged_weights.csv` 360b7576ec0bcdd7
- `results/studies/20261025T152603Z_activity_seeds_a35t/aged_weights.csv` caf0216d7e63ceb3
- `results/studies/20261025T173038Z_activity_seeds_zu3eg/aged_weights.csv` f96ef6f0831c6a31
- `vivado/local_run/analyze_activity.py` 5fd8f7231a4cdc42
- `vivado/local_run/analyze_aged.py` 456a67dfca1c1e48
- `vivado/local_run/run_activity.tcl` 2567490fce757c77

Outputs: listed with SHA-256 in `study.json`.
