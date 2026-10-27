# S7S8: S7 and S8: vectorless activity and self-heating (Vivado power)

| | |
|---|---|
| Study | S7S8 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-25T21:13:12+00:00 to 2026-10-25T23:28:14+00:00 |
| Original code commit(s) | `56f2c25d0f` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (12 commits), Claude Fable 5.1 (1 commits) |
| Status | complete |

**Question.** a designer without a testbench would use Vivado's vectorless propagation (UG907, "Vectorless Power Analysis"; `set_switching_activity`, `report_switching_activity`). How wrong is the aged margin then?

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261025T211312Z_activity_power_a35t | 2026-10-25T21:13:12+00:00 | 2026-10-25T22:51:00+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T211312Z_activity_power_a35t.json |
| 20261025T212007Z_activity_power_zu3eg | 2026-10-25T21:20:07+00:00 | 2026-10-25T23:28:14+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T212007Z_activity_power_zu3eg.json |

## Question, method and results (as documented at the time)
From `docs/STUDY_PLAN_2026-10-24.md`, section 'S7 Vectorless':

* Question: a designer without a testbench would use Vivado's vectorless propagation (UG907,
  "Vectorless Power Analysis"; `set_switching_activity`, `report_switching_activity`). How wrong is
  the aged margin then?
* Method: on the routed run-6 netlists, defaults and stated input activity; read the propagated
  static probability per path net; compare with the SAIF (also `read_saif -strip_path`, UG835,
  which failed in run 6 without -strip_path).
* Output: per-net SP error, margin with vectorless vs simulated activity.
From `docs/STUDY_PLAN_2026-10-24.md`, section 'S8 Self-heating':

* Question: the margins assume Tj = 100 degC. Vivado's power model gives Tj from power, ambient,
  airflow and heat sink (UG907 "Junction Temperature"; `set_operating_conditions`).
* Method: `report_power` with the SAIF (S7 read_saif fix) and vectorless, for the 11 designs and
  the activity designs, ambient 25/50/85 degC, default board and heat sink.
* Output: Tj - Tambient per design; whether self-heating changes the 20-year margin (through the
  temperature term of the drift model).
From `docs/STUDY_PLAN_2026-10-24.md`, section 'Results of plan run':

* S8 (`power`; 20261025T211312Z / 20261025T212007Z): Vivado Tj - ambient (default board, heat sink,
  airflow) 0.4-1.0 degC (xc7a35t, 0.08-0.21 W) and 0.6-1.7 degC (xczu3eg, 0.23-0.61 W) at 25/50/85 degC
  ambient. Self-heating of these designs does not change the 100 degC assumption.

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_activity.tcl`, `vivado/local_run/analyze_activity.py`, `vivado/local_run/analyze_aged.py`, `vivado/local_run/analyze_power.py` up to the commit that ran (56f2c25d0f). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- docs/STUDY_PLAN_2026-10-24.md: 'S7 Vectorless'
- docs/STUDY_PLAN_2026-10-24.md: 'S8 Self-heating'
- docs/STUDY_PLAN_2026-10-24.md: 'Results of plan run'

Inputs (SHA-256):

- `docs/STUDY_PLAN_2026-10-24.md` 371fa33433758af3
- `results/manifests/20261025T211312Z_activity_power_a35t.json` a293009268d40258
- `results/manifests/20261025T212007Z_activity_power_zu3eg.json` cf770efe4854edf0
- `results/studies/20261025T211312Z_activity_power_a35t/power_table.csv` 6ca440e825ad789c
- `results/studies/20261025T211312Z_activity_power_a35t/vectorless_table.csv` 15123a5322f35574
- `results/studies/20261025T212007Z_activity_power_zu3eg/power_table.csv` 8c0ea58f50497f6a
- `results/studies/20261025T212007Z_activity_power_zu3eg/vectorless_table.csv` 15123a5322f35574
- `vivado/local_run/analyze_activity.py` 5fd8f7231a4cdc42
- `vivado/local_run/analyze_aged.py` 456a67dfca1c1e48
- `vivado/local_run/analyze_power.py` 894b2e71491e9904
- `vivado/local_run/run_activity.tcl` 2567490fce757c77

Outputs: listed with SHA-256 in `study.json`.
