# S18: Uncertainty budget of the end-of-life margin (Monte Carlo + Sobol)

| | |
|---|---|
| Study | S18 |
| Status | complete |
| Started (UTC) | 2026-10-27T10:51:15+00:00 |
| Finished (UTC) | 2026-10-27T10:54:25+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `3a29405b8b` |
| Command | `s18_uncertainty_budget.py <runs> <registry> <plan> 4096` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** Over the sourced ranges of the uncertain inputs, what is the band of the activity-aware end-of-life margin of every design-condition, and which input dominates its variance?

## Method
Per design-condition (the 160 of S15) the per-path sums S_L (logic, incl. the 7 series LUT pin delay) and
S_R (routing) of model v2 are formed once; the margin is then a closed function of the inputs (module docstring).
Inputs and ranges (inputs.csv):

| family | input | low | high | distribution | source |
|---|---|---|---|---|---|
| 7s | s_data | 0.542 | 2.618 | log-uniform | S16 summary.csv: external 28 nm datasets / Coutet model (all except Cook) |
| 7s | V | 1.0 | 1.05 | uniform | AMD DS181 Table 2: VCCINT 1.00 V nominal, 1.05 V maximum (-1 grade) |
| 7s | years | 10.0 | 20.0 | uniform | S17: AMD WP517 10 y to the paper's 20 y |
| 7s | f_RO | 0.26 | 0.35 | uniform | analyze_aged.py docstring: pin-corrected Coutet packing, run 5, xc7a 0.26-0.35 |
| 7s | r | 0.4737 | 0.6667 | uniform | params/path_mapping_factors.yaml routing_to_lut_ratio.range_used (Sobas 2023 p. 143, Stott 2010 via Sobas p. 52) |
| 7s | w_duty | 0.0 | 1.0 | uniform | S15: duty table 1.10 V (0) to 1.50 V (1), Coutet Fig. 105 via S13 |
| 7s | w_freq | 0.0 | 1.0 | uniform | S15: frequency factor off (0) to on (1), Coutet Fig. 103 via S13 |
| usp | s_data | 0.882 | 1.494 | log-uniform | S14 drift.csv at 0.876 V: ESREF 2025 HT long / thesis to HT short / thesis |
| usp | V | 0.85 | 0.876 | uniform | DS925 v1.30 Table 2: VCCINT 0.850 V typical, 0.876 V maximum (-1I) |
| usp | years | 10.0 | 20.0 | uniform | S17: AMD WP517 10 y to the paper's 20 y |
| usp | f_RO | 0.61 | 0.64 | uniform | S14: thesis Fig. 3.27 (L1 B 0.61, L2 XB 0.64) |
| usp | r | 0.4737 | 0.6667 | uniform | params/path_mapping_factors.yaml routing_to_lut_ratio.range_used (Sobas 2023 p. 143, Stott 2010 via Sobas p. 52) |
| usp | kappa | 2.41 | 3.25 | uniform | S14 kappa.csv: measured 16 nm kappa 2000-4000 h; scales the duty factor D |

Monte Carlo with N = 4096 base samples (seed 20261027); Sobol indices: first order (Saltelli 2010),
total (Jansen 1999), each design-condition separately (36864 / 32768 evaluations for 28 / 16 nm).

## Results
Check: at the S15 constants the closed form reproduces the S15 v2_activity margin of every design-condition
within a factor 1.0007 (check_vs_s15.csv; the g of 28 nm differs by the 1.05 V / 8766 h-per-year evaluation).

Margin band (band_summary.csv, % of the period; medians over the design-conditions):

| family | n | median P5 | median P50 | median P95 | largest P95 |
|---|---|---|---|---|---|
| 7s | 79 | 1.9 | 3.867 | 7.946 | 9.776 |
| usp | 81 | 0.802 | 1.08 | 1.462 | 4.063 |

Sobol indices (sobol_summary.csv, medians over the design-conditions):

| family | input | n | median S1 | median ST | largest ST |
|---|---|---|---|---|---|
| 7s | s_data | 79 | 0.959 | 0.972 | 1.023 |
| 7s | V | 79 | 0.001 | 0.002 | 0.002 |
| 7s | years | 79 | 0.013 | 0.017 | 0.018 |
| 7s | f_RO | 79 | 0.001 | 0.001 | 0.001 |
| 7s | r | 79 | 0.001 | 0.002 | 0.006 |
| 7s | w_duty | 79 | 0.006 | 0.01 | 0.091 |
| 7s | w_freq | 79 | 0.0 | 0.0 | 0.001 |
| usp | s_data | 81 | 0.697 | 0.687 | 0.72 |
| usp | V | 81 | 0.013 | 0.015 | 0.018 |
| usp | years | 81 | 0.08 | 0.076 | 0.086 |
| usp | f_RO | 81 | 0.0 | 0.001 | 0.001 |
| usp | r | 81 | 0.0 | 0.003 | 0.011 |
| usp | kappa | 81 | 0.218 | 0.221 | 0.238 |

## Findings
1. 28 nm: the 90 % band of the margin is 1.90-7.95 % of the period (medians); the largest P95 of any
   design-condition is 9.78 %. The dominant input is s_data (median total index 0.97).
2. 16 nm: 0.80-1.46 % (largest P95 4.06 %); dominant input s_data (median total index 0.69).
3. Inputs with total index below 0.05 can be fixed at any value of their range without changing the result.

## Limitations
- Uniform / log-uniform distributions inside the ranges are assumptions; the ranges are sourced.
- The per-path sums use the S15 element model (worst edge per element; cell stress from the output net).
- The 28 nm duty-table and frequency choices are mixed linearly between the two tables (an interpolation of a
  discrete choice).
- Temperature is fixed at 100 degC (the design condition), not sampled.

## Provenance

Sources:

- Saltelli et al., Comput. Phys. Commun. 181 (2010) 259-270 (first-order estimator); Jansen, Comput. Phys. Commun. 117 (1999) 35-43 (total-effect estimator)

Inputs (SHA-256):

- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/PLAN_20261025T081610Z.md` ced5c93255450d8d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/study_registry.csv` b90c6258159adb72
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261017T125327Z_activity/design_paths.csv` bee34d8b9750636a
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261017T125327Z_activity/net_activity.csv` 8e08dcce6f3ed2e3
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261020T015618Z_activity_act_zu3eg/design_paths.csv` 080f1ddf759aecee
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261020T015618Z_activity_act_zu3eg/net_activity.csv` 4e608ec97258310c
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261022T120331Z_activity_wl_a35t/design_paths.csv` 6074c7cce05dcf15
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261022T120331Z_activity_wl_a35t/net_activity.csv` 76e6f157ba48a055
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261022T120331Z_activity_wl_zu3eg/design_paths.csv` dddf7ea42bdb07f7
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261022T120331Z_activity_wl_zu3eg/net_activity.csv` c5c5f8a58e5a30e8
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261024T122427Z_activity_tim_a35t/design_paths.csv` 412e5ff051b0f72e
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261024T122427Z_activity_tim_a35t/net_activity.csv` 4cb3af42fb7b5024
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261024T122427Z_activity_tim_zu3eg/design_paths.csv` 6e0846fb7dcd2245
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261024T122427Z_activity_tim_zu3eg/net_activity.csv` 0152c21c7e2893e6
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T081618Z_activity_simlen_a35t/design_paths.csv` 16cf361bd220c691
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T081618Z_activity_simlen_a35t/net_activity.csv` 14b16f2f6db92611
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T081618Z_activity_simlen_zu3eg/design_paths.csv` 6dee0295b09fcb4c
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T081618Z_activity_simlen_zu3eg/net_activity.csv` b3e111e2009be844
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T095925Z_activity_act6_a35t/design_paths.csv` d046a7b92fd190af
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T095925Z_activity_act6_a35t/net_activity.csv` fd6bf43c560e734d
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T105903Z_activity_act6_zu3eg/design_paths.csv` 48f2e257bb3c7259
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T105903Z_activity_act6_zu3eg/net_activity.csv` 5bbe592f0f572d9d
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T112929Z_activity_mix_a35t/design_paths.csv` e889bf7a695b811c
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T112929Z_activity_mix_a35t/net_activity.csv` 6b40ef6511646d00
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T130833Z_activity_mix_zu3eg/design_paths.csv` 5c45af8099c0927d
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T130833Z_activity_mix_zu3eg/net_activity.csv` 38fa2962b9ca061a
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T132459Z_activity_mit_a35t/design_paths.csv` 5881cda8b375eadb
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T132459Z_activity_mit_a35t/net_activity.csv` a8d1a5556399c943
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T145557Z_activity_mit_zu3eg/design_paths.csv` 05aa89686ea80d7b
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T145557Z_activity_mit_zu3eg/net_activity.csv` 2a9cc90d81e427b8
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T152603Z_activity_seeds_a35t/design_paths.csv` 83c6606eca62ea25
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T152603Z_activity_seeds_a35t/net_activity.csv` 9dca5c952a210d60
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T173038Z_activity_seeds_zu3eg/design_paths.csv` be547efc0f62998a
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T173038Z_activity_seeds_zu3eg/net_activity.csv` 6f2c6bb37cd6a63c
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T174449Z_activity_kpaths_a35t/design_paths.csv` 777f8c7f815ec0d1
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T174449Z_activity_kpaths_a35t/net_activity.csv` ac08ca7c35363c24
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T184856Z_activity_kpaths_zu3eg/design_paths.csv` 7dda0f47e34c4394
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T184856Z_activity_kpaths_zu3eg/net_activity.csv` 8e7415b742d2ae77
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T211312Z_activity_power_a35t/design_paths.csv` 777f8c7f815ec0d1
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T211312Z_activity_power_a35t/net_activity.csv` c1458f632f02b9e5
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T212007Z_activity_power_zu3eg/design_paths.csv` 7dda0f47e34c4394
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T212007Z_activity_power_zu3eg/net_activity.csv` b15c59c1a8b06de9
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T225130Z_activity_clock_a35t/design_paths.csv` 04288ed8d285eea4
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T225130Z_activity_clock_a35t/net_activity.csv` 35aad251aa976524
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T232843Z_activity_clock_zu3eg/design_paths.csv` ced360a2ecdca353
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T232843Z_activity_clock_zu3eg/net_activity.csv` 1187e05651eea123
- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `params/path_mapping_factors.yaml` e316e3651ccaa413
- `scripts/s15_element_model_v2.py` 019bda55dc76a8aa
- `scripts/s18_uncertainty_budget.py` f2cc97cd38a00cd4
- `studies/S14_usp_parameters/drift.csv` d89e318c2db3d0a5
- `studies/S14_usp_parameters/kappa.csv` 454b29d46a75ea3d
- `studies/S16_interdataset_28nm/summary.csv` 88ca9f12a7f0b98d
- `studies/S17_horizon_profiles/profiles.csv` ab7ae0b2bf94b17d

Outputs: listed with SHA-256 in `study.json`.
