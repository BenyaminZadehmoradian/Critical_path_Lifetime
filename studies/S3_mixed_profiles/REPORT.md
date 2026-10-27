# S3: mixed active/idle profiles, simulated

| | |
|---|---|
| Study | S3 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-25T11:29:29+00:00 to 2026-10-25T15:25:56+00:00 |
| Original code commit(s) | `56f2c25d0f` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (12 commits), Claude Fable 5.1 (1 commits) |
| Status | complete |

**Question.** C9 has only pure profiles (always working, always idle). A real device alternates. A workload that works a fraction f of the time and idles otherwise can be simulated directly, so the time-averaged static probability of every net comes from xsim, not from an assumed rule.

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261025T112929Z_activity_mix_a35t | 2026-10-25T11:29:29+00:00 | 2026-10-25T13:08:26+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T112929Z_activity_mix_a35t.json |
| 20261025T130833Z_activity_mix_zu3eg | 2026-10-25T13:08:33+00:00 | 2026-10-25T15:25:56+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T130833Z_activity_mix_zu3eg.json |

## Question, method and results (as documented at the time)
From `docs/STUDY_PLAN_2026-10-24.md`, section 'S3 Mixed':

* Question: C9 has only pure profiles (always working, always idle). A real device alternates.
  A workload that works a fraction f of the time and idles otherwise can be simulated directly,
  so the time-averaged static probability of every net comes from xsim, not from an assumed rule.
* Method: tier `mix` of `run_activity.tcl`: testbench generic ACTIVE_PERCENT in {10, 50, 90}
  (bursts of operations followed by idle within the 200 us window), same netlist; analysis with
  every weight model of S2.
* Limit: alternation at the microsecond scale; recovery over hours/days between phases is not in
  any simulation (no source for 28 nm) and stays stated.
From `docs/STUDY_PLAN_2026-10-24.md`, section 'Results of plan run':

* S3 (`mix`; 20261025T112929Z / 20261025T130833Z): removed share (wp224) for 10/50/90 % active:
  aes 28 nm 21/62/72 %, 16 nm 5/48/57 %; sha256 87/90/90 % (28 nm), 88/90/90 % (16 nm). sha256 needs
  only 10 % activity to leave the quasi-static band on its path nets, aes needs most of the time.
  With naouss_mean the activity effect is small throughout (aes 28 nm 3.78-3.79 % vs 4.15 % static).

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_activity.tcl`, `vivado/local_run/analyze_activity.py`, `vivado/local_run/analyze_aged.py` up to the commit that ran (56f2c25d0f). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- docs/STUDY_PLAN_2026-10-24.md: 'S3 Mixed'
- docs/STUDY_PLAN_2026-10-24.md: 'Results of plan run'

Inputs (SHA-256):

- `docs/STUDY_PLAN_2026-10-24.md` 371fa33433758af3
- `results/manifests/20261025T112929Z_activity_mix_a35t.json` 1c46e03896291ea7
- `results/manifests/20261025T130833Z_activity_mix_zu3eg.json` 9498550cec3efe84
- `results/studies/20261025T112929Z_activity_mix_a35t/aged_weights.csv` b23a7813ae6a5298
- `results/studies/20261025T130833Z_activity_mix_zu3eg/aged_weights.csv` 397019a0452c8e6e
- `vivado/local_run/analyze_activity.py` 5fd8f7231a4cdc42
- `vivado/local_run/analyze_aged.py` 456a67dfca1c1e48
- `vivado/local_run/run_activity.tcl` 2567490fce757c77

Outputs: listed with SHA-256 in `study.json`.
