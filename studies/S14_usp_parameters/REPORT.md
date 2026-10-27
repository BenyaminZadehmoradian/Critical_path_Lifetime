# S14: 16 nm (Zynq UltraScale+) parameters re-derived from the sources

| | |
|---|---|
| Study | S14 |
| Status | complete |
| Started (UTC) | 2026-10-27T10:14:25+00:00 |
| Finished (UTC) | 2026-10-27T10:14:37+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `2bb97be17b` |
| Command | `s14_usp_parameters.py` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** At the data-sheet supply of our part (xczu3eg -1I) and 100 degC / 20 y: what drift g do the published 16 nm models give (thesis, long-window ESREF 2025 / MR 2026), and what are the edge factor kappa, the routing share f_RO of the ROs behind g, and the degraded-edge ratio r at 16 nm?

## Method
1. Supply: DS925 v1.30 Table 2 gives the PL VCCINT of our part (xczu3eg-sbva484-1-i) as 0.825/0.850/0.876 V
   (min/typ/max); 0.90 V, used until now, is the -3E grade (Table 3). g is evaluated at 0.85, 0.876 and 0.90 V.
2. Drift models: thesis Table 4.4 (DC0/DC1, 8000 h fit, as in params/sobas2023_zynqusp_16nm.yaml); ESREF 2025
   Table 1 (DC0, fits on <=1000 h and <=20000 h); MR 2026 Tables 1/3 (DC1, long window). Frequency drift
   f -> delay drift 1/(1-f)-1. 100 degC, 20 y = 175320 h.
3. kappa at 16 nm: Sobas & Marc MR 2023 Fig. 6 (vector figure) rendered at 400 dpi; axes calibrated from the
   tick marks on the frame (y: 1 ps steps, x: 1000 h steps); the 100 degC / Vnom group (legend colour
   255,165,70) read at 1000-4000 h (+-100 h). kappa = worst edge / mean of the two edges (the other edge
   improves at 16 nm, which makes kappa larger than at 28 nm).
4. f_RO and r: values printed in thesis Figs. 3.27 (LUT share 0.39 / 0.36 for the model ROs L1 B / L2 XB) and
   3.32 (degraded-edge slopes 0.017 LUT, 0.009 routing).

## Results
Drift at 0.876 V, 100 degC, 20 y:

| model | V | Tj | y | freq drift % | delay drift % |
|---|---|---|---|---|---|
| thesis DC0_exp (Table 4.4, 8000 h fit) | 0.876 | 100 | 20 | 1.136 | 1.1491 |
| thesis DC1_exp (Table 4.4, 8000 h fit) | 0.876 | 100 | 20 | 1.0575 | 1.0688 |
| thesis envelope max(DC0, DC1) | 0.876 | 100 | 20 | 1.136 | 1.1491 |
| ESREF 2025 DC0 HT short (<=1000 h) | 0.876 | 100 | 20 | 1.6875 | 1.7165 |
| ESREF 2025 DC0 HT long (<=20000 h) | 0.876 | 100 | 20 | 1.0033 | 1.0135 |
| MR 2026 short_path_DC1 HT long | 0.876 | 100 | 20 | 0.8955 | 0.9036 |
| MR 2026 long_path_DC1 HT long | 0.876 | 100 | 20 | 0.5533 | 0.5563 |

Edge factor at 16 nm (MR 2023 Fig. 6, 100 degC / Vnom):

| stress | t h | worst edge ps | other edge ps | mean ps | kappa |
|---|---|---|---|---|---|
| DC0 | 2000 | 1.372 | -0.444 | 0.464 | 2.957 |
| DC1 | 2000 | 1.132 | -0.191 | 0.47 | 2.406 |
| DC0 | 4000 | 1.649 | -0.633 | 0.508 | 3.245 |
| DC1 | 4000 | 1.32 | -0.39 | 0.465 | 2.839 |
| DC0 extrapolated (not used) | 20000 | 2.725 | -1.189 | 0.768 | 3.548 |
| DC0 extrapolated (not used) | 175320 | 5.364 | -2.784 | 1.29 | 4.159 |
| DC1 extrapolated (not used) | 20000 | 2.182 | -0.733 | 0.724 | 3.013 |
| DC1 extrapolated (not used) | 175320 | 4.295 | -1.718 | 1.288 | 3.333 |

Effect on the logic ageing coefficient a_L = kappa g / (1 - f_RO (1 - r)) (routing a_R = r a_L):

| case | kappa | g % | f_RO | r | a_L % | a_R % | a_L / old |
|---|---|---|---|---|---|---|---|
| old (as used until 2026-10-27) | 1.56 | 1.234 | 0.45 | 0.57 | 2.3869 | 1.3605 | 1.0 |
| supply 0.876 V only | 1.56 | 1.1491 | 0.45 | 0.57 | 2.2227 | 1.2669 | 0.931 |
| + f_RO of the model ROs (0.61-0.64, mean 0.625) | 1.56 | 1.1491 | 0.625 | 0.57 | 2.4514 | 1.3973 | 1.027 |
| + r degraded edge 16 nm (0.53) | 1.56 | 1.1491 | 0.625 | 0.53 | 2.5382 | 1.3452 | 1.063 |
| + kappa 16 nm (median 2.90) | 2.898 | 1.1491 | 0.625 | 0.53 | 4.7152 | 2.499 | 1.975 |
| same, kappa low 2.41 | 2.406 | 1.1491 | 0.625 | 0.53 | 3.9147 | 2.0748 | 1.64 |
| same, kappa high 3.25 | 3.245 | 1.1491 | 0.625 | 0.53 | 5.2798 | 2.7983 | 2.212 |
| kappa 2.90, long-window DC0 g (ESREF HT long) | 2.898 | 1.0135 | 0.625 | 0.53 | 4.1588 | 2.2041 | 1.742 |

Checks:

| check | condition | published | computed | ratio |
|---|---|---|---|---|
| ESREF Table 2 HT short (<=1000 h) | 65 degC, 0.9775 V, 20000 h | 0.474 | 0.465 | 0.98 |
| ESREF Table 2 HT short (<=1000 h) | 65 degC, 0.9775 V, 262980 h | 1.078 | 1.059 | 0.983 |
| ESREF Table 2 HT short (<=1000 h) | 25 degC, 1.1050 V, 20000 h | 0.194 | 0.19 | 0.98 |
| ESREF Table 2 HT short (<=1000 h) | 25 degC, 1.1050 V, 262980 h | 0.442 | 0.433 | 0.981 |
| ESREF Table 2 HT long (<=20000 h) | 65 degC, 0.9775 V, 20000 h | 0.399 | 0.369 | 0.926 |
| ESREF Table 2 HT long (<=20000 h) | 65 degC, 0.9775 V, 262980 h | 0.729 | 0.668 | 0.916 |
| ESREF Table 2 HT long (<=20000 h) | 25 degC, 1.1050 V, 20000 h | 0.189 | 0.174 | 0.922 |
| ESREF Table 2 HT long (<=20000 h) | 25 degC, 1.1050 V, 262980 h | 0.345 | 0.315 | 0.913 |
| project g (16 nm) as used | 100 degC, 0.90 V, 20 y | 1.234 | 1.2346 | 1.0005 |

## Findings
1. The supply correction lowers the thesis 16 nm g from 1.235 % (0.90 V) to
   1.149 % (0.876 V).
2. The long-window DC0 fit (ESREF 2025, <=20000 h) gives 1.014 % at 0.876 V, below the thesis
   value; the short-window fit gives more. ESREF Table 2 is reproduced within the rounding of the printed
   parameters (ratios in checks.csv).
3. kappa at 16 nm is 2.41-3.25 (median 2.90) at 2000-4000 h, not 1.56: at 16 nm the
   non-degraded edge improves, so the worst edge is far above the RO mean. kappa grows with time
   (MR 2023 p. 5: mean time exponent 0.312 for degradation, 0.392 for improvement). A power-law
   extrapolation of the 4000 h readings (kappa.csv, rows 'not used') gives
   4.16 (DC0) / 3.33 (DC1) at 20 y; it is shown only to document the
   instability, the measured range is what the model uses.
4. f_RO of the ROs behind g is 0.61-0.64 (not 0.45) and r on the degraded edge is 0.53.
5. Net effect on the 16 nm logic coefficient: x1.98 of the old value with the median kappa
   (range x1.64-x2.21); with the long-window g x1.74. The 16 nm
   static-bound margins rise accordingly (S15 recomputes them).

## Limitations
- The DC1 fall (improving edge) series is partly covered by other groups (48-189 pixels per window,
  kappa_fig6_readings.csv); its reading has the largest uncertainty.
- kappa comes from one figure (the 100 degC / Vnom group, mean over that group's ROs) read at <= 4000 h.
- MR 2023 Fig. 6 does not state the RO architecture of the plotted group; the thesis model ROs are L1 B / L2 XB.
- The 0.876 V supply is the data-sheet maximum; with a regulator at 0.85 V the drift is lower (row 0.85 V
  in drift.csv).

## Provenance

Sources:

- AMD DS925 v1.30 (2026-07-09) Table 2 p. 4: VCCINT 0.825 / 0.850 / 0.876 V (min/typ/max) for the PL; Table 3: 0.90 V is the -3E grade
- Sobas 2023 thesis: Table 4.4 p. 157 (DC0/DC1 model), Fig. 3.27 p. 119 (LUT share of the RO propagation time: L1 B 0.39, L2 XB 0.36, printed in the figure), Fig. 3.32 p. 123 (degraded-edge slopes LUT 0.017, routing 0.009 at 100 degC / Vnom, printed in the figure), p. 156 (model ROs: L1 B, L2 XB)
- Sobas & Marc, ESREF 2025 (HAL hal-05323090): Table 1 (DC0 HT short/long parameters), Table 2 (check values)
- Sobas & Marc, Microelectron. Reliab. 150 (2023) 115065, Fig. 6 p. 4 (per-edge drift, 100 degC-0 % group)

Inputs (SHA-256):

- `params/path_mapping_factors.yaml` e316e3651ccaa413
- `params/sobas2023_zynqusp_16nm.yaml` bfc7437a05e49d20
- `scripts/s14_usp_parameters.py` 923c253260f918aa
- `sources/amd-ds925-v1.30_zynqusp-datasheet.pdf` 774d99f03d768358
- `sources/sobas2023_mr_16nm-static-dynamic-bti.pdf` 0d05b31b67afd12e
- `sources/sobas2023_thesis.pdf` 1be9668f2f7484df
- `sources/sobas2025_esref_20000h-hal.pdf` 9aa2266dc3839182

Outputs: listed with SHA-256 in `study.json`.
