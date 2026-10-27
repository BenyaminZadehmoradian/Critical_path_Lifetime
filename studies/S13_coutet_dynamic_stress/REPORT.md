# S13: 28 nm dynamic-stress data from the Coutet 2020 thesis (Figs. 99, 103, 105)

| | |
|---|---|
| Study | S13 |
| Status | complete |
| Started (UTC) | 2026-10-27T10:04:39+00:00 |
| Finished (UTC) | 2026-10-27T10:04:43+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `bca0e7a10a` (uncommitted changes in src/scripts/params) |
| Command | `s13_coutet_dynamic.py` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** What do Coutet's measured ring-oscillator data at 28 nm (Artix-7) give for the drift under duty-cycled and high-frequency stress relative to static stress, per edge and for the RO mean, and which of our dynamic-stress weight models (WP224 0.1, Sobas 1/3, Naouss 2026) do they support?

## Method
The three figures are the original raster images embedded in the thesis PDF (about 1040 x 730 px),
extracted with `pdfimages` without resampling. `scripts/digitise.py` calibrates each panel from the image:
the dotted horizontal gridlines are detected and fitted against the printed gridline values (largest RMS
residual of all panels: 0.128 in axis units, see `calibration.csv`); the x axis is fitted to the
centres of the printed time labels (the last label is excluded because the plotting tool moves it to fit
the panel). Each saturated pixel is assigned to the nearest legend colour (colours read from the legend
markers). The value at a time T is the median of the series' pixels within +-300 h (800 h if fewer
than 5 pixels); `q1`/`q3` give the spread of the marker pixels. Values marked "hidden" are covered by
later-drawn series (the curves overlap there; they are not missing data in the thesis).

Uncertainty of a reading: gridline fit residual plus marker spread; typically +-0.05 % (Figs. 99, 103) and
+-0.5 ps (Fig. 105). Each curve is the mean of 8-16 ROs on 2-4 DUTs (thesis captions); device spread is
not visible in these mean figures.

Conditions (thesis section 3.3.2): Artix-7 28 nm (thesis DUT XC7A15T per Coutet MR 2023), 9-stage buffer RO,
stress signal 25 Hz with duty 0-100 % (Figs. 99, 105) or 50 % duty at 25 Hz-800 MHz (Fig. 103); the nominal
core voltage of the part is 1.0 V, so 1.1 V is +10 %, 1.5 V is +50 %.

## Results at 12,000 h

RO mean frequency drift relative to the larger of DC0/DC1 (Fig. 99):

| quantity | condition | duty | drift % | ref % | ratio | note |
|---|---|---|---|---|---|---|
| fig99 RO mean | Tj 90 degC, 1.1 V, 25 Hz | 0.25 |  | 1.802 |  | not computed: a series is hidden under the others |
| fig99 RO mean | Tj 90 degC, 1.1 V, 25 Hz | 0.50 | 1.699 | 1.802 | 0.943 | RO drift / larger of DC0, DC1 |
| fig99 RO mean | Tj 90 degC, 1.1 V, 25 Hz | 0.75 | 1.528 | 1.802 | 0.848 | RO drift / larger of DC0, DC1 |
| fig99 RO mean | Tj 90 degC, 1.3 V, 25 Hz | 0.25 |  | 2.344 |  | not computed: a series is hidden under the others |
| fig99 RO mean | Tj 90 degC, 1.3 V, 25 Hz | 0.50 | 2.687 | 2.344 | 1.146 | RO drift / larger of DC0, DC1 |
| fig99 RO mean | Tj 90 degC, 1.3 V, 25 Hz | 0.75 | 2.55 | 2.344 | 1.088 | RO drift / larger of DC0, DC1 |
| fig99 RO mean | Tj 90 degC, 1.5 V, 25 Hz | 0.25 | 5.184 | 6.451 | 0.804 | RO drift / larger of DC0, DC1 |
| fig99 RO mean | Tj 90 degC, 1.5 V, 25 Hz | 0.50 | 5.629 | 6.451 | 0.873 | RO drift / larger of DC0, DC1 |
| fig99 RO mean | Tj 90 degC, 1.5 V, 25 Hz | 0.75 | 5.817 | 6.451 | 0.902 | RO drift / larger of DC0, DC1 |
| fig99 RO mean | Tj 115 degC, 1.1 V, 25 Hz | 0.25 |  |  |  | not computed: a series is hidden under the others |
| fig99 RO mean | Tj 115 degC, 1.1 V, 25 Hz | 0.50 | 2.219 |  |  | not computed: a series is hidden under the others |
| fig99 RO mean | Tj 115 degC, 1.1 V, 25 Hz | 0.75 | 1.979 |  |  | not computed: a series is hidden under the others |
| fig99 RO mean | Tj 115 degC, 1.3 V, 25 Hz | 0.25 | 2.836 | 3.179 | 0.892 | RO drift / larger of DC0, DC1 |
| fig99 RO mean | Tj 115 degC, 1.3 V, 25 Hz | 0.50 | 2.939 | 3.179 | 0.925 | RO drift / larger of DC0, DC1 |
| fig99 RO mean | Tj 115 degC, 1.3 V, 25 Hz | 0.75 | 2.974 | 3.179 | 0.936 | RO drift / larger of DC0, DC1 |
| fig99 RO mean | Tj 115 degC, 1.5 V, 25 Hz | 0.25 | 6.078 | 8.977 | 0.677 | RO drift / larger of DC0, DC1 |
| fig99 RO mean | Tj 115 degC, 1.5 V, 25 Hz | 0.50 | 6.953 | 8.977 | 0.775 | RO drift / larger of DC0, DC1 |
| fig99 RO mean | Tj 115 degC, 1.5 V, 25 Hz | 0.75 | 7.416 | 8.977 | 0.826 | RO drift / larger of DC0, DC1 |

Per-stage edge drift (Fig. 105, 115 degC):

| quantity | condition | duty | value ps | ref ps | ratio | note |
|---|---|---|---|---|---|---|
| fig105 worst edge | Tj 115 degC, 1.10 V, 25 Hz | 0.00 | 9.54 | 9.54 | 1.0 | rise 2.91 ps, fall 9.54 ps |
| fig105 mean edge | Tj 115 degC, 1.10 V, 25 Hz | 0.00 | 6.22 | 6.22 | 1.0 |  |
| fig105 edge asymmetry worst/mean | Tj 115 degC, 1.10 V, 25 Hz | 0.00 | 9.54 | 6.22 | 1.533 | kappa of this duty |
| fig105 worst edge | Tj 115 degC, 1.10 V, 25 Hz | 0.25 | 7.15 | 9.54 | 0.75 | rise 5.56 ps, fall 7.15 ps |
| fig105 mean edge | Tj 115 degC, 1.10 V, 25 Hz | 0.25 | 6.36 | 6.22 | 1.021 |  |
| fig105 edge asymmetry worst/mean | Tj 115 degC, 1.10 V, 25 Hz | 0.25 | 7.15 | 6.36 | 1.125 | kappa of this duty |
| fig105 worst edge | Tj 115 degC, 1.10 V, 25 Hz | 0.50 | 6.62 | 9.54 | 0.694 | rise 6.62 ps, fall 6.09 ps |
| fig105 mean edge | Tj 115 degC, 1.10 V, 25 Hz | 0.50 | 6.36 | 6.22 | 1.021 |  |
| fig105 edge asymmetry worst/mean | Tj 115 degC, 1.10 V, 25 Hz | 0.50 | 6.62 | 6.36 | 1.042 | kappa of this duty |
| fig105 worst edge | Tj 115 degC, 1.10 V, 25 Hz | 0.75 | 8.48 | 9.54 | 0.889 | rise 8.48 ps, fall 3.70 ps |
| fig105 mean edge | Tj 115 degC, 1.10 V, 25 Hz | 0.75 | 6.09 | 6.22 | 0.979 |  |
| fig105 edge asymmetry worst/mean | Tj 115 degC, 1.10 V, 25 Hz | 0.75 | 8.48 | 6.09 | 1.392 | kappa of this duty |
| fig105 worst edge | Tj 115 degC, 1.10 V, 25 Hz | 1.00 | 7.68 | 9.54 | 0.805 | rise 7.68 ps, fall 1.84 ps |
| fig105 mean edge | Tj 115 degC, 1.10 V, 25 Hz | 1.00 | 4.76 | 6.22 | 0.765 |  |
| fig105 edge asymmetry worst/mean | Tj 115 degC, 1.10 V, 25 Hz | 1.00 | 7.68 | 4.76 | 1.613 | kappa of this duty |
| fig105 worst edge | Tj 115 degC, 1.50 V, 25 Hz | 0.00 | 25.43 | 61.84 | 0.411 | rise -9.60 ps, fall 25.43 ps |
| fig105 mean edge | Tj 115 degC, 1.50 V, 25 Hz | 0.00 | 7.91 | 26.46 | 0.299 |  |
| fig105 edge asymmetry worst/mean | Tj 115 degC, 1.50 V, 25 Hz | 0.00 | 25.43 | 7.91 | 3.214 | kappa of this duty |
| fig105 worst edge | Tj 115 degC, 1.50 V, 25 Hz | 0.25 | 25.2 | 61.84 | 0.407 | rise 25.20 ps, fall 8.65 ps |
| fig105 mean edge | Tj 115 degC, 1.50 V, 25 Hz | 0.25 | 16.92 | 26.46 | 0.64 |  |
| fig105 edge asymmetry worst/mean | Tj 115 degC, 1.50 V, 25 Hz | 0.25 | 25.2 | 16.92 | 1.489 | kappa of this duty |
| fig105 worst edge | Tj 115 degC, 1.50 V, 25 Hz | 0.50 | 33.37 | 61.84 | 0.54 | rise 33.37 ps, fall 6.14 ps |
| fig105 mean edge | Tj 115 degC, 1.50 V, 25 Hz | 0.50 | 19.76 | 26.46 | 0.747 |  |
| fig105 edge asymmetry worst/mean | Tj 115 degC, 1.50 V, 25 Hz | 0.50 | 33.37 | 19.76 | 1.689 | kappa of this duty |
| fig105 worst edge | Tj 115 degC, 1.50 V, 25 Hz | 0.75 | 49.98 | 61.84 | 0.808 | rise 49.98 ps, fall -7.86 ps |
| fig105 mean edge | Tj 115 degC, 1.50 V, 25 Hz | 0.75 | 21.06 | 26.46 | 0.796 |  |
| fig105 edge asymmetry worst/mean | Tj 115 degC, 1.50 V, 25 Hz | 0.75 | 49.98 | 21.06 | 2.373 | kappa of this duty |
| fig105 worst edge | Tj 115 degC, 1.50 V, 25 Hz | 1.00 | 61.84 | 61.84 | 1.0 | rise 61.84 ps, fall -8.92 ps |
| fig105 mean edge | Tj 115 degC, 1.50 V, 25 Hz | 1.00 | 26.46 | 26.46 | 1.0 |  |
| fig105 edge asymmetry worst/mean | Tj 115 degC, 1.50 V, 25 Hz | 1.00 | 61.84 | 26.46 | 2.337 | kappa of this duty |

Stress frequency (Fig. 103, 1.5 V):

| quantity | condition | f | drift % | 25 Hz % | ratio | note |
|---|---|---|---|---|---|---|
| fig103 frequency | Tj -30 degC, 1.5 V, 50 % duty | 50e6 | 1.106 | 1.033 | 1.071 | RO drift / RO drift at 25 Hz |
| fig103 frequency | Tj -30 degC, 1.5 V, 50 % duty | 400e6 | 1.283 | 1.033 | 1.242 | RO drift / RO drift at 25 Hz |
| fig103 frequency | Tj -30 degC, 1.5 V, 50 % duty | 800e6 | 1.534 | 1.033 | 1.485 | RO drift / RO drift at 25 Hz |
| fig103 frequency | Tj 55 degC, 1.5 V, 50 % duty | 50e6 | 2.563 | 2.374 | 1.08 | RO drift / RO drift at 25 Hz |
| fig103 frequency | Tj 55 degC, 1.5 V, 50 % duty | 400e6 | 2.641 | 2.374 | 1.112 | RO drift / RO drift at 25 Hz |
| fig103 frequency | Tj 55 degC, 1.5 V, 50 % duty | 800e6 | 2.441 | 2.374 | 1.028 | RO drift / RO drift at 25 Hz |
| fig103 frequency | Tj 90 degC, 1.5 V, 50 % duty | 50e6 | 5.992 | 5.75 | 1.042 | RO drift / RO drift at 25 Hz |
| fig103 frequency | Tj 90 degC, 1.5 V, 50 % duty | 400e6 | 4.869 | 5.75 | 0.847 | RO drift / RO drift at 25 Hz |
| fig103 frequency | Tj 90 degC, 1.5 V, 50 % duty | 800e6 | 3.46 | 5.75 | 0.602 | RO drift / RO drift at 25 Hz |
| fig103 frequency | Tj 115 degC, 1.5 V, 50 % duty | 50e6 | 7.088 | 6.877 | 1.031 | RO drift / RO drift at 25 Hz |
| fig103 frequency | Tj 115 degC, 1.5 V, 50 % duty | 400e6 | 4.509 | 6.877 | 0.656 | RO drift / RO drift at 25 Hz |
| fig103 frequency | Tj 115 degC, 1.5 V, 50 % duty | 800e6 | 3.298 | 6.877 | 0.48 | RO drift / RO drift at 25 Hz |

## Findings
1. Near use conditions (1.1 V) the RO mean drift barely depends on the duty: at 90 degC the 50 % and 75 % duty ROs drift 0.94 and 0.85 times the larger static (DC0/DC1) drift (Fig. 99).
2. Per edge (Fig. 105, 1.1 V, 115 degC) the worst edge under 25/50/75 % duty drifts 0.75/0.69/0.89 of the worst DC edge (DC1: 0.81); the mean of the two edges drifts 1.02/1.02/0.98 of the DC mean.
3. What changes with the duty is the edge asymmetry (worst/mean, i.e. kappa): DC0 1.53, 25 % 1.12, 50 % 1.04, 75 % 1.39, DC1 1.61. The DC0 value reproduces the kappa = 1.56 of params/path_mapping_factors.yaml (same figure, independent reading).
4. Stress frequency (Fig. 103, 1.5 V): 50 MHz drifts 1.03-1.08 times the 25 Hz drift at -30..115 degC, i.e. no reduction; only 400-800 MHz reduce it at 90-115 degC (800 MHz: 0.60, 0.48), and at -30 degC high frequency increases it (HCI).
5. Consequence for the activity model: under switching stress the drift of a path element is close to the static drift; the reduction is in kappa, not in g. Relative to the static worst edge the 28 nm weight is about 0.69-0.89, far from WP224's 0.1 and from Sobas' 1/3 (16 nm). The weight model must act on kappa (study S15).

## Limitations
- Per-edge data (Fig. 105) exist only at 115 degC and at 1.1 / 1.5 V; Fig. 103 (frequency) only at 1.5 V.
  The 1.1 V rows are the closest to use conditions (+10 % over the 1.0 V nominal).
- The stress is a 25 Hz square wave on a 9-stage buffer RO; a design net toggles irregularly at MHz rates.
  Fig. 103 shows no reduction from 25 Hz to 50 MHz at any temperature, so the 25 Hz duty data are taken
  to represent the duty dependence at our toggle rates (5-16 MHz on the path nets of run 6).
- Curves are means over 8-16 ROs; device spread and the measurement read-out delay are not visible here.
- Where series overlap, the covered series cannot be read ("hidden"); no value is interpolated.
- DUT: XC7A15T (Coutet MR 2023), the same 28 nm process as our XC7A35T.

## Provenance

Sources:

- J. Coutet, PhD thesis, Univ. Bordeaux 2020 (tel-03352879): Fig. 99 p. 142, Fig. 103 p. 145, Fig. 105 p. 147 (printed page numbers), section 3.3.2
- This study's digitiser: scripts/digitise.py

Inputs (SHA-256):

- `scripts/digitise.py` e296f57175a7d344
- `scripts/s13_coutet_dynamic.py` b8e8ea4d9c41b3a2
- `sources/coutet2020_thesis.pdf` ef091cc98c42232a

Outputs: listed with SHA-256 in `study.json`.
