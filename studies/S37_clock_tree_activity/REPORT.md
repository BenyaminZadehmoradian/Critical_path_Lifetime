# S37: Setup margin and hold slack with a routed clock tree and simulated activity

| | |
|---|---|
| Study | S37 (run 1) |
| Status | complete |
| Started (UTC) | 2026-12-24T15:50:20+00:00 |
| Finished (UTC) | 2026-12-24T15:50:30+00:00 |
| Implemented by | claude-opus-5-6 (configured session model; Claude Code, Anthropic) |
| Code commit | `1f5df4b48f` |
| Command | `python3 scripts/s37_clock_tree_activity.py <20261122T063637Z_activity_clktree_a35t> <20261208T184601Z_activity_clktree_picorv32_a35t> <20261209T161328Z_activity_clktree_zu3eg>` |
| Python / numpy | 3.13.18 / 2.5.3 |

**Question.** With the clock through a global buffer and routed clock branches, how much does clock-tree ageing change the setup margin of the eight designs, and can ageing violate hold?

## Setup

| part | case | designs | median_margin_data_only_pct | median_margin_with_clock_pct | median_clock_effect_pp | min_clock_effect_pp | max_clock_effect_pp | largest_effect_by_name_pp |
|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | random | 8 | 3.683 | 3.681 | 0.015 | -0.009 | 0.057 | 0.045 |
| xc7a35tcpg236-1 | idle | 8 | 4.482 | 4.497 | 0.015 | -0.009 | 0.057 | 0.045 |
| xc7a35tcpg236-1 | bound | 8 | 4.787 | 4.805 | 0.015 | -0.009 | 0.057 | 0.045 |
| xczu3eg-sbva484-1-i | random | 8 | 1.074 | 1.098 | 0.024 | 0.005 | 0.072 | 0.088 |
| xczu3eg-sbva484-1-i | idle | 8 | 2.883 | 2.903 | 0.024 | 0.005 | 0.072 | 0.088 |
| xczu3eg-sbva484-1-i | bound | 8 | 2.967 | 2.991 | 0.024 | 0.005 | 0.072 | 0.088 |

Margins: (WNS - aged WNS) / critical delay in % at the shortest period of each design with the routed clock. clock_effect: margin with minus
without clock-tree ageing (positive: the clock tree makes it larger). by_name: the same with the element removal of S21 / S26.
Check: the clock delays summed from the reports equal Vivado's SCD and DCD within 1 ps.

| part | design | case | period_ns | wns_ns | paths | saif_matched_share | margin_data_only_pct | margin_with_clock_pct | clock_effect_pp | clock_effect_by_name_pp | skew_of_worst_aged_path_ns | skew_change_of_it_ps | largest_skew_change_ps |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | random | 10.0 | 0.195 | 100 | 1.0 | 3.685 | 3.676 | -0.009 | 0.008 | 0.045 | 0.89 | 2.6 |
| xc7a35tcpg236-1 | aes | idle | 10.0 | 0.195 | 100 | 1.0 | 4.295 | 4.286 | -0.009 | 0.008 | 0.045 | 0.89 | 2.6 |
| xc7a35tcpg236-1 | aes | bound | 10.0 | 0.195 | 100 | 1.0 | 4.456 | 4.447 | -0.009 | 0.008 | 0.045 | 0.89 | 2.6 |
| xc7a35tcpg236-1 | blake2s | random | 16.718 | 0.15 | 100 | 1.0 | 3.681 | 3.686 | 0.005 | 0.0 | -0.033 | -0.87 | 2.97 |
| xc7a35tcpg236-1 | blake2s | idle | 16.718 | 0.15 | 100 | 1.0 | 4.665 | 4.67 | 0.005 | 0.0 | -0.033 | -0.87 | 2.97 |
| xc7a35tcpg236-1 | blake2s | bound | 16.718 | 0.15 | 100 | 1.0 | 4.84 | 4.845 | 0.005 | 0.0 | -0.033 | -0.87 | 2.97 |
| xc7a35tcpg236-1 | chacha | random | 14.164 | 0.061 | 100 | 1.0 | 4.168 | 4.185 | 0.017 | 0.0 | -0.1 | -2.42 | 4.87 |
| xc7a35tcpg236-1 | chacha | idle | 14.164 | 0.061 | 100 | 1.0 | 4.464 | 4.481 | 0.017 | 0.0 | -0.1 | -2.42 | 4.87 |
| xc7a35tcpg236-1 | chacha | bound | 14.164 | 0.061 | 100 | 1.0 | 4.764 | 4.781 | 0.017 | 0.0 | -0.1 | -2.42 | 4.87 |
| xc7a35tcpg236-1 | picorv32 | random | 5.12 | 0.083 | 100 | 0.9656 | 4.018 | 4.075 | 0.057 | 0.0 | -0.139 | -2.87 | 3.45 |
| xc7a35tcpg236-1 | picorv32 | idle | 5.12 | 0.083 | 100 | 0.9656 | 3.635 | 3.692 | 0.057 | 0.0 | -0.139 | -2.87 | 3.45 |
| xc7a35tcpg236-1 | picorv32 | bound | 5.12 | 0.083 | 100 | 0.9656 | 4.277 | 4.334 | 0.057 | 0.0 | -0.139 | -2.87 | 3.45 |
| xc7a35tcpg236-1 | serv | random | 5.419 | 0.03 | 100 | 1.0 | 3.881 | 3.893 | 0.012 | 0.045 | -0.027 | -0.64 | 0.95 |
| xc7a35tcpg236-1 | serv | idle | 5.419 | 0.03 | 100 | 1.0 | 3.586 | 3.598 | 0.012 | 0.045 | -0.027 | -0.64 | 0.95 |
| xc7a35tcpg236-1 | serv | bound | 5.419 | 0.03 | 100 | 1.0 | 4.369 | 4.381 | 0.012 | 0.045 | -0.027 | -0.64 | 0.95 |
| xc7a35tcpg236-1 | sha256 | random | 12.117 | 0.093 | 100 | 1.0 | 3.582 | 3.602 | 0.02 | 0.034 | -0.102 | -2.42 | 2.94 |
| xc7a35tcpg236-1 | sha256 | idle | 12.117 | 0.093 | 100 | 1.0 | 4.799 | 4.819 | 0.02 | 0.034 | -0.102 | -2.42 | 2.94 |
| xc7a35tcpg236-1 | sha256 | bound | 12.117 | 0.093 | 100 | 1.0 | 5.053 | 5.074 | 0.02 | 0.034 | -0.102 | -2.42 | 2.94 |
| xc7a35tcpg236-1 | sha512 | random | 14.04 | 0.104 | 100 | 1.0 | 3.529 | 3.549 | 0.02 | 0.019 | -0.117 | -2.79 | 2.88 |
| xc7a35tcpg236-1 | sha512 | idle | 14.04 | 0.104 | 100 | 1.0 | 4.569 | 4.589 | 0.02 | 0.019 | -0.117 | -2.79 | 2.88 |
| xc7a35tcpg236-1 | sha512 | bound | 14.04 | 0.104 | 100 | 1.0 | 4.809 | 4.829 | 0.02 | 0.019 | -0.117 | -2.79 | 2.88 |
| xc7a35tcpg236-1 | xgmii_tx | random | 5.366 | 0.035 | 100 | 1.0 | 3.55 | 3.563 | 0.013 | 0.0 | -0.029 | -0.68 | 2.4 |
| xc7a35tcpg236-1 | xgmii_tx | idle | 5.366 | 0.035 | 100 | 1.0 | 4.5 | 4.513 | 0.013 | 0.0 | -0.029 | -0.68 | 2.4 |
| xc7a35tcpg236-1 | xgmii_tx | bound | 5.366 | 0.035 | 100 | 1.0 | 4.895 | 4.908 | 0.013 | 0.0 | -0.029 | -0.68 | 2.4 |
| xczu3eg-sbva484-1-i | aes | random | 3.367 | 0.019 | 100 | 1.0 | 1.592 | 1.611 | 0.019 | 0.038 | -0.095 | -0.65 | 0.81 |
| xczu3eg-sbva484-1-i | aes | idle | 3.367 | 0.019 | 100 | 1.0 | 2.887 | 2.906 | 0.019 | 0.038 | -0.095 | -0.65 | 0.81 |
| xczu3eg-sbva484-1-i | aes | bound | 3.367 | 0.019 | 100 | 1.0 | 2.929 | 2.949 | 0.019 | 0.038 | -0.095 | -0.65 | 0.81 |
| xczu3eg-sbva484-1-i | blake2s | random | 6.508 | 0.046 | 100 | 1.0 | 0.942 | 0.962 | 0.02 | 0.0 | -0.189 | -1.27 | 1.35 |
| xczu3eg-sbva484-1-i | blake2s | idle | 6.508 | 0.046 | 100 | 1.0 | 2.88 | 2.9 | 0.02 | 0.0 | -0.189 | -1.27 | 1.35 |
| xczu3eg-sbva484-1-i | blake2s | bound | 6.508 | 0.046 | 100 | 1.0 | 2.922 | 2.941 | 0.02 | 0.0 | -0.189 | -1.27 | 1.35 |
| xczu3eg-sbva484-1-i | chacha | random | 5.233 | 0.017 | 100 | 1.0 | 1.339 | 1.367 | 0.029 | 0.0 | -0.223 | -1.49 | 1.56 |
| xczu3eg-sbva484-1-i | chacha | idle | 5.233 | 0.017 | 100 | 1.0 | 2.95 | 2.979 | 0.029 | 0.0 | -0.223 | -1.49 | 1.56 |
| xczu3eg-sbva484-1-i | chacha | bound | 5.233 | 0.017 | 100 | 1.0 | 3.006 | 3.034 | 0.029 | 0.0 | -0.223 | -1.49 | 1.56 |
| xczu3eg-sbva484-1-i | picorv32 | random | 1.726 | 0.002 | 100 | 0.9706 | 2.675 | 2.709 | 0.034 | 0.088 | -0.085 | -0.58 | 0.93 |
| xczu3eg-sbva484-1-i | picorv32 | idle | 1.726 | 0.002 | 100 | 0.9706 | 2.675 | 2.709 | 0.034 | 0.088 | -0.085 | -0.58 | 0.93 |
| xczu3eg-sbva484-1-i | picorv32 | bound | 1.726 | 0.002 | 100 | 0.9706 | 2.675 | 2.709 | 0.034 | 0.088 | -0.085 | -0.58 | 0.93 |
| xczu3eg-sbva484-1-i | serv | random | 1.747 | 0.022 | 100 | 1.0 | 1.206 | 1.234 | 0.027 | 0.068 | -0.068 | -0.47 | 0.92 |
| xczu3eg-sbva484-1-i | serv | idle | 1.747 | 0.022 | 100 | 1.0 | 2.762 | 2.789 | 0.027 | 0.068 | -0.068 | -0.47 | 0.92 |
| xczu3eg-sbva484-1-i | serv | bound | 1.747 | 0.022 | 100 | 1.0 | 3.124 | 3.151 | 0.027 | 0.068 | -0.068 | -0.47 | 0.92 |
| xczu3eg-sbva484-1-i | sha256 | random | 4.763 | 0.095 | 100 | 1.0 | 0.903 | 0.921 | 0.019 | 0.036 | -0.129 | -0.87 | 0.91 |
| xczu3eg-sbva484-1-i | sha256 | idle | 4.763 | 0.095 | 100 | 1.0 | 3.015 | 3.034 | 0.019 | 0.036 | -0.129 | -0.87 | 0.91 |
| xczu3eg-sbva484-1-i | sha256 | bound | 4.763 | 0.095 | 100 | 1.0 | 3.048 | 3.067 | 0.019 | 0.036 | -0.129 | -0.87 | 0.91 |
| xczu3eg-sbva484-1-i | sha512 | random | 5.505 | 0.046 | 100 | 1.0 | 0.93 | 0.935 | 0.005 | 0.02 | -0.036 | -0.26 | 0.48 |
| xczu3eg-sbva484-1-i | sha512 | idle | 5.505 | 0.046 | 100 | 1.0 | 3.105 | 3.11 | 0.005 | 0.02 | -0.036 | -0.26 | 0.48 |
| xczu3eg-sbva484-1-i | sha512 | bound | 5.505 | 0.046 | 100 | 1.0 | 3.175 | 3.18 | 0.005 | 0.02 | -0.036 | -0.26 | 0.48 |
| xczu3eg-sbva484-1-i | xgmii_tx | random | 1.928 | 0.006 | 100 | 1.0 | 0.728 | 0.8 | 0.072 | 0.0 | -0.208 | -1.39 | 1.4 |
| xczu3eg-sbva484-1-i | xgmii_tx | idle | 1.928 | 0.006 | 100 | 1.0 | 2.437 | 2.51 | 0.072 | 0.0 | -0.208 | -1.39 | 1.4 |
| xczu3eg-sbva484-1-i | xgmii_tx | bound | 1.928 | 0.006 | 100 | 1.0 | 2.537 | 2.609 | 0.072 | 0.0 | -0.208 | -1.39 | 1.4 |

## Hold

| part | design | period_ns | paths | saif_matched_share | fresh_worst_hold_ns | aged_random_ns | aged_idle_ns | aged_bound_ns | aged_no_data_ageing_ns | aged_best_edge_ns | worst_change_ps | aged_no_data_by_name_ns | largest_skew_ns | largest_skew_change_ps | slack_of_last_reported_path_ns | skew_a_further_path_would_need_ns | hold_met_in_all_cases |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | 10.0 | 100 | 1.0 | 0.05 | 0.0573 | 0.0624 | 0.063 | 0.0441 | 0.0477 | -5.85 | 0.0441 | 0.267 | 5.96 | 0.269 | 10.19 | yes |
| xc7a35tcpg236-1 | blake2s | 16.718 | 100 | 1.0 | 0.048 | 0.0555 | 0.0605 | 0.0612 | 0.0417 | 0.0454 | -6.26 | 0.048 | 0.271 | 6.45 | 0.168 | 5.35 | yes |
| xc7a35tcpg236-1 | chacha | 14.164 | 100 | 1.0 | 0.093 | 0.102 | 0.1076 | 0.1084 | 0.0868 | 0.0908 | -6.2 | 0.0868 | 0.276 | 6.45 | 0.186 | 4.29 | yes |
| xc7a35tcpg236-1 | picorv32 | 5.12 | 100 | 0.9658 | 0.075 | 0.0867 | 0.0889 | 0.0897 | 0.0694 | 0.0732 | -5.62 | 0.075 | 0.291 | 5.91 | 0.267 | 9.85 | yes |
| xc7a35tcpg236-1 | serv | 5.419 | 100 | 1.0 | 0.144 | 0.1548 | 0.1581 | 0.1586 | 0.1437 | 0.1465 | -0.33 | 0.144 | 0.039 | 0.86 | 0.314 | 8.42 | yes |
| xc7a35tcpg236-1 | sha256 | 12.117 | 100 | 1.0 | 0.061 | 0.0674 | 0.072 | 0.0726 | 0.0549 | 0.0582 | -6.05 | 0.0549 | 0.279 | 6.39 | 0.174 | 5.26 | yes |
| xc7a35tcpg236-1 | sha512 | 14.04 | 100 | 1.0 | 0.027 | 0.0344 | 0.039 | 0.0397 | 0.0208 | 0.0243 | -6.19 | 0.027 | 0.291 | 6.79 | 0.139 | 5.12 | yes |
| xc7a35tcpg236-1 | xgmii_tx | 5.366 | 100 | 1.0 | 0.228 | 0.2403 | 0.2434 | 0.2439 | 0.2279 | 0.2309 | -0.07 | 0.228 | 0.064 | 1.36 | 0.686 | 22.67 | yes |
| xczu3eg-sbva484-1-i | aes | 3.367 | 100 | 1.0 | 0.052 | 0.0543 | 0.0558 | 0.0558 | 0.0519 | 0.0483 | -3.69 | 0.0512 | 0.166 | 1.11 | 0.09 | 6.34 | yes |
| xczu3eg-sbva484-1-i | blake2s | 6.508 | 100 | 1.0 | 0.033 | 0.0338 | 0.0358 | 0.0358 | 0.0329 | 0.0315 | -1.47 | 0.0324 | 0.17 | 1.14 | 0.059 | 4.18 | yes |
| xczu3eg-sbva484-1-i | chacha | 5.233 | 100 | 1.0 | 0.044 | 0.0449 | 0.0481 | 0.0481 | 0.0437 | 0.0416 | -2.37 | 0.0434 | 0.11 | 0.73 | 0.078 | 5.54 | yes |
| xczu3eg-sbva484-1-i | picorv32 | 1.726 | 100 | 1.0 | 0.053 | 0.054 | 0.0564 | 0.0564 | 0.0528 | 0.0511 | -1.85 | 0.053 | 0.055 | 0.37 | 0.081 | 4.54 | yes |
| xczu3eg-sbva484-1-i | serv | 1.747 | 100 | 1.0 | 0.04 | 0.0428 | 0.0433 | 0.0433 | 0.0399 | 0.0383 | -1.74 | 0.0393 | 0.112 | 0.76 | 0.132 | 14.26 | yes |
| xczu3eg-sbva484-1-i | sha256 | 4.763 | 100 | 1.0 | 0.025 | 0.0259 | 0.0286 | 0.0286 | 0.0247 | 0.0228 | -2.17 | 0.0241 | 0.128 | 0.86 | 0.065 | 6.42 | yes |
| xczu3eg-sbva484-1-i | sha512 | 5.505 | 100 | 1.0 | 0.016 | 0.0167 | 0.0208 | 0.0208 | 0.0153 | 0.0127 | -3.33 | 0.0144 | 0.19 | 1.27 | 0.057 | 6.75 | yes |
| xczu3eg-sbva484-1-i | xgmii_tx | 1.928 | 100 | 1.0 | 0.049 | 0.0531 | 0.0524 | 0.0531 | 0.0487 | 0.0466 | -2.41 | 0.049 | 0.102 | 0.68 | 0.2 | 23.35 | yes |

Hold violated by ageing: 0 of 16 design-part pairs. Every column takes the worst of the 100 reported paths (fast corner). 'aged_no_data_ageing'
keeps the data path fresh, 'aged_best_edge' ages it by the smallest measured edge factor (28 nm 0.296, 16 nm -1.246; negative: faster).
'skew_a_further_path_would_need': a path that is not reported has at least the slack of the last reported one; it could only fall below
the smaller of these two columns with at least this skew (data path fresh).

## Limits

- The ageing coefficients were measured at one supply and are relative to nominal delays; they are applied unchanged to the fast corner.
- Clock buffers and clock routing age by no published 28/16 nm model of their own; they take the logic and routing coefficients at duty 0.5.
- One BUFG, no gated clock (S30 covers gated and disabled clocks).

## Provenance

Sources:

- AMD UG906, Clock Pessimism Removal; studies S15 (model v2), S21, S26 (earlier in-context checks), S13 / S14 (edge factors)

Inputs (SHA-256):

- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `scripts/s15_element_model_v2.py` a160d0ac1c857928
- `scripts/s21_incontext_clock.py` a6c6e83648c3a1d3
- `scripts/s26_checks_v2.py` 6dd0592d1eb50b8d
- `scripts/s37_clock_tree_activity.py` 94a0fd1e061609d2
- `vivado/local_run/analyze_clock.py` 1d59900c41692fb6
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/arcs.csv` 0d9126640753d17f
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/clk_props.csv` 7dd6d579cc1cd84b
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/periods.csv` a9175f7be569f05c
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/reports/clk_hold_aes.ck.random.xc7a35tcpg236-1.txt` 2ca43f44029f6afa
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/reports/clk_hold_blake2s.ck.random.xc7a35tcpg236-1.txt` 95dbb61b7d440b14
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/reports/clk_hold_chacha.ck.random.xc7a35tcpg236-1.txt` b2818a817a7336c6
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/reports/clk_hold_serv.ck.random.xc7a35tcpg236-1.txt` daa971931ec13aa2
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/reports/clk_hold_sha256.ck.random.xc7a35tcpg236-1.txt` 022adf9ceb0f05ca
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/reports/clk_hold_sha512.ck.random.xc7a35tcpg236-1.txt` 3fea2083eefc1c8c
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/reports/clk_hold_xgmii_tx.ck.random.xc7a35tcpg236-1.txt` 4bf237c36aed645b
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/reports/clk_setup_aes.ck.random.xc7a35tcpg236-1.txt` ae59dde01f5d7b25
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/reports/clk_setup_blake2s.ck.random.xc7a35tcpg236-1.txt` f6dc65ce85bc852f
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/reports/clk_setup_chacha.ck.random.xc7a35tcpg236-1.txt` 4e121fec638ce1cd
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/reports/clk_setup_serv.ck.random.xc7a35tcpg236-1.txt` 2a8ffb2ec9bb2e78
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/reports/clk_setup_sha256.ck.random.xc7a35tcpg236-1.txt` 764e429214b04702
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/reports/clk_setup_sha512.ck.random.xc7a35tcpg236-1.txt` f8e222a9a264b98b
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/reports/clk_setup_xgmii_tx.ck.random.xc7a35tcpg236-1.txt` 1eb8442e0a6640c1
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/sim_aes.ck.idle.xc7a35tcpg236-1/activity.saif` 940ff669cd755d76
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/sim_aes.ck.random.xc7a35tcpg236-1/activity.saif` 4c728d1fe9283cf3
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/sim_blake2s.ck.idle.xc7a35tcpg236-1/activity.saif` 22005c614fef7558
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/sim_blake2s.ck.random.xc7a35tcpg236-1/activity.saif` 198ba87d80b9e912
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/sim_chacha.ck.idle.xc7a35tcpg236-1/activity.saif` b384d4b6779081bd
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/sim_chacha.ck.random.xc7a35tcpg236-1/activity.saif` 06f88f4b3ada7682
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/sim_serv.ck.idle.xc7a35tcpg236-1/activity.saif` 1e47c849c8c310b1
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/sim_serv.ck.random.xc7a35tcpg236-1/activity.saif` 0eda2064949bac79
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/sim_sha256.ck.idle.xc7a35tcpg236-1/activity.saif` 463253bcd05e6cfe
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/sim_sha256.ck.random.xc7a35tcpg236-1/activity.saif` 253aa78ab3ba0798
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/sim_sha512.ck.idle.xc7a35tcpg236-1/activity.saif` d9ba836ce9addf48
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/sim_sha512.ck.random.xc7a35tcpg236-1/activity.saif` 101cc985caa1eb97
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/sim_xgmii_tx.ck.idle.xc7a35tcpg236-1/activity.saif` bd2d0909c5d7cf30
- `vivado/local_run/runs/20261122T063637Z_activity_clktree_a35t/sim_xgmii_tx.ck.random.xc7a35tcpg236-1/activity.saif` 90131b04d8fe8751
- `vivado/local_run/runs/20261208T184601Z_activity_clktree_picorv32_a35t/arcs.csv` 5790f0bae8a99fdb
- `vivado/local_run/runs/20261208T184601Z_activity_clktree_picorv32_a35t/clk_props.csv` 76799ca17ba1ccb2
- `vivado/local_run/runs/20261208T184601Z_activity_clktree_picorv32_a35t/periods.csv` 95e068c75a933b3d
- `vivado/local_run/runs/20261208T184601Z_activity_clktree_picorv32_a35t/reports/clk_hold_picorv32.ck.random.xc7a35tcpg236-1.txt` 05a84dda25c6d435
- `vivado/local_run/runs/20261208T184601Z_activity_clktree_picorv32_a35t/reports/clk_setup_picorv32.ck.random.xc7a35tcpg236-1.txt` abc5104749ce90a3
- `vivado/local_run/runs/20261208T184601Z_activity_clktree_picorv32_a35t/sim_picorv32.ck.idle.xc7a35tcpg236-1/activity.saif` d810efcd82591149
- `vivado/local_run/runs/20261208T184601Z_activity_clktree_picorv32_a35t/sim_picorv32.ck.random.xc7a35tcpg236-1/activity.saif` a28af78655264407
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/arcs.csv` 8dd6671d4c79b211
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/clk_props.csv` 9a66ed78ac88aa8d
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/periods.csv` 0866b6647134b40d
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_hold_aes.ck.random.xczu3eg-sbva484-1-i.txt` 8fa0edae54257462
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_hold_blake2s.ck.random.xczu3eg-sbva484-1-i.txt` c6da9c9080bfd95e
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_hold_chacha.ck.random.xczu3eg-sbva484-1-i.txt` fa55c592271892ac
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_hold_picorv32.ck.random.xczu3eg-sbva484-1-i.txt` efc2ca7da7155ae3
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_hold_serv.ck.random.xczu3eg-sbva484-1-i.txt` 1cb9c07b6a0a1e82
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_hold_sha256.ck.random.xczu3eg-sbva484-1-i.txt` 14e42812147a71ee
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_hold_sha512.ck.random.xczu3eg-sbva484-1-i.txt` 89cdd2c4a7ef6ed8
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_hold_xgmii_tx.ck.random.xczu3eg-sbva484-1-i.txt` 10e9fe8cde1a1cd7
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_setup_aes.ck.random.xczu3eg-sbva484-1-i.txt` bdaafb9163beb5ae
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_setup_blake2s.ck.random.xczu3eg-sbva484-1-i.txt` 1a5eae7b90d1b935
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_setup_chacha.ck.random.xczu3eg-sbva484-1-i.txt` 54316481fb642ba7
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_setup_picorv32.ck.random.xczu3eg-sbva484-1-i.txt` a92bd1afcafcf498
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_setup_serv.ck.random.xczu3eg-sbva484-1-i.txt` 65d76c40e81c02c6
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_setup_sha256.ck.random.xczu3eg-sbva484-1-i.txt` d95cc240b4528dc2
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_setup_sha512.ck.random.xczu3eg-sbva484-1-i.txt` 78be66e0a637e9c5
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/reports/clk_setup_xgmii_tx.ck.random.xczu3eg-sbva484-1-i.txt` 51e37c3ab37570fe
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_aes.ck.idle.xczu3eg-sbva484-1-i/activity.saif` 93206fb1b84e0a05
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_aes.ck.random.xczu3eg-sbva484-1-i/activity.saif` b761e4fef2010d70
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_blake2s.ck.idle.xczu3eg-sbva484-1-i/activity.saif` 8a6c5e195217c892
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_blake2s.ck.random.xczu3eg-sbva484-1-i/activity.saif` f32869bae40e83a0
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_chacha.ck.idle.xczu3eg-sbva484-1-i/activity.saif` 51e9a65d8e8d63d1
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_chacha.ck.random.xczu3eg-sbva484-1-i/activity.saif` 27d6e10dc228e232
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_picorv32.ck.idle.xczu3eg-sbva484-1-i/activity.saif` bfd933f5496aadff
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_picorv32.ck.random.xczu3eg-sbva484-1-i/activity.saif` 82fe0699a7a8b70b
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_serv.ck.idle.xczu3eg-sbva484-1-i/activity.saif` 5894e2de5a44b508
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_serv.ck.random.xczu3eg-sbva484-1-i/activity.saif` 9692c2a7b78bb56c
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_sha256.ck.idle.xczu3eg-sbva484-1-i/activity.saif` 3438c1e33742f081
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_sha256.ck.random.xczu3eg-sbva484-1-i/activity.saif` 513ddddce48d0396
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_sha512.ck.idle.xczu3eg-sbva484-1-i/activity.saif` 4234892497c84ce4
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_sha512.ck.random.xczu3eg-sbva484-1-i/activity.saif` 7c41d356b3f63a50
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_xgmii_tx.ck.idle.xczu3eg-sbva484-1-i/activity.saif` 8764c244df9b4d50
- `vivado/local_run/runs/20261209T161328Z_activity_clktree_zu3eg/sim_xgmii_tx.ck.random.xczu3eg-sbva484-1-i/activity.saif` 01f511a2c2136bd1

Outputs: listed with SHA-256 in `study.json`.
