# S16: Drift amplitude of the 28 nm datasets against the Coutet model

| | |
|---|---|
| Study | S16 |
| Status | complete |
| Started (UTC) | 2026-10-27T10:43:15+00:00 |
| Finished (UTC) | 2026-10-27T10:43:15+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `49991e35d6` |
| Command | `s16_interdataset_28nm.py` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** At each dataset's own temperature, voltage and stress time, how far is the measured 28 nm RO drift from the Coutet 2020 model used in the paper, and how wide is the band of the in-range datasets?

## Method
The Coutet 2020 BTI model of the paper (Eq. 103, Tables 26-27: DC0_exp, DC1_exp; DC0_pow for the form
spread) is evaluated at each dataset's junction temperature, voltage and stress time. Measured values are
those printed in the text or tables (quotes in ratios.csv); unstated conditions are assumptions listed per
row. ratio = measured / model DC0_exp (DC0 is the largest stress in every source that separates stresses).
Coutet's own Fig. 99 static references (S13, 12,000 h) check the fit itself.

## Results
| dataset | quantity | Tj C | V | t h | measured % | model (same stress) % | ratio | in range |
|---|---|---|---|---|---|---|---|---|
| Slimani 2017 | largest stress (DC0, text) | 125 | 1.0 | 312 | 1.8 | 0.6875 | 2.618 | no |
| Slimani 2017 | largest stress (DC0, text) | 35 | 1.0 | 312 | 0.3 | 0.3231 | 0.928 | no |
| Li 2022 | largest stress (text) | 100 | 1.1 | 1000 | 1.8 | 0.8873 | 2.029 | yes |
| Li 2022 | largest stress (text) | 25 | 1.1 | 1000 | 0.9 | 0.4433 | 2.03 | no |
| Gehrer 2015 | median of all ROs and stress types (text) | 125 | 1.1 | 2880 | 1.0 | 1.392 | 0.718 | no |
| Gehrer 2015 | median of all ROs and stress types (text) | 85 | 1.0 | 2880 | 0.5 | 0.9221 | 0.542 | yes |
| Cook 2022 | Mid RO, short-circuit heating (Table 1) | 177.7 | 0.9523 | 840 | 5.1 | 1.1369 | 4.486 | no |
| Coutet 2020 (own data) | DC0 RO (Fig. 99, S13) | 90.0 | 1.1 | 12000.0 | 1.802 | 1.5769 | 1.143 | yes |
| Coutet 2020 (own data) | DC1 RO (Fig. 99, S13) | 90.0 | 1.1 | 12000.0 | 1.186 | 0.9292 | 1.276 | yes |
| Coutet 2020 (own data) | DC1 RO (Fig. 99, S13) | 115.0 | 1.1 | 12000.0 | 1.601 | 1.2927 | 1.239 | yes |
| Coutet 2020 (own data) | DC0 RO (Fig. 99, S13) | 90.0 | 1.3 | 12000.0 | 2.105 | 2.0171 | 1.044 | yes |
| Coutet 2020 (own data) | DC1 RO (Fig. 99, S13) | 90.0 | 1.3 | 12000.0 | 2.344 | 2.4287 | 0.965 | yes |
| Coutet 2020 (own data) | DC0 RO (Fig. 99, S13) | 115.0 | 1.3 | 12000.0 | 2.459 | 2.4211 | 1.016 | yes |
| Coutet 2020 (own data) | DC1 RO (Fig. 99, S13) | 115.0 | 1.3 | 12000.0 | 3.179 | 3.3787 | 0.941 | yes |
| Coutet 2020 (own data) | DC0 RO (Fig. 99, S13) | 90.0 | 1.5 | 12000.0 | 2.789 | 2.5802 | 1.081 | yes |
| Coutet 2020 (own data) | DC1 RO (Fig. 99, S13) | 90.0 | 1.5 | 12000.0 | 6.451 | 6.3482 | 1.016 | yes |
| Coutet 2020 (own data) | DC0 RO (Fig. 99, S13) | 115.0 | 1.5 | 12000.0 | 3.076 | 3.097 | 0.993 | yes |
| Coutet 2020 (own data) | DC1 RO (Fig. 99, S13) | 115.0 | 1.5 | 12000.0 | 8.977 | 8.8312 | 1.017 | yes |

| group | n | min | max | median |
|---|---|---|---|---|
| external, inside the model range (Tj 55-115 C, V 1.0-1.5 V) | 2 | 0.542 | 2.029 | 1.285 |
| external, all except Cook (incl. 25/35 C) | 6 | 0.542 | 2.618 | 1.478 |
| Coutet own Fig. 99 (fit self-check) | 11 | 0.941 | 1.276 | 1.017 |

## Findings
1. Inside the model range, the external datasets drift 0.54-2.03 times the Coutet DC0 model
   at their own conditions (median 1.28); with the 25/35 C points 0.54-2.62.
2. The fit reproduces Coutet's own 12,000 h static references to 0.94-1.28.
3. 3 of 6 external points lie above the model. The spread between laboratories is
   larger than the misfit of the model to its own data; S18 propagates it as an uncertainty of g, not as a
   correction (the sources differ in part, RO design and measurement protocol).
4. Cook 2022 (short-circuit heating, 177.7 C, 0.95 V) is 4.5 times the model: outside the model range and
   not BTI alone; it is reported, not used.

## Limitations
- Text values are rounded (0.3 %, 1.8 %, 'around 99 %'); the ratio inherits that rounding.
- Slimani: voltage and stress time not stated; Gehrer: medians over all stress types and recovery during the
  6-hourly cool-down; Li: part not named. Junction temperatures are taken equal to the stated stress
  temperature, which underestimates Tj (self-heating) and so overestimates the ratio slightly.

## Provenance

Sources:

- Slimani, Benkalaia, Naviner, Microelectron. Reliab. 76-77 (2017) 168-173
- Li et al., Sensors 22 (2022) 4439
- Gehrer, Leger, Sigl, ReConFig 2015
- Cook et al., ACM TRETS 15(4) (2022) 41
- Coutet 2020 thesis, Tables 26-27 (model), Fig. 99 via S13

Inputs (SHA-256):

- `params/coutet2020_artix7_28nm.yaml` d8e72c9b237040ea
- `scripts/s16_interdataset_28nm.py` 8c41d0beeac84ca5
- `sources/cook2022_trets_nonuniform-aging-short-circuits.pdf` c48750c33fef7592
- `sources/coutet2020_thesis.pdf` ef091cc98c42232a
- `sources/gehrer2015_reconfig_ro-puf-aging-zynq.pdf` 746ab6f7ca469799
- `sources/li2022_sensors_7series-aging.pdf` c446d5c76f90df92
- `sources/slimani2017_mr_artix7-ageing.pdf` 267b1956b2b6cb06
- `studies/S13_coutet_dynamic_stress/fig99_duty.csv` 32dd2fc9c1237020

Outputs: listed with SHA-256 in `study.json`.
