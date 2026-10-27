# S4: idle-time mitigation (input toggling, keep-alive)

| | |
|---|---|
| Study | S4 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-25T13:24:59+00:00 to 2026-10-25T17:30:30+00:00 |
| Original code commit(s) | `56f2c25d0f` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (12 commits), Claude Fable 5.1 (1 commits) |
| Status | complete |

**Question.** an idle design returns to the static bound (C9). Can a designer avoid it? Known methods: input-vector control in standby (Wu & Marculescu, DATE 2011, refs. 15-16), duty-cycle balancing (Khaleghi et al., FPL 2016 / TVLSI 2019), FPGA lifetime countermeasures (Srinivasan et al., TDSC 2008).

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261025T132459Z_activity_mit_a35t | 2026-10-25T13:24:59+00:00 | 2026-10-25T14:55:51+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T132459Z_activity_mit_a35t.json |
| 20261025T145557Z_activity_mit_zu3eg | 2026-10-25T14:55:57+00:00 | 2026-10-25T17:30:30+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T145557Z_activity_mit_zu3eg.json |

## Question, method and results (as documented at the time)
From `docs/STUDY_PLAN_2026-10-24.md`, section 'S4 Idle-time':

* Question: an idle design returns to the static bound (C9). Can a designer avoid it? Known
  methods: input-vector control in standby (Wu & Marculescu, DATE 2011, refs. 15-16), duty-cycle
  balancing (Khaleghi et al., FPL 2016 / TVLSI 2019), FPGA lifetime countermeasures (Srinivasan et
  al., TDSC 2008).
* Method: workloads `idle_toggle` (the bus master keeps writing LFSR data into the input
  registers without starting an operation) and `idle_keepalive` (one dummy operation every N
  cycles, N from 2^6..2^10), same netlist; aged margin with S2 weights.
* Output: how much of the idle penalty each method recovers; cost in activity (HCI, power from S8).
From `docs/STUDY_PLAN_2026-10-24.md`, section 'Results of plan run':

* S4 (`mitigate`; 20261025T132459Z / 20261025T145557Z): idle_toggle (LFSR data into the input registers,
  no start) recovers 0 % (path-net static share 0.99-1.00): the worst paths are inside the cores and
  are not reached by input toggling. Keep-alive every 64 idle cycles: aes 62 % (28 nm) / 48 % (16 nm),
  sha256 90 %; every 1024 cycles: aes 21 % / 5 %, sha256 87-88 %. The binary-model values of keep1024
  equal those of mix10, and keep64 those of mix50 (same static net set; the continuous Naouss models
  differ), to be checked on the SAIFs.

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_activity.tcl`, `vivado/local_run/analyze_activity.py`, `vivado/local_run/analyze_aged.py` up to the commit that ran (56f2c25d0f). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- docs/STUDY_PLAN_2026-10-24.md: 'S4 Idle-time'
- docs/STUDY_PLAN_2026-10-24.md: 'Results of plan run'

Inputs (SHA-256):

- `docs/STUDY_PLAN_2026-10-24.md` 371fa33433758af3
- `results/manifests/20261025T132459Z_activity_mit_a35t.json` 87d8dda1b9470796
- `results/manifests/20261025T145557Z_activity_mit_zu3eg.json` 567b13f3091a6b41
- `results/studies/20261025T132459Z_activity_mit_a35t/aged_weights.csv` a43e1d48bad91aef
- `results/studies/20261025T145557Z_activity_mit_zu3eg/aged_weights.csv` 2620e578e62dda43
- `vivado/local_run/analyze_activity.py` 5fd8f7231a4cdc42
- `vivado/local_run/analyze_aged.py` 456a67dfca1c1e48
- `vivado/local_run/run_activity.tcl` 2567490fce757c77

Outputs: listed with SHA-256 in `study.json`.
