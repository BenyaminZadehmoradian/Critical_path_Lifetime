# S17: Lifetime horizon and temperature mission profiles

| | |
|---|---|
| Study | S17 |
| Status | complete |
| Started (UTC) | 2026-10-27T10:45:46+00:00 |
| Finished (UTC) | 2026-10-27T10:45:47+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `4928ba6118` |
| Command | `s17_horizon_profiles.py` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** How does the end-of-life drift and margin change if the 20 y / 100 degC assumption is replaced by the vendor lifetimes (AMD 10 y, Altera 11.4 y) or by the automotive mission profiles (AEC-Q100, ZVEI)?

## Method
g = delay drift of the DC0/DC1 envelope of the paper's models (28 nm Coutet, 1.05 V; 16 nm Sobas thesis, 0.876 V
from S14; 16 nm also ESREF 2025 long-window DC0 for the single-temperature profiles, its margins scaled to the thesis g used in S15). Multi-bin profiles:
equivalent-time superposition of the power law (module docstring). Hours per year 8760 (AMD WP517
convention). Margins = S15 median margins (v2 activity, v2 bound) times the ratio of g to the paper's
20 y / 100 degC value.

## Results
| device | profile | operating h | Tref C | model | g % | ratio | margin v2 activity % | margin v2 bound % | in range |
|---|---|---|---|---|---|---|---|---|---|
| 28 nm xc7a35t, 1.05 V | paper: 20 y at 100 degC | 175200 | 100.0 | DC0_exp | 3.3372 | 1.0 | 3.526 | 4.229 | yes |
| 28 nm xc7a35t, 1.05 V | AMD: 10 y at 100 degC | 87600 | 100.0 | DC0_exp | 2.7676 | 0.8293 | 2.924 | 3.507 | yes |
| 28 nm xc7a35t, 1.05 V | Altera: 11.4 y at 100 degC | 99864 | 100.0 | DC0_exp | 2.8671 | 0.8591 | 3.029 | 3.633 | yes |
| 28 nm xc7a35t, 1.05 V | AEC-Q100: 12,000 h at 87 degC (15 y) | 12000 | 87.0 | DC0_exp | 1.4694 | 0.4403 | 1.553 | 1.862 | yes |
| 28 nm xc7a35t, 1.05 V | ZVEI: binned profile (Table F1) | 9990 | 150.0 | DC0_exp | 1.6271 | 0.4876 | 1.719 | 2.062 | no (bins at 48, 150 C outside 55-115 C) |
| 16 nm xczu3eg, 0.876 V | paper: 20 y at 100 degC | 175200 | 100.0 | DC0_exp | 1.1489 | 1.0 | 0.996 | 2.138 | yes |
| 16 nm xczu3eg, 0.876 V | AMD: 10 y at 100 degC | 87600 | 100.0 | DC0_exp | 0.9637 | 0.8388 | 0.835 | 1.793 | yes |
| 16 nm xczu3eg, 0.876 V | Altera: 11.4 y at 100 degC | 99864 | 100.0 | DC0_exp | 0.9962 | 0.8671 | 0.864 | 1.854 | yes |
| 16 nm xczu3eg, 0.876 V | AEC-Q100: 12,000 h at 87 degC (15 y) | 12000 | 87.0 | DC0_exp | 0.4274 | 0.372 | 0.371 | 0.795 | yes |
| 16 nm xczu3eg, 0.876 V | ZVEI: binned profile (Table F1) | 9990 | 150.0 | DC0_exp | 0.8874 | 0.7724 | 0.769 | 1.651 | no (bins at 150 C outside 25-115 C) |
| 16 nm xczu3eg, 0.876 V | paper: 20 y at 100 degC [ESREF long-window DC0] | 175200 | 100.0 | ESREF2025_HT_long | 1.0133 | 1.0 | 0.878 | 1.886 | yes |
| 16 nm xczu3eg, 0.876 V | AMD: 10 y at 100 degC [ESREF long-window DC0] | 87600 | 100.0 | ESREF2025_HT_long | 0.8627 | 0.8514 | 0.748 | 1.605 | yes |
| 16 nm xczu3eg, 0.876 V | Altera: 11.4 y at 100 degC [ESREF long-window DC0] | 99864 | 100.0 | ESREF2025_HT_long | 0.8893 | 0.8776 | 0.771 | 1.655 | yes |
| 16 nm xczu3eg, 0.876 V | AEC-Q100: 12,000 h at 87 degC (15 y) [ESREF long-window DC0] | 12000 | 87.0 | ESREF2025_HT_long | 0.4248 | 0.4192 | 0.368 | 0.791 | yes |

## Findings
1. A 10-year horizon (AMD) reduces g to 0.83 (28 nm) and 0.84 (16 nm) of the 20-year value;
   11.4 years (Altera) to 0.86 / 0.87. The time exponent n ~ 0.25-0.26 makes the
   horizon a weak lever: halving the lifetime (20 to 10 y) removes 17 % (28 nm) of the drift.
2. The AEC-Q100 example profile (12,000 h at 87 degC) gives 0.44 (28 nm) and 0.37 (16 nm) of the
   paper's value: operating hours, not calendar years, set the drift.
3. The ZVEI binned profile gives 0.49 (28 nm) and 0.77 (16 nm); its 150 degC bin lies above the
   model range and above the junction limit of both parts (and 48 degC is below the 28 nm range), so this row
   is an extrapolation.
4. The 20 y / 100 degC assumption of the paper is therefore the conservative end of the stated horizons; the
   vendor horizons lower the margins by the factors above, uniformly for all designs.

## Limitations
- Equivalent-time superposition ignores recovery between bins and the temperature dependence of n.
- The AEC-Q100 and ZVEI profiles are examples in those documents ('for reference only'), not requirements.
- AMD WP517's excursion allowance (Table 1) does not list the -1I grade of the xczu3eg; it is not applied.

## Provenance

Sources:

- AMD WP517 v1.0 (2019-10-23)
- Altera AN 950 (2026-02-03)
- AEC-Q100 Rev J (2023-08-11), Appendix 7, Table A7.1
- ZVEI Robustness Validation Handbook, 3rd ed. 2015, Appendix F

Inputs (SHA-256):

- `params/coutet2020_artix7_28nm.yaml` d8e72c9b237040ea
- `params/sobas2023_zynqusp_16nm.yaml` bfc7437a05e49d20
- `scripts/s17_horizon_profiles.py` c9e22edb2757026e
- `sources/aec2023_q100-revj.pdf` 23de2b78511149e3
- `sources/altera-an950-2026.02.03_temperature-excursions.pdf` 2a032d35640c65c6
- `sources/amd-wp517-v1.0_excursion-temperatures.pdf` 6ed14a8bf96d8040
- `sources/zvei2015_robustness-validation-handbook.pdf` 46fb5944ac6e4f2d
- `studies/S15_element_model_v2/aggregate.csv` 6231718532c4e2ea

Outputs: listed with SHA-256 in `study.json`.
