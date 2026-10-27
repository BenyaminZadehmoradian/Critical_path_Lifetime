# S26: Path completeness, hold and clock pessimism against the activity-aware model

| | |
|---|---|
| Study | S26 |
| Status | complete |
| Started (UTC) | 2026-10-27T21:19:46+00:00 |
| Finished (UTC) | 2026-10-27T21:20:29+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `c056eb4c66` (uncommitted changes in src/scripts/params) |
| Command | `s26_checks_v2.py /mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** Does the reported path set contain the aged worst path when the aged WNS is that of the activity-aware model; how large is the aged hold slack with fresh or best-edge data paths; how large is the error of removing the common clock path by name?

## Method
See the module docstring of `scripts/s26_checks_v2.py`. Run folder: `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs`; S15 conditions: 160.
a_max: 28 nm 0.06103, 16 nm 0.04325 (as S19). Best-edge factor (part 2b):
28 nm 0.296 (smallest edge drift at 1.10 V / RO-mean DC0, Fig. 105), 16 nm -1.246
(improving edge / mean, MR 2023 Fig. 6, measured rows).

## Results

### 1. Path completeness against the activity-aware aged WNS (completeness_activity.csv)

| family | verdict | conditions |
|---|---|---|
| 7s | covered_1000 | 19 |
| 7s | proven | 60 |
| usp | proven | 81 |

Candidate endpoints per condition: 28 nm 4-113, 16 nm 2-27.
Conditions with candidates beyond the reported paths: 19
(aes xc7a35t).

| run | design | K | candidates | last index | verdict | SAIF matched (1000) | aged WNS 1000 - reported (ps) | first K on kpaths - reported (ps) |
|---|---|---|---|---|---|---|---|---|
| activity | aes | 100 | 106 | 105 | covered_1000 | 1.0 | -0.002 | -0.002 |
| activity_wl_a35t | aes.constant | 100 | 103 | 102 | covered_1000 | 1.0 | -0.004 | -0.004 |
| activity_wl_a35t | aes.random | 100 | 106 | 105 | covered_1000 | 1.0 | -0.002 | -0.002 |
| activity_tim_a35t | aes.func | 100 | 106 | 105 | covered_1000 | 1.0 | -0.002 | -0.002 |
| activity_tim_a35t | aes.timing | 100 | 113 | 112 | covered_1000 | 1.0 | 0.002 | 0.002 |
| activity_simlen_a35t | aes.len100 | 100 | 106 | 105 | covered_1000 | 1.0 | -0.004 | -0.004 |
| activity_simlen_a35t | aes.len200 | 100 | 106 | 105 | covered_1000 | 1.0 | -0.002 | -0.002 |
| activity_simlen_a35t | aes.len400 | 100 | 106 | 105 | covered_1000 | 1.0 | -0.003 | -0.003 |
| activity_simlen_a35t | aes.len50 | 100 | 108 | 107 | covered_1000 | 1.0 | -0.001 | -0.001 |
| activity_simlen_a35t | aes.len800 | 100 | 106 | 105 | covered_1000 | 1.0 | -0.0 | -0.0 |
| activity_mix_a35t | aes.mix90 | 100 | 105 | 104 | covered_1000 | 1.0 | 0.002 | 0.002 |
| activity_mix_a35t | aes.random | 100 | 106 | 105 | covered_1000 | 1.0 | -0.002 | -0.002 |
| activity_mit_a35t | aes.random | 100 | 106 | 105 | covered_1000 | 1.0 | -0.002 | -0.002 |
| activity_seeds_a35t | aes.seed0 | 100 | 106 | 105 | covered_1000 | 1.0 | -0.002 | -0.002 |
| activity_seeds_a35t | aes.seed1 | 100 | 106 | 105 | covered_1000 | 1.0 | -0.001 | -0.001 |
| activity_seeds_a35t | aes.seed2 | 100 | 106 | 105 | covered_1000 | 1.0 | 0.001 | 0.001 |
| activity_seeds_a35t | aes.seed3 | 100 | 106 | 105 | covered_1000 | 1.0 | -0.001 | -0.001 |
| activity_seeds_a35t | aes.seed4 | 100 | 106 | 105 | covered_1000 | 1.0 | 0.004 | 0.004 |
| activity_power_a35t | aes.random | 100 | 106 | 105 | covered_1000 | 1.0 | -0.002 | -0.002 |

### 2. Hold (hold_cases.csv; worst of 100 hold paths, ns)

| run | design | clock | part | D best | fresh | (a) no data ageing | (b) best edge | (c) S21 bound |
|---|---|---|---|---|---|---|---|---|
| 20261027T133615Z | aes | bufg | xc7a35tcpg236-1 | 0.2963 | 0.058 | 0.05205 | 0.05564 | 0.07133 |
| 20261027T133615Z | aes | bufgce | xc7a35tcpg236-1 | 0.2963 | 0.048 | 0.04206 | 0.04579 | 0.06212 |
| 20261027T133615Z | sha256 | bufg | xc7a35tcpg236-1 | 0.2963 | 0.035 | 0.02896 | 0.03239 | 0.04737 |
| 20261027T133615Z | sha256 | bufgce | xc7a35tcpg236-1 | 0.2963 | 0.048 | 0.04183 | 0.04556 | 0.06187 |
| 20261027T113555Z | aes | bufg | xczu3eg-sbva484-1-i | -1.2461 | 0.025 | 0.025 | 0.02183 | 0.03175 |
| 20261027T113555Z | aes | bufgce | xczu3eg-sbva484-1-i | -1.2461 | 0.041 | 0.041 | 0.03893 | 0.04543 |
| 20261027T113555Z | sha256 | bufg | xczu3eg-sbva484-1-i | -1.2461 | 0.033 | 0.033 | 0.03098 | 0.03731 |
| 20261027T113555Z | sha256 | bufgce | xczu3eg-sbva484-1-i | -1.2461 | 0.031 | 0.031 | 0.02795 | 0.03692 |

### 3. Clock pessimism (clock_pessimism.csv)

| run | design | clock | part | check | paths | max CPR ns | max CPR not matched ns | a_clk | bound whole CPR ps | bound unmatched ps |
|---|---|---|---|---|---|---|---|---|---|---|
| 20261027T133615Z | aes | bufg | xc7a35tcpg236-1 | setup | 100 | 0.351 | 0.095 | 0.038655 | 13.568 | 3.672 |
| 20261027T133615Z | aes | bufg | xc7a35tcpg236-1 | hold | 100 | 0.524 | 0.269 | 0.038655 | 20.255 | 10.398 |
| 20261027T133615Z | aes | bufgce | xc7a35tcpg236-1 | setup | 100 | 0.35 | 0.094 | 0.038626 | 13.519 | 3.631 |
| 20261027T133615Z | aes | bufgce | xc7a35tcpg236-1 | hold | 100 | 0.525 | 0.258 | 0.038626 | 20.279 | 9.966 |
| 20261027T133615Z | sha256 | bufg | xc7a35tcpg236-1 | setup | 100 | 0.349 | 0.08 | 0.03967 | 13.845 | 3.174 |
| 20261027T133615Z | sha256 | bufg | xc7a35tcpg236-1 | hold | 100 | 0.513 | 0.257 | 0.03967 | 20.351 | 10.195 |
| 20261027T133615Z | sha256 | bufgce | xc7a35tcpg236-1 | setup | 100 | 0.35 | 0.08 | 0.040114 | 14.04 | 3.209 |
| 20261027T133615Z | sha256 | bufgce | xc7a35tcpg236-1 | hold | 100 | 0.524 | 0.257 | 0.040114 | 21.02 | 10.309 |
| 20261027T113555Z | aes | bufg | xczu3eg-sbva484-1-i | setup | 100 | 0.515 | 0.194 | 0.012399 | 6.386 | 2.405 |
| 20261027T113555Z | aes | bufg | xczu3eg-sbva484-1-i | hold | 100 | 0.455 | 0.129 | 0.012399 | 5.642 | 1.599 |
| 20261027T113555Z | aes | bufgce | xczu3eg-sbva484-1-i | setup | 100 | 0.545 | 0.222 | 0.012399 | 6.757 | 2.753 |
| 20261027T113555Z | aes | bufgce | xczu3eg-sbva484-1-i | hold | 100 | 0.441 | 0.141 | 0.012399 | 5.468 | 1.748 |
| 20261027T113555Z | sha256 | bufg | xczu3eg-sbva484-1-i | setup | 100 | 0.407 | 0.084 | 0.012399 | 5.046 | 1.042 |
| 20261027T113555Z | sha256 | bufg | xczu3eg-sbva484-1-i | hold | 100 | 0.343 | 0.044 | 0.012399 | 4.253 | 0.546 |
| 20261027T113555Z | sha256 | bufgce | xczu3eg-sbva484-1-i | setup | 100 | 0.409 | 0.02 | 0.012399 | 5.071 | 0.248 |
| 20261027T113555Z | sha256 | bufgce | xczu3eg-sbva484-1-i | hold | 100 | 0.344 | 0.044 | 0.012399 | 4.265 | 0.546 |

## Findings
1. Against the activity-aware aged WNS, 141 of 160 conditions are proven complete by
   the bound with their own reported paths; 19 are covered by the 1000-path lists of the same implementation
   (largest difference of the aged WNS over 1000 paths from the reported value 0.004 ps; the first K kpaths
   paths with the same SAIF reproduce the reported value within 0.004 ps); 0 remain open.
2. Hold: the worst aged hold slack over all designs, clocks and parts is 0.0250 ns without data-path ageing,
   0.0218 ns with the best-edge data path and 0.0318 ns with the S21 choice (fresh 0.0250 ns).
   No aged hold violation in any treatment for these single-clock designs; the margin to violation is set by the
   fresh hold slack, not by the data-path ageing.
3. The name-based removal of the common clock path can err on the skew change by at most 10.398 ps per path:
   the part of Vivado's clock pessimism not carried by elements matched by name, times the largest clock-element
   coefficient (whole CPR, an upper bound that ignores the matching: 21.020 ps).

## Limitations
- The bound covers the endpoints of the 2000-endpoint list and, through the tail bound, those beyond it; paths
  that are not the worst of their endpoint are covered by S19b (bound model) only.
- The kpaths lists exist for the random-workload implementation; other workloads are covered through their
  SAIF only where the implementation is identical (period, WNS and all 2000 endpoint slacks equal).
- Part 3 bounds the error; it does not reproduce Vivado's CPR element by element (UG906: the common point is a
  routing resource that does not appear in the path details).

## Provenance

Sources:

- Lorenz, Barke, Schlichtmann, ICCAD 2010, Sec. C (path-based reduction) - bound as in S19
- AMD UG906 v2026.1, Clock Pessimism Removal (common point after routing not in the netlist)
- Coutet 2020 thesis Fig. 105 via S13; Sobas & Marc MR 2023 Fig. 6 via S14

Inputs (SHA-256):

- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261017T125327Z_activity/design_paths.csv` bee34d8b9750636a
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261017T125327Z_activity/sim_aes/activity.saif` 844709864d54fcde
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261020T015618Z_activity_act_zu3eg/design_paths.csv` 080f1ddf759aecee
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/design_paths.csv` 6074c7cce05dcf15
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/sim_aes.constant/activity.saif` 14f55e1a66f135d4
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/sim_aes.random/activity.saif` 4c0489000479e74a
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/design_paths.csv` dddf7ea42bdb07f7
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261024T122427Z_activity_tim_a35t/design_paths.csv` 412e5ff051b0f72e
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261024T122427Z_activity_tim_a35t/sim_aes.func/activity.saif` 983bc34744130248
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261024T122427Z_activity_tim_a35t/sim_aes.timing/activity.saif` 01f6beb5f49b7a52
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261024T122427Z_activity_tim_zu3eg/design_paths.csv` 6e0846fb7dcd2245
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T081618Z_activity_simlen_a35t/design_paths.csv` 16cf361bd220c691
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T081618Z_activity_simlen_a35t/sim_aes.len100/activity.saif` 18032974b1236506
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T081618Z_activity_simlen_a35t/sim_aes.len200/activity.saif` d507ae86ddcfac03
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T081618Z_activity_simlen_a35t/sim_aes.len400/activity.saif` 2bd54cd62efa1498
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T081618Z_activity_simlen_a35t/sim_aes.len50/activity.saif` 51e41fc08f1e2c91
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T081618Z_activity_simlen_a35t/sim_aes.len800/activity.saif` a0f0d65abbd5f3d7
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T081618Z_activity_simlen_zu3eg/design_paths.csv` 6dee0295b09fcb4c
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/design_paths.csv` d046a7b92fd190af
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/design_paths.csv` 48f2e257bb3c7259
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T112929Z_activity_mix_a35t/design_paths.csv` e889bf7a695b811c
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T112929Z_activity_mix_a35t/sim_aes.mix90/activity.saif` 2e4f13e6364ef4c7
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T112929Z_activity_mix_a35t/sim_aes.random/activity.saif` 2293713480fd67b1
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T130833Z_activity_mix_zu3eg/design_paths.csv` 5c45af8099c0927d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T132459Z_activity_mit_a35t/design_paths.csv` 5881cda8b375eadb
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T132459Z_activity_mit_a35t/sim_aes.random/activity.saif` 316819701699e7b2
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T145557Z_activity_mit_zu3eg/design_paths.csv` 05aa89686ea80d7b
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T152603Z_activity_seeds_a35t/design_paths.csv` 83c6606eca62ea25
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T152603Z_activity_seeds_a35t/sim_aes.seed0/activity.saif` 1b51f2316be15d85
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T152603Z_activity_seeds_a35t/sim_aes.seed1/activity.saif` e107d169f0a33353
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T152603Z_activity_seeds_a35t/sim_aes.seed2/activity.saif` cfa0761bfded5ca4
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T152603Z_activity_seeds_a35t/sim_aes.seed3/activity.saif` 9ba7cf7fb4982b76
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T152603Z_activity_seeds_a35t/sim_aes.seed4/activity.saif` ef459fc8f5de314d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T173038Z_activity_seeds_zu3eg/design_paths.csv` be547efc0f62998a
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T174449Z_activity_kpaths_a35t/arcs.csv` b92be3ffa3c32e77
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T174449Z_activity_kpaths_a35t/design_paths.csv` 777f8c7f815ec0d1
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T174449Z_activity_kpaths_a35t/net_activity.csv` ac08ca7c35363c24
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T174449Z_activity_kpaths_a35t/reports/des_aes.random_Slow.txt` c561fe920a2c0ea5
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T184856Z_activity_kpaths_zu3eg/design_paths.csv` 7dda0f47e34c4394
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/design_paths.csv` 777f8c7f815ec0d1
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T211312Z_activity_power_a35t/sim_aes.random/activity.saif` ef88642176c4357e
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T212007Z_activity_power_zu3eg/design_paths.csv` 7dda0f47e34c4394
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T225130Z_activity_clock_a35t/design_paths.csv` 04288ed8d285eea4
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T232843Z_activity_clock_zu3eg/design_paths.csv` ced360a2ecdca353
- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `results/studies/20261027T113555Z_incontext/reports/clk_hold_aes.bufg.txt` af9f8ecc4ad3243f
- `results/studies/20261027T113555Z_incontext/reports/clk_hold_aes.bufgce.txt` 3e18e266d5e34c77
- `results/studies/20261027T113555Z_incontext/reports/clk_hold_sha256.bufg.txt` 0eb8d8b95c996446
- `results/studies/20261027T113555Z_incontext/reports/clk_hold_sha256.bufgce.txt` 83c24b00709953ee
- `results/studies/20261027T113555Z_incontext/timing_summary.csv` d7cae7ff92171a5f
- `results/studies/20261027T133615Z_incontext/reports/clk_hold_aes.bufg.xc7a35tcpg236-1.txt` 5d2588889b862ff3
- `results/studies/20261027T133615Z_incontext/reports/clk_hold_aes.bufgce.xc7a35tcpg236-1.txt` 10d2c9615a731e95
- `results/studies/20261027T133615Z_incontext/reports/clk_hold_sha256.bufg.xc7a35tcpg236-1.txt` cc1d40815358772e
- `results/studies/20261027T133615Z_incontext/reports/clk_hold_sha256.bufgce.xc7a35tcpg236-1.txt` 353b2fb2d3a1cfbc
- `results/studies/20261027T133615Z_incontext/timing_summary.csv` 101bcf050007b5a6
- `scripts/s15_element_model_v2.py` 019bda55dc76a8aa
- `scripts/s19_path_completeness.py` 979b9759b50c3ba4
- `scripts/s21_incontext_clock.py` 3a1b75503cb6b29e
- `scripts/s26_checks_v2.py` 82d3840c8efcf25b
- `studies/S13_coutet_dynamic_stress/fig105_edges.csv` 84c3e87aed07b01e
- `studies/S14_usp_parameters/kappa.csv` 454b29d46a75ea3d
- `studies/S15_element_model_v2/margins.csv` 6912018994c5233a

Outputs: listed with SHA-256 in `study.json`.
