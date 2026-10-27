# S23: 28 nm drift-amplitude evidence against the Coutet model, rebuilt

| | |
|---|---|
| Study | S23 |
| Status | complete |
| Started (UTC) | 2026-10-27T21:24:36+00:00 |
| Finished (UTC) | 2026-10-27T21:24:37+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `c056eb4c66` (uncommitted changes in src/scripts/params) |
| Command | `s23_amplitude_28nm_v2.py` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** Measured against the Coutet 2020 model at their own conditions, what do all usable 28 nm data say about the drift amplitude near nominal voltage (incl. Coutet's own 1.0 V data, Slimani's figure, Ebrahimi's path data relative to the clock period), what voltage slope do they imply, and which amplitude distributions can a budget defend?

## Method
See the module docstring. Image calibration (calibration.csv): every panel's log axes are fitted on 12-21 gridlines
(y) and 27 gridlines (x), rms residual at most 0.0020 decade (y) and
0.0021 decade (x). The plotted model lines agree with Eq. 103 at the label voltage and panel
temperature to 0.65-1.08 (1.0 V lines; the
thesis draws them at the mean voltage of each range), which checks the calibration.

## Results
### Coutet's own data at 1.0 and 1.1 V (Figs. 117/118; all voltages in coutet_fig117_118_ratios.csv)
| stress | Tj | V | t h | px | data/line | IQR | line/Eq.103 | data/Eq.103 (label) |
|---|---|---|---|---|---|---|---|---|
| DC0 | 55 | 1.0 | 1000 | 130 | 0.535 | 0.435-0.628 | 1.032 | 0.552 |
| DC0 | 55 | 1.0 | 3000 | 437 | 0.581 | 0.485-0.689 | 1.032 | 0.599 |
| DC0 | 55 | 1.0 | 8000 | 722 | 0.604 | 0.508-0.698 | 1.032 | 0.623 |
| DC0 | 90 | 1.0 | 1000 | 153 | 0.79 | 0.518-1.261 | 0.94 | 0.743 |
| DC0 | 90 | 1.0 | 3000 | 378 | 0.644 | 0.446-1.055 | 0.94 | 0.606 |
| DC0 | 90 | 1.0 | 8000 | 333 | 0.742 | 0.655-0.81 | 0.94 | 0.698 |
| DC0 | 90 | 1.1 | 1000 | 100 | 1.029 | 0.437-1.124 | 1.094 | 1.126 |
| DC0 | 90 | 1.1 | 3000 | 327 | 0.305 | 0.237-0.897 | 1.094 | 0.333 |
| DC0 | 90 | 1.1 | 8000 | 676 | 0.436 | 0.361-0.856 | 1.094 | 0.477 |
| DC0 | 115 | 1.0 | 1000 | 170 | 0.775 | 0.716-0.864 | 0.883 | 0.684 |
| DC0 | 115 | 1.0 | 3000 | 436 | 0.718 | 0.617-0.892 | 0.883 | 0.634 |
| DC0 | 115 | 1.0 | 8000 | 9 | 1.018 | 1.016-1.02 | 0.883 | 0.899 |
| DC0 | 115 | 1.1 | 1000 | 214 | 1.117 | 0.859-1.311 | 0.888 | 0.992 |
| DC0 | 115 | 1.1 | 3000 | 274 | 1.028 | 0.907-1.122 | 0.888 | 0.913 |
| DC0 | 115 | 1.1 | 8000 | 434 | 1.127 | 1.04-1.257 | 0.888 | 1.001 |
| DC1 | 55 | 1.0 | 1000 | 92 | 0.889 | 0.527-1.093 | 1.079 | 0.959 |
| DC1 | 55 | 1.0 | 3000 | 368 | 0.94 | 0.693-1.215 | 1.079 | 1.014 |
| DC1 | 55 | 1.0 | 8000 | 751 | 0.931 | 0.654-1.25 | 1.079 | 1.004 |
| DC1 | 90 | 1.0 | 1000 | 108 | 2.231 | 0.709-2.685 | 0.873 | 1.948 |
| DC1 | 90 | 1.0 | 3000 | 176 | 1.137 | 0.575-2.108 | 0.873 | 0.993 |
| DC1 | 90 | 1.0 | 8000 | 410 | 0.932 | 0.677-1.257 | 0.873 | 0.814 |
| DC1 | 90 | 1.1 | 1000 | 272 | 1.41 | 1.235-1.571 | 1.067 | 1.505 |
| DC1 | 90 | 1.1 | 3000 | 546 | 1.202 | 0.385-1.413 | 1.067 | 1.283 |
| DC1 | 90 | 1.1 | 8000 | 858 | 0.648 | 0.283-1.22 | 1.067 | 0.692 |
| DC1 | 115 | 1.0 | 1000 | 185 | 1.06 | 0.573-1.493 | 0.649 | 0.687 |
| DC1 | 115 | 1.0 | 3000 | 310 | 1.193 | 0.523-1.569 | 0.649 | 0.774 |
| DC1 | 115 | 1.0 | 8000 | 1 |  |  | 0.649 |  |
| DC1 | 115 | 1.1 | 1000 | 412 | 1.035 | 0.621-1.206 | 1.097 | 1.134 |
| DC1 | 115 | 1.1 | 3000 | 716 | 1.061 | 0.732-1.315 | 1.097 | 1.164 |
| DC1 | 115 | 1.1 | 8000 | 652 | 1.058 | 0.81-1.283 | 1.097 | 1.16 |

### Slimani Fig. 9 (312 h)
| panel | drift % | y-cal rms | marker px |
|---|---|---|---|
| DC0-35 | -0.4539 | 0.00036 | 20 |
| DC0-125 | -1.6385 | 0.00169 | 29 |

### Ebrahimi & Navabi, path drift relative to the period (ebrahimi_table5_relative.csv)
Measured aging-induced path delay is 2.81-3.43 % of the clock period after 4 months and
2.88-3.74 % after 6 months (12 paths, 3 designs). Against the largest path drift the
element model allows (factor 1.761 x g):

| months | Tj C | V | g % | max model path % | measured % of P | ratio (lower bound) |
|---|---|---|---|---|---|---|
| 4 | 36.85 | 1.0 | 0.5957 | 1.0491 | 2.808-3.432 | 2.68-3.27 |
| 4 | 36.85 | 1.05 | 0.6338 | 1.1161 | 2.808-3.432 | 2.52-3.08 |
| 4 | 76.85 | 1.0 | 0.8731 | 1.5375 | 2.808-3.432 | 1.83-2.23 |
| 4 | 76.85 | 1.05 | 0.929 | 1.636 | 2.808-3.432 | 1.72-2.1 |
| 4 | 100.0 | 1.0 | 1.0497 | 1.8484 | 2.808-3.432 | 1.52-1.86 |
| 4 | 100.0 | 1.05 | 1.117 | 1.9671 | 2.808-3.432 | 1.43-1.74 |
| 6 | 36.85 | 1.0 | 0.6629 | 1.1674 | 2.882-3.744 | 2.47-3.21 |
| 6 | 36.85 | 1.05 | 0.7053 | 1.2421 | 2.882-3.744 | 2.32-3.01 |
| 6 | 76.85 | 1.0 | 0.9719 | 1.7115 | 2.882-3.744 | 1.68-2.19 |
| 6 | 76.85 | 1.05 | 1.0342 | 1.8212 | 2.882-3.744 | 1.58-2.06 |
| 6 | 100.0 | 1.0 | 1.1687 | 2.058 | 2.882-3.744 | 1.4-1.82 |
| 6 | 100.0 | 1.05 | 1.2438 | 2.1903 | 2.882-3.744 | 1.32-1.71 |

Table I (examinee-block ageing vs duty, RO mean): the 50 % duty value is
0.76-0.91 of the larger extreme (10 % or 90 %), the minimum
0.76-0.88 at duty [0.4, 0.5] (ebrahimi_table1_duty.csv).

### Voltage slope (voltage_slope.csv) and amplitude at 1.05 V (amplitude_at_1p05V.csv)
| source | Tj | t h | 1.0 V % | 1.1 V % | gamma /V | note |
|---|---|---|---|---|---|---|
| Coutet Fig. 118 DC0, 1.0 vs 1.1 V data | 90 | 1000 | 0.5402 | 0.926 | 5.39 | label voltages 0.1 V apart; data medians; NOT USED: IQR ratio > 2.0 (bimodal or noise-dominated cloud) |
| Coutet Fig. 118 DC0, 1.0 vs 1.1 V data | 90 | 3000 | 0.5872 | 0.366 | -4.73 | label voltages 0.1 V apart; data medians; NOT USED: IQR ratio > 2.0 (bimodal or noise-dominated cloud) |
| Coutet Fig. 118 DC0, 1.0 vs 1.1 V data | 90 | 8000 | 0.8748 | 0.6765 | -2.57 | label voltages 0.1 V apart; data medians; NOT USED: IQR ratio > 2.0 (bimodal or noise-dominated cloud) |
| Coutet Fig. 118 DC0, 1.0 vs 1.1 V data | 115 | 1000 | 0.5973 | 0.9793 | 4.94 | label voltages 0.1 V apart; data medians |
| Coutet Fig. 118 DC0, 1.0 vs 1.1 V data | 115 | 3000 | 0.738 | 1.2018 | 4.88 | label voltages 0.1 V apart; data medians |
| Coutet DC0 fit (Table 27) |  |  |  |  | 1.231 | model of the paper |
| Coutet DC1 fit (Table 26) |  |  |  |  | 4.804 |  |
| Coutet statistical fit, n x gamma_stat (Eq. 111, Table 29) |  |  |  |  | 3.11 | gamma_stat 11.88 /V from DC1 ROs to 10 % (thesis Table 29); n of DC0 |
| Bernstein 2017 BTI 28 nm, gamma_FIT 17.2 /V x n = 1/4 (stated BTI decay) |  |  |  |  | 4.3 | FIT ~ a^(1/n) for a power law a t^n reaching a fixed criterion |
| Bernstein 2017, gamma_FIT / 2 (authors' sqrt(t) FIT convention, Eqs. 4-7) |  |  |  |  | 8.6 | authors' FIT convention, inconsistent with their stated t^(1/4) |

| slope | gamma /V | data/model at 1.1 V (anchor) | amplitude factor 1.05 V | amplitude factor 1.00 V |
|---|---|---|---|---|
| DC0 fit | 1.231 | 1.143 | 1.143 | 1.143 |
| Coutet local 1.0-1.1 V (median) | 4.91 | 1.143 | 0.951 | 0.791 |
| statistical n*gamma_stat | 3.11 | 1.143 | 1.041 | 0.947 |
| Bernstein n*gamma_FIT | 4.3 | 1.143 | 0.98 | 0.841 |
| Bernstein gamma_FIT/2 | 8.6 | 1.143 | 0.791 | 0.547 |

### Evidence set (evidence.csv) and distributions (distributions.csv)
| id | lab | Tj | V | ratio | in range | near nominal | kind |
|---|---|---|---|---|---|---|---|
| coutet_1V_55C | Coutet | 55.0 | 1.0 | 0.581 | yes | yes | ratio |
| coutet_1V_90C | Coutet | 90.0 | 1.0 | 0.742 | yes | yes | ratio |
| coutet_1V_115C | Coutet | 115.0 | 1.0 | 0.746 | yes | yes | ratio |
| coutet_1V_DC1_55C | Coutet | 55.0 | 1.0 | 0.936 | yes | yes | ratio (DC1, not governing at 1.0 V) |
| coutet_1V_DC1_90C | Coutet | 90.0 | 1.0 | 0.932 | yes | yes | ratio (DC1, not governing at 1.0 V) |
| coutet_fig99_90C_1.1V | Coutet | 90.0 | 1.1 | 1.143 | yes | yes | ratio |
| slimani_fig9_35C | Slimani | 35.0 | 1.0 | 1.405 | no | unknown V | ratio |
| slimani_fig9_125C | Slimani | 125.0 | 1.0 | 2.383 | no | unknown V | ratio |
| li_100C | Li | 100.0 | 1.1 | 2.029 | yes | yes | ratio |
| li_25C | Li | 25.0 | 1.1 | 2.03 | no | yes | ratio |
| gehrer_125C | Gehrer | 125.0 | 1.1 | 0.718 | no | yes | ratio |
| gehrer_85C | Gehrer | 85.0 | 1.0 | 0.542 | yes | yes | ratio |
| ebrahimi_6mo_100C | Ebrahimi | 100.0 | 1.0-1.05 (not stated) | 1.32 | unknown (T, V of the validation not stated) | unknown | lower bound |
| ebrahimi_6mo_77C | Ebrahimi | 76.85 | 1.0-1.05 (not stated) | 1.58 | unknown (T, V of the validation not stated) | unknown | lower bound |

| distribution | s P5 | s P50 | s P95 |
|---|---|---|---|
| loguniform_near_nominal | 0.579 | 1.052 | 1.899 |
| lognormal_near_nominal | 0.38 | 0.857 | 1.942 |
| empirical_lab_weighted | 0.542 | 1.405 | 2.383 |
| empirical_lab_weighted_plus_ebrahimi_lower_bound | 0.542 | 1.405 | 2.383 |
| loguniform_S16_old | 0.587 | 1.195 | 2.421 |

## Findings
1. Coutet's own DC0 data at 1.0 V lie below the model in every panel: data/line
   55C 0.581, 90C 0.742, 115C 0.746 (medians of the 1,000/3,000/8,000 h readings that pass the pixel-count and IQR filters).
   At 1.1-1.5 V the same figures give 0.9-1.4 (coutet_fig117_118_ratios.csv). The data closest to nominal voltage
   therefore put the amplitude below the model, not above it.
2. Slimani's Fig. 9 gives -0.454 % (35 C) and -1.639 % (125 C) at 312 h, i.e. ratios
   1.405 and 2.383; both temperatures are outside the fitted range and the voltage is not stated.
3. Ebrahimi & Navabi measured path drifts of 2.9-3.7 % of the period in six months. Even
   against the largest path drift the model allows, at 100 C and 1.05 V, this is 1.32-1.71 times the model
   (lower bound), and 1.58-2.06 times at 350 K. Their voltage and the temperature of the validation are
   not stated; the result is the strongest evidence for an amplitude above the model and cannot be reconciled with
   Coutet's 1.0 V data without knowing those conditions.
4. Voltage slope: Coutet's own 1.0/1.1 V data imply gamma 4.94, 4.88 /V
   where both clouds are unimodal (115 C; the 90 C readings are bimodal and not used), against the DC0 fit's
   1.231 /V; the statistical fit and Bernstein give 3.1-8.6 /V. With the 1.1 V anchor
   (1.143), the amplitude factor at 1.05 V is 0.79-1.14 and at 1.00 V 0.55-1.14.
5. Distributions of the amplitude factor s (distribution_quantiles.csv): the S16 prior (log-uniform 0.54-2.62)
   has P50 1.195 and P95 2.421; the in-range points at 1.0-1.1 V (n = 6: coutet_1V_55C, coutet_1V_90C, coutet_1V_115C, coutet_fig99_90C_1.1V, li_100C, gehrer_85C)
   give P50 0.857 and P95 1.942 (lognormal) or 1.052 / 1.899
   (log-uniform); the lab-weighted empirical set gives 1.405 / 2.383, unchanged in P95 by Ebrahimi's
   lower bounds (1.32, 1.58), which lie inside the set. The in-range points at 1.0-1.1 V centre the amplitude near or
   below the model (P50 0.86-1.05); Li at 100 C / 1.1 V (2.03) is the only in-range point well above it; the
   other points above the model are outside the fitted range or have unstated conditions (Slimani 1.41-2.38,
   Ebrahimi lower bounds 1.32-1.58).
   The budget has to be run under these alternatives.

## Limitations
- Fig. 117/118 points are single RO measurements near the measurement noise; markers of later series cover
  earlier ones (the 1.0 V series is drawn first). The ratio to the drawn line removes the calibration of the
  absolute scale but not these biases.
- Coutet Fig. 99 points are fit data of the model; they test the fit, not an independent amplitude.
- Ebrahimi Tables I, III, V are image tables transcribed from the rendered pages; the 'model' ratio uses the
  largest element-model factor, so it is a lower bound; continuous stress is assumed.
- Bernstein 2017 gives no drift at 1.0 V without choosing a time law (its FIT uses sqrt(t) while it states t^(1/4)
  for BTI); it is used for the voltage slope only.
- Sangani 2023 (28 nm bulk CMOS, not an FPGA, 1.4-2.0 V at 25 C) is not used: its slope at 1.5-2 x nominal says
  nothing about 1.00-1.05 V without extrapolating the voltage law.

## Provenance

Sources:

- Coutet 2020 thesis (tel-03352879): Figs. 117 (p. 163, PDF p. 184) and 118 (p. 165, PDF p. 186); text p. 163 (coloured lines = exp-form model at the mean voltage of each range), p. 165 (DC0 'encore proches de la marge de bruit'), noise 850 kHz = 0.42 % (txt line 4835-4837); Tables 26-27 (model), Table 29 and Eq. 111 (statistical gamma)
- Slimani et al., MR 76-77 (2017) 168-173: Fig. 9 (PDF p. 5, embedded raster image), text p. 170 ('1.8% ... at 125 C versa 0.3% at 35 C'), time exponent 0.25
- Li et al., Sensors 22 (2022) 4439: Sec. 4.2.1 p. 8 (1.8 % at 100 C, 0.9 % at 25 C after 1000 h), Table 1 p. 5 (stress 1.1 V, 373 K)
- Gehrer, Leger, Sigl, ReConFig 2015: p. 4 text ('around 99%' high V/T, '99.5%' low V/T after 4 months), Fig. 5 (curves start at 1.000 at about day 7), stress/measure cycle p. 4
- Ebrahimi & Navabi, IEEE TCAD 39(10) 2020: Table I (PDF p. 6), Table III (PDF p. 11), Table V (PDF p. 12), validation on XC7A200T (txt line 350-351), six months (line 763)
- Bernstein, Bensoussan, Bender, MR 68 (2017): Table 1 (BTI 28 nm Ea 0.52 eV, gamma 17.2 /V on FIT), Eqs. 4-7 (FIT from sqrt(t) slope), BTI decay 'proportional to the 4th root of time' (txt l. 340-343)

Inputs (SHA-256):

- `/tmp/s23_bf82ft6g/img-000.png` 66916d6490f27cc9
- `/tmp/s23_bf82ft6g/img-001.png` 27e6787c44169f68
- `/tmp/s23s_uuaueb84/sl-000.jpg` 4e6fb9f32139c988
- `params/coutet2020_artix7_28nm.yaml` d8e72c9b237040ea
- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `scripts/digitise.py` e296f57175a7d344
- `scripts/s23_amplitude_28nm_v2.py` 19dfe37c3fedf48d
- `sources/bernstein2017_mr_mtol-28nm.pdf` 70e1783c64d9e2a5
- `sources/coutet2020_thesis.pdf` ef091cc98c42232a
- `sources/ebrahimi2020_tcad_representative-critical-paths.pdf` 0ac21903284d4071
- `sources/gehrer2015_reconfig_ro-puf-aging-zynq.pdf` 746ab6f7ca469799
- `sources/li2022_sensors_7series-aging.pdf` c446d5c76f90df92
- `sources/slimani2017_mr_artix7-ageing.pdf` 267b1956b2b6cb06
- `studies/S13_coutet_dynamic_stress/fig99_duty.csv` 32dd2fc9c1237020
- `studies/S15_element_model_v2/duty_factor.csv` c925c971c06a2565
- `studies/S16_interdataset_28nm/ratios.csv` 0dc64d06baa6db1f

Outputs: listed with SHA-256 in `study.json`.
