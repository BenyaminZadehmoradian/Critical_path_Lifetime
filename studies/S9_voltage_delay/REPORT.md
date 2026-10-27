# S9: voltage dependence of Vivado's delay model (0.85 V vs 0.72 V)

| | |
|---|---|
| Study | S9 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-26T00:26:40+00:00 to 2026-10-26T02:57:08+00:00 |
| Original code commit(s) | `56f2c25d0f` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (5 commits) |
| Status | complete |

**Question.** the Ulm factor 1.95 (C8) is the slow-corner headroom; its split into process, voltage and temperature is not published. Vivado has delay models at two VCCINT for UltraScale+ L devices: -2LE and -1LI run at VCCINT 0.85 V or 0.72 V (DS925 v1.30 p. 1 for Zynq UltraScale+; DS923 v1.20 p. 1 for Virtex UltraScale+).

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261026T002640Z_lutarc_volt_lut | 2026-10-26T00:26:40+00:00 | 2026-10-26T01:42:43+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261026T002640Z_lutarc_volt_lut.json |
| 20261026T013819Z_ulmro_volt_ulm | 2026-10-26T01:38:19+00:00 | 2026-10-26T02:57:08+00:00 | 56f2c25d0f | 2025.2.1 | complete | plan PLAN_20261025T081610Z: complete | 20261026T013819Z_ulmro_volt_ulm.json |

## Question, method and results (as documented at the time)
From `docs/STUDY_PLAN_2026-10-24.md`, section 'S9 Voltage':

* Question: the Ulm factor 1.95 (C8) is the slow-corner headroom; its split into process, voltage
  and temperature is not published. Vivado has delay models at two VCCINT for UltraScale+
  L devices: -2LE and -1LI run at VCCINT 0.85 V or 0.72 V (DS925 v1.30 p. 1 for Zynq UltraScale+; DS923 v1.20 p. 1 for Virtex UltraScale+).
* Method: same design and constraints on xczu3eg -2LE and -2LV (and -1L 7-series if installed),
  per-arc and per-net delays, path delays.
* Output: Vivado's own delay change per volt; one documented component of the corner headroom.
* Needs: `check_parts.tcl` for the L parts.
From `docs/STUDY_PLAN_2026-10-24.md`, section 'Results of plan run':

* S9 (`volt_lut` 20261026T002640Z, `volt_ulm` 20261026T013819Z): Vivado installs xczu3eg -1/-1L (0.85 V),
  -1LV and -2LV (0.72 V), -2/-2L (0.85 V); xc7a35t -1, -2, -2L, -3. Same-grade delay ratio 0.72 V /
  0.85 V (slow max): Ulm RO period x1.337 (-1) and x1.343 (-2); LUT arc A1 x1.42, A6 x1.5; loop
  nets x1.21. 7-series LUT6 arc: -1 0.124, -2 and -2L 0.105, -3 0.097 ns. -1L and -2L have the same
  delays as -1 and -2. This is Vivado's own voltage sensitivity, one documented component of the
  corner headroom (C8).

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_lutarc.tcl`, `vivado/local_run/run_ulmro.tcl`, `vivado/local_run/analyze_lutarc.py`, `vivado/local_run/analyze_ulmro.py` up to the commit that ran (56f2c25d0f). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- docs/STUDY_PLAN_2026-10-24.md: 'S9 Voltage'
- docs/STUDY_PLAN_2026-10-24.md: 'Results of plan run'

Inputs (SHA-256):

- `docs/STUDY_PLAN_2026-10-24.md` 371fa33433758af3
- `results/manifests/20261026T002640Z_lutarc_volt_lut.json` 992928388b1c9197
- `results/manifests/20261026T013819Z_ulmro_volt_ulm.json` 9040f4b0b6c7cbc1
- `results/studies/20261026T002640Z_lutarc_volt_lut/lutarc_table.csv` e4625d24a23b698f
- `results/studies/20261026T013819Z_ulmro_volt_ulm/ulmro_table.csv` f68daacffaabc087
- `vivado/local_run/analyze_lutarc.py` 2eb3ab7b4765474a
- `vivado/local_run/analyze_ulmro.py` 9c3bdb251c8d3df8
- `vivado/local_run/run_lutarc.tcl` 8a18780d264aca85
- `vivado/local_run/run_ulmro.tcl` 0bb0a32118842df6

Outputs: listed with SHA-256 in `study.json`.
