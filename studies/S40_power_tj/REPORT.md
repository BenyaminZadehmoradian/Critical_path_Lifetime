# S40: Junction temperature rise of the eight designs at their shortest period

| | |
|---|---|
| Study | S40 (run 1) |
| Status | complete |
| Started (UTC) | 2026-12-24T16:36:10+00:00 |
| Finished (UTC) | 2026-12-24T16:36:10+00:00 |
| Implemented by | claude-opus-5-6 (configured session model; Claude Code, Anthropic) |
| Code commit | `35059cd00e` |
| Command | `python3 scripts/s40_power_tj.py <20261122T032450Z_activity_tightx_a35t> <20261208T181946Z_activity_tightx_picorv32_a35t> <20261209T070612Z_activity_tightx_zu3eg>` |
| Python / numpy | 3.13.18 / 2.5.3 |

**Question.** Does self-heating at the shortest period change the assumed 100 degC junction temperature or the margin?

## Rise of Tj above ambient (activity from the SAIF, eight designs, random and idle)

| part | ambient_C | cases | min_rise_C | max_rise_C | largest_in | largest_dynamic_W | largest_total_W |
|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | 25 | 16 | 0.4 | 0.7 | xgmii_tx random | 0.081 | 0.15 |
| xc7a35tcpg236-1 | 50 | 16 | 0.4 | 0.8 | xgmii_tx random | 0.081 | 0.169 |
| xc7a35tcpg236-1 | 85 | 16 | 0.9 | 1.3 | xgmii_tx random | 0.081 | 0.26 |
| xczu3eg-sbva484-1-i | 25 | 16 | 0.6 | 1.1 | xgmii_tx random | 0.185 | 0.407 |
| xczu3eg-sbva484-1-i | 50 | 16 | 0.8 | 1.3 | xgmii_tx random | 0.185 | 0.474 |
| xczu3eg-sbva484-1-i | 85 | 16 | 1.6 | 2.1 | xgmii_tx random | 0.185 | 0.766 |

## Worth in drift (relative; the margin is proportional to the drift)

| part | drift_20y_100C_pct | drift_change_per_degC_pct | largest_rise_C | drift_change_if_Tj_is_100_plus_rise_pct | drift_change_at_Tj_85C_pct |
|---|---|---|---|---|---|
| xc7a35tcpg236-1 | 3.23 | 0.74 | 1.3 | 1.0 | -10.9 |
| xczu3eg-sbva484-1-i | 1.136 | 2.31 | 2.1 | 4.9 | -30.1 |

A design at an ambient of 100 degC minus its rise sits at the assumed Tj. The last column shows a junction at 85 degC.
Vectorless dynamic power against SAIF at 85 degC: factor 0.23-23.12.

## Limits

One design alone in the device, core power of small designs (at most 0.77 W); Vivado's default board and cooling. A full device or other logic in the same package
heats these paths as well: Tj must come from the report_power of the complete design.

## Provenance

Sources:

- AMD UG907 (report_power, junction temperature); study S8 (two-pass periods); Coutet 2020 Eq. (103); Sobas thesis

Inputs (SHA-256):

- `params/coutet2020_artix7_28nm.yaml` 2694720e58ad4fe3
- `params/sobas2023_zynqusp_16nm.yaml` 8b2ed16c67564e18
- `scripts/s40_power_tj.py` 770e0e07a979206b
- `vivado/local_run/runs/20261122T032450Z_activity_tightx_a35t/periods.csv` ce8591b47cad5d82
- `vivado/local_run/runs/20261122T032450Z_activity_tightx_a35t/power.csv` 787b3ff9832b5e6e
- `vivado/local_run/runs/20261208T181946Z_activity_tightx_picorv32_a35t/periods.csv` cf35a2c457ec37b5
- `vivado/local_run/runs/20261208T181946Z_activity_tightx_picorv32_a35t/power.csv` 0ef2a82179c2f82b
- `vivado/local_run/runs/20261209T070612Z_activity_tightx_zu3eg/periods.csv` 4ef5a97ec29ef7a1
- `vivado/local_run/runs/20261209T070612Z_activity_tightx_zu3eg/power.csv` ee467bad74789597

Outputs: listed with SHA-256 in `study.json`.
