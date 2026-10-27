# S10: aged hold and clock-network ageing (out of context)

| | |
|---|---|
| Study | S10 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-25T22:51:30+00:00 to 2026-10-26T01:37:54+00:00 |
| Original code commit(s) | `56f2c25d0f` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (12 commits), Claude Fable 5.1 (1 commits) |
| Status | complete |

**Question.** all studies are out-of-context with the clock on a port (skew <= 0.05 ns, setup only). With a real clock tree (BUFG), clock buffers toggle (dynamic stress) while data nodes may be static: asymmetric ageing can change skew and create hold violations (Arasu et al., ISQED 2014; "Clock tree design considerations in the presence of asymmetric transistor aging").

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261025T225130Z_activity_clock_a35t | 2026-10-25T22:51:30+00:00 | 2026-10-26T00:26:13+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T225130Z_activity_clock_a35t.json |
| 20261025T232843Z_activity_clock_zu3eg | 2026-10-25T23:28:43+00:00 | 2026-10-26T01:37:54+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T232843Z_activity_clock_zu3eg.json |

## Question, method and results (as documented at the time)
From `docs/STUDY_PLAN_2026-10-24.md`, section 'S10 Aged hold':

* Question: all studies are out-of-context with the clock on a port (skew <= 0.05 ns, setup only).
  With a real clock tree (BUFG), clock buffers toggle (dynamic stress) while data nodes may be
  static: asymmetric ageing can change skew and create hold violations (Arasu et al., ISQED 2014;
  "Clock tree design considerations in the presence of asymmetric transistor aging").
* Method: in-context wrapper (IBUF + BUFG, I/O registered), implementation, setup and hold paths
  (`get_timing_paths -hold`), aged delays per element with S2 weights, clock path included.
* Output: aged WHS and skew change per design.
From `docs/STUDY_PLAN_2026-10-24.md`, section 'Results of plan run':

* S10 (`clock`; 20261025T225130Z / 20261025T232843Z): HD.CLK_SRC does not produce a routed clock tree
  out of context; the clock path is one estimated 'net (fo=N, unset)'. Clock-tree ageing (skew) can
  therefore not be computed in this flow. Data-path ageing alone increases the hold slack (aes 28 nm
  0.058 -> 0.060-0.077 ns): no ageing-induced hold violation without asymmetric clock ageing.
  -> S10b: in-context wrapper (IBUF+BUFG, registered and serialised I/O to fit the package).

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_activity.tcl`, `vivado/local_run/analyze_activity.py`, `vivado/local_run/analyze_aged.py`, `vivado/local_run/analyze_clock.py` up to the commit that ran (56f2c25d0f). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- docs/STUDY_PLAN_2026-10-24.md: 'S10 Aged hold'
- docs/STUDY_PLAN_2026-10-24.md: 'Results of plan run'

Inputs (SHA-256):

- `docs/STUDY_PLAN_2026-10-24.md` 371fa33433758af3
- `results/manifests/20261025T225130Z_activity_clock_a35t.json` efae4cee3724f2d5
- `results/manifests/20261025T232843Z_activity_clock_zu3eg.json` 5d40f5787adf0286
- `results/studies/20261025T225130Z_activity_clock_a35t/clock_table.csv` f777002b5ea25ce0
- `results/studies/20261025T232843Z_activity_clock_zu3eg/clock_table.csv` 13a423af0b9965f4
- `vivado/local_run/analyze_activity.py` 5fd8f7231a4cdc42
- `vivado/local_run/analyze_aged.py` 456a67dfca1c1e48
- `vivado/local_run/analyze_clock.py` a59cfd2db351fee5
- `vivado/local_run/run_activity.tcl` 2567490fce757c77

Outputs: listed with SHA-256 in `study.json`.
