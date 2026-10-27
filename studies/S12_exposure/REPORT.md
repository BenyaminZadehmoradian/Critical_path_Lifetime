# S12: exposure to elements no source characterises (CARRY, DSP, BRAM)

| | |
|---|---|
| Study | S12 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | no Vivado run |
| Original code commit(s) | - |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (1 commits) |
| Status | complete |

**Question.** carry chains (CARRY4/CARRY8), DSP and BRAM paths age by no published model.

## Runs
No Vivado run.

## Question, method and results (as documented at the time)
From `docs/STUDY_PLAN_2026-10-24.md`, section 'S12 Exposure':

* Question: carry chains (CARRY4/CARRY8), DSP and BRAM paths age by no published model.
* Method: share of the aged worst-path delay in these elements over all impl studies (11 designs,
  two nodes).
* Output: exposure table; the margin's sensitivity if these elements aged like LUTs or not at all.
From `docs/STUDY_PLAN_2026-10-24.md`, section 'S2 first result':

| model | aes | picorv32 | sha256 |
|---|---|---|---|
| static (upper bound) | 4.15 | 4.14 | 4.82 |
| wp224 (0.1) | 1.17 | 2.76 | 0.48 |
| sobas (1/3) | 1.86 | 3.12 | 1.61 |
| naouss_worst | 2.69 | 3.03 | 1.73 |
| naouss_mean | 3.79 | 3.84 | 4.25 |

The activity reduction depends strongly on the weight: with WP224 it is 33-90 %, with the
two measured FPGA sources 25-67 % (sobas, naouss_worst) and 7-12 % (naouss_mean). The paper must
give this band, not the single WP224 value. S12 on run 6: sha256 has 15.7 % CARRY share; its
margin drops from 4.81 % to 3.33 % if carry elements did not age at all.

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`scripts/exposure_elements.py` up to the commit that ran (HEAD). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- docs/STUDY_PLAN_2026-10-24.md: 'S12 Exposure'
- docs/STUDY_PLAN_2026-10-24.md: 'S2 first result'

Inputs (SHA-256):

- `docs/STUDY_PLAN_2026-10-24.md` 371fa33433758af3
- `results/cross/2026-10/S12_exposure.csv` 6b1b791c432b0a5d
- `scripts/exposure_elements.py` 5bf93a4309e9b105

Outputs: listed with SHA-256 in `study.json`.
