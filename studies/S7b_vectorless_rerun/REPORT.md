# S7b: Vectorless against simulated activity, re-analysed from the Vivado reports

| | |
|---|---|
| Study | S7b |
| Status | complete |
| Started (UTC) | 2026-10-27T21:21:58+00:00 |
| Finished (UTC) | 2026-10-27T21:22:11+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `c056eb4c66` (uncommitted changes in src/scripts/params) |
| Command | `s7b_vectorless.py 20261025T211312Z_activity_power_a35t 20261025T212007Z_activity_power_zu3eg` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** How far is the static probability that Vivado's vectorless propagation assigns to the critical-path nets from the simulated (SAIF) value, and what does it do to the model-v2 end-of-life margin?

## Method
See the module docstring. Runs: `20261025T211312Z_activity_power_a35t`, `20261025T212007Z_activity_power_zu3eg`.

## Results
Static probability of the path nets (sp_comparison.csv):

| run | design | Vivado mode | path nets (SAIF) | matched | median abs diff | quasi-static, Vivado | quasi-static, SAIF | Vivado sources |
|---|---|---|---|---|---|---|---|---|
| 20261025T211312Z | aes.random | vectorless | 121 | 121 | 0.0547 | 0.4711 | 0.0826 | P:121 |
| 20261025T211312Z | aes.random | saif | 121 | 121 | 0.0 | 0.0826 | 0.0826 | P:19 S:102 |
| 20261025T211312Z | picorv32.random | vectorless | 98 | 98 | 0.1058 | 0.398 | 0.1224 | P:98 |
| 20261025T211312Z | picorv32.random | saif | 98 | 98 | 0.0003 | 0.1224 | 0.1224 | P:50 S:48 |
| 20261025T211312Z | sha256.random | vectorless | 220 | 220 | 0.0336 | 0.1455 | 0.0045 | P:220 |
| 20261025T211312Z | sha256.random | saif | 220 | 220 | 0.0023 | 0.0045 | 0.0045 | P:129 S:91 |
| 20261025T212007Z | aes.random | vectorless | 124 | 124 | 0.1738 | 0.9919 | 0.0565 | P:124 |
| 20261025T212007Z | aes.random | saif | 124 | 124 | 0.0 | 0.0645 | 0.0565 | P:34 S:90 |
| 20261025T212007Z | picorv32.random | vectorless | 96 | 96 | 0.0967 | 0.2396 | 0.4583 | P:97 |
| 20261025T212007Z | picorv32.random | saif | 96 | 96 | 0.0 | 0.4375 | 0.4583 | P:37 S:60 |
| 20261025T212007Z | sha256.random | vectorless | 202 | 202 | 0.4858 | 1.0 | 0.0099 | P:202 |
| 20261025T212007Z | sha256.random | saif | 202 | 202 | 0.0004 | 0.0099 | 0.0099 | P:107 S:95 |

End-of-life margin, model v2, 20 y at 100 degC (margins.csv, % of the period):

| run | design | part | v2 bound | v2 activity, SAIF | v2 activity, vectorless | nets substituted | path nets |
|---|---|---|---|---|---|---|---|
| 20261025T211312Z | aes.random | xc7a35tcpg236-1 | 4.229 | 3.489 | 3.82 | 121 | 121 |
| 20261025T211312Z | picorv32.random | xc7a35tcpg236-1 | 4.227 | 3.69 | 3.916 | 98 | 98 |
| 20261025T211312Z | sha256.random | xc7a35tcpg236-1 | 4.912 | 3.46 | 4.165 | 220 | 220 |
| 20261025T212007Z | aes.random | xczu3eg-sbva484-1-i | 2.138 | 1.074 | 2.046 | 124 | 124 |
| 20261025T212007Z | picorv32.random | xczu3eg-sbva484-1-i | 2.028 | 0.839 | 0.878 | 96 | 96 |
| 20261025T212007Z | sha256.random | xczu3eg-sbva484-1-i | 2.777 | 0.787 | 2.764 | 202 | 202 |

## Findings
1. With read_saif, Vivado reproduces the SAIF parse on the matched nets (median |difference| at most
   0.0023); the comparison method is therefore sound.
2. Vectorless propagation puts 0.15-1.00 of the matched path nets in the quasi-static
   band, against 0.00-0.46 with the simulated activity (median |difference| per design
   0.0336-0.4858).
3. Substituting the vectorless values moves the v2 activity-aware margin by +0.039 to +1.977
   percentage points, i.e. 3%-99% of the way from the simulated value to the bound.

## Limitations
- Only the nets that report_switching_activity listed for the K worst paths are substituted; the others keep the
  SAIF value (columns nets substituted / path nets).
- Vectorless results depend on Vivado's default input activity (UG907); no user activity was set.
- Replaces the S7 part of the retroactive record S7S8, whose vectorless_table.csv predates the analyze_power.py fix.

## Provenance

Sources:

- AMD UG907 v2026.1 (vectorless propagation, report_switching_activity source letters S/P/D)
- Study S7S8 (runs 20261025T211312Z_activity_power_a35t, 20261025T212007Z_activity_power_zu3eg); reviewer R9 of 2026-10-28

Inputs (SHA-256):

- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/MANIFEST.json` a293009268d40258
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/arcs.csv` 40962f8a28d4a24e
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/design_paths.csv` 777f8c7f815ec0d1
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/net_activity.csv` c1458f632f02b9e5
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/reports/des_aes.random_Slow.txt` 935ea19c7b3b27de
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/reports/des_picorv32.random_Slow.txt` a7700ec6e3e53208
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/reports/des_sha256.random_Slow.txt` 6ad21de7ce38bd4f
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/reports/swact_aes.random_saif.txt` 2286b203c8e3251e
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/reports/swact_aes.random_vectorless.txt` a7fd9c6cc8aa9a87
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/reports/swact_picorv32.random_saif.txt` 48b4b8e16ba3be82
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/reports/swact_picorv32.random_vectorless.txt` 3f2ed8ddd664a25f
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/reports/swact_sha256.random_saif.txt` d6ddabfb63e1543c
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/reports/swact_sha256.random_vectorless.txt` 7b2f99eced4c53d0
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/sim_aes.random/activity.saif` ef88642176c4357e
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/sim_picorv32.random/activity.saif` 8f6c0828dd4003a6
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/sim_sha256.random/activity.saif` a189e27aa7813028
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/MANIFEST.json` cf770efe4854edf0
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/arcs.csv` ac7d9f9e3c5ae1da
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/design_paths.csv` 7dda0f47e34c4394
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/net_activity.csv` b15c59c1a8b06de9
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/reports/des_aes.random_Slow.txt` 41a352526f873c26
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/reports/des_picorv32.random_Slow.txt` 786a48cbfdd3de0f
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/reports/des_sha256.random_Slow.txt` 9f6e3d790391221b
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/reports/swact_aes.random_saif.txt` 61fa08f75ef244b0
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/reports/swact_aes.random_vectorless.txt` 43447964318092a8
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/reports/swact_picorv32.random_saif.txt` 978c1f2ccdc36953
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/reports/swact_picorv32.random_vectorless.txt` ae9e0dadc3a225e7
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/reports/swact_sha256.random_saif.txt` 28228c6f01d7198d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/reports/swact_sha256.random_vectorless.txt` 2b714174740f1e7a
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/sim_aes.random/activity.saif` 8305f7fc84c8a4db
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/sim_picorv32.random/activity.saif` 597221eef60c1dee
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/sim_sha256.random/activity.saif` 79bf4331969c7e29
- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `scripts/s15_element_model_v2.py` 019bda55dc76a8aa
- `scripts/s7b_vectorless.py` 6f08dffa2ca0f162
- `vivado/local_run/analyze_activity.py` 5fd8f7231a4cdc42
- `vivado/local_run/analyze_power.py` 894b2e71491e9904

Outputs: listed with SHA-256 in `study.json`.
