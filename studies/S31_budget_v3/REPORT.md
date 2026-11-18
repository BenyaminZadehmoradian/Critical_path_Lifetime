# S31: Uncertainty budget v3 (implementation as a sampled choice, kappa tied to the horizon)

| | |
|---|---|
| Study | S31 |
| Status | complete |
| Started (UTC) | 2026-11-18T18:32:06+00:00 |
| Finished (UTC) | 2026-11-18T18:34:40+00:00 |
| Implemented by | claude-fable-5-2 (configured session model; Claude Code, Anthropic) |
| Code commit | `9f0a123002` (uncommitted changes in src/scripts/params) |
| Command | `python3 scripts/s31_budget_v3.py <spreadwl a35t> <spreadwl zu3eg> <tightb a35t> <tightb zu3eg> 16384` |
| Python / numpy | 3.13.18 / 2.5.3 |

**Question.** With every design represented by its own measured implementations for the random and the idle workload, the 16 nm edge factor tied to the sampled horizon and the quasi-static threshold as a choice, what are the band and the variance shares of the end-of-life margin, and what changes against S27?

## Findings

1. **28 nm: unchanged.** With the implementation sampled per design, the bands of S27 are reproduced within
   Monte Carlo and implementation scatter: median P95 of the random workload 6.4-8.2 % of the critical delay
   over the five amplitude distributions of S23 (S27: 6.3-8.0 %), largest P95 x population 9.0-11.4 %
   (8.8-11.3 %); idle 7.1-9.4 % and 9.7-12.5 %. The amplitude keeps a median total index of 0.94-0.97 under the five distributions (single designs 0.81-0.99);
   the implementation carries 0.003 (median), at most 0.07 (picorv32).
2. **16 nm, random workload: the band moves up and the largest design value rises by half.** P5 / P50 / P95 =
   1.03 / 1.67 / 2.24 % (S27: 0.87 / 1.44 / 2.05 %). The largest P95 is 3.94 % (picorv32; S27 2.50 %) and
   5.1 % with the population factor (S27 3.25 %). Causes: the reference implementation of picorv32 was the
   lowest of its set, kappa now starts at its 10-year value (2.98-3.73 at 10 y, 3.07-3.93 at 20 y) instead of
   2.41, and the quasi-static threshold is sampled.
3. **16 nm: the implementation matters in two designs only.** Total index of the implementation, random
   workload: picorv32 0.57, aes 0.50, the other four designs 0.02-0.06 (median over designs 0.05). Idle:
   picorv32 0.39, aes 0.07, others about 0.01. S27's pooled figure of 0.28 for every design was an artefact.
   Median total indices, random workload: amplitude 0.59 (0.26-0.76), duty model 0.13 (0.02-0.29), horizon
   0.08, implementation 0.05, kappa 0.05, threshold 0.01 (aes 0.24).
4. **16 nm, idle workload:** 3.06 / 4.05 / 5.32 % (S27: 2.69 / 3.86 / 5.23 %; the lower end rises because of
   kappa); largest P95 x population 7.0 %.
5. **Sensitivity to the Coutet 1.0 V points (audit finding B4).** A lognormal through the three remaining
   near-nominal in-range values (Coutet Fig. 99 1.14, Li 2.03, Gehrer 0.54; n = 3, sigma_ln 0.66) gives a median
   P95 of 10.7 % (random) and 11.7 % (idle), and 15-16 % with the population factor. The 28 nm upper band
   therefore rests on whether the digitised 1.0 V points are accepted; no analysis of the existing data can
   settle this (S23: the 90 degC fitting panels at 1.1-1.2 V digitise to 0.31-0.61 of the model as well).
6. S27 is superseded by this study for all 16 nm numbers and for the statement about the implementation.

## Method
See the module docstring. N = 16384 base samples per design, workload and amplitude distribution; seed 20261116;
bootstrap 95 % intervals of the total indices (200 resamples). Margin = (WNS - WNS_aged) / (P - WNS) of the sampled
implementation.

16 nm kappa at the horizon (kappa_horizon.csv):

| years | kappa DC1 | kappa DC0 |
|---|---|---|
| 10 | 2.983 | 3.731 |
| 12 | 3.005 | 3.78 |
| 15 | 3.033 | 3.841 |
| 20 | 3.07 | 3.926 |

Implementation sets (implementation_sets.csv): 76 design-workload-implementations at
28 nm and 72 at 16 nm.

## Band (band_summary.csv; % of the fresh critical delay; medians over the six designs; S27 values for comparison)

| family | amplitude | workload | n | P5 | P50 | P95 | max P95 | max P95 x pop | design of max | S27 P5 | S27 P50 | S27 P95 | S27 max P95 | S27 max P95 x pop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 7s | loguniform_near_nominal | random | 6 | 1.86 | 3.44 | 6.4 | 6.84 | 8.96 | chacha | 1.82 | 3.4 | 6.33 | 6.75 | 8.84 |
| 7s | loguniform_near_nominal | idle | 6 | 1.88 | 3.64 | 7.3 | 7.41 | 9.71 | chacha | 1.93 | 3.69 | 7.31 | 7.45 | 9.76 |
| 7s | lognormal_near_nominal | random | 6 | 1.22 | 2.82 | 6.57 | 6.95 | 9.11 | chacha | 1.2 | 2.79 | 6.43 | 6.84 | 8.96 |
| 7s | lognormal_near_nominal | idle | 6 | 1.27 | 2.99 | 7.14 | 7.4 | 9.7 | chacha | 1.29 | 3.04 | 7.16 | 7.39 | 9.68 |
| 7s | empirical_lab_weighted | random | 6 | 1.7 | 4.07 | 8.15 | 8.7 | 11.39 | chacha | 1.66 | 3.98 | 8.02 | 8.6 | 11.27 |
| 7s | empirical_lab_weighted | idle | 6 | 1.72 | 4.2 | 9.36 | 9.51 | 12.46 | chacha | 1.73 | 4.29 | 9.32 | 9.44 | 12.36 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | random | 6 | 1.74 | 4.47 | 8.0 | 8.51 | 11.15 | chacha | 1.69 | 4.35 | 7.87 | 8.45 | 11.07 |
| 7s | empirical_lab_weighted_plus_ebrahimi_lower_bound | idle | 6 | 1.76 | 4.68 | 9.14 | 9.22 | 12.07 | chacha | 1.78 | 4.7 | 9.11 | 9.21 | 12.06 |
| 7s | loguniform_S16_old | random | 6 | 1.89 | 3.88 | 8.14 | 8.62 | 11.29 | chacha | 1.84 | 3.83 | 8.03 | 8.59 | 11.25 |
| 7s | loguniform_S16_old | idle | 6 | 1.93 | 4.13 | 9.24 | 9.31 | 12.2 | chacha | 1.96 | 4.18 | 9.19 | 9.34 | 12.23 |
| 7s | lognormal_near_nominal_without_coutet_1V | random | 6 | 1.19 | 3.55 | 10.74 | 11.62 | 15.22 | chacha |  |  |  |  |  |
| 7s | lognormal_near_nominal_without_coutet_1V | idle | 6 | 1.23 | 3.78 | 11.72 | 12.2 | 15.98 | sha256 |  |  |  |  |  |
| usp | loguniform_S14 | random | 6 | 1.03 | 1.67 | 2.24 | 3.94 | 5.12 | picorv32 | 0.87 | 1.44 | 2.05 | 2.5 | 3.25 |
| usp | loguniform_S14 | idle | 6 | 3.06 | 4.05 | 5.32 | 5.36 | 6.97 | chacha | 2.69 | 3.86 | 5.23 | 5.32 | 6.92 |

## Total Sobol indices (sobol_summary.csv: median, smallest and largest over the six designs)

| family | amplitude | workload | input | n | median ST | min ST | max ST | max ST hi95 |
|---|---|---|---|---|---|---|---|---|
| 7s | empirical_lab_weighted | random | s | 6 | 0.962 | 0.901 | 0.975 | 0.991 |
| 7s | empirical_lab_weighted | random | V | 6 | 0.002 | 0.002 | 0.002 | 0.002 |
| 7s | empirical_lab_weighted | random | years | 6 | 0.013 | 0.012 | 0.014 | 0.014 |
| 7s | empirical_lab_weighted | random | f_RO | 6 | 0.001 | 0.001 | 0.001 | 0.001 |
| 7s | empirical_lab_weighted | random | r | 6 | 0.001 | 0.001 | 0.003 | 0.003 |
| 7s | empirical_lab_weighted | random | duty_table | 6 | 0.02 | 0.003 | 0.052 | 0.053 |
| 7s | empirical_lab_weighted | random | freq | 6 | 0.002 | 0.0 | 0.002 | 0.002 |
| 7s | empirical_lab_weighted | random | impl | 6 | 0.003 | 0.001 | 0.07 | 0.073 |
| 7s | empirical_lab_weighted | idle | s | 6 | 0.915 | 0.857 | 0.958 | 0.973 |
| 7s | empirical_lab_weighted | idle | V | 6 | 0.002 | 0.001 | 0.002 | 0.002 |
| 7s | empirical_lab_weighted | idle | years | 6 | 0.012 | 0.012 | 0.013 | 0.013 |
| 7s | empirical_lab_weighted | idle | f_RO | 6 | 0.001 | 0.001 | 0.001 | 0.001 |
| 7s | empirical_lab_weighted | idle | r | 6 | 0.001 | 0.001 | 0.003 | 0.003 |
| 7s | empirical_lab_weighted | idle | duty_table | 6 | 0.077 | 0.031 | 0.165 | 0.169 |
| 7s | empirical_lab_weighted | idle | freq | 6 | 0.0 | 0.0 | 0.0 | 0.0 |
| 7s | empirical_lab_weighted | idle | impl | 6 | 0.005 | 0.001 | 0.061 | 0.064 |
| usp | loguniform_S14 | random | s | 6 | 0.589 | 0.264 | 0.758 | 0.771 |
| usp | loguniform_S14 | random | V | 6 | 0.013 | 0.006 | 0.017 | 0.018 |
| usp | loguniform_S14 | random | years | 6 | 0.078 | 0.036 | 0.103 | 0.106 |
| usp | loguniform_S14 | random | f_RO | 6 | 0.0 | 0.0 | 0.0 | 0.0 |
| usp | loguniform_S14 | random | r | 6 | 0.0 | 0.0 | 0.002 | 0.002 |
| usp | loguniform_S14 | random | duty_model | 6 | 0.126 | 0.024 | 0.29 | 0.295 |
| usp | loguniform_S14 | random | impl | 6 | 0.052 | 0.024 | 0.569 | 0.583 |
| usp | loguniform_S14 | random | kappa_u | 6 | 0.049 | 0.026 | 0.073 | 0.075 |
| usp | loguniform_S14 | random | threshold | 6 | 0.009 | 0.0 | 0.235 | 0.24 |
| usp | loguniform_S14 | idle | s | 6 | 0.774 | 0.492 | 0.784 | 0.799 |
| usp | loguniform_S14 | idle | V | 6 | 0.017 | 0.011 | 0.018 | 0.018 |
| usp | loguniform_S14 | idle | years | 6 | 0.107 | 0.069 | 0.109 | 0.111 |
| usp | loguniform_S14 | idle | f_RO | 6 | 0.0 | 0.0 | 0.001 | 0.001 |
| usp | loguniform_S14 | idle | r | 6 | 0.0 | 0.0 | 0.004 | 0.004 |
| usp | loguniform_S14 | idle | duty_model | 6 | 0.051 | 0.035 | 0.071 | 0.073 |
| usp | loguniform_S14 | idle | impl | 6 | 0.012 | 0.007 | 0.389 | 0.399 |
| usp | loguniform_S14 | idle | kappa_u | 6 | 0.077 | 0.049 | 0.08 | 0.082 |
| usp | loguniform_S14 | idle | threshold | 6 | 0.0 | 0.0 | 0.0 | 0.0 |

Implementation, per design (sobol_impl_per_design.csv):

| family | amplitude | design | workload | ST impl | lo95 | hi95 |
|---|---|---|---|---|---|---|
| 7s | empirical_lab_weighted | aes | idle | 0.0143 | 0.0138 | 0.0148 |
| 7s | empirical_lab_weighted | aes | random | 0.0187 | 0.0179 | 0.0193 |
| 7s | empirical_lab_weighted | blake2s | idle | 0.0047 | 0.0045 | 0.0049 |
| 7s | empirical_lab_weighted | blake2s | random | 0.0021 | 0.002 | 0.0021 |
| 7s | empirical_lab_weighted | chacha | idle | 0.0007 | 0.0007 | 0.0008 |
| 7s | empirical_lab_weighted | chacha | random | 0.0012 | 0.0012 | 0.0013 |
| 7s | empirical_lab_weighted | picorv32 | idle | 0.0613 | 0.0589 | 0.0635 |
| 7s | empirical_lab_weighted | picorv32 | random | 0.0705 | 0.068 | 0.073 |
| 7s | empirical_lab_weighted | sha256 | idle | 0.0062 | 0.006 | 0.0064 |
| 7s | empirical_lab_weighted | sha256 | random | 0.0014 | 0.0013 | 0.0014 |
| 7s | empirical_lab_weighted | sha512 | idle | 0.0019 | 0.0019 | 0.002 |
| 7s | empirical_lab_weighted | sha512 | random | 0.003 | 0.0029 | 0.0031 |
| usp | loguniform_S14 | aes | idle | 0.0747 | 0.0727 | 0.0768 |
| usp | loguniform_S14 | aes | random | 0.4956 | 0.4822 | 0.5122 |
| usp | loguniform_S14 | blake2s | idle | 0.0103 | 0.01 | 0.0105 |
| usp | loguniform_S14 | blake2s | random | 0.0606 | 0.0589 | 0.0626 |
| usp | loguniform_S14 | chacha | idle | 0.0116 | 0.0113 | 0.0119 |
| usp | loguniform_S14 | chacha | random | 0.037 | 0.0362 | 0.0379 |
| usp | loguniform_S14 | picorv32 | idle | 0.3892 | 0.382 | 0.3993 |
| usp | loguniform_S14 | picorv32 | random | 0.569 | 0.5568 | 0.5827 |
| usp | loguniform_S14 | sha256 | idle | 0.0122 | 0.012 | 0.0126 |
| usp | loguniform_S14 | sha256 | random | 0.0241 | 0.0235 | 0.0246 |
| usp | loguniform_S14 | sha512 | idle | 0.0069 | 0.0067 | 0.0071 |
| usp | loguniform_S14 | sha512 | random | 0.0426 | 0.0416 | 0.0436 |

## Per design (bands.csv, amplitude: empirical per laboratory at 28 nm)

| family | amplitude | design | workload | implementations | P5 | P50 | P95 | P95 x pop |
|---|---|---|---|---|---|---|---|---|
| 7s | empirical_lab_weighted | aes | idle | 6 | 1.748 | 4.129 | 8.691 | 11.386 |
| 7s | empirical_lab_weighted | aes | random | 6 | 1.69 | 4.051 | 8.241 | 10.796 |
| 7s | empirical_lab_weighted | blake2s | idle | 6 | 1.524 | 3.811 | 9.315 | 12.203 |
| 7s | empirical_lab_weighted | blake2s | random | 6 | 1.736 | 4.091 | 8.035 | 10.525 |
| 7s | empirical_lab_weighted | chacha | idle | 6 | 1.792 | 4.435 | 9.508 | 12.455 |
| 7s | empirical_lab_weighted | chacha | random | 6 | 1.809 | 4.356 | 8.697 | 11.393 |
| 7s | empirical_lab_weighted | picorv32 | idle | 7 | 1.544 | 4.057 | 8.969 | 11.75 |
| 7s | empirical_lab_weighted | picorv32 | random | 7 | 1.528 | 3.847 | 8.51 | 11.148 |
| 7s | empirical_lab_weighted | sha256 | idle | 6 | 1.789 | 4.469 | 9.418 | 12.338 |
| 7s | empirical_lab_weighted | sha256 | random | 6 | 1.693 | 4.023 | 8.064 | 10.563 |
| 7s | empirical_lab_weighted | sha512 | idle | 7 | 1.686 | 4.278 | 9.405 | 12.321 |
| 7s | empirical_lab_weighted | sha512 | random | 7 | 1.703 | 4.092 | 8.004 | 10.486 |
| usp | loguniform_S14 | aes | idle | 6 | 2.799 | 3.743 | 4.998 | 6.497 |
| usp | loguniform_S14 | aes | random | 6 | 0.989 | 1.986 | 3.047 | 3.961 |
| usp | loguniform_S14 | blake2s | idle | 6 | 3.06 | 4.055 | 5.327 | 6.926 |
| usp | loguniform_S14 | blake2s | random | 6 | 1.077 | 1.487 | 2.023 | 2.629 |
| usp | loguniform_S14 | chacha | idle | 6 | 3.07 | 4.064 | 5.363 | 6.972 |
| usp | loguniform_S14 | chacha | random | 6 | 1.393 | 1.856 | 2.454 | 3.19 |
| usp | loguniform_S14 | picorv32 | idle | 6 | 2.115 | 3.536 | 4.878 | 6.342 |
| usp | loguniform_S14 | picorv32 | random | 6 | 1.35 | 2.708 | 3.935 | 5.116 |
| usp | loguniform_S14 | sha256 | idle | 6 | 3.055 | 4.037 | 5.319 | 6.914 |
| usp | loguniform_S14 | sha256 | random | 6 | 0.919 | 1.294 | 1.79 | 2.327 |
| usp | loguniform_S14 | sha512 | idle | 6 | 3.074 | 4.054 | 5.333 | 6.933 |
| usp | loguniform_S14 | sha512 | random | 6 | 0.943 | 1.324 | 1.829 | 2.378 |

## Provenance

Sources:

- Vivado runs 20261102T093407Z_activity_spreadwl_a35t, 20261103T165536Z_activity_spreadwl_zu3eg, 20261104T115256Z_activity_tightb_a35t, 20261104T133544Z_activity_tightb_zu3eg (activity-14)
- Saltelli et al., Comput. Phys. Commun. 181 (2010) 259-270; Jansen, Comput. Phys. Commun. 117 (1999) 35-43
- docs/review_2026-10-31/REVIEW.md audit findings B1, B2, B6, B7; studies S23, S24, S27, S29

Inputs (SHA-256):

- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T093407Z_activity_spreadwl_a35t/arcs.csv` b5bf4499f9146c9a
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T093407Z_activity_spreadwl_a35t/design_paths.csv` 2a32804f2440d6cc
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T093407Z_activity_spreadwl_a35t/net_activity.csv` 5e8543253e23f1d4
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261103T165536Z_activity_spreadwl_zu3eg/arcs.csv` 5b63a68c4785d851
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261103T165536Z_activity_spreadwl_zu3eg/design_paths.csv` 90f0e8d4816db1f6
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261103T165536Z_activity_spreadwl_zu3eg/net_activity.csv` cd6f4525ac99a764
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T115256Z_activity_tightb_a35t/arcs.csv` ea3586c086bea602
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T115256Z_activity_tightb_a35t/design_paths.csv` d77f8aa0ec44a6b3
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T115256Z_activity_tightb_a35t/net_activity.csv` 2b30a711f9853240
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T133544Z_activity_tightb_zu3eg/arcs.csv` 7ea5ae0912c9eaa1
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T133544Z_activity_tightb_zu3eg/design_paths.csv` c06ddda2e0df0326
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T133544Z_activity_tightb_zu3eg/net_activity.csv` 8580967c71c3a679
- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `scripts/s15_element_model_v2.py` 4dc776e91e5f2b69
- `scripts/s18_uncertainty_budget.py` f2cc97cd38a00cd4
- `scripts/s24_usp_sensitivity.py` 8174ddeaadc3a2ea
- `scripts/s27_budget_v2.py` 7c46ddffa3979847
- `scripts/s31_budget_v3.py` 32d30a191f535f80
- `studies/S23_amplitude_28nm_v2/distributions.csv` fe105a4275bf1bfc
- `studies/S23_amplitude_28nm_v2/evidence.csv` 680b80ca20098395
- `studies/S24_usp_sensitivity/kappa_growth.csv` be30e341daa69eac
- `studies/S27_budget_v2/band_summary.csv` 84c8ec1119b0906c

Outputs: listed with SHA-256 in `study.json`.
