# S38: Gated clock domain held disabled: setup and hold over six implementations per part

| | |
|---|---|
| Study | S38 (run 1) |
| Status | complete |
| Started (UTC) | 2026-12-24T16:04:38+00:00 |
| Finished (UTC) | 2026-12-24T16:04:40+00:00 |
| Implemented by | claude-opus-5-6 (configured session model; Claude Code, Anthropic) |
| Code commit | `23410089f9` |
| Command | `python3 scripts/s38_xdomain_spread.py <20261210T002034Z_xdomain>` |
| Python / numpy | 3.13.18 / 2.5.3 |

**Question.** How much setup and hold slack do paths within and between a free-running and a long-disabled gated clock domain lose, over five placer directives and the shortest period, with the shared clock path taken out by Vivado's CPR?

## Hold

| part | check | group | clock_scenario | implementations | smallest_aged_slack_ps | where | skew_loss_min_over_impl_ps | skew_loss_max_over_impl_ps | largest_slack_loss_of_a_path_ps | implementations_violated |
|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | hold | fa_fa | enabled | 6 | 18.7 | ExtraNetDelay_high/no_data | 0.8 | 5.4 | 5.4 | 0 |
| xc7a35tcpg236-1 | hold | fa_fa | disabled | 6 | 18.7 | ExtraNetDelay_high/no_data | 0.8 | 5.4 | 5.4 | 0 |
| xc7a35tcpg236-1 | hold | fa_fa | disabled_free_fresh | 6 | 24.0 | ExtraNetDelay_high/no_data | 0.0 | 0.0 | 0.0 | 0 |
| xc7a35tcpg236-1 | hold | fa_gb | enabled | 6 | 61.2 | ExtraTimingOpt/no_data | 6.6 | 6.9 | 6.9 | 0 |
| xc7a35tcpg236-1 | hold | fa_gb | disabled | 6 | 48.6 | ExtraTimingOpt/no_data | 19.7 | 20.3 | 20.3 | 0 |
| xc7a35tcpg236-1 | hold | fa_gb | disabled_free_fresh | 6 | 37.6 | ExtraTimingOpt/no_data | 30.5 | 30.6 | 30.6 | 0 |
| xc7a35tcpg236-1 | hold | gb_gb | enabled | 6 | 76.8 | WLDrivenBlockPlacement/no_data | 0.7 | 5.4 | 5.4 | 0 |
| xc7a35tcpg236-1 | hold | gb_gb | disabled | 6 | 72.9 | WLDrivenBlockPlacement/no_data | 1.3 | 9.4 | 9.4 | 0 |
| xc7a35tcpg236-1 | hold | gb_gb | disabled_free_fresh | 6 | 72.9 | WLDrivenBlockPlacement/no_data | 1.3 | 9.4 | 9.4 | 0 |
| xc7a35tcpg236-1 | hold | gb_fa | enabled | 6 | 102.4 | WLDrivenBlockPlacement/no_data | 6.6 | 7.0 | 7.0 | 0 |
| xc7a35tcpg236-1 | hold | gb_fa | disabled | 6 | 111.3 | WLDrivenBlockPlacement/no_data | 0.0 | 0.0 | 0.0 | 0 |
| xc7a35tcpg236-1 | hold | gb_fa | disabled_free_fresh | 6 | 130.0 | WLDrivenBlockPlacement/no_data | 0.0 | 0.0 | 0.0 | 0 |
| xczu3eg-sbva484-1-i | hold | fa_fa | enabled | 6 | 47.4 | Default/best_edge | 0.4 | 0.5 | 5.9 | 0 |
| xczu3eg-sbva484-1-i | hold | fa_fa | disabled | 6 | 47.4 | Default/best_edge | 0.4 | 0.5 | 5.9 | 0 |
| xczu3eg-sbva484-1-i | hold | fa_fa | disabled_k20 | 6 | 47.4 | Default/best_edge | 0.4 | 0.5 | 5.9 | 0 |
| xczu3eg-sbva484-1-i | hold | fa_fa | disabled_free_fresh | 6 | 47.7 | Default/best_edge | 0.0 | 0.0 | 5.6 | 0 |
| xczu3eg-sbva484-1-i | hold | fa_fa | disabled_free_fresh_k20 | 6 | 47.7 | Default/best_edge | 0.0 | 0.0 | 5.6 | 0 |
| xczu3eg-sbva484-1-i | hold | fa_gb | enabled | 6 | 30.1 | Default/best_edge | 0.9 | 0.9 | 5.7 | 0 |
| xczu3eg-sbva484-1-i | hold | fa_gb | disabled | 6 | 19.9 | Default/best_edge | 11.0 | 11.3 | 15.9 | 0 |
| xczu3eg-sbva484-1-i | hold | fa_gb | disabled_k20 | 6 | 13.2 | Default/best_edge | 17.8 | 18.2 | 22.7 | 0 |
| xczu3eg-sbva484-1-i | hold | fa_gb | disabled_free_fresh | 6 | 16.7 | Default/best_edge | 14.2 | 14.6 | 19.1 | 0 |
| xczu3eg-sbva484-1-i | hold | fa_gb | disabled_free_fresh_k20 | 6 | 9.9 | Default/best_edge | 21.0 | 21.5 | 25.9 | 0 |
| xczu3eg-sbva484-1-i | hold | gb_gb | enabled | 6 | 39.0 | ExtraTimingOpt/best_edge | 0.4 | 0.4 | 5.4 | 0 |
| xczu3eg-sbva484-1-i | hold | gb_gb | disabled | 6 | 38.7 | ExtraTimingOpt/best_edge | 1.2 | 1.5 | 6.2 | 0 |
| xczu3eg-sbva484-1-i | hold | gb_gb | disabled_k20 | 6 | 38.5 | ExtraTimingOpt/best_edge | 1.8 | 2.2 | 6.7 | 0 |
| xczu3eg-sbva484-1-i | hold | gb_gb | disabled_free_fresh | 6 | 38.7 | ExtraTimingOpt/best_edge | 1.2 | 1.5 | 6.2 | 0 |
| xczu3eg-sbva484-1-i | hold | gb_gb | disabled_free_fresh_k20 | 6 | 38.5 | ExtraTimingOpt/best_edge | 1.8 | 2.2 | 6.7 | 0 |
| xczu3eg-sbva484-1-i | hold | gb_fa | enabled | 6 | 45.2 | tightb/best_edge | 0.8 | 0.8 | 6.9 | 0 |
| xczu3eg-sbva484-1-i | hold | gb_fa | disabled | 6 | 53.9 | tightb/best_edge | 0.0 | 0.0 | 0.0 | 0 |
| xczu3eg-sbva484-1-i | hold | gb_fa | disabled_k20 | 6 | 59.7 | tightb/best_edge | 0.0 | 0.0 | 0.0 | 0 |
| xczu3eg-sbva484-1-i | hold | gb_fa | disabled_free_fresh | 6 | 58.1 | tightb/best_edge | 0.0 | 0.0 | 0.0 | 0 |
| xczu3eg-sbva484-1-i | hold | gb_fa | disabled_free_fresh_k20 | 6 | 63.9 | tightb/best_edge | 0.0 | 0.0 | 0.0 | 0 |

skew_loss: slack a path loses through the clock paths alone, the largest over the reported paths of an implementation; min and max over
the implementations. largest_slack_loss_of_a_path: clock and data path together, worst data case. smallest_aged_slack: worst data case.

## Setup (data path at the bound)

| part | check | group | clock_scenario | implementations | smallest_aged_slack_ps | where | skew_loss_min_over_impl_ps | skew_loss_max_over_impl_ps | largest_slack_loss_of_a_path_ps | implementations_violated |
|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | setup | fa_fa | enabled | 6 | -126.0 | tightb/bound | 0.7 | 2.3 | 224.4 | 1 |
| xc7a35tcpg236-1 | setup | fa_fa | disabled | 6 | -126.0 | tightb/bound | 0.7 | 2.3 | 224.4 | 1 |
| xc7a35tcpg236-1 | setup | fa_fa | disabled_free_fresh | 6 | -125.5 | tightb/bound | 0.0 | 0.0 | 222.1 | 1 |
| xc7a35tcpg236-1 | setup | fa_gb | enabled | 6 | -42.3 | tightb/bound | 4.8 | 5.0 | 216.2 | 1 |
| xc7a35tcpg236-1 | setup | fa_gb | disabled | 6 | -17.5 | tightb/bound | 0.0 | 0.0 | 192.7 | 1 |
| xc7a35tcpg236-1 | setup | fa_gb | disabled_free_fresh | 6 | 18.1 | tightb/bound | 0.0 | 0.0 | 155.8 | 0 |
| xc7a35tcpg236-1 | setup | gb_gb | enabled | 6 | -11.4 | tightb/bound | 0.7 | 2.4 | 213.4 | 1 |
| xc7a35tcpg236-1 | setup | gb_gb | disabled | 6 | -11.7 | tightb/bound | 1.3 | 4.1 | 215.1 | 1 |
| xc7a35tcpg236-1 | setup | gb_gb | disabled_free_fresh | 6 | -11.7 | tightb/bound | 1.3 | 4.1 | 215.1 | 1 |
| xc7a35tcpg236-1 | setup | gb_fa | enabled | 6 | -158.0 | tightb/bound | 4.7 | 5.1 | 224.9 | 1 |
| xc7a35tcpg236-1 | setup | gb_fa | disabled | 6 | -184.6 | tightb/bound | 30.1 | 31.3 | 249.9 | 1 |
| xc7a35tcpg236-1 | setup | gb_fa | disabled_free_fresh | 6 | -213.3 | tightb/bound | 59.8 | 60.1 | 280.0 | 1 |
| xczu3eg-sbva484-1-i | setup | fa_fa | enabled | 6 | 80.5 | tightb/bound | 0.7 | 0.9 | 66.6 | 0 |
| xczu3eg-sbva484-1-i | setup | fa_fa | disabled | 6 | 80.5 | tightb/bound | 0.7 | 0.9 | 66.6 | 0 |
| xczu3eg-sbva484-1-i | setup | fa_fa | disabled_k20 | 6 | 80.5 | tightb/bound | 0.7 | 0.9 | 66.6 | 0 |
| xczu3eg-sbva484-1-i | setup | fa_fa | disabled_free_fresh | 6 | 81.1 | tightb/bound | 0.0 | 0.0 | 65.9 | 0 |
| xczu3eg-sbva484-1-i | setup | fa_fa | disabled_free_fresh_k20 | 6 | 81.1 | tightb/bound | 0.0 | 0.0 | 65.9 | 0 |
| xczu3eg-sbva484-1-i | setup | fa_gb | enabled | 6 | 204.7 | tightb/bound | 1.2 | 1.5 | 60.5 | 0 |
| xczu3eg-sbva484-1-i | setup | fa_gb | disabled | 6 | 219.4 | tightb/bound | 0.0 | 0.0 | 45.6 | 0 |
| xczu3eg-sbva484-1-i | setup | fa_gb | disabled_k20 | 6 | 229.2 | tightb/bound | 0.0 | 0.0 | 35.7 | 0 |
| xczu3eg-sbva484-1-i | setup | fa_gb | disabled_free_fresh | 6 | 226.6 | tightb/bound | 0.0 | 0.0 | 38.6 | 0 |
| xczu3eg-sbva484-1-i | setup | fa_gb | disabled_free_fresh_k20 | 6 | 236.4 | tightb/bound | 0.0 | 0.0 | 28.7 | 0 |
| xczu3eg-sbva484-1-i | setup | gb_gb | enabled | 6 | 72.2 | tightb/bound | 0.8 | 0.9 | 60.8 | 0 |
| xczu3eg-sbva484-1-i | setup | gb_gb | disabled | 6 | 70.4 | tightb/bound | 2.7 | 3.1 | 61.9 | 0 |
| xczu3eg-sbva484-1-i | setup | gb_gb | disabled_k20 | 6 | 69.3 | tightb/bound | 4.0 | 4.6 | 62.6 | 0 |
| xczu3eg-sbva484-1-i | setup | gb_gb | disabled_free_fresh | 6 | 70.4 | tightb/bound | 2.7 | 3.1 | 61.9 | 0 |
| xczu3eg-sbva484-1-i | setup | gb_gb | disabled_free_fresh_k20 | 6 | 69.3 | tightb/bound | 4.0 | 4.6 | 62.6 | 0 |
| xczu3eg-sbva484-1-i | setup | gb_fa | enabled | 6 | 131.2 | tightb/bound | 1.4 | 1.5 | 57.5 | 0 |
| xczu3eg-sbva484-1-i | setup | gb_fa | disabled | 6 | 114.4 | tightb/bound | 18.4 | 18.9 | 74.6 | 0 |
| xczu3eg-sbva484-1-i | setup | gb_fa | disabled_k20 | 6 | 103.1 | tightb/bound | 29.8 | 30.5 | 86.1 | 0 |
| xczu3eg-sbva484-1-i | setup | gb_fa | disabled_free_fresh | 6 | 108.9 | tightb/bound | 23.9 | 24.4 | 80.1 | 0 |
| xczu3eg-sbva484-1-i | setup | gb_fa | disabled_free_fresh_k20 | 6 | 97.7 | tightb/bound | 35.3 | 36.0 | 91.6 | 0 |

## Setup margin of the whole design (bound, % of critical delay, worst of the four groups)

| part | impl | period_ns | wns_ps | margin_enabled_pct | worst_group_enabled | margin_disabled_pct | worst_group_disabled | margin_free_fresh_pct | worst_group_free_fresh | disabled_minus_enabled_pp | free_fresh_minus_enabled_pp |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | Default | 5.076 | 462.0 | 4.863 | fa_fa | 4.863 | fa_fa | 4.814 | fa_fa | 0.0 | -0.049 |
| xc7a35tcpg236-1 | Explore | 5.076 | 462.0 | 4.863 | fa_fa | 4.863 | fa_fa | 4.814 | fa_fa | 0.0 | -0.049 |
| xc7a35tcpg236-1 | ExtraNetDelay_high | 5.194 | 637.0 | 4.602 | gb_fa | 5.157 | gb_fa | 5.806 | gb_fa | 0.555 | 1.204 |
| xc7a35tcpg236-1 | ExtraTimingOpt | 5.579 | 837.0 | 4.743 | gb_fa | 5.27 | gb_fa | 5.905 | gb_fa | 0.527 | 1.162 |
| xc7a35tcpg236-1 | WLDrivenBlockPlacement | 5.098 | 536.0 | 4.822 | fa_fa | 5.0 | gb_fa | 5.647 | gb_fa | 0.178 | 0.825 |
| xc7a35tcpg236-1 | tightb | 3.966 | 43.0 | 5.124 | gb_fa | 5.802 | gb_fa | 6.533 | gb_fa | 0.678 | 1.409 |
| xczu3eg-sbva484-1-i | Default | 3.381 | 1152.0 | 2.988 | fa_fa | 2.988 | fa_fa | 2.956 | fa_fa | 0.0 | -0.032 |
| xczu3eg-sbva484-1-i | Explore | 3.381 | 1152.0 | 2.988 | fa_fa | 2.988 | fa_fa | 2.956 | fa_fa | 0.0 | -0.032 |
| xczu3eg-sbva484-1-i | ExtraNetDelay_high | 3.097 | 1088.0 | 2.743 | gb_fa | 3.609 | gb_fa | 3.888 | gb_fa | 0.866 | 1.145 |
| xczu3eg-sbva484-1-i | ExtraTimingOpt | 2.451 | 526.0 | 2.977 | fa_fa | 2.977 | fa_fa | 2.935 | fa_fa | 0.0 | -0.042 |
| xczu3eg-sbva484-1-i | WLDrivenBlockPlacement | 3.055 | 885.0 | 2.968 | fa_fa | 2.968 | fa_fa | 2.935 | fa_fa | 0.0 | -0.033 |
| xczu3eg-sbva484-1-i | tightb | 1.681 | 120.0 | 3.062 | gb_gb | 3.177 | gb_gb | 3.177 | gb_gb | 0.115 | 0.115 |

## Violations

A setup violation of a design that is run at its shortest period without margin is expected; it is what the margin is for.

11 of 768 rows.

| part | impl | period_ns | group | check | paths | fresh_worst_slack_ps | clock_scenario | data_case | aged_worst_slack_ps | change_of_worst_slack_ps | largest_skew_loss_ps | largest_slack_loss_of_a_path_ps | largest_gated_branch_ns | status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | tightb | 3.966 | fa_fa | setup | 100 | 77.0 | enabled | bound | -126.0 | -203.0 | 0.7 | 203.0 | 0 | VIOLATED |
| xc7a35tcpg236-1 | tightb | 3.966 | fa_fa | setup | 100 | 77.0 | disabled | bound | -126.0 | -203.0 | 0.7 | 203.0 | 0 | VIOLATED |
| xc7a35tcpg236-1 | tightb | 3.966 | fa_fa | setup | 100 | 77.0 | disabled_free_fresh | bound | -125.5 | -202.5 | 0.0 | 202.5 | 0 | VIOLATED |
| xc7a35tcpg236-1 | tightb | 3.966 | fa_gb | setup | 32 | 150.0 | enabled | bound | -42.3 | -192.3 | 4.8 | 192.3 | 1.534 | VIOLATED |
| xc7a35tcpg236-1 | tightb | 3.966 | fa_gb | setup | 32 | 150.0 | disabled | bound | -17.5 | -167.5 | 0.0 | 167.5 | 1.534 | VIOLATED |
| xc7a35tcpg236-1 | tightb | 3.966 | gb_gb | setup | 64 | 184.0 | enabled | bound | -11.4 | -195.4 | 0.7 | 197.5 | 1.536 | VIOLATED |
| xc7a35tcpg236-1 | tightb | 3.966 | gb_gb | setup | 64 | 184.0 | disabled | bound | -11.7 | -195.7 | 1.3 | 197.7 | 1.536 | VIOLATED |
| xc7a35tcpg236-1 | tightb | 3.966 | gb_gb | setup | 64 | 184.0 | disabled_free_fresh | bound | -11.7 | -195.7 | 1.3 | 197.7 | 1.536 | VIOLATED |
| xc7a35tcpg236-1 | tightb | 3.966 | gb_fa | setup | 64 | 43.0 | enabled | bound | -158.0 | -201.0 | 4.7 | 201.0 | 1.646 | VIOLATED |
| xc7a35tcpg236-1 | tightb | 3.966 | gb_fa | setup | 64 | 43.0 | disabled | bound | -184.6 | -227.6 | 31.3 | 227.6 | 1.646 | VIOLATED |
| xc7a35tcpg236-1 | tightb | 3.966 | gb_fa | setup | 64 | 43.0 | disabled_free_fresh | bound | -213.3 | -256.3 | 59.8 | 256.3 | 1.646 | VIOLATED |

## Comparison with S30 (implementation Default, the same netlist: 0 of 128 rows differ in fresh slack)

Largest difference in aged worst slack: 9.2 ps (vs_s30.csv).

| part | group | check | clock_scenario | data_case | fresh_ps | s30_fresh_ps | aged_ps | s30_aged_ps | difference_ps |
|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | gb_gb | hold | disabled | no_data | 87.0 | 87.0 | 77.8 | 87.0 | -9.2 |
| xc7a35tcpg236-1 | gb_gb | hold | disabled | best_edge | 87.0 | 87.0 | 81.7 | 90.9 | -9.2 |
| xc7a35tcpg236-1 | gb_gb | hold | disabled | bound | 87.0 | 87.0 | 98.7 | 107.9 | -9.2 |
| xc7a35tcpg236-1 | gb_gb | hold | disabled_free_fresh | no_data | 87.0 | 87.0 | 77.8 | 87.0 | -9.2 |
| xc7a35tcpg236-1 | gb_gb | hold | disabled_free_fresh | best_edge | 87.0 | 87.0 | 81.7 | 90.9 | -9.2 |
| xc7a35tcpg236-1 | gb_gb | hold | disabled_free_fresh | bound | 87.0 | 87.0 | 98.7 | 107.9 | -9.2 |
| xc7a35tcpg236-1 | gb_gb | hold | enabled | no_data | 87.0 | 87.0 | 81.7 | 87.0 | -5.3 |
| xc7a35tcpg236-1 | gb_gb | hold | enabled | best_edge | 87.0 | 87.0 | 85.6 | 90.9 | -5.3 |
| xc7a35tcpg236-1 | gb_gb | hold | enabled | bound | 87.0 | 87.0 | 102.6 | 107.9 | -5.3 |
| xc7a35tcpg236-1 | fa_fa | hold | enabled | no_data | 50.0 | 50.0 | 44.8 | 50.0 | -5.2 |
| xc7a35tcpg236-1 | fa_fa | hold | enabled | best_edge | 50.0 | 50.0 | 48.5 | 53.7 | -5.2 |
| xc7a35tcpg236-1 | fa_fa | hold | enabled | bound | 50.0 | 50.0 | 64.7 | 69.9 | -5.2 |

## Checks

Clock delays summed from the reports equal Vivado's SCD and DCD within 1 ps. Part of the CPR that found no shared element: at
most 1 ps on any path.

## Limits

- One synthetic design; the gated tree is static for the whole mission. No BTI data for clock buffers or clock routing exist in the sources.
- Vivado's hold report takes the launch path at its shortest and the capture path at its longest delay (derating); that remains in dS.
- Coefficients from the slow-corner / nominal data are applied to fast-corner delays. Paths beyond the 100 reported per group are not aged.

## Provenance

Sources:

- AMD UG906, Clock Pessimism Removal; Arasu et al., ISQED 2014; Ramadan et al., IEEE Access 2024; studies S24, S26, S30, S37

Inputs (SHA-256):

- `scripts/s15_element_model_v2.py` a160d0ac1c857928
- `scripts/s26_checks_v2.py` 6dd0592d1eb50b8d
- `scripts/s30_xdomain.py` 492ba596cf4496f6
- `scripts/s37_clock_tree_activity.py` 94a0fd1e061609d2
- `scripts/s38_xdomain_spread.py` 03927a7cecfc65f3
- `studies/S24_usp_sensitivity/kappa_growth.csv` be30e341daa69eac
- `studies/S30_xdomain_gated_clock/aged_slack.csv` 345449633cc093f3
- `vivado/local_run/runs/20261210T002034Z_xdomain/path_props.csv` bee25cb0a0c4a32b
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_fa.Default.xc7a35tcpg236-1.txt` 0ce44a729716b317
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_fa.Default.xczu3eg-sbva484-1-i.txt` 64b828230f1c9faa
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_fa.Explore.xc7a35tcpg236-1.txt` bcd54926154b62db
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_fa.Explore.xczu3eg-sbva484-1-i.txt` d61344ef4268f3f6
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_fa.ExtraNetDelay_high.xc7a35tcpg236-1.txt` 0ceb6c2fe8c261d0
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_fa.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 68e69054631afaf7
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_fa.ExtraTimingOpt.xc7a35tcpg236-1.txt` 00db9928d698cfff
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_fa.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 9ae455839ed23832
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_fa.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` e0a191a23dc9f286
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_fa.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` 280006826c0ad526
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_fa.tightb.xc7a35tcpg236-1.txt` 9821ba103ca7bc4f
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_fa.tightb.xczu3eg-sbva484-1-i.txt` 2873c64e3dc37319
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_gb.Default.xc7a35tcpg236-1.txt` 62d8d358bd7d0413
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_gb.Default.xczu3eg-sbva484-1-i.txt` 4868fedbf017c9ca
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_gb.Explore.xc7a35tcpg236-1.txt` d7cd35c10f368b42
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_gb.Explore.xczu3eg-sbva484-1-i.txt` a6cdc02be3d62095
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_gb.ExtraNetDelay_high.xc7a35tcpg236-1.txt` 06e78d68cb2cb53a
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_gb.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 9a8c36a0d298ca17
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_gb.ExtraTimingOpt.xc7a35tcpg236-1.txt` c95417bfec67429b
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_gb.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 362b733f389788ae
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_gb.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` 16576518bc35d326
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_gb.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` d190840e6a1f7109
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_gb.tightb.xc7a35tcpg236-1.txt` 4a5df9071c827f0f
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_fa_gb.tightb.xczu3eg-sbva484-1-i.txt` 673eded3f97071ac
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_fa.Default.xc7a35tcpg236-1.txt` d67e95c8c59538d5
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_fa.Default.xczu3eg-sbva484-1-i.txt` 3df5b8f923d1f19e
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_fa.Explore.xc7a35tcpg236-1.txt` 13e6100fe9019a90
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_fa.Explore.xczu3eg-sbva484-1-i.txt` ce822d5f7966b474
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_fa.ExtraNetDelay_high.xc7a35tcpg236-1.txt` 4d022691954fcadd
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_fa.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` b049abfc3b53164c
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_fa.ExtraTimingOpt.xc7a35tcpg236-1.txt` 203767ad5389d570
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_fa.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 6b50354bdff876ab
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_fa.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` bc83af9c39306b34
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_fa.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` e02ac7ef6ae8ed28
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_fa.tightb.xc7a35tcpg236-1.txt` c20c60c33d215371
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_fa.tightb.xczu3eg-sbva484-1-i.txt` 4fbc2b1f4bbebed3
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_gb.Default.xc7a35tcpg236-1.txt` 959428afdeaeced2
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_gb.Default.xczu3eg-sbva484-1-i.txt` 8ceea6fa7b277ee4
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_gb.Explore.xc7a35tcpg236-1.txt` fb8aa0ac376a51c0
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_gb.Explore.xczu3eg-sbva484-1-i.txt` 5d07e83988c3ce2a
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_gb.ExtraNetDelay_high.xc7a35tcpg236-1.txt` 9f3bd27ac8c6ba71
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_gb.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 9e7ecfc068f821fc
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_gb.ExtraTimingOpt.xc7a35tcpg236-1.txt` f7fbcda1a297d901
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_gb.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 38fad511d03dd0dd
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_gb.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` 1edf64850bf375ed
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_gb.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` b4776739175e06c0
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_gb.tightb.xc7a35tcpg236-1.txt` fe275392f1e4d91b
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_hold_gb_gb.tightb.xczu3eg-sbva484-1-i.txt` 8b873e4c304d036f
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_fa.Default.xc7a35tcpg236-1.txt` 044987a50f8f24a7
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_fa.Default.xczu3eg-sbva484-1-i.txt` 9a528d5c220abe24
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_fa.Explore.xc7a35tcpg236-1.txt` 5ad902689cd3bf28
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_fa.Explore.xczu3eg-sbva484-1-i.txt` 297cc21883cdf40e
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_fa.ExtraNetDelay_high.xc7a35tcpg236-1.txt` 540bf3d03f08a9ed
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_fa.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 4f62a92dc12805fc
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_fa.ExtraTimingOpt.xc7a35tcpg236-1.txt` 9a0f16177f4c8303
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_fa.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 6aaa6fde7db0207f
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_fa.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` bedaf8c9bfaa6701
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_fa.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` 13288c637b3f03ad
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_fa.tightb.xc7a35tcpg236-1.txt` 2cb22344705d061c
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_fa.tightb.xczu3eg-sbva484-1-i.txt` 290c5012b4e1916b
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_gb.Default.xc7a35tcpg236-1.txt` a84f233b523ecb6a
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_gb.Default.xczu3eg-sbva484-1-i.txt` e3156993a72f2102
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_gb.Explore.xc7a35tcpg236-1.txt` 962d5d949d3c6790
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_gb.Explore.xczu3eg-sbva484-1-i.txt` 61f99e35eebc453d
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_gb.ExtraNetDelay_high.xc7a35tcpg236-1.txt` f348c4c074b9bf91
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_gb.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 1c15b3663d9df5cb
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_gb.ExtraTimingOpt.xc7a35tcpg236-1.txt` ced9131f961e395c
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_gb.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 2dc5393a76498ce2
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_gb.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` 121455f715034889
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_gb.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` 829e53aef89dcf92
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_gb.tightb.xc7a35tcpg236-1.txt` 84fbc633a5e5c8e3
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_fa_gb.tightb.xczu3eg-sbva484-1-i.txt` c3475442db6b05db
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_fa.Default.xc7a35tcpg236-1.txt` 425a949f9d158853
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_fa.Default.xczu3eg-sbva484-1-i.txt` de8b762f40a98497
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_fa.Explore.xc7a35tcpg236-1.txt` 42f505c0bd15b8ff
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_fa.Explore.xczu3eg-sbva484-1-i.txt` 807c329ca73fd5d6
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_fa.ExtraNetDelay_high.xc7a35tcpg236-1.txt` e8ccfb7f1b078cb3
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_fa.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 386cd3ebce3efa2a
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_fa.ExtraTimingOpt.xc7a35tcpg236-1.txt` 32c69514a11fa43d
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_fa.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 0a83209e9b2d95ee
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_fa.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` f007cc9d22066d52
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_fa.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` 84e0f72e71cace43
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_fa.tightb.xc7a35tcpg236-1.txt` 25bfd674c21a30fd
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_fa.tightb.xczu3eg-sbva484-1-i.txt` e5b1342ddc37e6a7
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_gb.Default.xc7a35tcpg236-1.txt` 095a8372047c97ed
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_gb.Default.xczu3eg-sbva484-1-i.txt` acc7cd8d70dc7899
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_gb.Explore.xc7a35tcpg236-1.txt` 75647151002cc16f
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_gb.Explore.xczu3eg-sbva484-1-i.txt` 9026024969dce979
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_gb.ExtraNetDelay_high.xc7a35tcpg236-1.txt` 8827dfd072d15bc5
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_gb.ExtraNetDelay_high.xczu3eg-sbva484-1-i.txt` 40eee2cca88ff4e8
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_gb.ExtraTimingOpt.xc7a35tcpg236-1.txt` 1c248b0df4c87800
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_gb.ExtraTimingOpt.xczu3eg-sbva484-1-i.txt` 89d1994b129ce839
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_gb.WLDrivenBlockPlacement.xc7a35tcpg236-1.txt` 828653061a0a192e
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_gb.WLDrivenBlockPlacement.xczu3eg-sbva484-1-i.txt` 9e59b7c5a4e9b72d
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_gb.tightb.xc7a35tcpg236-1.txt` c2315460c4c4ebaf
- `vivado/local_run/runs/20261210T002034Z_xdomain/reports/xd_setup_gb_gb.tightb.xczu3eg-sbva484-1-i.txt` 926ae1f3905bf6d7
- `vivado/local_run/runs/20261210T002034Z_xdomain/timing_summary.csv` 56b96b20d1a9dfb7

Outputs: listed with SHA-256 in `study.json`.
