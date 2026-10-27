# S25: Element-model variants against model v2: naive, uniform kappa g, worst LUT pin, routing ratio by stress state, quasi-static threshold

| | |
|---|---|
| Study | S25 |
| Status | complete |
| Started (UTC) | 2026-10-27T21:21:40+00:00 |
| Finished (UTC) | 2026-10-27T21:22:13+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `c056eb4c66` (uncommitted changes in src/scripts/params) |
| Command | `s25_model_variants.py <runs>` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** Does the structure of the element ageing model (edge factor, logic/routing split, which net stresses a LUT, the routing ratio and the quasi-static threshold) change the end-of-life margin by more than the spread of the drift amplitude between 28 nm data sets?

## Method
See the module docstring. Runs: 20261022T120331Z_activity_wl_a35t, 20261022T120331Z_activity_wl_zu3eg, 20261025T095925Z_activity_act6_a35t, 20261025T105903Z_activity_act6_zu3eg (six designs, both parts). The variants c and d reproduce S15
(largest difference 0.0000 and 0.0000 percentage points; check_vs_s15.csv). Worst-pin coverage
(worst_pin_coverage.csv): share of the LUT arcs on the reported paths whose cell was found in the netlist, and share of
their input pins with a SAIF value.

Stott FPL 2010 routing ratios (absolute ps; the R24 and LUT circuits have similar fresh delays, about 3.2-3.8 ns, Figs. 5
and 7): DC0 0.635, DC1 0.069, LF/HF mean 0.573.

## Results
Summary over designs (summary.csv; change relative to v2 activity of the same design and workload):

| part | workload | variant | designs | margin % P median | range | change % median | change range |
|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | random | a_naive | 6 | 3.377 | 2.94-3.45 | -8.8 | -21.9--2.6 |
| xc7a35tcpg236-1 | random | b_kappa_g | 6 | 5.18 | 4.51-5.29 | 39.8 | 19.7-49.5 |
| xc7a35tcpg236-1 | random | c_v2_bound | 6 | 4.885 | 4.23-5.10 | 26.2 | 14.5-42.0 |
| xc7a35tcpg236-1 | random | d_v2_activity | 6 | 3.651 | 3.46-4.34 | 0.0 | 0.0-0.0 |
| xc7a35tcpg236-1 | random | e_worst_pin | 6 | 3.733 | 3.51-4.35 | 1.9 | 0.4-3.7 |
| xc7a35tcpg236-1 | random | f_r_dc0 | 6 | 3.795 | 3.59-4.49 | 4.0 | 3.4-5.8 |
| xc7a35tcpg236-1 | random | f_r_dc1 | 6 | 2.507 | 1.99-3.19 | -30.5 | -43.0--26.4 |
| xc7a35tcpg236-1 | random | f_r_state | 6 | 3.662 | 3.47-4.35 | 0.2 | 0.1-3.6 |
| xc7a35tcpg236-1 | random | g_sp_thr_0.02 | 6 | 3.652 | 3.46-4.34 | 0.0 | -0.2-0.1 |
| xc7a35tcpg236-1 | random | g_sp_thr_0.10 | 6 | 3.651 | 3.46-4.35 | 0.0 | 0.0-0.3 |
| xc7a35tcpg236-1 | idle | a_naive | 6 | 3.377 | 2.94-3.45 | -27.6 | -28.7--22.3 |
| xc7a35tcpg236-1 | idle | b_kappa_g | 6 | 5.18 | 4.51-5.29 | 11.0 | 9.3-19.2 |
| xc7a35tcpg236-1 | idle | c_v2_bound | 6 | 4.885 | 4.23-5.10 | 5.5 | 3.8-9.3 |
| xc7a35tcpg236-1 | idle | d_v2_activity | 6 | 4.666 | 3.87-4.84 | 0.0 | 0.0-0.0 |
| xc7a35tcpg236-1 | idle | e_worst_pin | 6 | 4.671 | 3.93-4.86 | 0.3 | 0.0-1.5 |
| xc7a35tcpg236-1 | idle | f_r_dc0 | 6 | 4.852 | 4.02-5.01 | 3.9 | 3.4-5.6 |
| xc7a35tcpg236-1 | idle | f_r_dc1 | 6 | 3.238 | 2.33-3.52 | -30.2 | -42.9--25.8 |
| xc7a35tcpg236-1 | idle | f_r_state | 6 | 4.617 | 3.61-4.88 | 0.7 | -6.6-5.6 |
| xc7a35tcpg236-1 | idle | g_sp_thr_0.02 | 6 | 4.666 | 3.87-4.84 | 0.0 | 0.0-0.0 |
| xc7a35tcpg236-1 | idle | g_sp_thr_0.10 | 6 | 4.666 | 3.87-4.84 | 0.0 | 0.0-0.0 |
| xczu3eg-sbva484-1-i | random | a_naive | 6 | 1.014 | 0.83-1.05 | 4.2 | -18.0-33.6 |
| xczu3eg-sbva484-1-i | random | b_kappa_g | 6 | 2.696 | 2.21-2.80 | 177.1 | 118.0-255.0 |
| xczu3eg-sbva484-1-i | random | c_v2_bound | 6 | 2.668 | 2.03-2.78 | 163.8 | 99.0-252.6 |
| xczu3eg-sbva484-1-i | random | d_v2_activity | 6 | 0.884 | 0.79-1.19 | 0.0 | 0.0-0.0 |
| xczu3eg-sbva484-1-i | random | e_worst_pin | 6 | 0.967 | 0.81-1.35 | 9.4 | 1.9-25.7 |
| xczu3eg-sbva484-1-i | random | f_r_dc0 | 6 | 0.979 | 0.86-1.29 | 9.8 | 9.0-12.5 |
| xczu3eg-sbva484-1-i | random | f_r_dc1 | 6 | 0.489 | 0.42-0.72 | -43.0 | -54.9--39.2 |
| xczu3eg-sbva484-1-i | random | f_r_state | 6 | 0.927 | 0.82-1.23 | 4.0 | 3.6-7.0 |
| xczu3eg-sbva484-1-i | random | g_sp_thr_0.02 | 6 | 0.873 | 0.79-1.19 | 0.0 | -8.2-0.0 |
| xczu3eg-sbva484-1-i | random | g_sp_thr_0.10 | 6 | 0.884 | 0.79-1.41 | 0.0 | 0.0-31.6 |
| xczu3eg-sbva484-1-i | idle | a_naive | 6 | 1.014 | 0.83-1.05 | -61.7 | -62.3--34.9 |
| xczu3eg-sbva484-1-i | idle | b_kappa_g | 6 | 2.696 | 2.21-2.80 | 1.9 | 0.2-73.1 |
| xczu3eg-sbva484-1-i | idle | c_v2_bound | 6 | 2.668 | 2.03-2.78 | 1.4 | 0.0-59.0 |
| xczu3eg-sbva484-1-i | idle | d_v2_activity | 6 | 2.644 | 1.28-2.76 | 0.0 | 0.0-0.0 |
| xczu3eg-sbva484-1-i | idle | e_worst_pin | 6 | 2.651 | 1.33-2.78 | 0.5 | 0.0-4.4 |
| xczu3eg-sbva484-1-i | idle | f_r_dc0 | 6 | 2.898 | 1.43-3.03 | 9.8 | 9.1-12.4 |
| xczu3eg-sbva484-1-i | idle | f_r_dc1 | 6 | 1.531 | 0.59-1.63 | -42.7 | -54.2--39.8 |
| xczu3eg-sbva484-1-i | idle | f_r_state | 6 | 2.759 | 1.37-3.03 | 6.4 | -3.4-9.9 |
| xczu3eg-sbva484-1-i | idle | g_sp_thr_0.02 | 6 | 2.644 | 1.28-2.76 | 0.0 | 0.0-0.0 |
| xczu3eg-sbva484-1-i | idle | g_sp_thr_0.10 | 6 | 2.644 | 1.28-2.76 | 0.0 | 0.0-0.0 |

Per design (variants.csv):

| part | design | wl | P | WNS | variant | % P | % crit | change % |
|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | idle | 9.896 | 0.347 | a_naive | 3.1675 | 3.2826 | -22.3 |
| xc7a35tcpg236-1 | aes | idle | 9.896 | 0.347 | b_kappa_g | 4.8582 | 5.0348 | 19.2 |
| xc7a35tcpg236-1 | aes | idle | 9.896 | 0.347 | c_v2_bound | 4.2294 | 4.383 | 3.8 |
| xc7a35tcpg236-1 | aes | idle | 9.896 | 0.347 | d_v2_activity | 4.0761 | 4.2242 | 0.0 |
| xc7a35tcpg236-1 | aes | idle | 9.896 | 0.347 | e_worst_pin | 4.0761 | 4.2242 | 0.0 |
| xc7a35tcpg236-1 | aes | idle | 9.896 | 0.347 | f_r_dc0 | 4.3043 | 4.4607 | 5.6 |
| xc7a35tcpg236-1 | aes | idle | 9.896 | 0.347 | f_r_dc1 | 2.3263 | 2.4109 | -42.9 |
| xc7a35tcpg236-1 | aes | idle | 9.896 | 0.347 | f_r_state | 4.3043 | 4.4607 | 5.6 |
| xc7a35tcpg236-1 | aes | idle | 9.896 | 0.347 | g_sp_thr_0.02 | 4.0761 | 4.2242 | 0.0 |
| xc7a35tcpg236-1 | aes | idle | 9.896 | 0.347 | g_sp_thr_0.10 | 4.0761 | 4.2242 | 0.0 |
| xc7a35tcpg236-1 | aes | random | 9.896 | 0.347 | a_naive | 3.1675 | 3.2826 | -9.2 |
| xc7a35tcpg236-1 | aes | random | 9.896 | 0.347 | b_kappa_g | 4.8582 | 5.0348 | 39.2 |
| xc7a35tcpg236-1 | aes | random | 9.896 | 0.347 | c_v2_bound | 4.2294 | 4.383 | 21.2 |
| xc7a35tcpg236-1 | aes | random | 9.896 | 0.347 | d_v2_activity | 3.4893 | 3.6161 | 0.0 |
| xc7a35tcpg236-1 | aes | random | 9.896 | 0.347 | e_worst_pin | 3.5574 | 3.6867 | 2.0 |
| xc7a35tcpg236-1 | aes | random | 9.896 | 0.347 | f_r_dc0 | 3.6923 | 3.8265 | 5.8 |
| xc7a35tcpg236-1 | aes | random | 9.896 | 0.347 | f_r_dc1 | 1.9874 | 2.0596 | -43.0 |
| xc7a35tcpg236-1 | aes | random | 9.896 | 0.347 | f_r_state | 3.533 | 3.6614 | 1.3 |
| xc7a35tcpg236-1 | aes | random | 9.896 | 0.347 | g_sp_thr_0.02 | 3.4822 | 3.6087 | -0.2 |
| xc7a35tcpg236-1 | aes | random | 9.896 | 0.347 | g_sp_thr_0.10 | 3.4983 | 3.6254 | 0.3 |
| xc7a35tcpg236-1 | picorv32 | idle | 6.692 | 0.79 | a_naive | 2.9422 | 3.336 | -23.9 |
| xc7a35tcpg236-1 | picorv32 | idle | 6.692 | 0.79 | b_kappa_g | 4.5127 | 5.1167 | 16.7 |
| xc7a35tcpg236-1 | picorv32 | idle | 6.692 | 0.79 | c_v2_bound | 4.2273 | 4.7931 | 9.3 |
| xc7a35tcpg236-1 | picorv32 | idle | 6.692 | 0.79 | d_v2_activity | 3.8683 | 4.386 | 0.0 |
| xc7a35tcpg236-1 | picorv32 | idle | 6.692 | 0.79 | e_worst_pin | 3.9252 | 4.4506 | 1.5 |
| xc7a35tcpg236-1 | picorv32 | idle | 6.692 | 0.79 | f_r_dc0 | 4.0249 | 4.5637 | 4.1 |
| xc7a35tcpg236-1 | picorv32 | idle | 6.692 | 0.79 | f_r_dc1 | 2.6669 | 3.0239 | -31.1 |
| xc7a35tcpg236-1 | picorv32 | idle | 6.692 | 0.79 | f_r_state | 3.6122 | 4.0957 | -6.6 |
| xc7a35tcpg236-1 | picorv32 | idle | 6.692 | 0.79 | g_sp_thr_0.02 | 3.8683 | 4.386 | 0.0 |
| xc7a35tcpg236-1 | picorv32 | idle | 6.692 | 0.79 | g_sp_thr_0.10 | 3.8683 | 4.386 | 0.0 |
| xc7a35tcpg236-1 | picorv32 | random | 6.692 | 0.79 | a_naive | 2.9422 | 3.336 | -20.3 |
| xc7a35tcpg236-1 | picorv32 | random | 6.692 | 0.79 | b_kappa_g | 4.5127 | 5.1167 | 22.3 |
| xc7a35tcpg236-1 | picorv32 | random | 6.692 | 0.79 | c_v2_bound | 4.2273 | 4.7931 | 14.5 |
| xc7a35tcpg236-1 | picorv32 | random | 6.692 | 0.79 | d_v2_activity | 3.6905 | 4.1845 | 0.0 |
| xc7a35tcpg236-1 | picorv32 | random | 6.692 | 0.79 | e_worst_pin | 3.827 | 4.3393 | 3.7 |
| xc7a35tcpg236-1 | picorv32 | random | 6.692 | 0.79 | f_r_dc0 | 3.8494 | 4.3646 | 4.3 |
| xc7a35tcpg236-1 | picorv32 | random | 6.692 | 0.79 | f_r_dc1 | 2.4723 | 2.8033 | -33.0 |
| xc7a35tcpg236-1 | picorv32 | random | 6.692 | 0.79 | f_r_state | 3.8235 | 4.3352 | 3.6 |
| xc7a35tcpg236-1 | picorv32 | random | 6.692 | 0.79 | g_sp_thr_0.02 | 3.6925 | 4.1868 | 0.1 |
| xc7a35tcpg236-1 | picorv32 | random | 6.692 | 0.79 | g_sp_thr_0.10 | 3.6905 | 4.1845 | 0.0 |
| xc7a35tcpg236-1 | sha256 | idle | 12.127 | -0.166 | a_naive | 3.3714 | 3.3259 | -27.5 |
| xc7a35tcpg236-1 | sha256 | idle | 12.127 | -0.166 | b_kappa_g | 5.1709 | 5.1011 | 11.2 |
| xc7a35tcpg236-1 | sha256 | idle | 12.127 | -0.166 | c_v2_bound | 4.9121 | 4.8458 | 5.6 |
| xc7a35tcpg236-1 | sha256 | idle | 12.127 | -0.166 | d_v2_activity | 4.6499 | 4.5871 | 0.0 |
| xc7a35tcpg236-1 | sha256 | idle | 12.127 | -0.166 | e_worst_pin | 4.6616 | 4.5987 | 0.3 |
| xc7a35tcpg236-1 | sha256 | idle | 12.127 | -0.166 | f_r_dc0 | 4.8284 | 4.7632 | 3.8 |
| xc7a35tcpg236-1 | sha256 | idle | 12.127 | -0.166 | f_r_dc1 | 3.281 | 3.2367 | -29.4 |
| xc7a35tcpg236-1 | sha256 | idle | 12.127 | -0.166 | f_r_state | 4.6769 | 4.6138 | 0.6 |
| xc7a35tcpg236-1 | sha256 | idle | 12.127 | -0.166 | g_sp_thr_0.02 | 4.6499 | 4.5871 | 0.0 |
| xc7a35tcpg236-1 | sha256 | idle | 12.127 | -0.166 | g_sp_thr_0.10 | 4.6499 | 4.5871 | 0.0 |
| xc7a35tcpg236-1 | sha256 | random | 12.127 | -0.166 | a_naive | 3.3714 | 3.3259 | -2.6 |
| xc7a35tcpg236-1 | sha256 | random | 12.127 | -0.166 | b_kappa_g | 5.1709 | 5.1011 | 49.5 |
| xc7a35tcpg236-1 | sha256 | random | 12.127 | -0.166 | c_v2_bound | 4.9121 | 4.8458 | 42.0 |
| xc7a35tcpg236-1 | sha256 | random | 12.127 | -0.166 | d_v2_activity | 3.4599 | 3.4132 | 0.0 |
| xc7a35tcpg236-1 | sha256 | random | 12.127 | -0.166 | e_worst_pin | 3.5125 | 3.465 | 1.5 |
| xc7a35tcpg236-1 | sha256 | random | 12.127 | -0.166 | f_r_dc0 | 3.5933 | 3.5448 | 3.9 |
| xc7a35tcpg236-1 | sha256 | random | 12.127 | -0.166 | f_r_dc1 | 2.437 | 2.4041 | -29.6 |
| xc7a35tcpg236-1 | sha256 | random | 12.127 | -0.166 | f_r_state | 3.4656 | 3.4188 | 0.2 |
| xc7a35tcpg236-1 | sha256 | random | 12.127 | -0.166 | g_sp_thr_0.02 | 3.4599 | 3.4132 | 0.0 |
| xc7a35tcpg236-1 | sha256 | random | 12.127 | -0.166 | g_sp_thr_0.10 | 3.4599 | 3.4132 | 0.0 |
| xczu3eg-sbva484-1-i | aes | idle | 6.495 | 1.496 | a_naive | 0.8805 | 1.144 | -57.0 |
| xczu3eg-sbva484-1-i | aes | idle | 6.495 | 1.496 | b_kappa_g | 2.3408 | 3.0413 | 14.4 |
| xczu3eg-sbva484-1-i | aes | idle | 6.495 | 1.496 | c_v2_bound | 2.1376 | 2.7773 | 4.5 |
| xczu3eg-sbva484-1-i | aes | idle | 6.495 | 1.496 | d_v2_activity | 2.0457 | 2.6579 | 0.0 |
| xczu3eg-sbva484-1-i | aes | idle | 6.495 | 1.496 | e_worst_pin | 2.0846 | 2.7085 | 1.9 |
| xczu3eg-sbva484-1-i | aes | idle | 6.495 | 1.496 | f_r_dc0 | 2.299 | 2.9869 | 12.4 |
| xczu3eg-sbva484-1-i | aes | idle | 6.495 | 1.496 | f_r_dc1 | 0.9373 | 1.2179 | -54.2 |
| xczu3eg-sbva484-1-i | aes | idle | 6.495 | 1.496 | f_r_state | 1.9761 | 2.5675 | -3.4 |
| xczu3eg-sbva484-1-i | aes | idle | 6.495 | 1.496 | g_sp_thr_0.02 | 2.0457 | 2.6579 | 0.0 |
| xczu3eg-sbva484-1-i | aes | idle | 6.495 | 1.496 | g_sp_thr_0.10 | 2.0457 | 2.6579 | 0.0 |
| xczu3eg-sbva484-1-i | aes | random | 6.495 | 1.496 | a_naive | 0.8805 | 1.144 | -18.0 |
| xczu3eg-sbva484-1-i | aes | random | 6.495 | 1.496 | b_kappa_g | 2.3408 | 3.0413 | 118.0 |
| xczu3eg-sbva484-1-i | aes | random | 6.495 | 1.496 | c_v2_bound | 2.1376 | 2.7773 | 99.0 |
| xczu3eg-sbva484-1-i | aes | random | 6.495 | 1.496 | d_v2_activity | 1.0739 | 1.3953 | 0.0 |
| xczu3eg-sbva484-1-i | aes | random | 6.495 | 1.496 | e_worst_pin | 1.3502 | 1.7542 | 25.7 |
| xczu3eg-sbva484-1-i | aes | random | 6.495 | 1.496 | f_r_dc0 | 1.2085 | 1.5702 | 12.5 |
| xczu3eg-sbva484-1-i | aes | random | 6.495 | 1.496 | f_r_dc1 | 0.4847 | 0.6297 | -54.9 |
| xczu3eg-sbva484-1-i | aes | random | 6.495 | 1.496 | f_r_state | 1.1493 | 1.4932 | 7.0 |
| xczu3eg-sbva484-1-i | aes | random | 6.495 | 1.496 | g_sp_thr_0.02 | 0.9855 | 1.2805 | -8.2 |
| xczu3eg-sbva484-1-i | aes | random | 6.495 | 1.496 | g_sp_thr_0.10 | 1.4133 | 1.8363 | 31.6 |
| xczu3eg-sbva484-1-i | picorv32 | idle | 3.099 | 0.77 | a_naive | 0.8306 | 1.1052 | -34.9 |
| xczu3eg-sbva484-1-i | picorv32 | idle | 3.099 | 0.77 | b_kappa_g | 2.208 | 2.9381 | 73.1 |
| xczu3eg-sbva484-1-i | picorv32 | idle | 3.099 | 0.77 | c_v2_bound | 2.0283 | 2.6989 | 59.0 |
| xczu3eg-sbva484-1-i | picorv32 | idle | 3.099 | 0.77 | d_v2_activity | 1.2756 | 1.6973 | 0.0 |
| xczu3eg-sbva484-1-i | picorv32 | idle | 3.099 | 0.77 | e_worst_pin | 1.3316 | 1.7718 | 4.4 |
| xczu3eg-sbva484-1-i | picorv32 | idle | 3.099 | 0.77 | f_r_dc0 | 1.432 | 1.9054 | 12.3 |
| xczu3eg-sbva484-1-i | picorv32 | idle | 3.099 | 0.77 | f_r_dc1 | 0.5911 | 0.7865 | -53.7 |
| xczu3eg-sbva484-1-i | picorv32 | idle | 3.099 | 0.77 | f_r_state | 1.366 | 1.8177 | 7.1 |
| xczu3eg-sbva484-1-i | picorv32 | idle | 3.099 | 0.77 | g_sp_thr_0.02 | 1.2756 | 1.6973 | 0.0 |
| xczu3eg-sbva484-1-i | picorv32 | idle | 3.099 | 0.77 | g_sp_thr_0.10 | 1.2756 | 1.6973 | 0.0 |
| xczu3eg-sbva484-1-i | picorv32 | random | 3.099 | 0.77 | a_naive | 0.8306 | 1.1052 | -1.0 |
| xczu3eg-sbva484-1-i | picorv32 | random | 3.099 | 0.77 | b_kappa_g | 2.208 | 2.9381 | 163.2 |
| xczu3eg-sbva484-1-i | picorv32 | random | 3.099 | 0.77 | c_v2_bound | 2.0283 | 2.6989 | 141.8 |
| xczu3eg-sbva484-1-i | picorv32 | random | 3.099 | 0.77 | d_v2_activity | 0.8388 | 1.1161 | 0.0 |
| xczu3eg-sbva484-1-i | picorv32 | random | 3.099 | 0.77 | e_worst_pin | 0.9205 | 1.2249 | 9.7 |
| xczu3eg-sbva484-1-i | picorv32 | random | 3.099 | 0.77 | f_r_dc0 | 0.9346 | 1.2436 | 11.4 |
| xczu3eg-sbva484-1-i | picorv32 | random | 3.099 | 0.77 | f_r_dc1 | 0.4195 | 0.5583 | -50.0 |
| xczu3eg-sbva484-1-i | picorv32 | random | 3.099 | 0.77 | f_r_state | 0.8866 | 1.1798 | 5.7 |
| xczu3eg-sbva484-1-i | picorv32 | random | 3.099 | 0.77 | g_sp_thr_0.02 | 0.7926 | 1.0546 | -5.5 |
| xczu3eg-sbva484-1-i | picorv32 | random | 3.099 | 0.77 | g_sp_thr_0.10 | 0.8388 | 1.1161 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | idle | 6.242 | 0.508 | a_naive | 1.0517 | 1.1449 | -62.0 |
| xczu3eg-sbva484-1-i | sha256 | idle | 6.242 | 0.508 | b_kappa_g | 2.7959 | 3.0436 | 1.1 |
| xczu3eg-sbva484-1-i | sha256 | idle | 6.242 | 0.508 | c_v2_bound | 2.7769 | 3.0229 | 0.4 |
| xczu3eg-sbva484-1-i | sha256 | idle | 6.242 | 0.508 | d_v2_activity | 2.7645 | 3.0094 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | idle | 6.242 | 0.508 | e_worst_pin | 2.7763 | 3.0223 | 0.4 |
| xczu3eg-sbva484-1-i | sha256 | idle | 6.242 | 0.508 | f_r_dc0 | 3.0292 | 3.2976 | 9.6 |
| xczu3eg-sbva484-1-i | sha256 | idle | 6.242 | 0.508 | f_r_dc1 | 1.6056 | 1.7478 | -41.9 |
| xczu3eg-sbva484-1-i | sha256 | idle | 6.242 | 0.508 | f_r_state | 3.0259 | 3.294 | 9.5 |
| xczu3eg-sbva484-1-i | sha256 | idle | 6.242 | 0.508 | g_sp_thr_0.02 | 2.7645 | 3.0094 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | idle | 6.242 | 0.508 | g_sp_thr_0.10 | 2.7645 | 3.0094 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | random | 6.242 | 0.508 | a_naive | 1.0517 | 1.1449 | 33.6 |
| xczu3eg-sbva484-1-i | sha256 | random | 6.242 | 0.508 | b_kappa_g | 2.7959 | 3.0436 | 255.0 |
| xczu3eg-sbva484-1-i | sha256 | random | 6.242 | 0.508 | c_v2_bound | 2.7769 | 3.0229 | 252.6 |
| xczu3eg-sbva484-1-i | sha256 | random | 6.242 | 0.508 | d_v2_activity | 0.7875 | 0.8572 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | random | 6.242 | 0.508 | e_worst_pin | 0.8122 | 0.8842 | 3.1 |
| xczu3eg-sbva484-1-i | sha256 | random | 6.242 | 0.508 | f_r_dc0 | 0.8624 | 0.9388 | 9.5 |
| xczu3eg-sbva484-1-i | sha256 | random | 6.242 | 0.508 | f_r_dc1 | 0.4597 | 0.5004 | -41.6 |
| xczu3eg-sbva484-1-i | sha256 | random | 6.242 | 0.508 | f_r_state | 0.8179 | 0.8904 | 3.9 |
| xczu3eg-sbva484-1-i | sha256 | random | 6.242 | 0.508 | g_sp_thr_0.02 | 0.7875 | 0.8572 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | random | 6.242 | 0.508 | g_sp_thr_0.10 | 0.7875 | 0.8572 | 0.0 |
| xc7a35tcpg236-1 | blake2s | idle | 16.282 | -0.214 | a_naive | 3.3831 | 3.3392 | -27.7 |
| xc7a35tcpg236-1 | blake2s | idle | 16.282 | -0.214 | b_kappa_g | 5.1888 | 5.1215 | 10.8 |
| xc7a35tcpg236-1 | blake2s | idle | 16.282 | -0.214 | c_v2_bound | 4.8573 | 4.7943 | 3.8 |
| xc7a35tcpg236-1 | blake2s | idle | 16.282 | -0.214 | d_v2_activity | 4.6813 | 4.6206 | 0.0 |
| xc7a35tcpg236-1 | blake2s | idle | 16.282 | -0.214 | e_worst_pin | 4.6813 | 4.6206 | 0.0 |
| xc7a35tcpg236-1 | blake2s | idle | 16.282 | -0.214 | f_r_dc0 | 4.8752 | 4.812 | 4.1 |
| xc7a35tcpg236-1 | blake2s | idle | 16.282 | -0.214 | f_r_dc1 | 3.1945 | 3.1531 | -31.8 |
| xc7a35tcpg236-1 | blake2s | idle | 16.282 | -0.214 | f_r_state | 4.8752 | 4.812 | 4.1 |
| xc7a35tcpg236-1 | blake2s | idle | 16.282 | -0.214 | g_sp_thr_0.02 | 4.6813 | 4.6206 | 0.0 |
| xc7a35tcpg236-1 | blake2s | idle | 16.282 | -0.214 | g_sp_thr_0.10 | 4.6813 | 4.6206 | 0.0 |
| xc7a35tcpg236-1 | blake2s | random | 16.282 | -0.214 | a_naive | 3.3831 | 3.3392 | -8.5 |
| xc7a35tcpg236-1 | blake2s | random | 16.282 | -0.214 | b_kappa_g | 5.1888 | 5.1215 | 40.3 |
| xc7a35tcpg236-1 | blake2s | random | 16.282 | -0.214 | c_v2_bound | 4.8573 | 4.7943 | 31.3 |
| xc7a35tcpg236-1 | blake2s | random | 16.282 | -0.214 | d_v2_activity | 3.6985 | 3.6505 | 0.0 |
| xc7a35tcpg236-1 | blake2s | random | 16.282 | -0.214 | e_worst_pin | 3.7686 | 3.7197 | 1.9 |
| xc7a35tcpg236-1 | blake2s | random | 16.282 | -0.214 | f_r_dc0 | 3.8494 | 3.7995 | 4.1 |
| xc7a35tcpg236-1 | blake2s | random | 16.282 | -0.214 | f_r_dc1 | 2.5414 | 2.5085 | -31.3 |
| xc7a35tcpg236-1 | blake2s | random | 16.282 | -0.214 | f_r_state | 3.705 | 3.6569 | 0.2 |
| xc7a35tcpg236-1 | blake2s | random | 16.282 | -0.214 | g_sp_thr_0.02 | 3.6985 | 3.6505 | 0.0 |
| xc7a35tcpg236-1 | blake2s | random | 16.282 | -0.214 | g_sp_thr_0.10 | 3.6985 | 3.6505 | 0.0 |
| xc7a35tcpg236-1 | chacha | idle | 13.605 | -0.244 | a_naive | 3.3864 | 3.3267 | -28.3 |
| xc7a35tcpg236-1 | chacha | idle | 13.605 | -0.244 | b_kappa_g | 5.1939 | 5.1024 | 10.0 |
| xc7a35tcpg236-1 | chacha | idle | 13.605 | -0.244 | c_v2_bound | 5.0401 | 4.9513 | 6.7 |
| xc7a35tcpg236-1 | chacha | idle | 13.605 | -0.244 | d_v2_activity | 4.7225 | 4.6393 | 0.0 |
| xc7a35tcpg236-1 | chacha | idle | 13.605 | -0.244 | e_worst_pin | 4.7735 | 4.6894 | 1.1 |
| xc7a35tcpg236-1 | chacha | idle | 13.605 | -0.244 | f_r_dc0 | 4.8815 | 4.7955 | 3.4 |
| xc7a35tcpg236-1 | chacha | idle | 13.605 | -0.244 | f_r_dc1 | 3.5035 | 3.4418 | -25.8 |
| xc7a35tcpg236-1 | chacha | idle | 13.605 | -0.244 | f_r_state | 4.5581 | 4.4777 | -3.5 |
| xc7a35tcpg236-1 | chacha | idle | 13.605 | -0.244 | g_sp_thr_0.02 | 4.7225 | 4.6393 | 0.0 |
| xc7a35tcpg236-1 | chacha | idle | 13.605 | -0.244 | g_sp_thr_0.10 | 4.7225 | 4.6393 | 0.0 |
| xc7a35tcpg236-1 | chacha | random | 13.605 | -0.244 | a_naive | 3.3864 | 3.3267 | -21.9 |
| xc7a35tcpg236-1 | chacha | random | 13.605 | -0.244 | b_kappa_g | 5.1939 | 5.1024 | 19.7 |
| xc7a35tcpg236-1 | chacha | random | 13.605 | -0.244 | c_v2_bound | 5.0401 | 4.9513 | 16.2 |
| xc7a35tcpg236-1 | chacha | random | 13.605 | -0.244 | d_v2_activity | 4.3387 | 4.2622 | 0.0 |
| xc7a35tcpg236-1 | chacha | random | 13.605 | -0.244 | e_worst_pin | 4.354 | 4.2773 | 0.4 |
| xc7a35tcpg236-1 | chacha | random | 13.605 | -0.244 | f_r_dc0 | 4.4879 | 4.4088 | 3.4 |
| xc7a35tcpg236-1 | chacha | random | 13.605 | -0.244 | f_r_dc1 | 3.1943 | 3.138 | -26.4 |
| xc7a35tcpg236-1 | chacha | random | 13.605 | -0.244 | f_r_state | 4.3451 | 4.2685 | 0.1 |
| xc7a35tcpg236-1 | chacha | random | 13.605 | -0.244 | g_sp_thr_0.02 | 4.3387 | 4.2622 | 0.0 |
| xc7a35tcpg236-1 | chacha | random | 13.605 | -0.244 | g_sp_thr_0.10 | 4.3496 | 4.2729 | 0.3 |
| xc7a35tcpg236-1 | sha512 | idle | 13.221 | -0.477 | a_naive | 3.4471 | 3.3271 | -28.7 |
| xc7a35tcpg236-1 | sha512 | idle | 13.221 | -0.477 | b_kappa_g | 5.2871 | 5.1029 | 9.3 |
| xc7a35tcpg236-1 | sha512 | idle | 13.221 | -0.477 | c_v2_bound | 5.1025 | 4.9248 | 5.5 |
| xc7a35tcpg236-1 | sha512 | idle | 13.221 | -0.477 | d_v2_activity | 4.8357 | 4.6673 | 0.0 |
| xc7a35tcpg236-1 | sha512 | idle | 13.221 | -0.477 | e_worst_pin | 4.8572 | 4.688 | 0.4 |
| xc7a35tcpg236-1 | sha512 | idle | 13.221 | -0.477 | f_r_dc0 | 5.0071 | 4.8327 | 3.5 |
| xc7a35tcpg236-1 | sha512 | idle | 13.221 | -0.477 | f_r_dc1 | 3.5212 | 3.3986 | -27.2 |
| xc7a35tcpg236-1 | sha512 | idle | 13.221 | -0.477 | f_r_state | 4.8742 | 4.7045 | 0.8 |
| xc7a35tcpg236-1 | sha512 | idle | 13.221 | -0.477 | g_sp_thr_0.02 | 4.8357 | 4.6673 | 0.0 |
| xc7a35tcpg236-1 | sha512 | idle | 13.221 | -0.477 | g_sp_thr_0.10 | 4.8357 | 4.6673 | 0.0 |
| xc7a35tcpg236-1 | sha512 | random | 13.221 | -0.477 | a_naive | 3.4471 | 3.3271 | -4.6 |
| xc7a35tcpg236-1 | sha512 | random | 13.221 | -0.477 | b_kappa_g | 5.2871 | 5.1029 | 46.4 |
| xc7a35tcpg236-1 | sha512 | random | 13.221 | -0.477 | c_v2_bound | 5.1025 | 4.9248 | 41.2 |
| xc7a35tcpg236-1 | sha512 | random | 13.221 | -0.477 | d_v2_activity | 3.6125 | 3.4867 | 0.0 |
| xc7a35tcpg236-1 | sha512 | random | 13.221 | -0.477 | e_worst_pin | 3.698 | 3.5692 | 2.4 |
| xc7a35tcpg236-1 | sha512 | random | 13.221 | -0.477 | f_r_dc0 | 3.7405 | 3.6102 | 3.5 |
| xc7a35tcpg236-1 | sha512 | random | 13.221 | -0.477 | f_r_dc1 | 2.6312 | 2.5395 | -27.2 |
| xc7a35tcpg236-1 | sha512 | random | 13.221 | -0.477 | f_r_state | 3.618 | 3.492 | 0.2 |
| xc7a35tcpg236-1 | sha512 | random | 13.221 | -0.477 | g_sp_thr_0.02 | 3.6125 | 3.4867 | 0.0 |
| xc7a35tcpg236-1 | sha512 | random | 13.221 | -0.477 | g_sp_thr_0.10 | 3.6125 | 3.4867 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | idle | 8.04 | 0.897 | a_naive | 1.0182 | 1.146 | -61.7 |
| xczu3eg-sbva484-1-i | blake2s | idle | 8.04 | 0.897 | b_kappa_g | 2.7068 | 3.0467 | 1.9 |
| xczu3eg-sbva484-1-i | blake2s | idle | 8.04 | 0.897 | c_v2_bound | 2.6561 | 2.9896 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | idle | 8.04 | 0.897 | d_v2_activity | 2.6561 | 2.9896 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | idle | 8.04 | 0.897 | e_worst_pin | 2.6561 | 2.9896 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | idle | 8.04 | 0.897 | f_r_dc0 | 2.9197 | 3.2864 | 9.9 |
| xczu3eg-sbva484-1-i | blake2s | idle | 8.04 | 0.897 | f_r_dc1 | 1.502 | 1.6906 | -43.5 |
| xczu3eg-sbva484-1-i | blake2s | idle | 8.04 | 0.897 | f_r_state | 2.9197 | 3.2864 | 9.9 |
| xczu3eg-sbva484-1-i | blake2s | idle | 8.04 | 0.897 | g_sp_thr_0.02 | 2.6561 | 2.9896 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | idle | 8.04 | 0.897 | g_sp_thr_0.10 | 2.6561 | 2.9896 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | random | 8.04 | 0.897 | a_naive | 1.0182 | 1.146 | 9.5 |
| xczu3eg-sbva484-1-i | blake2s | random | 8.04 | 0.897 | b_kappa_g | 2.7068 | 3.0467 | 191.1 |
| xczu3eg-sbva484-1-i | blake2s | random | 8.04 | 0.897 | c_v2_bound | 2.6561 | 2.9896 | 185.7 |
| xczu3eg-sbva484-1-i | blake2s | random | 8.04 | 0.897 | d_v2_activity | 0.9298 | 1.0465 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | random | 8.04 | 0.897 | e_worst_pin | 1.0139 | 1.1413 | 9.1 |
| xczu3eg-sbva484-1-i | blake2s | random | 8.04 | 0.897 | f_r_dc0 | 1.0241 | 1.1527 | 10.1 |
| xczu3eg-sbva484-1-i | blake2s | random | 8.04 | 0.897 | f_r_dc1 | 0.5169 | 0.5818 | -44.4 |
| xczu3eg-sbva484-1-i | blake2s | random | 8.04 | 0.897 | f_r_state | 0.9681 | 1.0897 | 4.1 |
| xczu3eg-sbva484-1-i | blake2s | random | 8.04 | 0.897 | g_sp_thr_0.02 | 0.9298 | 1.0465 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | random | 8.04 | 0.897 | g_sp_thr_0.10 | 0.9298 | 1.0465 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | idle | 6.805 | 0.801 | a_naive | 1.0101 | 1.1449 | -61.6 |
| xczu3eg-sbva484-1-i | chacha | idle | 6.805 | 0.801 | b_kappa_g | 2.6853 | 3.0436 | 2.0 |
| xczu3eg-sbva484-1-i | chacha | idle | 6.805 | 0.801 | c_v2_bound | 2.6799 | 3.0374 | 1.8 |
| xczu3eg-sbva484-1-i | chacha | idle | 6.805 | 0.801 | d_v2_activity | 2.6316 | 2.9827 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | idle | 6.805 | 0.801 | e_worst_pin | 2.645 | 2.9979 | 0.5 |
| xczu3eg-sbva484-1-i | chacha | idle | 6.805 | 0.801 | f_r_dc0 | 2.8762 | 3.26 | 9.3 |
| xczu3eg-sbva484-1-i | chacha | idle | 6.805 | 0.801 | f_r_dc1 | 1.561 | 1.7693 | -40.7 |
| xczu3eg-sbva484-1-i | chacha | idle | 6.805 | 0.801 | f_r_state | 2.6633 | 3.0187 | 1.2 |
| xczu3eg-sbva484-1-i | chacha | idle | 6.805 | 0.801 | g_sp_thr_0.02 | 2.6316 | 2.9827 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | idle | 6.805 | 0.801 | g_sp_thr_0.10 | 2.6316 | 2.9827 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | random | 6.805 | 0.801 | a_naive | 1.0101 | 1.1449 | -14.9 |
| xczu3eg-sbva484-1-i | chacha | random | 6.805 | 0.801 | b_kappa_g | 2.6853 | 3.0436 | 126.2 |
| xczu3eg-sbva484-1-i | chacha | random | 6.805 | 0.801 | c_v2_bound | 2.6799 | 3.0374 | 125.7 |
| xczu3eg-sbva484-1-i | chacha | random | 6.805 | 0.801 | d_v2_activity | 1.1873 | 1.3457 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | random | 6.805 | 0.801 | e_worst_pin | 1.2102 | 1.3716 | 1.9 |
| xczu3eg-sbva484-1-i | chacha | random | 6.805 | 0.801 | f_r_dc0 | 1.2936 | 1.4662 | 9.0 |
| xczu3eg-sbva484-1-i | chacha | random | 6.805 | 0.801 | f_r_dc1 | 0.7219 | 0.8182 | -39.2 |
| xczu3eg-sbva484-1-i | chacha | random | 6.805 | 0.801 | f_r_state | 1.2305 | 1.3946 | 3.6 |
| xczu3eg-sbva484-1-i | chacha | random | 6.805 | 0.801 | g_sp_thr_0.02 | 1.1873 | 1.3457 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | random | 6.805 | 0.801 | g_sp_thr_0.10 | 1.1873 | 1.3457 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | idle | 7.343 | 0.817 | a_naive | 1.018 | 1.1454 | -62.3 |
| xczu3eg-sbva484-1-i | sha512 | idle | 7.343 | 0.817 | b_kappa_g | 2.7062 | 3.045 | 0.2 |
| xczu3eg-sbva484-1-i | sha512 | idle | 7.343 | 0.817 | c_v2_bound | 2.7235 | 3.0645 | 0.9 |
| xczu3eg-sbva484-1-i | sha512 | idle | 7.343 | 0.817 | d_v2_activity | 2.7001 | 3.0381 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | idle | 7.343 | 0.817 | e_worst_pin | 2.7001 | 3.0381 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | idle | 7.343 | 0.817 | f_r_dc0 | 2.9455 | 3.3143 | 9.1 |
| xczu3eg-sbva484-1-i | sha512 | idle | 7.343 | 0.817 | f_r_dc1 | 1.626 | 1.8295 | -39.8 |
| xczu3eg-sbva484-1-i | sha512 | idle | 7.343 | 0.817 | f_r_state | 2.8547 | 3.2121 | 5.7 |
| xczu3eg-sbva484-1-i | sha512 | idle | 7.343 | 0.817 | g_sp_thr_0.02 | 2.7001 | 3.0381 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | idle | 7.343 | 0.817 | g_sp_thr_0.10 | 2.7001 | 3.0381 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | random | 7.343 | 0.817 | a_naive | 1.018 | 1.1454 | 24.8 |
| xczu3eg-sbva484-1-i | sha512 | random | 7.343 | 0.817 | b_kappa_g | 2.7062 | 3.045 | 231.8 |
| xczu3eg-sbva484-1-i | sha512 | random | 7.343 | 0.817 | c_v2_bound | 2.7235 | 3.0645 | 233.9 |
| xczu3eg-sbva484-1-i | sha512 | random | 7.343 | 0.817 | d_v2_activity | 0.8156 | 0.9178 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | random | 7.343 | 0.817 | e_worst_pin | 0.8994 | 1.012 | 10.3 |
| xczu3eg-sbva484-1-i | sha512 | random | 7.343 | 0.817 | f_r_dc0 | 0.8893 | 1.0006 | 9.0 |
| xczu3eg-sbva484-1-i | sha512 | random | 7.343 | 0.817 | f_r_dc1 | 0.4934 | 0.5551 | -39.5 |
| xczu3eg-sbva484-1-i | sha512 | random | 7.343 | 0.817 | f_r_state | 0.8456 | 0.9514 | 3.7 |
| xczu3eg-sbva484-1-i | sha512 | random | 7.343 | 0.817 | g_sp_thr_0.02 | 0.8156 | 0.9178 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | random | 7.343 | 0.817 | g_sp_thr_0.10 | 0.8156 | 0.9178 | 0.0 |

Worst-pin coverage:

| part | design | LUT arcs | cells found | input pins | pins with SAIF | share cells | share pins |
|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes.idle | 886 | 886 | 4482 | 4382 | 1.0 | 0.9777 |
| xc7a35tcpg236-1 | aes.random | 886 | 886 | 4482 | 4382 | 1.0 | 0.9777 |
| xc7a35tcpg236-1 | picorv32.idle | 469 | 469 | 2201 | 2201 | 1.0 | 1.0 |
| xc7a35tcpg236-1 | picorv32.random | 469 | 469 | 2201 | 2201 | 1.0 | 1.0 |
| xc7a35tcpg236-1 | sha256.idle | 540 | 540 | 1568 | 1568 | 1.0 | 1.0 |
| xc7a35tcpg236-1 | sha256.random | 540 | 540 | 1568 | 1568 | 1.0 | 1.0 |
| xczu3eg-sbva484-1-i | aes.idle | 840 | 840 | 4212 | 4127 | 1.0 | 0.9798 |
| xczu3eg-sbva484-1-i | aes.random | 840 | 840 | 4212 | 4127 | 1.0 | 0.9798 |
| xczu3eg-sbva484-1-i | picorv32.idle | 366 | 366 | 1406 | 1405 | 1.0 | 0.9993 |
| xczu3eg-sbva484-1-i | picorv32.random | 366 | 366 | 1406 | 1405 | 1.0 | 0.9993 |
| xczu3eg-sbva484-1-i | sha256.idle | 675 | 675 | 2093 | 2050 | 1.0 | 0.9795 |
| xczu3eg-sbva484-1-i | sha256.random | 675 | 675 | 2093 | 2050 | 1.0 | 0.9795 |
| xc7a35tcpg236-1 | blake2s.idle | 1046 | 1046 | 2718 | 2718 | 1.0 | 1.0 |
| xc7a35tcpg236-1 | blake2s.random | 1046 | 1046 | 2718 | 2718 | 1.0 | 1.0 |
| xc7a35tcpg236-1 | chacha.idle | 754 | 754 | 2812 | 2812 | 1.0 | 1.0 |
| xc7a35tcpg236-1 | chacha.random | 754 | 754 | 2812 | 2812 | 1.0 | 1.0 |
| xc7a35tcpg236-1 | sha512.idle | 1075 | 1075 | 3308 | 3054 | 1.0 | 0.9232 |
| xc7a35tcpg236-1 | sha512.random | 1075 | 1075 | 3308 | 3054 | 1.0 | 0.9232 |
| xczu3eg-sbva484-1-i | blake2s.idle | 1173 | 1173 | 3728 | 3728 | 1.0 | 1.0 |
| xczu3eg-sbva484-1-i | blake2s.random | 1173 | 1173 | 3728 | 3728 | 1.0 | 1.0 |
| xczu3eg-sbva484-1-i | chacha.idle | 777 | 777 | 2884 | 2884 | 1.0 | 1.0 |
| xczu3eg-sbva484-1-i | chacha.random | 777 | 777 | 2884 | 2884 | 1.0 | 1.0 |
| xczu3eg-sbva484-1-i | sha512.idle | 1097 | 1097 | 3350 | 3097 | 1.0 | 0.9245 |
| xczu3eg-sbva484-1-i | sha512.random | 1097 | 1097 | 3350 | 3097 | 1.0 | 0.9245 |

## Findings
1. Naive model (every element ages by g, random workload): median change against v2 activity
   -8.8 % on 28 nm (-21.9--2.6 %) and 4.2 % on
   16 nm (-18.0-33.6 %). Uniform kappa g: 39.8 % / 177.1 %.
2. Worst LUT pin instead of the output net: 1.9 % (0.4-3.7 %) on 28 nm,
   9.4 % (1.9-25.7 %) on 16 nm (random workload); always at or below the bound
   by construction (D of any net is at most D_max).
3. Routing ratio by stress state (Stott, 65 nm): r_DC0 4.0 %, r_DC1 -30.5 %,
   r_state 0.2 % on 28 nm; 9.8 / -43.0 /
   4.0 % on 16 nm.
4. Quasi-static threshold 0.02 / 0.10 instead of 0.05 (median, range over designs): 0.0 %
   (-0.2-0.1) / 0.0 % (0.0-0.3) on 28 nm,
   0.0 % (-8.2-0.0) / 0.0 %
   (0.0-31.6) on 16 nm, where D falls steeply next to SP 0 and 1.
5. Amplitude ranges used by S18 as relative change of the margin: 28 nm -46 to +162 %, 16 nm -12 to +49 %. Variants whose per-design change leaves that range: 16 nm random a_naive: -18.0 to 33.6 %; 16 nm random b_kappa_g: 118.0 to 255.0 %; 16 nm random c_v2_bound: 99.0 to 252.6 %; 16 nm random f_r_dc1: -54.9 to -39.2 %; 16 nm idle a_naive: -62.3 to -34.9 %; 16 nm idle b_kappa_g: 0.2 to 73.1 %; 16 nm idle c_v2_bound: 0.0 to 59.0 %; 16 nm idle f_r_dc1: -54.2 to -39.8 %. The naive model lies close to v2 activity for the random workload but not for idle designs (idle: -28.7--22.3 % on 28 nm, -62.3--34.9 % on 16 nm), because it has no dependence on the stress state.

## Limitations
- Stott's routing ratios are 65 nm Cyclone III measurements (1000 h, accelerated); used only as a sensitivity.
- The worst-pin variant takes the largest D over a LUT's inputs and output; which transistors of a LUT a given input
  stresses is not modelled (Cook FPL 2024 measured 22-34 % path-dependent differences).
- One implementation per design (the activity-study netlist).

## Provenance

Sources:

- Stott, Wong, Cheung, FPL 2010: Fig. 5 (LUT circuits DC0 +266 ps, DC1 +29, LF +144, HF +161 ps) and Fig. 7 (R24 interconnect DC0 +169, DC1 +2, LF +80, HF +95 ps), 1000 h; sources/txt/stott2010_fpl_degradation-mitigation.txt lines 319-381 and 438-464
- Study S15 (model v2 constants, duty and frequency factors); S16 (amplitude ratios 0.54-2.62)
- docs/review_2026-10-28/SYNTHESIS.md items R-12, R-13; R3 (worst-pin screening), R10 (naive comparison)

Inputs (SHA-256):

- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/arcs.csv` cac292f7e0f1b01b
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/design_paths.csv` 6074c7cce05dcf15
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/net_activity.csv` 76e6f157ba48a055
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_aes.idle_Slow.txt` 3416a1c127761d73
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_aes.random_Slow.txt` 5cfad023a3f4e31c
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_picorv32.idle_Slow.txt` 5b53b9fcc14534b7
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_picorv32.random_Slow.txt` 3408e5e5f8c898ce
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_sha256.idle_Slow.txt` dd5fd17deccd6f77
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/reports/des_sha256.random_Slow.txt` d3c61ecc42c1079d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/sim_aes.idle/activity.saif` 22bec86c88966a75
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/sim_aes.random/activity.saif` 4c0489000479e74a
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/sim_aes.random/netlist.v` 3d855d30ab525245
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/sim_picorv32.idle/activity.saif` 4baaf879a3e3936c
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/sim_picorv32.random/activity.saif` 222a8f9031c59e4f
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/sim_picorv32.random/netlist.v` b4a5203889efe9a0
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/sim_sha256.idle/activity.saif` bd67a1606f2a575c
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/sim_sha256.random/activity.saif` 1f26b14aa8a558dd
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_a35t/sim_sha256.random/netlist.v` 6043773101b00979
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/arcs.csv` ba6e17d0e3e30fa3
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/design_paths.csv` dddf7ea42bdb07f7
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/net_activity.csv` c5c5f8a58e5a30e8
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_aes.idle_Slow.txt` 1a5b0caa458e794a
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_aes.random_Slow.txt` 7c770d2d2466221f
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_picorv32.idle_Slow.txt` 44c77f79c6e41000
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_picorv32.random_Slow.txt` daec5db8d2712482
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_sha256.idle_Slow.txt` e733c7fb5ec18d64
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/reports/des_sha256.random_Slow.txt` ab63b88f9ed01e91
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/sim_aes.idle/activity.saif` c7c5193ff5b71632
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/sim_aes.random/activity.saif` 2c8c1f383d7cf97c
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/sim_aes.random/netlist.v` bac5729126c5e6f9
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/sim_picorv32.idle/activity.saif` 17a2de32a4b928ff
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/sim_picorv32.random/activity.saif` 5efd4a513caa2c0f
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/sim_picorv32.random/netlist.v` a485585fa28aedcd
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/sim_sha256.idle/activity.saif` d1e584a19f725ddb
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/sim_sha256.random/activity.saif` be835b5e2248bbba
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/sim_sha256.random/netlist.v` 76c6696ea1384608
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/arcs.csv` 5c34ee43aa1c4e90
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/design_paths.csv` d046a7b92fd190af
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/net_activity.csv` fd6bf43c560e734d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_blake2s.idle_Slow.txt` fd1e0d3baa02b2e4
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_blake2s.random_Slow.txt` 2fa1a0e2029db3d7
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_chacha.idle_Slow.txt` 8bfe83d0d147b682
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_chacha.random_Slow.txt` 067af829b01927c7
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_sha512.idle_Slow.txt` 92da06dc8cc0701a
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/reports/des_sha512.random_Slow.txt` 53977e0e8f3fc21c
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/sim_blake2s.idle/activity.saif` 1495c72a9529fc21
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/sim_blake2s.random/activity.saif` bbb64651778c4159
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/sim_blake2s.random/netlist.v` b5d9147ada6c4b09
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/sim_chacha.idle/activity.saif` c7162d25a8990897
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/sim_chacha.random/activity.saif` 3efc2baaea5b3f2d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/sim_chacha.random/netlist.v` b8f673e2aa77cf74
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/sim_sha512.idle/activity.saif` 33bf562335db6bde
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/sim_sha512.random/activity.saif` c88002de7ac297d2
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T095925Z_activity_act6_a35t/sim_sha512.random/netlist.v` 7fe97af2f957b13b
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/arcs.csv` 83c7383ff90067e7
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/design_paths.csv` 48f2e257bb3c7259
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/net_activity.csv` 5bbe592f0f572d9d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_blake2s.idle_Slow.txt` d4f7aa85330e3316
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_blake2s.random_Slow.txt` d55d15ae63c4855a
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_chacha.idle_Slow.txt` 648a3f2e924824b1
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_chacha.random_Slow.txt` 54b522de3e1b5085
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_sha512.idle_Slow.txt` 6c976d900c6467fa
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_sha512.random_Slow.txt` f5638dcc2e0303b6
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/sim_blake2s.idle/activity.saif` eaaeb20bacbf3a7a
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/sim_blake2s.random/activity.saif` 52abfe49596266f9
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/sim_blake2s.random/netlist.v` 5a3cdfc6dac2cebd
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/sim_chacha.idle/activity.saif` d5b2aafc3672baac
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/sim_chacha.random/activity.saif` 731dd0221e037462
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/sim_chacha.random/netlist.v` ee31d944a18e8aab
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/sim_sha512.idle/activity.saif` 1b7560944942fc8d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/sim_sha512.random/activity.saif` dcf37ccd1cffb1a9
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/sim_sha512.random/netlist.v` 811ffbb11829ea8e
- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `scripts/s15_element_model_v2.py` 019bda55dc76a8aa
- `scripts/s25_model_variants.py` 967f1a39adf00b24
- `sources/stott2010_fpl_degradation-mitigation.pdf` 6f911ba0491aad5b
- `studies/S15_element_model_v2/margins.csv` 6912018994c5233a

Outputs: listed with SHA-256 in `study.json`.
