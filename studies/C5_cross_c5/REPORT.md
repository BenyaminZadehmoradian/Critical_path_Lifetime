# C5: Cross-study comparison C5 Ulm RO

| | |
|---|---|
| Study | C5 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-19T22:30:48+00:00 to 2026-10-20T02:44:41+00:00 |
| Original code commit(s) | `6be4327592` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (1 commits) |
| Status | complete |

**Question.** Named cross-study comparison C5 of the 2026-10 campaign (scripts/cross_study_2026_10.py).

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261019T223048Z_ulmro_ulm_z7020 | 2026-10-19T22:30:48+00:00 | 2026-10-20T01:09:18+00:00 | 6be4327592 | 2025.2.1 | complete | yes | 20261019T223048Z_ulmro_ulm_z7020.json |
| 20261020T010918Z_ulmro_ulm_z7010 | 2026-10-20T01:09:18+00:00 | 2026-10-20T01:40:23+00:00 | 6be4327592 | 2025.2.1 | complete | yes | 20261020T010918Z_ulmro_ulm_z7010.json |
| 20261020T014023Z_ulmro_ulm_a35t | 2026-10-20T01:40:23+00:00 | 2026-10-20T02:44:41+00:00 | 6be4327592 | 2025.2.1 | complete | yes | 20261020T014023Z_ulmro_ulm_a35t.json |

## Question, method and results (as documented at the time)
From `results/cross/2026-10/CROSS_2026-10.md`, section 'C5 Ulm RO':

From 20261020T010918Z_ulmro_ulm_z7010 (SUMMARY_ulmro.md):

- slow_max: measured / Vivado frequency median 1.953 (5-95 % 1.919–1.985); per-site correlation of the relative patterns 0.964; odd/even column ratio measured 1.0511, Vivado 1.0284; Vivado relative SD 1.49 % vs measured 2.56 %
- slow_min: measured / Vivado frequency median 1.596 (5-95 % 1.452–1.622); per-site correlation of the relative patterns -0.615; odd/even column ratio measured 1.0511, Vivado 0.9742; Vivado relative SD 2.59 % vs measured 2.56 %
- fast_max: measured / Vivado frequency median 0.807 (5-95 % 0.792–0.815); per-site correlation of the relative patterns 0.955; odd/even column ratio measured 1.0511, Vivado 1.0380; Vivado relative SD 1.88 % vs measured 2.56 %
- fast_min: measured / Vivado frequency median 0.660 (5-95 % 0.614–0.669); per-site correlation of the relative patterns -0.073; odd/even column ratio measured 1.0511, Vivado 1.0032; Vivado relative SD 2.21 % vs measured 2.56 %

- 20261020T010918Z_ulmro_ulm_z7010: 3 distinct slow-max frequencies over all sites: [239.2, 243.1, 247.3] MHz
- 20261019T223048Z_ulmro_ulm_z7020: 3 distinct slow-max frequencies over all sites: [239.2, 243.1, 247.3] MHz
- 20261020T014023Z_ulmro_ulm_a35t: 3 distinct slow-max frequencies over all sites: [239.2, 243.1, 247.3] MHz

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_ulmro.tcl`, `vivado/local_run/analyze_ulmro.py`, `scripts/cross_study_2026_10.py` up to the commit that ran (6be4327592). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- results/cross/2026-10/CROSS_2026-10.md: 'C5 Ulm RO'

Inputs (SHA-256):

- `results/cross/2026-10/C5_ulm_vivado.csv` dc73e010a2d10801
- `results/cross/2026-10/CROSS_2026-10.md` 971b1f269e0d6fd0
- `results/manifests/20261019T223048Z_ulmro_ulm_z7020.json` a06568a7c03c4568
- `results/manifests/20261020T010918Z_ulmro_ulm_z7010.json` a46ce53734c44688
- `results/manifests/20261020T014023Z_ulmro_ulm_a35t.json` 4c66a23ad64b5b5f
- `scripts/cross_study_2026_10.py` 8262dc8a22820a73
- `vivado/local_run/analyze_ulmro.py` 9c3bdb251c8d3df8
- `vivado/local_run/run_ulmro.tcl` 0bb0a32118842df6

Outputs: listed with SHA-256 in `study.json`.
