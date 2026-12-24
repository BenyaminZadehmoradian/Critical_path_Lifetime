# S41: Element model with the transition edge followed through the path

| | |
|---|---|
| Study | S41 (run 1) |
| Status | complete |
| Started (UTC) | 2026-12-24T16:36:11+00:00 |
| Finished (UTC) | 2026-12-24T16:39:07+00:00 |
| Implemented by | claude-opus-5-6 (configured session model; Claude Code, Anthropic) |
| Code commit | `35059cd00e` |
| Command | `python3 scripts/s41_edge_resolved.py <runs>` |
| Python / numpy | 3.13.18 / 2.5.3 |

**Question.** How much of the margin of model v2 comes from ageing every element with its worse edge, instead of the edge that the transition actually has there?

## Result

| part | case | implementations | median_worst_edge_pct | median_edge_resolved_pct | min_edge_resolved_pct | max_edge_resolved_pct | median_difference_pp | min_difference_pp | max_difference_pp | median_relative_difference_pct |
|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | bound | 56 | 4.79 | 4.771 | 3.724 | 5.039 | -0.008 | -0.172 | -0.001 | -0.2 |
| xc7a35tcpg236-1 | random | 56 | 3.663 | 3.469 | 2.91 | 4.412 | -0.082 | -1.028 | -0.001 | -2.3 |
| xc7a35tcpg236-1 | idle | 14 | 3.782 | 3.646 | 3.291 | 3.922 | -0.154 | -0.494 | -0.001 | -4.0 |
| xczu3eg-sbva484-1-i | bound | 56 | 2.988 | 2.977 | 2.371 | 3.18 | -0.008 | -0.164 | 0.0 | -0.3 |
| xczu3eg-sbva484-1-i | random | 56 | 1.339 | 1.117 | 0.806 | 2.321 | 0.0 | -0.853 | 0.0 | 0.0 |
| xczu3eg-sbva484-1-i | idle | 14 | 2.585 | 2.551 | 1.907 | 2.86 | 0.0 | -0.867 | 0.0 | 0.0 |

Margins: (WNS - aged WNS) / critical delay in %, all listed paths. idle: serv and xgmii_tx only. bound: every element at the duty that is worst
for its edge.

## Per design (medians)

| part | design | case | implementations | median_worst_edge_pct | median_edge_resolved_pct |
|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | bound | 7 | 4.569 | 4.452 |
| xc7a35tcpg236-1 | aes | random | 7 | 3.963 | 3.339 |
| xc7a35tcpg236-1 | blake2s | bound | 7 | 4.794 | 4.792 |
| xc7a35tcpg236-1 | blake2s | random | 7 | 3.69 | 3.623 |
| xc7a35tcpg236-1 | chacha | bound | 7 | 4.971 | 4.962 |
| xc7a35tcpg236-1 | chacha | random | 7 | 4.293 | 4.292 |
| xc7a35tcpg236-1 | picorv32 | bound | 7 | 4.793 | 4.723 |
| xc7a35tcpg236-1 | picorv32 | random | 7 | 4.216 | 3.471 |
| xc7a35tcpg236-1 | serv | bound | 7 | 4.308 | 4.267 |
| xc7a35tcpg236-1 | serv | random | 7 | 3.658 | 3.495 |
| xc7a35tcpg236-1 | serv | idle | 7 | 3.78 | 3.564 |
| xc7a35tcpg236-1 | sha256 | bound | 7 | 4.856 | 4.854 |
| xc7a35tcpg236-1 | sha256 | random | 7 | 3.45 | 3.387 |
| xc7a35tcpg236-1 | sha512 | bound | 7 | 4.925 | 4.923 |
| xc7a35tcpg236-1 | sha512 | random | 7 | 3.558 | 3.475 |
| xc7a35tcpg236-1 | xgmii_tx | bound | 7 | 4.437 | 4.356 |
| xc7a35tcpg236-1 | xgmii_tx | random | 7 | 3.144 | 3.082 |
| xc7a35tcpg236-1 | xgmii_tx | idle | 7 | 3.848 | 3.695 |
| xczu3eg-sbva484-1-i | aes | bound | 7 | 2.773 | 2.715 |
| xczu3eg-sbva484-1-i | aes | random | 7 | 1.476 | 1.087 |
| xczu3eg-sbva484-1-i | blake2s | bound | 7 | 2.99 | 2.99 |
| xczu3eg-sbva484-1-i | blake2s | random | 7 | 1.058 | 1.058 |
| xczu3eg-sbva484-1-i | chacha | bound | 7 | 3.082 | 3.067 |
| xczu3eg-sbva484-1-i | chacha | random | 7 | 1.365 | 1.365 |
| xczu3eg-sbva484-1-i | picorv32 | bound | 7 | 2.823 | 2.823 |
| xczu3eg-sbva484-1-i | picorv32 | random | 7 | 1.882 | 1.567 |
| xczu3eg-sbva484-1-i | serv | bound | 7 | 2.844 | 2.787 |
| xczu3eg-sbva484-1-i | serv | random | 7 | 1.674 | 1.485 |
| xczu3eg-sbva484-1-i | serv | idle | 7 | 2.707 | 2.707 |
| xczu3eg-sbva484-1-i | sha256 | bound | 7 | 3.023 | 3.023 |
| xczu3eg-sbva484-1-i | sha256 | random | 7 | 0.887 | 0.887 |
| xczu3eg-sbva484-1-i | sha512 | bound | 7 | 3.064 | 3.064 |
| xczu3eg-sbva484-1-i | sha512 | random | 7 | 0.923 | 0.923 |
| xczu3eg-sbva484-1-i | xgmii_tx | bound | 7 | 2.649 | 2.572 |
| xczu3eg-sbva484-1-i | xgmii_tx | random | 7 | 1.715 | 1.715 |
| xczu3eg-sbva484-1-i | xgmii_tx | idle | 7 | 2.371 | 2.331 |

## Checks

- worst_edge reproduces S35 within 0.0000 pp (picorv32 random uses the net aliases of S39).
- Edges printed by Vivado against the edge rule of this study: 94134 arcs of the 200 worst paths per implementation with a fixed polarity,
  0 disagreements.

## Limits

- One RO type per node; at 28 nm the per-edge data are at 1.10 V and 115 degC, at 16 nm they are the published model, whose improving edge
  (negative drift) rests on 2,000-4,000 h data.
- The edge of an element is taken at its output net; the stress level is that of the same net.
- Edge data exist for LUT stages with their routing, not for carry, RAM or flip-flop arcs.

## Provenance

Sources:

- Coutet thesis 2020 Fig. 105 (via S13); Sobas & Marc, Microelectron. Reliab. 150 (2023) 115065, Eqs. (7)-(10); studies S15, S34 (equal rise and fall delays), S35, S39; plan item V5

Inputs (SHA-256):

- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `scripts/s15_element_model_v2.py` a160d0ac1c857928
- `scripts/s26_checks_v2.py` 6dd0592d1eb50b8d
- `scripts/s35_nworst_ageing.py` 2096d451a2026381
- `scripts/s39_workloads.py` a310c1a10358b8df
- `scripts/s41_edge_resolved.py` 715aba090f5671c6
- `studies/S13_coutet_dynamic_stress/fig105_edges.csv` 84c3e87aed07b01e
- `studies/S35_nworst_ageing/margins.csv` 4a10e15b46669844
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/deep_luts.csv` a3bbdaafa88c2542
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/deep_paths.csv` 3c5c32fecc9cc681
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_aes.Default.xc7a35tcpg236-1.txt` 9d9795e4349b7fe7
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_aes.Explore.xc7a35tcpg236-1.txt` 43fade710037df83
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_aes.ExtraNetDelay_high.xc7a35tcpg236-1.txt` de21ac60e7727d1f
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_aes.ExtraTimingOpt.xc7a35tcpg236-1.txt` 911bd2014a3dd9b5
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_aes.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` e48e87d14b34ddda
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_aes.tight.xc7a35tcpg236-1.txt` 713c8d1ecd32bb35
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_aes.tightb.xc7a35tcpg236-1.txt` cc28b554a5bc2a18
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_blake2s.Default.xc7a35tcpg236-1.txt` 81b656815edebf71
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_blake2s.Explore.xc7a35tcpg236-1.txt` 096d7b94195bce79
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_blake2s.ExtraNetDelay_high.xc7a35tcpg236-1.txt` 8c8e122ddc847205
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_blake2s.ExtraTimingOpt.xc7a35tcpg236-1.txt` 2b98a252024f52d1
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_blake2s.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` 42a314017da2cc78
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_blake2s.tight.xc7a35tcpg236-1.txt` 94eac86df573fbcf
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_blake2s.tightb.xc7a35tcpg236-1.txt` f5c4e3cf6c3b41fb
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_chacha.Default.xc7a35tcpg236-1.txt` f7c4d42ad6a33c6f
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_chacha.Explore.xc7a35tcpg236-1.txt` 03c072e13c7d486e
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_chacha.ExtraNetDelay_high.xc7a35tcpg236-1.txt` f117b14e39872305
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_chacha.ExtraTimingOpt.xc7a35tcpg236-1.txt` 27a3469ca00aa401
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_chacha.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` e1cc8c5ce4789b8c
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_chacha.tight.xc7a35tcpg236-1.txt` 798769453fe9d935
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_chacha.tightb.xc7a35tcpg236-1.txt` 05340b500d3eee67
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_serv.Default.xc7a35tcpg236-1.txt` a74996d65c5a86da
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_serv.Explore.xc7a35tcpg236-1.txt` 1eb935508cecde61
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_serv.ExtraNetDelay_high.xc7a35tcpg236-1.txt` 39eb2b26b2890440
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_serv.ExtraTimingOpt.xc7a35tcpg236-1.txt` 42da238b8c3b01c5
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_serv.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` c67b020076d4ade2
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_serv.tight.xc7a35tcpg236-1.txt` b5ce921cef165c77
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_serv.tightb.xc7a35tcpg236-1.txt` 6beb52c5f6760c5e
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha256.Default.xc7a35tcpg236-1.txt` c313cb2cab44b260
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha256.Explore.xc7a35tcpg236-1.txt` 410ef410f8468cbc
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha256.ExtraNetDelay_high.xc7a35tcpg236-1.txt` 809e2adcbb21541b
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha256.ExtraTimingOpt.xc7a35tcpg236-1.txt` 147f7ac0a3406855
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha256.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` 9ab1b42794479db4
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha256.tight.xc7a35tcpg236-1.txt` 1514aeb2e00b4e26
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha256.tightb.xc7a35tcpg236-1.txt` fe47fcaf00c8d307
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha512.Default.xc7a35tcpg236-1.txt` e41973bb39d28538
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha512.Explore.xc7a35tcpg236-1.txt` 8159e45bad08208b
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha512.ExtraNetDelay_high.xc7a35tcpg236-1.txt` 75d6103fc0bdb9ab
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha512.ExtraTimingOpt.xc7a35tcpg236-1.txt` b36c90a0435ee97b
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha512.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` cc6050409b3e3bc9
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha512.tight.xc7a35tcpg236-1.txt` 05dad4b6a67c64b4
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_sha512.tightb.xc7a35tcpg236-1.txt` a3c1002b0350583f
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_xgmii_tx.Default.xc7a35tcpg236-1.txt` 1441d3d214b229f1
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_xgmii_tx.Explore.xc7a35tcpg236-1.txt` 77a3f8b364e7a08b
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_xgmii_tx.ExtraNetDelay_high.xc7a35tcpg236-1.txt` 2c1b94077ff8f7cb
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_xgmii_tx.ExtraTimingOpt.xc7a35tcpg236-1.txt` d78d60fe300e6d87
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_xgmii_tx.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` 98e36b4acb2f13a6
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_xgmii_tx.tight.xc7a35tcpg236-1.txt` 7d3bdbb4a2cf5a0c
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/reports/deep_nworst_xgmii_tx.tightb.xc7a35tcpg236-1.txt` 0a80a526c10f8331
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_aes.Default.random.xc7a35tcpg236-1/activity.saif` 58de2a4753b7984d
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_aes.Explore.random.xc7a35tcpg236-1/activity.saif` a77638c554b14b71
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_aes.ExtraNetDelay_high.random.xc7a35tcpg236-1/activity.saif` 37b066f0f20b4167
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_aes.ExtraTimingOpt.random.xc7a35tcpg236-1/activity.saif` ca694bcbb16f8af7
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_aes.WLDrivenBlockPlacement.random.xc7a35tcpg236-1/activity.saif` 07f3295ae67dce77
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_aes.tight.random.xc7a35tcpg236-1/activity.saif` 792d32bbd25ff509
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_aes.tightb.random.xc7a35tcpg236-1/activity.saif` 4706a48e7979928e
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_blake2s.Default.random.xc7a35tcpg236-1/activity.saif` 6c68220fc58160dd
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_blake2s.Explore.random.xc7a35tcpg236-1/activity.saif` 8adc3bc43840ceea
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_blake2s.ExtraNetDelay_high.random.xc7a35tcpg236-1/activity.saif` 038aa8212259f10a
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_blake2s.ExtraTimingOpt.random.xc7a35tcpg236-1/activity.saif` b045d15eabc55c53
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_blake2s.WLDrivenBlockPlacement.random.xc7a35tcpg236-1/activity.saif` 036194925424b87e
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_blake2s.tight.random.xc7a35tcpg236-1/activity.saif` 54a7bca561471640
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_blake2s.tightb.random.xc7a35tcpg236-1/activity.saif` 125459982cea5976
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_chacha.Default.random.xc7a35tcpg236-1/activity.saif` bee652b24f22b031
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_chacha.Explore.random.xc7a35tcpg236-1/activity.saif` c92d05fef33419d9
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_chacha.ExtraNetDelay_high.random.xc7a35tcpg236-1/activity.saif` 19387d68c73fa30e
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_chacha.ExtraTimingOpt.random.xc7a35tcpg236-1/activity.saif` 77bf819ba3c095ab
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_chacha.WLDrivenBlockPlacement.random.xc7a35tcpg236-1/activity.saif` 6fe0fc6ea653d3be
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_chacha.tight.random.xc7a35tcpg236-1/activity.saif` bc35bdcfb278c9b5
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
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha256.Default.random.xc7a35tcpg236-1/activity.saif` 72ab3f0dfe2e8935
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha256.Explore.random.xc7a35tcpg236-1/activity.saif` 6b4b9a74d6d71692
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha256.ExtraNetDelay_high.random.xc7a35tcpg236-1/activity.saif` 7431e303596d42b6
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha256.ExtraTimingOpt.random.xc7a35tcpg236-1/activity.saif` 327eeb25d9021b34
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha256.WLDrivenBlockPlacement.random.xc7a35tcpg236-1/activity.saif` 382ece7b7a8fb3f9
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha256.tight.random.xc7a35tcpg236-1/activity.saif` 932cbeafd8ce67bf
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha256.tightb.random.xc7a35tcpg236-1/activity.saif` eff73c28cdc08402
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha512.Default.random.xc7a35tcpg236-1/activity.saif` 14619abcd0454457
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha512.Explore.random.xc7a35tcpg236-1/activity.saif` a0384457476de7e7
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha512.ExtraNetDelay_high.random.xc7a35tcpg236-1/activity.saif` 74cd9052b1a0a541
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha512.ExtraTimingOpt.random.xc7a35tcpg236-1/activity.saif` 9ff6f6c08127234f
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha512.WLDrivenBlockPlacement.random.xc7a35tcpg236-1/activity.saif` 6a438173336b3800
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha512.tight.random.xc7a35tcpg236-1/activity.saif` 2123e1afcc3f9a04
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/sim_sha512.tightb.random.xc7a35tcpg236-1/activity.saif` 09e0dff86f163ac3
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
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_aes.Default.xczu3eg-sbva484-1-i.txt` 793326bf6daf3326
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_aes.Explore.xczu3eg-sbva484-1-i.txt` e37ff1ea9a12df28
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_aes.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 810460e5442afbb8
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_aes.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 82353eccd21c3481
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_aes.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` 557f858b3e0fdbf1
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_aes.tight.xczu3eg-sbva484-1-i.txt` 8c6bbc44f52eb6dd
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_aes.tightb.xczu3eg-sbva484-1-i.txt` 01de2de9b168fe46
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_chacha.Default.xczu3eg-sbva484-1-i.txt` 81d84d3f509d0c51
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_chacha.Explore.xczu3eg-sbva484-1-i.txt` e1088d82f2bbd958
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_chacha.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 7142bd4fba9dee4c
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_chacha.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 88dd81ed54c6af6e
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_chacha.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` e307aaecbbde0ec8
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_chacha.tight.xczu3eg-sbva484-1-i.txt` 3bafe1a02ea99a50
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_chacha.tightb.xczu3eg-sbva484-1-i.txt` 3f3f3a2c72b7335b
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_serv.Default.xczu3eg-sbva484-1-i.txt` ff7ca736e37bf6ab
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_serv.Explore.xczu3eg-sbva484-1-i.txt` b67f907e9e6861b9
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_serv.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 5d69762df59223ec
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_serv.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 99c622f5df3cc540
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_serv.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` d0300983be038240
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_serv.tight.xczu3eg-sbva484-1-i.txt` 46eab8e91060d40d
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_serv.tightb.xczu3eg-sbva484-1-i.txt` 3006c2b6f1f5c67c
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha256.Default.xczu3eg-sbva484-1-i.txt` 944e47ff58dd2011
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha256.Explore.xczu3eg-sbva484-1-i.txt` 04399feae1ae17b7
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha256.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 53c904d3f6200ad1
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha256.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` e9678d2b92fbc6a7
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha256.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` 2c5110319546f220
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha256.tight.xczu3eg-sbva484-1-i.txt` 87235f9077ffbac3
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha256.tightb.xczu3eg-sbva484-1-i.txt` 57d48e599a12cc01
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha512.Default.xczu3eg-sbva484-1-i.txt` a0c40fb9fefd8ae3
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha512.Explore.xczu3eg-sbva484-1-i.txt` ddba9ba7ef779dfd
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha512.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` e0616d5415199d53
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha512.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` f32bcd3039256b77
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha512.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` e482f4e164332e61
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha512.tight.xczu3eg-sbva484-1-i.txt` 919a00172ff379f3
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_sha512.tightb.xczu3eg-sbva484-1-i.txt` 73a8a9147cf14854
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_xgmii_tx.Default.xczu3eg-sbva484-1-i.txt` 1aac5dce08e0d872
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_xgmii_tx.Explore.xczu3eg-sbva484-1-i.txt` f9d986ad79df0cf4
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_xgmii_tx.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` b8c01c6e17a0ac38
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_xgmii_tx.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` ea2fc59a782eede4
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_xgmii_tx.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` 6956e29e891542ca
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_xgmii_tx.tight.xczu3eg-sbva484-1-i.txt` 942b823e983c496d
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/reports/deep_nworst_xgmii_tx.tightb.xczu3eg-sbva484-1-i.txt` 6233c422393ace5e
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_aes.Default.random.xczu3eg-sbva484-1-i/activity.saif` bdd7fe913afb863a
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_aes.Explore.random.xczu3eg-sbva484-1-i/activity.saif` 14af9b7700ab5740
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_aes.ExtraNetDelay_high.random.xczu3eg-sbva484-1-i/activity.saif` 90fd362a346922dd
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_aes.ExtraTimingOpt.random.xczu3eg-sbva484-1-i/activity.saif` c6d30908599871f9
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_aes.WLDrivenBlockPlacement.random.xczu3eg-sbva484-1-i/activity.saif` c08c58e586404c4f
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_aes.tight.random.xczu3eg-sbva484-1-i/activity.saif` fae6f582cd26d486
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_aes.tightb.random.xczu3eg-sbva484-1-i/activity.saif` a04f78f872380d8b
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_chacha.Default.random.xczu3eg-sbva484-1-i/activity.saif` b5fc4b24074e1930
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_chacha.Explore.random.xczu3eg-sbva484-1-i/activity.saif` 52ff5f8b9595f402
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_chacha.ExtraNetDelay_high.random.xczu3eg-sbva484-1-i/activity.saif` 85309f511dd3f188
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_chacha.ExtraTimingOpt.random.xczu3eg-sbva484-1-i/activity.saif` 0c4a8bb627fc38cb
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_chacha.WLDrivenBlockPlacement.random.xczu3eg-sbva484-1-i/activity.saif` 97c1ba40cc1fc9e4
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_chacha.tight.random.xczu3eg-sbva484-1-i/activity.saif` e5ab93c1608565ad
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
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha256.Default.random.xczu3eg-sbva484-1-i/activity.saif` 9a7ecb57381affff
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha256.Explore.random.xczu3eg-sbva484-1-i/activity.saif` 9494148c259f8110
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha256.ExtraNetDelay_high.random.xczu3eg-sbva484-1-i/activity.saif` 69b12ba6bb2b6b03
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha256.ExtraTimingOpt.random.xczu3eg-sbva484-1-i/activity.saif` 154b7d1a39e7960a
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha256.WLDrivenBlockPlacement.random.xczu3eg-sbva484-1-i/activity.saif` 0ad726455d1f7c30
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha256.tight.random.xczu3eg-sbva484-1-i/activity.saif` 7dc397db298b1ee3
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha256.tightb.random.xczu3eg-sbva484-1-i/activity.saif` e4c5a34276f70932
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha512.Default.random.xczu3eg-sbva484-1-i/activity.saif` 81750d57ae936099
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha512.Explore.random.xczu3eg-sbva484-1-i/activity.saif` dc3e7f6b95b47361
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha512.ExtraNetDelay_high.random.xczu3eg-sbva484-1-i/activity.saif` ee8892c36b75750a
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha512.ExtraTimingOpt.random.xczu3eg-sbva484-1-i/activity.saif` dc3b3d3e2b4e13a8
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha512.WLDrivenBlockPlacement.random.xczu3eg-sbva484-1-i/activity.saif` 0b25f828c5adcd11
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/sim_sha512.tight.random.xczu3eg-sbva484-1-i/activity.saif` c8d36ed8e92e9400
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
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/deep_luts.csv` 01c351452c70c6d8
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/deep_nets.csv` 10485a4b35b40aea
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/deep_paths.csv` a3212ab86fa1246f
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_blake2s.Default.xczu3eg-sbva484-1-i.txt` fd80e3aad4db3ad7
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_blake2s.Explore.xczu3eg-sbva484-1-i.txt` ec0694595c398d80
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_blake2s.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 58d7da47a0e8a259
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_blake2s.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 0436eb599fe6cfbc
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_blake2s.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` 7c04fe6f39bbbccf
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_blake2s.tight.xczu3eg-sbva484-1-i.txt` 1af717a50bae843f
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_blake2s.tightb.xczu3eg-sbva484-1-i.txt` ebc15ba7b1b42eec
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_picorv32.Default.xczu3eg-sbva484-1-i.txt` 9bb7e012e3b55650
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_picorv32.Explore.xczu3eg-sbva484-1-i.txt` dd71881535065284
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_picorv32.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 8a4fbe432498c611
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_picorv32.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 3614c86b206d834c
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_picorv32.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` 263666871eeca1ac
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_picorv32.tight.xczu3eg-sbva484-1-i.txt` a851327720535765
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/reports/deep_nworst_picorv32.tightb.xczu3eg-sbva484-1-i.txt` 724734563aa1b4c4
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_blake2s.Default.random.xczu3eg-sbva484-1-i/activity.saif` 1c7a4285d30bdf53
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_blake2s.Explore.random.xczu3eg-sbva484-1-i/activity.saif` 17412543a8597c28
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_blake2s.ExtraNetDelay_high.random.xczu3eg-sbva484-1-i/activity.saif` 426333b5d61bc8ab
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_blake2s.ExtraTimingOpt.random.xczu3eg-sbva484-1-i/activity.saif` e5ca0e9a98f1eb90
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_blake2s.WLDrivenBlockPlacement.random.xczu3eg-sbva484-1-i/activity.saif` 198e0864336e5c8d
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_blake2s.tight.random.xczu3eg-sbva484-1-i/activity.saif` 5ee54929de0a3023
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_blake2s.tightb.random.xczu3eg-sbva484-1-i/activity.saif` cbd8ff8496f88986
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_picorv32.Default.random.xczu3eg-sbva484-1-i/activity.saif` 7407c06cd0054563
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_picorv32.Explore.random.xczu3eg-sbva484-1-i/activity.saif` a44546b48e109793
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_picorv32.ExtraNetDelay_high.random.xczu3eg-sbva484-1-i/activity.saif` 72e25affad3746bc
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_picorv32.ExtraTimingOpt.random.xczu3eg-sbva484-1-i/activity.saif` e78b9f28d720d922
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_picorv32.WLDrivenBlockPlacement.random.xczu3eg-sbva484-1-i/activity.saif` 1bb2222a579af141
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_picorv32.tight.random.xczu3eg-sbva484-1-i/activity.saif` 20964afd1d55eaae
- `vivado/local_run/runs/20261208T205639Z_activity_deep_picorv32_blake2s_zu3eg/sim_picorv32.tightb.random.xczu3eg-sbva484-1-i/activity.saif` c541101919ad9727

Outputs: listed with SHA-256 in `study.json`.
