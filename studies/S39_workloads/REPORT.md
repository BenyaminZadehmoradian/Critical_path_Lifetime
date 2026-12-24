# S39: Dhrystone, idle, net aliases and timing-simulated activity on the deep path lists

| | |
|---|---|
| Study | S39 (run 1) |
| Status | complete |
| Started (UTC) | 2026-12-24T16:34:36+00:00 |
| Finished (UTC) | 2026-12-24T16:36:09+00:00 |
| Implemented by | claude-opus-5-6 (configured session model; Claude Code, Anthropic) |
| Code commit | `35059cd00e` |
| Command | `python3 scripts/s39_workloads.py <runs>` |
| Python / numpy | 3.13.18 / 2.5.3 |

**Question.** How far do the margins move with a real program instead of the synthetic workload, for two further designs at idle, when RAM pin nets get their simulated activity, and when glitches are simulated?

## Medians over the seven implementations

| part | design | activity | implementations | median_margin_pct | min_pct | max_pct | median_bound_pct | smallest_matched_share |
|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | picorv32 | random_direct | 7 | 4.216 | 3.042 | 4.393 | 4.793 | 0.9638 |
| xc7a35tcpg236-1 | picorv32 | random | 7 | 4.216 | 3.042 | 4.393 | 4.793 | 1.0 |
| xc7a35tcpg236-1 | picorv32 | dhrystone | 7 | 4.247 | 3.033 | 4.587 | 4.793 | 1.0 |
| xc7a35tcpg236-1 | serv | random | 7 | 3.658 | 3.459 | 3.848 | 4.308 | 1.0 |
| xc7a35tcpg236-1 | serv | idle | 7 | 3.78 | 3.611 | 4.011 | 4.308 | 1.0 |
| xc7a35tcpg236-1 | xgmii_tx | random | 7 | 3.144 | 2.969 | 3.389 | 4.437 | 1.0 |
| xc7a35tcpg236-1 | xgmii_tx | idle | 7 | 3.848 | 3.696 | 4.23 | 4.437 | 1.0 |
| xczu3eg-sbva484-1-i | picorv32 | random_direct | 7 | 1.882 | 1.117 | 2.42 | 2.823 | 0.9497 |
| xczu3eg-sbva484-1-i | picorv32 | random | 7 | 1.882 | 1.117 | 2.42 | 2.823 | 1.0 |
| xczu3eg-sbva484-1-i | picorv32 | dhrystone | 7 | 1.664 | 1.116 | 2.318 | 2.823 | 1.0 |
| xczu3eg-sbva484-1-i | serv | random | 7 | 1.674 | 1.477 | 2.038 | 2.844 | 1.0 |
| xczu3eg-sbva484-1-i | serv | idle | 7 | 2.707 | 2.532 | 2.86 | 2.844 | 1.0 |
| xczu3eg-sbva484-1-i | xgmii_tx | random | 7 | 1.715 | 0.885 | 2.321 | 2.649 | 1.0 |
| xczu3eg-sbva484-1-i | xgmii_tx | idle | 7 | 2.371 | 2.265 | 2.819 | 2.649 | 1.0 |

Margins: (WNS - aged WNS) / critical delay in %, all listed paths aged. random_direct: names matched as in S29 / S35.

## picorv32: net aliases (V7) and Dhrystone (V12)

| part | impl | random_direct_pct | random_pct | dhrystone_pct | alias_effect_pp | dhrystone_minus_random_pp |
|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | Default | 4.375 | 4.375 | 4.507 | 0.0 | 0.132 |
| xc7a35tcpg236-1 | Explore | 4.216 | 4.216 | 4.247 | 0.0 | 0.031 |
| xc7a35tcpg236-1 | ExtraTimingOpt | 4.053 | 4.053 | 4.244 | 0.0 | 0.191 |
| xc7a35tcpg236-1 | ExtraNetDelay_high | 3.042 | 3.042 | 3.033 | 0.0 | -0.009 |
| xc7a35tcpg236-1 | WLDrivenBlockPlacement | 4.135 | 4.135 | 4.133 | 0.0 | -0.002 |
| xc7a35tcpg236-1 | tight | 4.393 | 4.393 | 4.403 | 0.0 | 0.01 |
| xc7a35tcpg236-1 | tightb | 4.386 | 4.386 | 4.587 | 0.0 | 0.201 |
| xczu3eg-sbva484-1-i | Default | 1.117 | 1.117 | 1.116 | 0.0 | -0.001 |
| xczu3eg-sbva484-1-i | Explore | 1.117 | 1.117 | 1.116 | 0.0 | -0.001 |
| xczu3eg-sbva484-1-i | ExtraTimingOpt | 2.42 | 2.42 | 1.959 | 0.0 | -0.461 |
| xczu3eg-sbva484-1-i | ExtraNetDelay_high | 2.124 | 2.124 | 2.133 | 0.0 | 0.009 |
| xczu3eg-sbva484-1-i | WLDrivenBlockPlacement | 1.83 | 1.83 | 1.539 | 0.0 | -0.291 |
| xczu3eg-sbva484-1-i | tight | 1.882 | 1.882 | 1.664 | 0.0 | -0.218 |
| xczu3eg-sbva484-1-i | tightb | 2.32 | 2.034 | 2.318 | -0.286 | 0.284 |

## Timing simulation against functional simulation (V10)

| part | design | active_nets_also_active_in_sdf | transitions_sdf_over_functional | margin_functional_pct | margin_sdf_pct | difference_pp | margin_functional_no_F_pct | margin_sdf_no_F_pct | difference_no_F_pp | largest_toggle_rate_on_paths_sdf_Mtps | hci_pct_of_bti | status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | 1.0 | 4.305 | 4.001 | 3.959 | -0.042 | 4.001 | 4.003 | 0.002 | 179.8 | 0.19 | usable |
| xc7a35tcpg236-1 | sha256 | 0.011 | 0.022 | 3.498 | 4.55 | 1.052 | 3.498 | 4.55 | 1.052 | 0.0 | 0.0 | design not running: excluded |
| xc7a35tcpg236-1 | xgmii_tx | 0.999 | 7.673 | 3.107 | 2.676 | -0.431 | 3.132 | 3.13 | -0.002 | 4062.4 | 0.78 | usable |
| xc7a35tcpg236-1 | chacha | 1.0 | 12.232 | 4.293 | 4.017 | -0.276 | 4.293 | 4.293 | 0.0 | 893.2 | 0.39 | usable |
| xc7a35tcpg236-1 | blake2s | 0.998 | 32.972 | 3.638 | 3.132 | -0.506 | 3.638 | 3.638 | 0.0 | 2928.0 | 0.67 | usable |
| xczu3eg-sbva484-1-i | sha256 | 0.011 | 0.022 | 0.916 | 3.132 | 2.216 | 0.916 | 3.132 | 2.216 | 0.0 |  | design not running: excluded |
| xczu3eg-sbva484-1-i | sha512 | 0.01 | 0.015 | 0.963 | 3.138 | 2.175 | 0.963 | 3.138 | 2.175 | 0.0 |  | design not running: excluded |
| xczu3eg-sbva484-1-i | chacha | 1.0 | 9.633 | 1.365 | 1.364 | -0.001 | 1.365 | 1.364 | -0.001 | 1852.1 |  | usable |
| xczu3eg-sbva484-1-i | blake2s | 0.998 | 19.135 | 0.968 | 0.971 | 0.003 | 0.968 | 0.971 | 0.003 | 3855.9 |  | one message |

All nine simulations have no (or one) setup / hold message. A design that does not run has none either: rows where fewer than 90 % of the
functionally active nets toggle are excluded. 'no_F': stress-frequency factor held at its value up to 50 MHz (28 nm only; the factor was
measured at 1.5 V with square waves, not with glitches). HCI in % of the BTI drift (28 nm): Coutet Eq. (115), a trend model fitted below
60 degC, at 100 degC, 1.05 V, 20 years and the largest toggle rate on any net of the listed paths.

## Checks

random_direct, random (serv, xgmii_tx) and functional reproduce S35 within 0.0000 pp. Period of the Dhrystone and SDF runs different from the
period of the paths: 0 cases.

## Provenance

Sources:

- Studies S15, S29, S35; Dhrystone 2.1 from the picorv32 repository (vivado/local_run/tb/dhrystone)

Inputs (SHA-256):

- `docs/review_2026-11-18/TIMING_SIM_STIMULUS.md` 43e1f1dd94cb8308
- `scripts/s15_element_model_v2.py` a160d0ac1c857928
- `scripts/s26_checks_v2.py` 6dd0592d1eb50b8d
- `scripts/s35_nworst_ageing.py` 2096d451a2026381
- `scripts/s39_workloads.py` a310c1a10358b8df
- `studies/S35_nworst_ageing/margins.csv` 4a10e15b46669844
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/deep_luts.csv` a3bbdaafa88c2542
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/deep_paths.csv` 3c5c32fecc9cc681
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_aes.tightb.xc7a35tcpg236-1.txt` cc28b554a5bc2a18
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_blake2s.tightb.xc7a35tcpg236-1.txt` f5c4e3cf6c3b41fb
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_chacha.tightb.xc7a35tcpg236-1.txt` 05340b500d3eee67
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_serv.Default.xc7a35tcpg236-1.txt` a74996d65c5a86da
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_serv.Explore.xc7a35tcpg236-1.txt` 1eb935508cecde61
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_serv.ExtraNetDelay_high.xc7a35tcpg236-1.txt` 39eb2b26b2890440
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_serv.ExtraTimingOpt.xc7a35tcpg236-1.txt` 42da238b8c3b01c5
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_serv.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` c67b020076d4ade2
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_serv.tight.xc7a35tcpg236-1.txt` b5ce921cef165c77
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_serv.tightb.xc7a35tcpg236-1.txt` 6beb52c5f6760c5e
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha256.tightb.xc7a35tcpg236-1.txt` fe47fcaf00c8d307
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_xgmii_tx.Default.xc7a35tcpg236-1.txt` 1441d3d214b229f1
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_xgmii_tx.Explore.xc7a35tcpg236-1.txt` 77a3f8b364e7a08b
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_xgmii_tx.ExtraNetDelay_high.xc7a35tcpg236-1.txt` 2c1b94077ff8f7cb
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_xgmii_tx.ExtraTimingOpt.xc7a35tcpg236-1.txt` d78d60fe300e6d87
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_xgmii_tx.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` 98e36b4acb2f13a6
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_xgmii_tx.tight.xc7a35tcpg236-1.txt` 7d3bdbb4a2cf5a0c
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_xgmii_tx.tightb.xc7a35tcpg236-1.txt` 0a80a526c10f8331
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_aes.tightb.random.xc7a35tcpg236-1/activity.saif` 4706a48e7979928e
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_blake2s.tightb.random.xc7a35tcpg236-1/activity.saif` 125459982cea5976
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_chacha.tightb.random.xc7a35tcpg236-1/activity.saif` 53dc6339db414f3b
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_serv.Default.idle.xc7a35tcpg236-1/activity.saif` e3da4d1783d485ba
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_serv.Default.random.xc7a35tcpg236-1/activity.saif` 42684e882d2cbfb1
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_serv.Explore.idle.xc7a35tcpg236-1/activity.saif` 38e2173c67738410
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_serv.Explore.random.xc7a35tcpg236-1/activity.saif` 45c1707fe5d9721e
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_serv.ExtraNetDelay_high.idle.xc7a35tcpg236-1/activity.saif` bd240466c598dad3
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_serv.ExtraNetDelay_high.random.xc7a35tcpg236-1/activity.saif` 84b2df8cdcd63c1c
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_serv.ExtraTimingOpt.idle.xc7a35tcpg236-1/activity.saif` 6a8360ed8cbcd88b
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_serv.ExtraTimingOpt.random.xc7a35tcpg236-1/activity.saif` 98586a7d5445b436
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_serv.WLDrivenBlockPlacement.idle.xc7a35tcpg236-1/activity.saif` 0d7d879df0860e8a
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_serv.WLDrivenBlockPlacement.random.xc7a35tcpg236-1/activity.saif` 8b08ec37b787fe16
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_serv.tight.idle.xc7a35tcpg236-1/activity.saif` 66598b8449a7183a
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_serv.tight.random.xc7a35tcpg236-1/activity.saif` 098c2b45104aa430
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_serv.tightb.idle.xc7a35tcpg236-1/activity.saif` 23f982a9f0ae5546
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_serv.tightb.random.xc7a35tcpg236-1/activity.saif` 8bb2130543fd86bd
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha256.tightb.random.xc7a35tcpg236-1/activity.saif` eff73c28cdc08402
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_xgmii_tx.Default.idle.xc7a35tcpg236-1/activity.saif` d71c177cbdcdc256
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_xgmii_tx.Default.random.xc7a35tcpg236-1/activity.saif` 6f81ad15f98fc103
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_xgmii_tx.Explore.idle.xc7a35tcpg236-1/activity.saif` 2a418e3b1d92874e
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_xgmii_tx.Explore.random.xc7a35tcpg236-1/activity.saif` f23617dfb6843133
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_xgmii_tx.ExtraNetDelay_high.idle.xc7a35tcpg236-1/activity.saif` b30b025ad47d0b0a
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_xgmii_tx.ExtraNetDelay_high.random.xc7a35tcpg236-1/activity.saif` fbb45754c59c7047
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_xgmii_tx.ExtraTimingOpt.idle.xc7a35tcpg236-1/activity.saif` 0191a8acfe45314c
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_xgmii_tx.ExtraTimingOpt.random.xc7a35tcpg236-1/activity.saif` 30771404f5d5c4b4
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_xgmii_tx.WLDrivenBlockPlacement.idle.xc7a35tcpg236-1/activity.saif` ed45aedfc85c898e
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_xgmii_tx.WLDrivenBlockPlacement.random.xc7a35tcpg236-1/activity.saif` deaed41b421e66e5
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_xgmii_tx.tight.idle.xc7a35tcpg236-1/activity.saif` c7f2d2492b015dbf
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_xgmii_tx.tight.random.xc7a35tcpg236-1/activity.saif` 92d4d53ba4d5e256
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_xgmii_tx.tightb.idle.xc7a35tcpg236-1/activity.saif` 6c1a3db0057c9824
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_xgmii_tx.tightb.random.xc7a35tcpg236-1/activity.saif` 703f22d16e28c1de
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/deep_luts.csv` 84970d68f7c12313
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/deep_paths.csv` adb26015b96ac0ef
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_chacha.tightb.xczu3eg-sbva484-1-i.txt` 3f3f3a2c72b7335b
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_serv.Default.xczu3eg-sbva484-1-i.txt` ff7ca736e37bf6ab
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_serv.Explore.xczu3eg-sbva484-1-i.txt` b67f907e9e6861b9
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_serv.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 5d69762df59223ec
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_serv.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 99c622f5df3cc540
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_serv.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` d0300983be038240
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_serv.tight.xczu3eg-sbva484-1-i.txt` 46eab8e91060d40d
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_serv.tightb.xczu3eg-sbva484-1-i.txt` 3006c2b6f1f5c67c
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha256.tightb.xczu3eg-sbva484-1-i.txt` 57d48e599a12cc01
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha512.tightb.xczu3eg-sbva484-1-i.txt` 73a8a9147cf14854
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_xgmii_tx.Default.xczu3eg-sbva484-1-i.txt` 1aac5dce08e0d872
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_xgmii_tx.Explore.xczu3eg-sbva484-1-i.txt` f9d986ad79df0cf4
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_xgmii_tx.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` b8c01c6e17a0ac38
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_xgmii_tx.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` ea2fc59a782eede4
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_xgmii_tx.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` 6956e29e891542ca
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_xgmii_tx.tight.xczu3eg-sbva484-1-i.txt` 942b823e983c496d
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_xgmii_tx.tightb.xczu3eg-sbva484-1-i.txt` 6233c422393ace5e
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_chacha.tightb.random.xczu3eg-sbva484-1-i/activity.saif` 6b6b872081115d03
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_serv.Default.idle.xczu3eg-sbva484-1-i/activity.saif` 5e1e70033180650e
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_serv.Default.random.xczu3eg-sbva484-1-i/activity.saif` b9251d3d3ad18c7e
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_serv.Explore.idle.xczu3eg-sbva484-1-i/activity.saif` 0458711b1ee635e0
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_serv.Explore.random.xczu3eg-sbva484-1-i/activity.saif` ae83b150bc2ee818
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_serv.ExtraNetDelay_high.idle.xczu3eg-sbva484-1-i/activity.saif` b5218b3230912c80
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_serv.ExtraNetDelay_high.random.xczu3eg-sbva484-1-i/activity.saif` d39b77a4a5b51dc0
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_serv.ExtraTimingOpt.idle.xczu3eg-sbva484-1-i/activity.saif` 456008c9b0410678
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_serv.ExtraTimingOpt.random.xczu3eg-sbva484-1-i/activity.saif` e6b78d1ee4aafb27
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_serv.WLDrivenBlockPlacement.idle.xczu3eg-sbva484-1-i/activity.saif` eaac20487dd734df
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_serv.WLDrivenBlockPlacement.random.xczu3eg-sbva484-1-i/activity.saif` f957e62b31e66b4c
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_serv.tight.idle.xczu3eg-sbva484-1-i/activity.saif` 046cb64825529d65
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_serv.tight.random.xczu3eg-sbva484-1-i/activity.saif` 3346088c4ce30dcb
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_serv.tightb.idle.xczu3eg-sbva484-1-i/activity.saif` 2e448511a10171e0
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_serv.tightb.random.xczu3eg-sbva484-1-i/activity.saif` 4e7e1f973c618048
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha256.tightb.random.xczu3eg-sbva484-1-i/activity.saif` e4c5a34276f70932
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha512.tightb.random.xczu3eg-sbva484-1-i/activity.saif` 1290617eb0ee6480
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_xgmii_tx.Default.idle.xczu3eg-sbva484-1-i/activity.saif` 2b1e3bc5034059e1
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_xgmii_tx.Default.random.xczu3eg-sbva484-1-i/activity.saif` f82e1c15c3adf27a
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_xgmii_tx.Explore.idle.xczu3eg-sbva484-1-i/activity.saif` 7e45ff254c29a65e
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_xgmii_tx.Explore.random.xczu3eg-sbva484-1-i/activity.saif` 1ffcb178e391ae79
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_xgmii_tx.ExtraNetDelay_high.idle.xczu3eg-sbva484-1-i/activity.saif` f2d92d4be7a2c6ef
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_xgmii_tx.ExtraNetDelay_high.random.xczu3eg-sbva484-1-i/activity.saif` 844db7852cc07085
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_xgmii_tx.ExtraTimingOpt.idle.xczu3eg-sbva484-1-i/activity.saif` 4efa7f618e3dfb4c
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_xgmii_tx.ExtraTimingOpt.random.xczu3eg-sbva484-1-i/activity.saif` 583ed9a19fb649ec
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_xgmii_tx.WLDrivenBlockPlacement.idle.xczu3eg-sbva484-1-i/activity.saif` 1543ee72a9a02688
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_xgmii_tx.WLDrivenBlockPlacement.random.xczu3eg-sbva484-1-i/activity.saif` 42164ce9ba8bc3ad
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_xgmii_tx.tight.idle.xczu3eg-sbva484-1-i/activity.saif` 47fbdcc4d0e9f6cb
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_xgmii_tx.tight.random.xczu3eg-sbva484-1-i/activity.saif` cf4de5b68de1e1dc
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_xgmii_tx.tightb.idle.xczu3eg-sbva484-1-i/activity.saif` 2e675c2dc49715be
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_xgmii_tx.tightb.random.xczu3eg-sbva484-1-i/activity.saif` e8bb2dd23ca08716
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/deep_luts.csv` cf2a8dfdb56c912c
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/deep_nets.csv` 7c795dbf3da2b0b2
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/deep_paths.csv` 2533def8e476bbc1
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/reports/deep_nworst_picorv32.Default.xc7a35tcpg236-1.txt` 233d629bcf54250c
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/reports/deep_nworst_picorv32.Explore.xc7a35tcpg236-1.txt` d4199c4184611af1
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/reports/deep_nworst_picorv32.ExtraNetDelay_high.xc7a35tcpg236-1.txt` 1f226db4039ee3f4
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/reports/deep_nworst_picorv32.ExtraTimingOpt.xc7a35tcpg236-1.txt` e66ccf5cb0dd81c8
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/reports/deep_nworst_picorv32.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` afac6ebba36acdec
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/reports/deep_nworst_picorv32.tight.xc7a35tcpg236-1.txt` 36b93850f5adeafb
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/reports/deep_nworst_picorv32.tightb.xc7a35tcpg236-1.txt` c504a177cf181992
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/sim_picorv32.Default.random.xc7a35tcpg236-1/activity.saif` 2d50ce719faf33cf
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/sim_picorv32.Explore.random.xc7a35tcpg236-1/activity.saif` dbe0114c06a551dd
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/sim_picorv32.ExtraNetDelay_high.random.xc7a35tcpg236-1/activity.saif` e13394ed40c1b700
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/sim_picorv32.ExtraTimingOpt.random.xc7a35tcpg236-1/activity.saif` e33ed0f225392c19
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/sim_picorv32.WLDrivenBlockPlacement.random.xc7a35tcpg236-1/activity.saif` 7ae8375d5645113d
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/sim_picorv32.tight.random.xc7a35tcpg236-1/activity.saif` 5c9f78c6ec992797
- `vivado/local_run/runs/20261208T143919Z_activity_deep_picorv32_a35t/sim_picorv32.tightb.random.xc7a35tcpg236-1/activity.saif` 7f747d8c0a01f0c7
- `vivado/local_run/runs/20261208T190448Z_activity_dhry_a35t_fix/design_paths.csv` 81879cc54cc46961
- `vivado/local_run/runs/20261208T190448Z_activity_dhry_a35t_fix/sim_picorv32.Default.dhry.xc7a35tcpg236-1/activity.saif` 0275bce5884c4c59
- `vivado/local_run/runs/20261208T190448Z_activity_dhry_a35t_fix/sim_picorv32.Explore.dhry.xc7a35tcpg236-1/activity.saif` 448e71757d6e8c84
- `vivado/local_run/runs/20261208T190448Z_activity_dhry_a35t_fix/sim_picorv32.ExtraNetDelay_high.dhry.xc7a35tcpg236-1/activity.saif` 8b82e3a0ac0cb956
- `vivado/local_run/runs/20261208T190448Z_activity_dhry_a35t_fix/sim_picorv32.ExtraTimingOpt.dhry.xc7a35tcpg236-1/activity.saif` 27d79782daba6afa
- `vivado/local_run/runs/20261208T190448Z_activity_dhry_a35t_fix/sim_picorv32.WLDrivenBlockPlacement.dhry.xc7a35tcpg236-1/activity.saif` 9d4fbbe2e1ac401d
- `vivado/local_run/runs/20261208T190448Z_activity_dhry_a35t_fix/sim_picorv32.tight.dhry.xc7a35tcpg236-1/activity.saif` 72e5609c9b53b5e5
- `vivado/local_run/runs/20261208T190448Z_activity_dhry_a35t_fix/sim_picorv32.tightb.dhry.xc7a35tcpg236-1/activity.saif` c9ce822de3d96c2b
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/deep_luts.csv` 01c351452c70c6d8
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/deep_nets.csv` 10485a4b35b40aea
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/deep_paths.csv` a3212ab86fa1246f
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_blake2s.tightb.xczu3eg-sbva484-1-i.txt` ebc15ba7b1b42eec
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_picorv32.Default.xczu3eg-sbva484-1-i.txt` 9bb7e012e3b55650
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_picorv32.Explore.xczu3eg-sbva484-1-i.txt` dd71881535065284
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_picorv32.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 8a4fbe432498c611
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_picorv32.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 3614c86b206d834c
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_picorv32.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` 263666871eeca1ac
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_picorv32.tight.xczu3eg-sbva484-1-i.txt` a851327720535765
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_picorv32.tightb.xczu3eg-sbva484-1-i.txt` 724734563aa1b4c4
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_blake2s.tightb.random.xczu3eg-sbva484-1-i/activity.saif` cbd8ff8496f88986
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_picorv32.Default.random.xczu3eg-sbva484-1-i/activity.saif` 7407c06cd0054563
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_picorv32.Explore.random.xczu3eg-sbva484-1-i/activity.saif` a44546b48e109793
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_picorv32.ExtraNetDelay_high.random.xczu3eg-sbva484-1-i/activity.saif` 72e25affad3746bc
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_picorv32.ExtraTimingOpt.random.xczu3eg-sbva484-1-i/activity.saif` e78b9f28d720d922
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_picorv32.WLDrivenBlockPlacement.random.xczu3eg-sbva484-1-i/activity.saif` 1bb2222a579af141
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_picorv32.tight.random.xczu3eg-sbva484-1-i/activity.saif` 20964afd1d55eaae
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_picorv32.tightb.random.xczu3eg-sbva484-1-i/activity.saif` c541101919ad9727
- `vivado/local_run/runs/20261209T221407Z_activity_dhry_zu3eg/design_paths.csv` 6a09ccce0204e29d
- `vivado/local_run/runs/20261209T221407Z_activity_dhry_zu3eg/sim_picorv32.Default.dhry.xczu3eg-sbva484-1-i/activity.saif` 603b6ba26c7b9ec6
- `vivado/local_run/runs/20261209T221407Z_activity_dhry_zu3eg/sim_picorv32.Explore.dhry.xczu3eg-sbva484-1-i/activity.saif` 785f7de9df5ba923
- `vivado/local_run/runs/20261209T221407Z_activity_dhry_zu3eg/sim_picorv32.ExtraNetDelay_high.dhry.xczu3eg-sbva484-1-i/activity.saif` 281e30e4af42910a
- `vivado/local_run/runs/20261209T221407Z_activity_dhry_zu3eg/sim_picorv32.ExtraTimingOpt.dhry.xczu3eg-sbva484-1-i/activity.saif` ef0c4a9a59d19abb
- `vivado/local_run/runs/20261209T221407Z_activity_dhry_zu3eg/sim_picorv32.WLDrivenBlockPlacement.dhry.xczu3eg-sbva484-1-i/activity.saif` be35f454ca6c35d7
- `vivado/local_run/runs/20261209T221407Z_activity_dhry_zu3eg/sim_picorv32.tight.dhry.xczu3eg-sbva484-1-i/activity.saif` bf467af80a39baae
- `vivado/local_run/runs/20261209T221407Z_activity_dhry_zu3eg/sim_picorv32.tightb.dhry.xczu3eg-sbva484-1-i/activity.saif` 2ec8d7687bd2a148
- `vivado/local_run/runs/20261214T100533Z_activity_tightx_infix_a35t/periods.csv` ce8591b47cad5d82
- `vivado/local_run/runs/20261214T100533Z_activity_tightx_infix_a35t/sim_aes.tightb.timing.xc7a35tcpg236-1/activity.saif` 54a5622434211530
- `vivado/local_run/runs/20261214T100533Z_activity_tightx_infix_a35t/sim_blake2s.tightb.timing.xc7a35tcpg236-1/activity.saif` 3d2234b8a146dd38
- `vivado/local_run/runs/20261214T100533Z_activity_tightx_infix_a35t/sim_chacha.tightb.timing.xc7a35tcpg236-1/activity.saif` b9010636b6fc4873
- `vivado/local_run/runs/20261214T100533Z_activity_tightx_infix_a35t/sim_sha256.tightb.timing.xc7a35tcpg236-1/activity.saif` 88e94c4c11bebef1
- `vivado/local_run/runs/20261214T100533Z_activity_tightx_infix_a35t/sim_xgmii_tx.tightb.timing.xc7a35tcpg236-1/activity.saif` 3615d88179e7a878
- `vivado/local_run/runs/20261214T131905Z_activity_tightx_infix_zu3eg/periods.csv` 4ef5a97ec29ef7a1
- `vivado/local_run/runs/20261214T131905Z_activity_tightx_infix_zu3eg/sim_blake2s.tightb.timing.xczu3eg-sbva484-1-i/activity.saif` ef70abcc8e89955d
- `vivado/local_run/runs/20261214T131905Z_activity_tightx_infix_zu3eg/sim_chacha.tightb.timing.xczu3eg-sbva484-1-i/activity.saif` 2bde46c8edd390c7
- `vivado/local_run/runs/20261214T131905Z_activity_tightx_infix_zu3eg/sim_sha256.tightb.timing.xczu3eg-sbva484-1-i/activity.saif` c0ca06f27bfd5432
- `vivado/local_run/runs/20261214T131905Z_activity_tightx_infix_zu3eg/sim_sha512.tightb.timing.xczu3eg-sbva484-1-i/activity.saif` 1b72f5dea1079000

Outputs: listed with SHA-256 in `study.json`.
