# S5: activity on sha512, chacha, blake2s

| | |
|---|---|
| Study | S5 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-25T09:59:25+00:00 to 2026-10-25T13:24:51+00:00 |
| Original code commit(s) | `56f2c25d0f` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (12 commits), Claude Fable 5.1 (1 commits) |
| Status | complete |

**Question.** C4/C9/C11 rest on three designs. The secworks cores sha512, chacha and blake2s use the same register interface as aes/sha256 and are already in `designs/`.

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261025T095925Z_activity_act6_a35t | 2026-10-25T09:59:25+00:00 | 2026-10-25T11:29:21+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T095925Z_activity_act6_a35t.json |
| 20261025T105903Z_activity_act6_zu3eg | 2026-10-25T10:59:03+00:00 | 2026-10-25T13:24:51+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261025T105903Z_activity_act6_zu3eg.json |

## Question, method and results (as documented at the time)
From `docs/STUDY_PLAN_2026-10-24.md`, section 'S5 Activity':

* Question: C4/C9/C11 rest on three designs. The secworks cores sha512, chacha and blake2s use the
  same register interface as aes/sha256 and are already in `designs/`.
* Method: extend `tb_bus_activity.v` with their register maps (from the cores' own RTL), tiers
  full and workload on both parts.
* Output: C4/C9 tables with six designs.
From `docs/STUDY_PLAN_2026-10-24.md`, section 'Results of plan run':

* S5 (`act6`; 20261025T095925Z / 20261025T105903Z): sha512, chacha, blake2s. idle = static bound on both
  nodes (28 nm 4.76-5.00 %, 16 nm 1.52-1.55 %); random removes 90 % (wp224); blake2s constant 83 % /
  75 %. With six designs the C9 statement holds: idle returns to the static bound.

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_activity.tcl`, `vivado/local_run/analyze_activity.py`, `vivado/local_run/analyze_aged.py` up to the commit that ran (56f2c25d0f). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- docs/STUDY_PLAN_2026-10-24.md: 'S5 Activity'
- docs/STUDY_PLAN_2026-10-24.md: 'Results of plan run'

Inputs (SHA-256):

- `docs/STUDY_PLAN_2026-10-24.md` 371fa33433758af3
- `results/manifests/20261025T095925Z_activity_act6_a35t.json` 1e14e18d3a3de11d
- `results/manifests/20261025T105903Z_activity_act6_zu3eg.json` 3201e2e9fc000da7
- `results/studies/20261025T095925Z_activity_act6_a35t/aged_weights.csv` a0e4d11d9f905701
- `results/studies/20261025T105903Z_activity_act6_zu3eg/aged_weights.csv` e673f207e692bf52
- `vivado/local_run/analyze_activity.py` 5fd8f7231a4cdc42
- `vivado/local_run/analyze_aged.py` 456a67dfca1c1e48
- `vivado/local_run/run_activity.tcl` 2567490fce757c77

Outputs: listed with SHA-256 in `study.json`.
