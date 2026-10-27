# S1: LUT arc over the whole die, pin lock vs router pins (not run)

| | |
|---|---|
| Study | S1 |
| Status | not run (refused at start: tier check; fixed in 6bc0199) |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | no Vivado run |
| Original code commit(s) | - |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (3 commits) |
| Status | not run (refused at start: tier check; fixed in 6bc0199) |

**Question.** Does the 0.30 ns class follow the location or the pin lock?

## Runs
No Vivado run.

## Question, method and results (as documented at the time)
From `docs/STUDY_PLAN_2026-10-24.md`, section 'S1 LUT arc':

* Question: the 0.30 ns 7-series class is a property of the LUT instance (lutctx-1: arc property =
  report in 310/310) but no cell or neighbour property selects it, and identical configurations
  occur in both classes. Every isolated LUT tested (lutarc-1) had LOCK_PINS and sat mid-die.
* Method: `run_lutarc.tcl` tier grid: ~800 LUT6 spread over the die, alternately LOCK_PINS
  I0:A1..I5:A6 and unlocked; arc property, report value, physical pin, input-net ROUTE (UG912).
* Outputs: share of 0.30 ns arcs by lock / X column / clock region; if it appears only unlocked,
  the class follows a router choice -> follow-up on the ROUTE end nodes.

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_lutarc.tcl` up to the commit that ran (HEAD). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- docs/STUDY_PLAN_2026-10-24.md: 'S1 LUT arc'
- docs/STUDY_PLAN_2026-10-24.md: 'Results of plan run'

Inputs (SHA-256):

- `docs/STUDY_PLAN_2026-10-24.md` 371fa33433758af3
- `vivado/local_run/run_lutarc.tcl` 8a18780d264aca85

Outputs: listed with SHA-256 in `study.json`.
