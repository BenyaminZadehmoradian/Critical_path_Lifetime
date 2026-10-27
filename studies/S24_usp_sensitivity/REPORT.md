# S24: 16 nm margin: edge-factor growth, duty model, quasi-static threshold, amplitude, population

| | |
|---|---|
| Study | S24 |
| Status | complete |
| Started (UTC) | 2026-10-27T21:21:42+00:00 |
| Finished (UTC) | 2026-10-27T21:21:52+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `c056eb4c66` (uncommitted changes in src/scripts/params) |
| Command | `s24_usp_sensitivity.py /mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** How much do the 16 nm (xczu3eg) bound and activity-aware margins change with the edge factor extrapolated to 20 years, with the thesis' per-resource duty model instead of the RO-level one, with the quasi-static threshold and the low-duty extrapolation, with a second laboratory's amplitude, and what is the 16 nm population factor?

## Method
See the module docstring. One implementation per design (6 designs), workloads random and idle, 100 reported paths
each (the S15 inputs). The script reproduces S15 for the 'model' variant at threshold 0.05 (largest difference
0.000 percentage points in the bound and 0.001 in the activity margin, check_vs_s15.csv, which also
compares the 'anchored 2.90' rows with S15 'v2_activity_alt').

## 1. Edge factor over time (kappa_growth.csv)
Fit of the S14 readings of MR 2023 Fig. 6 (100 degC, Vnom) with the published common exponents b = 0.312 (degrading edge)
and 0.392 (improving edge), amplitude by least squares through the origin. At 20 years (175,320 h):

| stress | worst edge ps | other edge ps | kappa (published b) | kappa (free b) | b worst (free) | b other (free) |
|---|---|---|---|---|---|---|
| DC0 | 5.488 | -2.692 | 3.925 | undefined (mean <= 0) | 0.278 | 0.554 |
| DC1 | 4.431 | -1.544 | 3.069 | undefined (mean <= 0) | 0.27 | 0.655 |

With exponents fitted freely to the four readings (1,000-4,000 h) the improving edge grows faster (b about 0.55-0.65)
and overtakes the degrading one before 20 years, so the RO mean would turn negative: the free fit cannot be
extrapolated, and the published common exponents are used.

The measured range used until now (2.41-3.25) is the 2,000-4,000 h value; with the published exponents the edge factor
grows to 3.07 (DC1) and 3.93 (DC0) at 20 years, as S14 extrapolated. The duty model itself
(MR 2023 Eqs. 3, 7-10, RO B) gives D(0) = 2.658 at 20 years because its fitted improvement amplitude is smaller
than Fig. 6 shows (S14).

## 2. Duty models (duty_curves.csv, resource_model_summary.csv)
| quantity | value |
|---|---|
| RO mean static (tables, %) | 1.3003 |
| LUT worst static (%) | 5.8173 |
| routing worst static (%) | 3.9342 |
| RO kappa (tables) | 3.59 |
| routing / LUT worst static (r_deg) | 0.676 |
| scale to g (S14) | 0.8837 |
| model D(0) | 2.6584 |
| model D(0.5) | 0.7621 |
| resource RO D(0.5) | 1.2323 |

The per-resource tables give a static RO edge factor of 3.59 and D_RO(0.5) = 1.232,
against 2.658 and 0.762 for the RO-level fit (MR 2023): the two published fits of the same campaign disagree.
In the 'resource' variant LUTs and routing age with their own curves (LUT static worst edge 5.82 %,
routing 3.93 % before rescaling to g).

## 3. Margins (summary.csv; per design in margins.csv; % of the period, 20 y, 100 degC, 0.876 V)
| variant | threshold | workload | designs | bound median | bound range | activity median | activity range | removed % (median) | activity vs P-WNS |
|---|---|---|---|---|---|---|---|---|---|
| model | 0.02 | random | 6 | 2.67 | 2.03-2.78 | 0.87 | 0.75-1.19 | 64.1 | 1.02 |
| model | 0.02 | idle | 6 | 2.67 | 2.03-2.78 | 2.64 | 1.28-2.76 | 1.4 | 2.99 |
| model | 0.05 | random | 6 | 2.67 | 2.03-2.78 | 0.88 | 0.79-1.19 | 61.8 | 1.08 |
| model | 0.05 | idle | 6 | 2.67 | 2.03-2.78 | 2.64 | 1.28-2.76 | 1.4 | 2.99 |
| model | 0.1 | random | 6 | 2.67 | 2.03-2.78 | 0.88 | 0.79-1.41 | 61.8 | 1.08 |
| model | 0.1 | idle | 6 | 2.67 | 2.03-2.78 | 2.64 | 1.28-2.76 | 1.4 | 2.99 |
| model | interp | random | 6 | 2.67 | 2.03-2.78 | 0.87 | 0.79-1.19 | 62.5 | 1.06 |
| model | interp | idle | 6 | 2.67 | 2.03-2.78 | 2.64 | 1.28-2.76 | 1.4 | 2.99 |
| anchored_k2.90 | 0.05 | random | 6 | 2.91 | 2.21-3.03 | 0.96 | 0.86-1.29 | 61.8 | 1.18 |
| anchored_k2.90 | 0.05 | idle | 6 | 2.91 | 2.21-3.03 | 2.88 | 1.39-3.02 | 1.4 | 3.26 |
| anchored_k3.25 | 0.05 | random | 6 | 3.26 | 2.48-3.40 | 1.08 | 0.96-1.45 | 61.8 | 1.32 |
| anchored_k3.25 | 0.05 | idle | 6 | 3.26 | 2.48-3.40 | 3.23 | 1.56-3.38 | 1.4 | 3.65 |
| anchored_k20y_DC1 | 0.05 | random | 6 | 3.08 | 2.34-3.21 | 1.02 | 0.91-1.37 | 61.8 | 1.25 |
| anchored_k20y_DC1 | 0.05 | idle | 6 | 3.08 | 2.34-3.21 | 3.05 | 1.47-3.19 | 1.4 | 3.45 |
| anchored_k20y_DC0 | 0.05 | random | 6 | 3.94 | 3.00-4.10 | 1.31 | 1.16-1.75 | 61.8 | 1.6 |
| anchored_k20y_DC0 | 0.05 | idle | 6 | 3.94 | 3.00-4.10 | 3.9 | 2.08-4.08 | 1.4 | 4.41 |
| resource | 0.02 | random | 6 | 3.6 | 2.82-3.74 | 1.3 | 1.07-1.62 | 61.5 | 1.51 |
| resource | 0.02 | idle | 6 | 3.6 | 2.82-3.74 | 3.57 | 1.76-3.70 | 1.4 | 4.02 |
| resource | 0.05 | random | 6 | 3.6 | 2.82-3.74 | 1.34 | 1.19-1.62 | 59.5 | 1.58 |
| resource | 0.05 | idle | 6 | 3.6 | 2.82-3.74 | 3.57 | 1.76-3.70 | 1.4 | 4.02 |
| resource | 0.1 | random | 6 | 3.6 | 2.82-3.74 | 1.34 | 1.19-1.95 | 59.5 | 1.58 |
| resource | 0.1 | idle | 6 | 3.6 | 2.82-3.74 | 3.57 | 1.76-3.70 | 1.4 | 4.02 |
| resource | interp | random | 6 | 3.6 | 2.82-3.74 | 1.34 | 1.16-1.62 | 60.0 | 1.56 |
| resource | interp | idle | 6 | 3.6 | 2.82-3.74 | 3.57 | 1.76-3.70 | 1.4 | 4.02 |

Path-net SP distribution (sp_bands.csv; shares of the matched path nets): exactly 0 or 1; snapped to static by the
0.05 threshold without being exactly static (0 < SP <= 0.05 or 0.95 <= SP < 1); and in the band below the lowest
measured stress duty that the 0.05 threshold leaves to the recovery fit (0.05 < SP <= 0.10 or 0.90 <= SP < 0.95):

| design | path nets | SP = 0 or 1 | 0 < SP <= 0.05 or 0.95 <= SP < 1 | 0.05 < SP <= 0.10 or 0.90 <= SP < 0.95 |
|---|---|---|---|---|
| aes.idle | 124 | 0.984 | 0.016 | 0.000 |
| aes.random | 124 | 0.000 | 0.056 | 0.137 |
| picorv32.idle | 96 | 0.729 | 0.188 | 0.000 |
| picorv32.random | 96 | 0.188 | 0.271 | 0.104 |
| sha256.idle | 202 | 1.000 | 0.000 | 0.000 |
| sha256.random | 202 | 0.000 | 0.010 | 0.000 |
| blake2s.idle | 326 | 1.000 | 0.000 | 0.000 |
| blake2s.random | 326 | 0.000 | 0.000 | 0.000 |
| chacha.idle | 299 | 1.000 | 0.000 | 0.000 |
| chacha.random | 299 | 0.000 | 0.000 | 0.000 |
| sha512.idle | 253 | 1.000 | 0.000 | 0.000 |
| sha512.random | 253 | 0.000 | 0.000 | 0.000 |

## 4. Amplitude: Bender et al. 2020 (bender2020_ratio.csv)
Bender et al. aged the same part (XCZU3EG on Ultra96, MR 114 (2020) 113809) with free-running ring oscillators.
A drift amplitude comparable with the thesis model cannot be read from their Fig. 2: its fitted curves
(e.g. y = 9.71E+05 x^0.245 for the 1 GHz ring) are three orders of magnitude below the plotted points (about 1.5E+09
to 3E+09 Hz on an axis labelled f0 + |delta f|), so the plotted quantity is not the drift. Their time to 10 % drift at
117 degC core and 1.06 V can be compared: the thesis model (Table 4.4 envelope) reaches 10 % at 2.64e+07 h; Bender's
values (Fig. 4 early failures, Eq. (1) scale 1.4E+08 h of the ~970 MHz rings, and that scale corrected to 0 Hz with
their Table II) give amplitude ratios Bender / model of
0.948, 0.739, 0.659, 0.503 (n = 0.25). Bender's text and figures are not consistent with each other
(Fig. 3 caption: 1 GHz TTF about 75 % of the low-frequency TTF; Table II: 33.9 %), 117 degC is 2 K above the thesis'
fitted range, and both extrapolate to 10 %. The second laboratory therefore gives no evidence above the thesis model
(ratios 0.50-0.95); it does not support the upper end 1.49 of the S18 16 nm amplitude range (the short-window fit,
which its authors show over-predicts their own 20,000 h data).

## 5. Population factor (population_factor.csv)
| node | exponent | sigma | sigma ln a | 90 % | 99 % |
|---|---|---|---|---|---|
| 16 nm | n = 0.251 (Table 4.4 DC0, governs at 0.876 V) | sigma 0.70 (lower) | 0.1757 | 1.253 | 1.505 |
| 16 nm | n = 0.251 (Table 4.4 DC0, governs at 0.876 V) | sigma 0.82 (standard) | 0.2058 | 1.302 | 1.614 |
| 16 nm | n = 0.251 (Table 4.4 DC0, governs at 0.876 V) | sigma 0.94 (upper) | 0.2359 | 1.353 | 1.731 |
| 16 nm | b = 0.30 (thesis Eq. 4.24) | sigma 0.70 (lower) | 0.21 | 1.309 | 1.63 |
| 16 nm | b = 0.30 (thesis Eq. 4.24) | sigma 0.82 (standard) | 0.246 | 1.371 | 1.772 |
| 16 nm | b = 0.30 (thesis Eq. 4.24) | sigma 0.94 (upper) | 0.282 | 1.435 | 1.927 |
| 28 nm (paper) | n = 0.262 | sigma 0.8021 (Coutet Table 29) | 0.2102 | 1.309 | 1.63 |

## Findings
1. Edge factor: measured 2.41-3.25 at 2,000-4,000 h; with the published exponents 3.07 (DC1) to 3.93 (DC0) at 20 years. Anchoring D to these values gives a 16 nm bound of 3.08-3.94 % and an activity margin (random) of 1.02-1.31 % (medians over 6 designs), against 2.67 % and 0.88 % with the MR 2023 model (D(0) = 2.66).
2. Duty model: the thesis' per-resource fits give a bound of 3.6 % and an activity margin of 1.34 % (random), the RO-level fit 2.67 % and 0.88 %. The share of the bound removed by activity is nearly the same (59.5 % vs 61.8 %): the choice moves the level, not the activity effect.
3. Threshold: activity margins (random, median) 0.87 / 0.88 / 0.88 / 0.87 % for thresholds 0.02 / 0.05 / 0.10 / interp (model); 1.3 / 1.34 / 1.34 / 1.34 % (resource). The low-duty extrapolation does not carry the result: under the random workload at most 13.7% of the path nets of a design lie in 0.05 < SP <= 0.10 or 0.90 <= SP < 0.95 (aes; none in four of six designs), and the idle path nets are static or near-static (SP <= 0.05 or >= 0.95) in every design.
4. Amplitude: Bender 2020 gives 0.50-0.95 of the thesis model (TTF to 10 %, indicative); no second-laboratory evidence above the thesis model.
5. Population: 16 nm factors 1.302 (90 %) and 1.614 (99 %) with the thesis' own sigma 0.82 and n = 0.251 (range 1.253-1.435 and 1.505-1.927); close to the 28 nm 1.31 / 1.63, now from a 16 nm source.

## Limitations
- The 'resource' variant uses the mean of the six LUT-input amplitudes (the input of the L1 B oscillator is not stated),
  the RO-level recovery fractions of MR 2023 for both resources, and Table 3.4 L1 B delays; it is indicative.
- The kappa extrapolation assumes the published common exponents hold to 20 years; Sobas & Marc MR 2026 report a slope
  change at about 1,000 h for the RO drift (the 20,000 h data), which would lower the extrapolation.
- One implementation per design; the implementation spread is a separate study.

## Provenance

Sources:

- Sobas & Marc, Microelectron. Reliab. 150 (2023) 115065: Eqs. 3, 7-10; Table 2 (b = 0.312 degradation, 0.392 improvement); Fig. 6 via S14
- Sobas 2023 thesis: Table 4.1 p. 141 (LUT, Eq. 4.4), Table 4.2 p. 145 (routing, Eqs. 4.5-4.6), Table 3.4 p. 125 (L1 B tau), Eq. 4.12 p. 150, Eqs. 4.26-4.27 p. 164, Fig. 3.27 p. 119 (LUT share 0.39), Table 4.5 p. 162 (sigma), Table 4.4 p. 157 (n), Table 2.1 p. 61 (lowest stress duty 0.1), SP RO = 13 LUTs (sources/txt/sobas2023_thesis.txt:6639)
- Bender, Bernstein, Bensoussan, Microelectron. Reliab. 114 (2020) 113809: Table I, Fig. 2, Fig. 3, Eq. (1), Table II

Inputs (SHA-256):

- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261022T120331Z_activity_wl_zu3eg/arcs.csv` ba6e17d0e3e30fa3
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
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261025T105903Z_activity_act6_zu3eg/arcs.csv` 83c7383ff90067e7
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
- `params/sobas2023_zynqusp_16nm.yaml` bfc7437a05e49d20
- `scripts/s15_element_model_v2.py` 019bda55dc76a8aa
- `scripts/s24_usp_sensitivity.py` 8174ddeaadc3a2ea
- `studies/S14_usp_parameters/kappa_fig6_readings.csv` 2f1fbeaf0f3c710f
- `studies/S15_element_model_v2/margins.csv` 6912018994c5233a

Outputs: listed with SHA-256 in `study.json`.
