# S27: Uncertainty budget v2 (one implementation per design, critical-delay normalisation, rebuilt amplitude, 16 nm kappa growth)

| | |
|---|---|
| Study | S27 |
| Status | complete |
| Started (UTC) | 2026-10-27T21:28:08+00:00 |
| Finished (UTC) | 2026-10-27T21:29:04+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `30aad427b4` (uncommitted changes in src/scripts/params) |
| Command | `s27_budget_v2.py <runs> 16384` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** With one implementation per design, the margin also normalised to the fresh critical delay, the 28 nm amplitude distributions rebuilt in S23, the 16 nm edge factor extended to its 20-year value and the two published 16 nm duty models as a choice, what are the band and the variance shares of the end-of-life margin, and how much do they depend on the amplitude distribution?

## Method
See the module docstring. Designs: 12 28 nm and 12 16 nm design-workload cases (six designs, random and
idle, one implementation each). N = 16384 base samples per case and amplitude distribution, seed 20261028; Sobol indices
with bootstrap 95 % intervals (200 resamples). Central-value check against S15/S22: central_values.csv.
Inputs (inputs.csv):

| family | amplitude case | input | distribution | source |
|---|---|---|---|---|
| 7s | loguniform_near_nominal | s | log-uniform {"low": 0.542, "high": 2.029} | S23 distributions.csv (coutet_1V_55C coutet_1V_90C coutet_1V_115C coutet_fig99_90C_1.1V li_100C gehrer_85C) |
| 7s | loguniform_near_nominal | V | uniform 1.00-1.05 V | AMD DS181 Table 2 |
| 7s | loguniform_near_nominal | years | uniform 10-20 y | AMD WP517 10 y; this work 20 y (S17) |
| 7s | loguniform_near_nominal | f_RO | uniform 0.26-0.35 | run 5 pin-corrected Coutet packing (S18) |
| 7s | loguniform_near_nominal | r | uniform 0.47-0.67 | params/path_mapping_factors.yaml (S18) |
| 7s | loguniform_near_nominal | duty_table | choice 1.10 V / 1.50 V (p 0.5) | Coutet Fig. 105 via S13/S15 |
| 7s | loguniform_near_nominal | freq | choice off / on (p 0.5) | Coutet Fig. 103 via S13/S15 |
| usp | loguniform_S14 | s | log-uniform 0.882-1.494 | S14 drift.csv: ESREF 2025 long / thesis to short / thesis (no second laboratory, S24) |
| usp | loguniform_S14 | V | uniform 0.850-0.876 V | AMD DS925 v1.30 Table 2 |
| usp | loguniform_S14 | years | uniform 10-20 y | AMD WP517 10 y; this work 20 y (S17) |
| usp | loguniform_S14 | f_RO | uniform 0.61-0.64 | Sobas thesis Fig. 3.27 (S14) |
| usp | loguniform_S14 | r | uniform 0.47-0.67 | params/path_mapping_factors.yaml |
| usp | loguniform_S14 | kappa | uniform 2.41-3.92 | S14 kappa.csv (lowest measured) to S24 kappa_growth.csv (DC0, 20 y) |
| usp | loguniform_S14 | duty_model | choice RO-level (S15) / per-resource (S24) (p 0.5) | MR 2023 Eqs. 3, 7-10; thesis Tables 4.1-4.2, Eq. 4.12 (S24) |

The 28 nm amplitude factor s is sampled from each S23 distribution in turn (rows of band_summary.csv).

## Results
Band (medians over the six designs; % of the period P and of the fresh critical delay P - WNS; last two columns:
largest P95 over the designs, and the same times the population factor for 90 % of devices, 1.31 at 28 nm,
1.3 at 16 nm):

| family | amplitude | workload | n | P5 (P) | P50 (P) | P95 (P) | P5 (crit) | P50 (crit) | P95 (crit) | max P95 (crit) | max P95 x pop (crit) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 7s | loguniform_near_nominal | random | 6 | 1.89 | 3.46 | 6.39 | 1.84 | 3.41 | 6.33 | 6.8 | 8.9 |
| 7s | loguniform_near_nominal | idle | 6 | 1.89 | 3.62 | 7.38 | 1.91 | 3.71 | 7.28 | 7.43 | 9.74 |
| 7s | lognormal_near_nominal | random | 6 | 1.24 | 2.83 | 6.49 | 1.22 | 2.81 | 6.42 | 6.87 | 9.0 |
| 7s | lognormal_near_nominal | idle | 6 | 1.28 | 2.97 | 7.04 | 1.29 | 3.02 | 7.07 | 7.32 | 9.58 |
| 7s | empirical_lab_weighted | random | 6 | 1.72 | 4.12 | 8.09 | 1.68 | 4.04 | 8.02 | 8.64 | 11.32 |
| 7s | empirical_lab_weighted | idle | 6 | 1.72 | 4.17 | 9.42 | 1.73 | 4.26 | 9.3 | 9.37 | 12.28 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | random | 6 | 1.76 | 4.49 | 7.91 | 1.72 | 4.41 | 7.85 | 8.41 | 11.02 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | idle | 6 | 1.76 | 4.61 | 9.18 | 1.78 | 4.71 | 9.06 | 9.25 | 12.12 |
| 7s | loguniform_S16_old | random | 6 | 1.92 | 3.93 | 8.07 | 1.88 | 3.88 | 8.01 | 8.59 | 11.25 |
| 7s | loguniform_S16_old | idle | 6 | 1.94 | 4.13 | 9.29 | 1.96 | 4.21 | 9.17 | 9.31 | 12.19 |
| usp | loguniform_S14 | random | 6 | 0.8 | 1.21 | 1.71 | 0.98 | 1.46 | 2.03 | 2.46 | 3.2 |
| usp | loguniform_S14 | idle | 6 | 2.39 | 3.42 | 4.66 | 2.7 | 3.86 | 5.26 | 5.31 | 6.9 |

Total Sobol indices, random workload (median over designs; largest upper 95 % bound; median first order):

| family | amplitude | input | n | median ST | max ST hi95 | median S1 |
|---|---|---|---|---|---|---|
| 7s | loguniform_near_nominal | s | 6 | 0.945 | 0.974 | 0.939 |
| 7s | loguniform_near_nominal | V | 6 | 0.003 | 0.003 | 0.002 |
| 7s | loguniform_near_nominal | years | 6 | 0.021 | 0.023 | 0.019 |
| 7s | loguniform_near_nominal | f_RO | 6 | 0.001 | 0.001 | 0.001 |
| 7s | loguniform_near_nominal | r | 6 | 0.002 | 0.007 | 0.001 |
| 7s | loguniform_near_nominal | duty_table | 6 | 0.032 | 0.117 | 0.028 |
| 7s | loguniform_near_nominal | freq | 6 | 0.003 | 0.003 | 0.002 |
| 7s | lognormal_near_nominal | s | 6 | 0.98 | 1.004 | 0.958 |
| 7s | lognormal_near_nominal | V | 6 | 0.002 | 0.002 | 0.001 |
| 7s | lognormal_near_nominal | years | 6 | 0.013 | 0.014 | 0.01 |
| 7s | lognormal_near_nominal | f_RO | 6 | 0.001 | 0.001 | 0.001 |
| 7s | lognormal_near_nominal | r | 6 | 0.001 | 0.004 | 0.001 |
| 7s | lognormal_near_nominal | duty_table | 6 | 0.019 | 0.072 | 0.015 |
| 7s | lognormal_near_nominal | freq | 6 | 0.002 | 0.002 | 0.001 |
| 7s | empirical_lab_weighted | s | 6 | 0.979 | 1.001 | 0.97 |
| 7s | empirical_lab_weighted | V | 6 | 0.002 | 0.002 | 0.001 |
| 7s | empirical_lab_weighted | years | 6 | 0.013 | 0.014 | 0.01 |
| 7s | empirical_lab_weighted | f_RO | 6 | 0.001 | 0.001 | 0.001 |
| 7s | empirical_lab_weighted | r | 6 | 0.001 | 0.004 | 0.001 |
| 7s | empirical_lab_weighted | duty_table | 6 | 0.02 | 0.074 | 0.017 |
| 7s | empirical_lab_weighted | freq | 6 | 0.002 | 0.002 | 0.001 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | s | 6 | 0.964 | 0.989 | 0.958 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | V | 6 | 0.002 | 0.002 | 0.002 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | years | 6 | 0.016 | 0.017 | 0.013 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | f_RO | 6 | 0.001 | 0.001 | 0.001 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | r | 6 | 0.001 | 0.005 | 0.001 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | duty_table | 6 | 0.024 | 0.089 | 0.018 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | freq | 6 | 0.002 | 0.002 | 0.001 |
| 7s | loguniform_S16_old | s | 6 | 0.963 | 1.004 | 0.96 |
| 7s | loguniform_S16_old | V | 6 | 0.002 | 0.002 | 0.002 |
| 7s | loguniform_S16_old | years | 6 | 0.016 | 0.017 | 0.013 |
| 7s | loguniform_S16_old | f_RO | 6 | 0.001 | 0.001 | 0.001 |
| 7s | loguniform_S16_old | r | 6 | 0.001 | 0.005 | 0.001 |
| 7s | loguniform_S16_old | duty_table | 6 | 0.024 | 0.088 | 0.019 |
| 7s | loguniform_S16_old | freq | 6 | 0.002 | 0.002 | 0.002 |
| usp | loguniform_S14 | s | 6 | 0.531 | 0.625 | 0.516 |
| usp | loguniform_S14 | V | 6 | 0.012 | 0.014 | 0.012 |
| usp | loguniform_S14 | years | 6 | 0.058 | 0.069 | 0.057 |
| usp | loguniform_S14 | f_RO | 6 | 0.0 | 0.0 | 0.0 |
| usp | loguniform_S14 | r | 6 | 0.0 | 0.003 | 0.0 |
| usp | loguniform_S14 | kappa | 6 | 0.178 | 0.229 | 0.086 |
| usp | loguniform_S14 | duty_model | 6 | 0.316 | 0.457 | 0.224 |

## Findings
(written from the tables above in the paper revision; the numbers are in bands.csv, band_summary.csv, sobol.csv)

## Limitations
- The implementation-to-implementation spread is not an input (no distribution yet; Vivado runs of the spread tier pending).
- Temperature fixed at 100 degC; the population factor is applied to the P95, not sampled.
- Structural variants of S25 (worst LUT pin, r by stress state) are not sampled; S25 gives their size.

## Provenance

Sources:

- Saltelli et al., Comput. Phys. Commun. 181 (2010) 259-270; Jansen, Comput. Phys. Commun. 117 (1999) 35-43
- Coutet 2020 thesis Table 29 p. 172 (sigma 0.8021); Sobas 2023 thesis Table 4.5 p. 162 via S24

Inputs (SHA-256):

- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/design_paths.csv` 6074c7cce05dcf15
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/net_activity.csv` 76e6f157ba48a055
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_aes.constant_Slow.txt` 20aeb9018608f064
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_aes.idle_Slow.txt` 3416a1c127761d73
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_aes.random_Slow.txt` 5cfad023a3f4e31c
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_picorv32.constant_Slow.txt` 9a82644c138b854c
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_picorv32.idle_Slow.txt` 5b53b9fcc14534b7
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_picorv32.random_Slow.txt` 3408e5e5f8c898ce
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_sha256.constant_Slow.txt` 842ae0cfd036b88f
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_sha256.idle_Slow.txt` dd5fd17deccd6f77
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_sha256.random_Slow.txt` d3c61ecc42c1079d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/design_paths.csv` dddf7ea42bdb07f7
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/net_activity.csv` c5c5f8a58e5a30e8
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_aes.constant_Slow.txt` 5cdc26947ede21fd
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_aes.idle_Slow.txt` 1a5b0caa458e794a
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_aes.random_Slow.txt` 7c770d2d2466221f
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_picorv32.constant_Slow.txt` fd88d404f3b70c9c
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_picorv32.idle_Slow.txt` 44c77f79c6e41000
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_picorv32.random_Slow.txt` daec5db8d2712482
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_sha256.constant_Slow.txt` c80c6e27be38a2e3
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_sha256.idle_Slow.txt` e733c7fb5ec18d64
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_sha256.random_Slow.txt` ab63b88f9ed01e91
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/design_paths.csv` d046a7b92fd190af
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/net_activity.csv` fd6bf43c560e734d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_blake2s.constant_Slow.txt` 281eace8526432c0
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_blake2s.idle_Slow.txt` fd1e0d3baa02b2e4
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_blake2s.random_Slow.txt` 2fa1a0e2029db3d7
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_chacha.constant_Slow.txt` 1429762c2b39e7eb
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_chacha.idle_Slow.txt` 8bfe83d0d147b682
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_chacha.random_Slow.txt` 067af829b01927c7
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_sha512.constant_Slow.txt` 04d4b6825fc0a20f
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_sha512.idle_Slow.txt` 92da06dc8cc0701a
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_sha512.random_Slow.txt` 53977e0e8f3fc21c
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/design_paths.csv` 48f2e257bb3c7259
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/net_activity.csv` 5bbe592f0f572d9d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_blake2s.constant_Slow.txt` 543fa59654d43b53
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_blake2s.idle_Slow.txt` d4f7aa85330e3316
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_blake2s.random_Slow.txt` d55d15ae63c4855a
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_chacha.constant_Slow.txt` dfd0b607b29f1901
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_chacha.idle_Slow.txt` 648a3f2e924824b1
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_chacha.random_Slow.txt` 54b522de3e1b5085
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_sha512.constant_Slow.txt` 218f531deaa0ffac
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_sha512.idle_Slow.txt` 6c976d900c6467fa
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_sha512.random_Slow.txt` f5638dcc2e0303b6
- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `scripts/s15_element_model_v2.py` 019bda55dc76a8aa
- `scripts/s18_uncertainty_budget.py` f2cc97cd38a00cd4
- `scripts/s24_usp_sensitivity.py` 8174ddeaadc3a2ea
- `scripts/s27_budget_v2.py` f59fd08d5dbf99da
- `studies/S22_per_design_margins/per_design.csv` 3d7655726b0d1434
- `studies/S23_amplitude_28nm_v2/distributions.csv` fe105a4275bf1bfc
- `studies/S24_usp_sensitivity/kappa_growth.csv` be30e341daa69eac

Outputs: listed with SHA-256 in `study.json`.
