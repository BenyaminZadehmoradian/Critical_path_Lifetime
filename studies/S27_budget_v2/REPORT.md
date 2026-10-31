# S27: Uncertainty budget v2 (one implementation per design, critical-delay normalisation, rebuilt amplitude, 16 nm kappa growth)

| | |
|---|---|
| Study | S27 |
| Status | complete |
| Started (UTC) | 2026-10-31T06:45:17+00:00 |
| Finished (UTC) | 2026-10-31T06:46:33+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `2a3f5d53fc` (uncommitted changes in src/scripts/params) |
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
| 7s | loguniform_near_nominal | impl | empirical, 32 implementations, 0.731-1.056 (random workload only; idle: 1) | S28 impl_factors.csv (activity case), Vivado spread runs 2026-10-28 |
| usp | loguniform_S14 | s | log-uniform 0.882-1.494 | S14 drift.csv: ESREF 2025 long / thesis to short / thesis (no second laboratory, S24) |
| usp | loguniform_S14 | V | uniform 0.850-0.876 V | AMD DS925 v1.30 Table 2 |
| usp | loguniform_S14 | years | uniform 10-20 y | AMD WP517 10 y; this work 20 y (S17) |
| usp | loguniform_S14 | f_RO | uniform 0.61-0.64 | Sobas thesis Fig. 3.27 (S14) |
| usp | loguniform_S14 | r | uniform 0.47-0.67 | params/path_mapping_factors.yaml |
| usp | loguniform_S14 | kappa | uniform 2.41-3.92 | S14 kappa.csv (lowest measured) to S24 kappa_growth.csv (DC0, 20 y) |
| usp | loguniform_S14 | duty_model | choice RO-level (S15) / per-resource (S24) (p 0.5) | MR 2023 Eqs. 3, 7-10; thesis Tables 4.1-4.2, Eq. 4.12 (S24) |
| usp | loguniform_S14 | impl | empirical, 30 implementations, 0.546-1.286 (random workload only; idle: 1) | S28 impl_factors.csv (activity case), Vivado spread runs 2026-10-28 |

The 28 nm amplitude factor s is sampled from each S23 distribution in turn (rows of band_summary.csv).

## Results
Band (medians over the six designs; % of the period P and of the fresh critical delay P - WNS; last two columns:
largest P95 over the designs, and the same times the population factor for 90 % of devices, 1.31 at 28 nm,
1.3 at 16 nm):

| family | amplitude | workload | n | P5 (P) | P50 (P) | P95 (P) | P5 (crit) | P50 (crit) | P95 (crit) | max P95 (crit) | max P95 x pop (crit) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 7s | loguniform_near_nominal | random | 6 | 1.86 | 3.44 | 6.36 | 1.82 | 3.4 | 6.33 | 6.75 | 8.84 |
| 7s | loguniform_near_nominal | idle | 6 | 1.9 | 3.63 | 7.41 | 1.93 | 3.69 | 7.31 | 7.45 | 9.76 |
| 7s | lognormal_near_nominal | random | 6 | 1.22 | 2.82 | 6.49 | 1.2 | 2.79 | 6.43 | 6.84 | 8.96 |
| 7s | lognormal_near_nominal | idle | 6 | 1.28 | 3.0 | 7.15 | 1.29 | 3.04 | 7.16 | 7.39 | 9.68 |
| 7s | empirical_lab_weighted | random | 6 | 1.7 | 4.06 | 8.08 | 1.66 | 3.98 | 8.02 | 8.6 | 11.27 |
| 7s | empirical_lab_weighted | idle | 6 | 1.73 | 4.24 | 9.45 | 1.73 | 4.29 | 9.32 | 9.44 | 12.36 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | random | 6 | 1.74 | 4.44 | 7.91 | 1.69 | 4.35 | 7.87 | 8.45 | 11.07 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | idle | 6 | 1.76 | 4.62 | 9.23 | 1.78 | 4.7 | 9.11 | 9.21 | 12.06 |
| 7s | loguniform_S16_old | random | 6 | 1.89 | 3.9 | 8.07 | 1.84 | 3.83 | 8.03 | 8.59 | 11.25 |
| 7s | loguniform_S16_old | idle | 6 | 1.93 | 4.11 | 9.3 | 1.96 | 4.18 | 9.19 | 9.34 | 12.23 |
| usp | loguniform_S14 | random | 6 | 0.71 | 1.19 | 1.73 | 0.87 | 1.44 | 2.05 | 2.5 | 3.25 |
| usp | loguniform_S14 | idle | 6 | 2.38 | 3.42 | 4.63 | 2.69 | 3.86 | 5.23 | 5.32 | 6.92 |

Total Sobol indices, random workload (median over designs; largest upper 95 % bound; median first order):

| family | amplitude | input | n | median ST | max ST hi95 | median S1 |
|---|---|---|---|---|---|---|
| 7s | loguniform_near_nominal | s | 6 | 0.931 | 0.958 | 0.926 |
| 7s | loguniform_near_nominal | V | 6 | 0.003 | 0.003 | 0.002 |
| 7s | loguniform_near_nominal | years | 6 | 0.021 | 0.022 | 0.019 |
| 7s | loguniform_near_nominal | f_RO | 6 | 0.001 | 0.001 | 0.001 |
| 7s | loguniform_near_nominal | r | 6 | 0.002 | 0.007 | 0.001 |
| 7s | loguniform_near_nominal | duty_table | 6 | 0.032 | 0.115 | 0.026 |
| 7s | loguniform_near_nominal | freq | 6 | 0.003 | 0.003 | 0.002 |
| 7s | loguniform_near_nominal | impl | 6 | 0.02 | 0.024 | 0.018 |
| 7s | lognormal_near_nominal | s | 6 | 0.962 | 1.002 | 0.96 |
| 7s | lognormal_near_nominal | V | 6 | 0.002 | 0.002 | 0.001 |
| 7s | lognormal_near_nominal | years | 6 | 0.013 | 0.013 | 0.01 |
| 7s | lognormal_near_nominal | f_RO | 6 | 0.001 | 0.001 | 0.0 |
| 7s | lognormal_near_nominal | r | 6 | 0.001 | 0.004 | 0.001 |
| 7s | lognormal_near_nominal | duty_table | 6 | 0.019 | 0.073 | 0.016 |
| 7s | lognormal_near_nominal | freq | 6 | 0.002 | 0.002 | 0.001 |
| 7s | lognormal_near_nominal | impl | 6 | 0.012 | 0.015 | 0.01 |
| 7s | empirical_lab_weighted | s | 6 | 0.964 | 0.991 | 0.956 |
| 7s | empirical_lab_weighted | V | 6 | 0.002 | 0.002 | 0.001 |
| 7s | empirical_lab_weighted | years | 6 | 0.013 | 0.014 | 0.011 |
| 7s | empirical_lab_weighted | f_RO | 6 | 0.001 | 0.001 | 0.001 |
| 7s | empirical_lab_weighted | r | 6 | 0.001 | 0.004 | 0.001 |
| 7s | empirical_lab_weighted | duty_table | 6 | 0.019 | 0.074 | 0.015 |
| 7s | empirical_lab_weighted | freq | 6 | 0.002 | 0.002 | 0.002 |
| 7s | empirical_lab_weighted | impl | 6 | 0.013 | 0.014 | 0.011 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | s | 6 | 0.946 | 0.983 | 0.929 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | V | 6 | 0.002 | 0.002 | 0.002 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | years | 6 | 0.016 | 0.017 | 0.013 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | f_RO | 6 | 0.001 | 0.001 | 0.001 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | r | 6 | 0.001 | 0.005 | 0.001 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | duty_table | 6 | 0.024 | 0.088 | 0.017 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | freq | 6 | 0.002 | 0.002 | 0.001 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | impl | 6 | 0.015 | 0.016 | 0.013 |
| 7s | loguniform_S16_old | s | 6 | 0.949 | 0.976 | 0.937 |
| 7s | loguniform_S16_old | V | 6 | 0.002 | 0.002 | 0.002 |
| 7s | loguniform_S16_old | years | 6 | 0.016 | 0.017 | 0.013 |
| 7s | loguniform_S16_old | f_RO | 6 | 0.001 | 0.001 | 0.001 |
| 7s | loguniform_S16_old | r | 6 | 0.001 | 0.005 | 0.001 |
| 7s | loguniform_S16_old | duty_table | 6 | 0.024 | 0.089 | 0.021 |
| 7s | loguniform_S16_old | freq | 6 | 0.002 | 0.002 | 0.002 |
| 7s | loguniform_S16_old | impl | 6 | 0.015 | 0.018 | 0.013 |
| usp | loguniform_S14 | s | 6 | 0.394 | 0.432 | 0.379 |
| usp | loguniform_S14 | V | 6 | 0.009 | 0.01 | 0.01 |
| usp | loguniform_S14 | years | 6 | 0.043 | 0.048 | 0.04 |
| usp | loguniform_S14 | f_RO | 6 | 0.0 | 0.0 | 0.0 |
| usp | loguniform_S14 | r | 6 | 0.0 | 0.002 | 0.0 |
| usp | loguniform_S14 | kappa | 6 | 0.132 | 0.163 | 0.064 |
| usp | loguniform_S14 | duty_model | 6 | 0.234 | 0.361 | 0.159 |
| usp | loguniform_S14 | impl | 6 | 0.282 | 0.319 | 0.278 |

## Findings
Revision 2026-10-31 (implementation factor of S28 added as an input; random workload only):
- 28 nm: the amplitude s keeps a total index of 0.93-0.96 (median over designs) under every distribution; the
  implementation factor carries 0.01-0.02, as much as the horizon. The band hardly changes (median P95 of the
  critical-delay margin 6.33-8.03 %, before 6.33-8.02 %; largest P95 x population 8.84-11.27 %).
- 16 nm, random workload: the implementation factor is the second-largest input (total index 0.28) after the
  amplitude (0.39), ahead of the duty model (0.23), kappa (0.13) and the horizon (0.04). The band widens
  downwards: P5 / P50 / P95 0.87 / 1.44 / 2.05 % of the critical delay (before 0.98 / 1.46 / 2.03 %); largest
  P95 2.50 %, x population 3.25 %.
- Idle workloads (no implementation factor) are unchanged within the Monte Carlo resampling.

## Limitations
- The implementation factor of S28 was measured with the random workload; for idle designs it is set to 1, and it is
  sampled independently of the other inputs (the 16 nm factor depends on the quasi-static share of the worst path,
  which the duty model and kappa also act on).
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
- `scripts/s15_element_model_v2.py` 4dc776e91e5f2b69
- `scripts/s18_uncertainty_budget.py` f2cc97cd38a00cd4
- `scripts/s24_usp_sensitivity.py` 8174ddeaadc3a2ea
- `scripts/s27_budget_v2.py` 7c46ddffa3979847
- `studies/S22_per_design_margins/per_design.csv` 3d7655726b0d1434
- `studies/S23_amplitude_28nm_v2/distributions.csv` fe105a4275bf1bfc
- `studies/S24_usp_sensitivity/kappa_growth.csv` be30e341daa69eac
- `studies/S28_implementation_spread/impl_factors.csv` ee7bfb052a8d76db

Outputs: listed with SHA-256 in `study.json`.
