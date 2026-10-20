<!-- study: 20261019T090645Z_resources_res_zynqusp | code 6be4327 | manifest sha256 a799683f94a5 | status complete | analysis code 6be4327 -->
# Run 5: input-pin delay separated from routing

## Pin delay relative to A6 (LUT6 chains, identical fixed placements)
dnet: extra delay booked in the net into the LUT; dlut: extra delay booked in the LUT cell.

| part | corner | pin | net ns | LUT ns | dnet ns | dlut ns | total ns | booked as net |
|---|---|---|---|---|---|---|---|---|
| xczu2cg-sbva484-1-e | Fast | A1 | 0.102 | 0.093 | +0.024 | +0.072 | +0.096 | 0.25 |
| xczu2cg-sbva484-1-e | Fast | A2 | 0.093 | 0.077 | +0.015 | +0.056 | +0.071 | 0.21 |
| xczu2cg-sbva484-1-e | Fast | A3 | 0.086 | 0.061 | +0.007 | +0.040 | +0.047 | 0.15 |
| xczu2cg-sbva484-1-e | Fast | A4 | 0.061 | 0.052 | -0.018 | +0.031 | +0.013 | -1.37 |
| xczu2cg-sbva484-1-e | Fast | A5 | 0.082 | 0.034 | +0.004 | +0.013 | +0.016 | 0.22 |
| xczu2cg-sbva484-1-e | Fast | A6 | 0.079 | 0.021 | +0.000 | +0.000 | +0.000 | – |
| xczu2cg-sbva484-1-e | Slow | A1 | 0.173 | 0.177 | +0.035 | +0.138 | +0.173 | 0.20 |
| xczu2cg-sbva484-1-e | Slow | A2 | 0.160 | 0.149 | +0.022 | +0.110 | +0.132 | 0.17 |
| xczu2cg-sbva484-1-e | Slow | A3 | 0.150 | 0.115 | +0.012 | +0.076 | +0.088 | 0.14 |
| xczu2cg-sbva484-1-e | Slow | A4 | 0.106 | 0.099 | -0.032 | +0.060 | +0.028 | -1.14 |
| xczu2cg-sbva484-1-e | Slow | A5 | 0.143 | 0.063 | +0.005 | +0.024 | +0.029 | 0.17 |
| xczu2cg-sbva484-1-e | Slow | A6 | 0.138 | 0.039 | +0.000 | +0.000 | +0.000 | – |
| xczu2cg-sbva484-1-e | SlowMin | A1 | 0.100 | 0.115 | +0.018 | +0.088 | +0.105 | 0.17 |
| xczu2cg-sbva484-1-e | SlowMin | A2 | 0.091 | 0.100 | +0.009 | +0.073 | +0.081 | 0.10 |
| xczu2cg-sbva484-1-e | SlowMin | A3 | 0.090 | 0.081 | +0.007 | +0.054 | +0.061 | 0.12 |
| xczu2cg-sbva484-1-e | SlowMin | A4 | 0.065 | 0.070 | -0.017 | +0.043 | +0.025 | -0.68 |
| xczu2cg-sbva484-1-e | SlowMin | A5 | 0.083 | 0.044 | +0.001 | +0.016 | +0.017 | 0.03 |
| xczu2cg-sbva484-1-e | SlowMin | A6 | 0.082 | 0.028 | +0.000 | +0.000 | +0.000 | – |
| xczu7ev-ffvc1156-2-e | Fast | A1 | 0.091 | 0.093 | +0.015 | +0.072 | +0.087 | 0.17 |
| xczu7ev-ffvc1156-2-e | Fast | A2 | 0.089 | 0.077 | +0.013 | +0.056 | +0.068 | 0.18 |
| xczu7ev-ffvc1156-2-e | Fast | A3 | 0.075 | 0.061 | -0.001 | +0.040 | +0.039 | -0.03 |
| xczu7ev-ffvc1156-2-e | Fast | A4 | 0.056 | 0.053 | -0.020 | +0.032 | +0.012 | -1.71 |
| xczu7ev-ffvc1156-2-e | Fast | A5 | 0.076 | 0.033 | +0.000 | +0.012 | +0.013 | 0.03 |
| xczu7ev-ffvc1156-2-e | Fast | A6 | 0.076 | 0.021 | +0.000 | +0.000 | +0.000 | – |
| xczu7ev-ffvc1156-2-e | Slow | A1 | 0.133 | 0.148 | +0.019 | +0.113 | +0.131 | 0.14 |
| xczu7ev-ffvc1156-2-e | Slow | A2 | 0.130 | 0.124 | +0.016 | +0.088 | +0.104 | 0.15 |
| xczu7ev-ffvc1156-2-e | Slow | A3 | 0.113 | 0.098 | -0.002 | +0.063 | +0.061 | -0.03 |
| xczu7ev-ffvc1156-2-e | Slow | A4 | 0.082 | 0.090 | -0.032 | +0.054 | +0.022 | -1.45 |
| xczu7ev-ffvc1156-2-e | Slow | A5 | 0.115 | 0.050 | +0.001 | +0.015 | +0.016 | 0.05 |
| xczu7ev-ffvc1156-2-e | Slow | A6 | 0.115 | 0.035 | +0.000 | +0.000 | +0.000 | – |
| xczu7ev-ffvc1156-2-e | SlowMin | A1 | 0.084 | 0.094 | +0.010 | +0.072 | +0.082 | 0.13 |
| xczu7ev-ffvc1156-2-e | SlowMin | A2 | 0.082 | 0.082 | +0.008 | +0.060 | +0.068 | 0.12 |
| xczu7ev-ffvc1156-2-e | SlowMin | A3 | 0.072 | 0.066 | -0.002 | +0.044 | +0.042 | -0.04 |
| xczu7ev-ffvc1156-2-e | SlowMin | A4 | 0.055 | 0.057 | -0.019 | +0.035 | +0.016 | -1.18 |
| xczu7ev-ffvc1156-2-e | SlowMin | A5 | 0.073 | 0.035 | -0.001 | +0.013 | +0.012 | -0.12 |
| xczu7ev-ffvc1156-2-e | SlowMin | A6 | 0.074 | 0.022 | +0.000 | +0.000 | +0.000 | – |

Sobas 2023, Table 3.3 (p.118), ZU3EG, relative to A6: A1 90 ps, A2 77 ps, A3 55 ps, A4 48 ps, A5 17 ps.
- xczu2cg-sbva484-1-e Fast: this run A1 96, A2 70, A3 47, A4 13, A5 16 ps; correlation with Table 3.3 0.92.
- xczu2cg-sbva484-1-e Slow: this run A1 173, A2 132, A3 88, A4 28, A5 29 ps; correlation with Table 3.3 0.93.
- xczu2cg-sbva484-1-e SlowMin: this run A1 105, A2 81, A3 61, A4 25, A5 17 ps; correlation with Table 3.3 0.96.
- xczu7ev-ffvc1156-2-e Fast: this run A1 87, A2 68, A3 39, A4 12, A5 13 ps; correlation with Table 3.3 0.92.
- xczu7ev-ffvc1156-2-e Slow: this run A1 131, A2 104, A3 61, A4 22, A5 16 ps; correlation with Table 3.3 0.94.
- xczu7ev-ffvc1156-2-e SlowMin: this run A1 82, A2 68, A3 42, A4 16, A5 12 ps; correlation with Table 3.3 0.95.

## Oscillator chains: net share before and after the pin correction
| part | corner | style | locked pin | placement | pins used | LUT ns | net ns | f_RO | f_RO corrected |
|---|---|---|---|---|---|---|---|---|---|
| xczu2cg-sbva484-1-e | Fast | dual | - | column | A1×3 A2×4 | 0.090 | 0.118 | 0.567 | 0.478 |
| xczu2cg-sbva484-1-e | Fast | dual | - | free | A1×3 A2×4 | 0.090 | 0.100 | 0.527 | 0.429 |
| xczu2cg-sbva484-1-e | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.091 | 0.135 | 0.597 | 0.514 |
| xczu2cg-sbva484-1-e | Fast | lut1 | - | column | A4×2 A5×3 A6×2 | 0.035 | 0.043 | 0.553 | 0.598 |
| xczu2cg-sbva484-1-e | Fast | lut1 | - | free | A5×2 A6×5 | 0.025 | 0.039 | 0.612 | 0.596 |
| xczu2cg-sbva484-1-e | Fast | lut1 | - | one_per_slice | A4×6 A6×1 | 0.048 | 0.068 | 0.589 | 0.722 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A1 | column | A1×7 | 0.093 | 0.090 | 0.493 | 0.364 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A1 | free | A1×7 | 0.093 | 0.052 | 0.361 | 0.198 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.094 | 0.114 | 0.548 | 0.434 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A2 | column | A2×7 | 0.076 | 0.082 | 0.517 | 0.423 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A2 | free | A2×7 | 0.076 | 0.047 | 0.380 | 0.260 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.077 | 0.105 | 0.577 | 0.496 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A3 | column | A3×7 | 0.060 | 0.077 | 0.560 | 0.509 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A3 | free | A3×7 | 0.061 | 0.050 | 0.454 | 0.391 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.061 | 0.094 | 0.607 | 0.562 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A4 | column | A4×7 | 0.052 | 0.057 | 0.524 | 0.688 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A4 | free | A4×7 | 0.052 | 0.048 | 0.476 | 0.656 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.052 | 0.064 | 0.552 | 0.706 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A5 | column | A5×7 | 0.033 | 0.069 | 0.676 | 0.642 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A5 | free | A5×7 | 0.033 | 0.049 | 0.593 | 0.550 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.034 | 0.095 | 0.736 | 0.709 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A6 | column | A6×7 | 0.021 | 0.063 | 0.750 | 0.750 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A6 | free | A6×7 | 0.021 | 0.043 | 0.671 | 0.671 |
| xczu2cg-sbva484-1-e | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.021 | 0.094 | 0.818 | 0.818 |
| xczu2cg-sbva484-1-e | Slow | dual | - | column | A1×3 A2×4 | 0.171 | 0.191 | 0.529 | 0.452 |
| xczu2cg-sbva484-1-e | Slow | dual | - | free | A1×3 A2×4 | 0.170 | 0.159 | 0.483 | 0.399 |
| xczu2cg-sbva484-1-e | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.171 | 0.221 | 0.563 | 0.492 |
| xczu2cg-sbva484-1-e | Slow | lut1 | - | column | A4×2 A5×3 A6×2 | 0.066 | 0.074 | 0.527 | 0.578 |
| xczu2cg-sbva484-1-e | Slow | lut1 | - | free | A5×2 A6×5 | 0.046 | 0.066 | 0.588 | 0.575 |
| xczu2cg-sbva484-1-e | Slow | lut1 | - | one_per_slice | A4×6 A6×1 | 0.091 | 0.119 | 0.565 | 0.696 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A1 | column | A1×7 | 0.176 | 0.153 | 0.465 | 0.358 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A1 | free | A1×7 | 0.177 | 0.086 | 0.328 | 0.194 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.179 | 0.193 | 0.519 | 0.425 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A2 | column | A2×7 | 0.148 | 0.142 | 0.489 | 0.413 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A2 | free | A2×7 | 0.149 | 0.077 | 0.342 | 0.245 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.150 | 0.178 | 0.543 | 0.476 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A3 | column | A3×7 | 0.115 | 0.135 | 0.541 | 0.492 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A3 | free | A3×7 | 0.115 | 0.085 | 0.425 | 0.363 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.116 | 0.165 | 0.588 | 0.544 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A4 | column | A4×7 | 0.099 | 0.101 | 0.504 | 0.665 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A4 | free | A4×7 | 0.099 | 0.080 | 0.448 | 0.627 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.100 | 0.111 | 0.526 | 0.678 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A5 | column | A5×7 | 0.063 | 0.121 | 0.660 | 0.634 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A5 | free | A5×7 | 0.063 | 0.083 | 0.567 | 0.534 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.064 | 0.164 | 0.719 | 0.698 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A6 | column | A6×7 | 0.039 | 0.109 | 0.738 | 0.738 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A6 | free | A6×7 | 0.039 | 0.074 | 0.655 | 0.655 |
| xczu2cg-sbva484-1-e | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.040 | 0.167 | 0.807 | 0.807 |
| xczu2cg-sbva484-1-e | SlowMin | dual | - | column | A1×3 A2×4 | 0.107 | 0.113 | 0.514 | 0.457 |
| xczu2cg-sbva484-1-e | SlowMin | dual | - | free | A1×3 A2×4 | 0.106 | 0.097 | 0.478 | 0.417 |
| xczu2cg-sbva484-1-e | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.106 | 0.130 | 0.551 | 0.499 |
| xczu2cg-sbva484-1-e | SlowMin | lut1 | - | column | A4×2 A5×3 A6×2 | 0.046 | 0.048 | 0.511 | 0.561 |
| xczu2cg-sbva484-1-e | SlowMin | lut1 | - | free | A5×2 A6×5 | 0.032 | 0.043 | 0.574 | 0.572 |
| xczu2cg-sbva484-1-e | SlowMin | lut1 | - | one_per_slice | A4×6 A6×1 | 0.065 | 0.072 | 0.526 | 0.634 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A1 | column | A1×7 | 0.114 | 0.092 | 0.447 | 0.361 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A1 | free | A1×7 | 0.114 | 0.057 | 0.332 | 0.230 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.116 | 0.108 | 0.482 | 0.403 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A2 | column | A2×7 | 0.100 | 0.082 | 0.451 | 0.404 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A2 | free | A2×7 | 0.100 | 0.052 | 0.343 | 0.288 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.101 | 0.100 | 0.498 | 0.455 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A3 | column | A3×7 | 0.081 | 0.082 | 0.505 | 0.461 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A3 | free | A3×7 | 0.080 | 0.055 | 0.406 | 0.353 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.082 | 0.097 | 0.542 | 0.502 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A4 | column | A4×7 | 0.070 | 0.063 | 0.474 | 0.604 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A4 | free | A4×7 | 0.069 | 0.051 | 0.424 | 0.568 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.071 | 0.068 | 0.489 | 0.613 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A5 | column | A5×7 | 0.043 | 0.072 | 0.626 | 0.621 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A5 | free | A5×7 | 0.043 | 0.053 | 0.550 | 0.544 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.044 | 0.094 | 0.681 | 0.677 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A6 | column | A6×7 | 0.027 | 0.067 | 0.712 | 0.712 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A6 | free | A6×7 | 0.027 | 0.048 | 0.638 | 0.638 |
| xczu2cg-sbva484-1-e | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.028 | 0.098 | 0.778 | 0.778 |
| xczu7ev-ffvc1156-2-e | Fast | dual | - | column | A1×3 A2×4 | 0.090 | 0.111 | 0.552 | 0.485 |
| xczu7ev-ffvc1156-2-e | Fast | dual | - | free | A1×3 A2×4 | 0.091 | 0.091 | 0.500 | 0.425 |
| xczu7ev-ffvc1156-2-e | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.091 | 0.127 | 0.583 | 0.521 |
| xczu7ev-ffvc1156-2-e | Fast | lut1 | - | column | A4×2 A5×3 A6×2 | 0.036 | 0.043 | 0.545 | 0.616 |
| xczu7ev-ffvc1156-2-e | Fast | lut1 | - | free | A5×1 A6×6 | 0.023 | 0.041 | 0.642 | 0.641 |
| xczu7ev-ffvc1156-2-e | Fast | lut1 | - | one_per_slice | A4×5 A6×2 | 0.044 | 0.064 | 0.594 | 0.726 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A1 | column | A1×7 | 0.092 | 0.079 | 0.462 | 0.374 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A1 | free | A1×7 | 0.092 | 0.053 | 0.366 | 0.263 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.093 | 0.103 | 0.526 | 0.449 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A2 | column | A2×7 | 0.076 | 0.076 | 0.500 | 0.418 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A2 | free | A2×7 | 0.076 | 0.048 | 0.387 | 0.287 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.077 | 0.101 | 0.567 | 0.496 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A3 | column | A3×7 | 0.061 | 0.060 | 0.496 | 0.506 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A3 | free | A3×7 | 0.061 | 0.047 | 0.439 | 0.450 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.061 | 0.090 | 0.596 | 0.604 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A4 | column | A4×7 | 0.052 | 0.052 | 0.499 | 0.690 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A4 | free | A4×7 | 0.053 | 0.054 | 0.507 | 0.694 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.053 | 0.060 | 0.531 | 0.707 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A5 | column | A5×7 | 0.034 | 0.064 | 0.654 | 0.650 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A5 | free | A5×7 | 0.034 | 0.041 | 0.551 | 0.546 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.033 | 0.089 | 0.730 | 0.727 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A6 | column | A6×7 | 0.021 | 0.067 | 0.759 | 0.759 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A6 | free | A6×7 | 0.021 | 0.045 | 0.675 | 0.675 |
| xczu7ev-ffvc1156-2-e | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.021 | 0.085 | 0.802 | 0.802 |
| xczu7ev-ffvc1156-2-e | Slow | dual | - | column | A1×3 A2×4 | 0.139 | 0.151 | 0.520 | 0.462 |
| xczu7ev-ffvc1156-2-e | Slow | dual | - | free | A1×3 A2×4 | 0.140 | 0.122 | 0.466 | 0.401 |
| xczu7ev-ffvc1156-2-e | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.140 | 0.175 | 0.555 | 0.501 |
| xczu7ev-ffvc1156-2-e | Slow | lut1 | - | column | A4×2 A5×3 A6×2 | 0.057 | 0.061 | 0.514 | 0.589 |
| xczu7ev-ffvc1156-2-e | Slow | lut1 | - | free | A5×1 A6×6 | 0.037 | 0.059 | 0.614 | 0.613 |
| xczu7ev-ffvc1156-2-e | Slow | lut1 | - | one_per_slice | A4×5 A6×2 | 0.074 | 0.095 | 0.562 | 0.697 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A1 | column | A1×7 | 0.147 | 0.115 | 0.440 | 0.369 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A1 | free | A1×7 | 0.147 | 0.074 | 0.335 | 0.251 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.149 | 0.151 | 0.503 | 0.441 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A2 | column | A2×7 | 0.123 | 0.111 | 0.474 | 0.407 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A2 | free | A2×7 | 0.123 | 0.068 | 0.357 | 0.275 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.124 | 0.150 | 0.547 | 0.490 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A3 | column | A3×7 | 0.098 | 0.088 | 0.474 | 0.485 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A3 | free | A3×7 | 0.098 | 0.068 | 0.411 | 0.423 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.098 | 0.137 | 0.583 | 0.591 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A4 | column | A4×7 | 0.089 | 0.077 | 0.463 | 0.657 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A4 | free | A4×7 | 0.090 | 0.079 | 0.469 | 0.659 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.090 | 0.088 | 0.494 | 0.675 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A5 | column | A5×7 | 0.050 | 0.097 | 0.658 | 0.652 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A5 | free | A5×7 | 0.050 | 0.059 | 0.541 | 0.533 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.050 | 0.134 | 0.728 | 0.724 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A6 | column | A6×7 | 0.036 | 0.099 | 0.736 | 0.736 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A6 | free | A6×7 | 0.036 | 0.065 | 0.645 | 0.645 |
| xczu7ev-ffvc1156-2-e | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.035 | 0.130 | 0.788 | 0.788 |
| xczu7ev-ffvc1156-2-e | SlowMin | dual | - | column | A1×3 A2×4 | 0.086 | 0.104 | 0.549 | 0.501 |
| xczu7ev-ffvc1156-2-e | SlowMin | dual | - | free | A1×3 A2×4 | 0.086 | 0.088 | 0.507 | 0.455 |
| xczu7ev-ffvc1156-2-e | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.086 | 0.118 | 0.579 | 0.535 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut1 | - | column | A4×2 A5×3 A6×2 | 0.038 | 0.041 | 0.520 | 0.596 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut1 | - | free | A5×1 A6×6 | 0.024 | 0.040 | 0.628 | 0.631 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut1 | - | one_per_slice | A4×5 A6×2 | 0.047 | 0.062 | 0.568 | 0.692 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A1 | column | A1×7 | 0.094 | 0.075 | 0.444 | 0.382 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A1 | free | A1×7 | 0.094 | 0.049 | 0.344 | 0.271 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.094 | 0.094 | 0.500 | 0.445 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A2 | column | A2×7 | 0.081 | 0.074 | 0.475 | 0.423 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A2 | free | A2×7 | 0.081 | 0.046 | 0.362 | 0.298 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.082 | 0.090 | 0.524 | 0.478 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A3 | column | A3×7 | 0.066 | 0.059 | 0.475 | 0.489 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A3 | free | A3×7 | 0.066 | 0.046 | 0.413 | 0.429 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.066 | 0.085 | 0.563 | 0.575 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A4 | column | A4×7 | 0.057 | 0.052 | 0.477 | 0.649 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A4 | free | A4×7 | 0.057 | 0.054 | 0.486 | 0.657 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.057 | 0.058 | 0.504 | 0.669 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A5 | column | A5×7 | 0.035 | 0.062 | 0.638 | 0.652 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A5 | free | A5×7 | 0.035 | 0.040 | 0.530 | 0.548 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.035 | 0.083 | 0.703 | 0.715 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A6 | column | A6×7 | 0.022 | 0.068 | 0.752 | 0.752 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A6 | free | A6×7 | 0.022 | 0.044 | 0.663 | 0.663 |
| xczu7ev-ffvc1156-2-e | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.022 | 0.080 | 0.785 | 0.785 |

## Designs: median of the 50 worst paths (DSP/BRAM paths excluded)
| design | part | corner | paths | with CARRY | f_path | f_path corrected | corrected, LUT-only paths | LUT input pins on these paths |
|---|---|---|---|---|---|---|---|---|
| aes | xczu2cg-sbva484-1-e | Fast | 50 | 0 | 0.841 | 0.825 | 0.825 | A1×51 A2×77 A3×33 A4×74 A5×83 A6×28 |
| aes | xczu2cg-sbva484-1-e | Slow | 50 | 0 | 0.753 | 0.738 | 0.738 | A1×95 A2×85 A3×32 A4×77 A5×111 A6×12 |
| aes | xczu7ev-ffvc1156-2-e | Fast | 50 | 0 | 0.809 | 0.806 | 0.806 | A1×52 A2×104 A3×78 A4×42 A5×36 A6×41 |
| aes | xczu7ev-ffvc1156-2-e | Slow | 50 | 0 | 0.819 | 0.820 | 0.820 | A1×26 A2×93 A3×102 A4×46 A5×44 A6×47 |
| biriscv | xczu2cg-sbva484-1-e | Fast | 50 | 50 | 0.745 | 0.719 | nan | A1×68 A2×214 A3×42 A4×90 A5×245 A6×116 |
| biriscv | xczu2cg-sbva484-1-e | Slow | 50 | 50 | 0.728 | 0.708 | nan | A1×68 A2×227 A3×60 A4×101 A5×233 A6×86 |
| biriscv | xczu7ev-ffvc1156-2-e | Fast | 50 | 50 | 0.762 | 0.766 | nan | A1×57 A2×142 A3×172 A4×176 A5×144 A6×86 |
| biriscv | xczu7ev-ffvc1156-2-e | Slow | 50 | 50 | 0.748 | 0.745 | nan | A1×124 A2×94 A3×137 A4×155 A5×194 A6×109 |
| blake2s | xczu2cg-sbva484-1-e | Fast | 50 | 50 | 0.637 | 0.623 | nan | A1×75 A2×65 A3×49 A4×55 A5×239 A6×99 |
| blake2s | xczu2cg-sbva484-1-e | Slow | 50 | 50 | 0.649 | 0.649 | nan | A1×63 A2×43 A3×72 A4×101 A5×219 A6×90 |
| blake2s | xczu7ev-ffvc1156-2-e | Fast | 50 | 50 | 0.658 | 0.653 | nan | A1×66 A2×97 A3×31 A4×61 A5×138 A6×187 |
| blake2s | xczu7ev-ffvc1156-2-e | Slow | 50 | 50 | 0.663 | 0.665 | nan | A1×93 A2×65 A3×25 A4×105 A5×135 A6×167 |
| chacha | xczu2cg-sbva484-1-e | Fast | 50 | 50 | 0.616 | 0.599 | nan | A1×97 A2×10 A3×54 A4×16 A5×78 A6×145 |
| chacha | xczu2cg-sbva484-1-e | Slow | 50 | 50 | 0.620 | 0.607 | nan | A1×96 A2×10 A3×55 A4×16 A5×80 A6×143 |
| chacha | xczu7ev-ffvc1156-2-e | Fast | 50 | 50 | 0.616 | 0.616 | nan | A1×39 A2×46 A3×88 A4×35 A5×113 A6×73 |
| chacha | xczu7ev-ffvc1156-2-e | Slow | 50 | 50 | 0.644 | 0.643 | nan | A1×38 A2×43 A3×87 A4×38 A5×117 A6×72 |
| fpu_add | xczu2cg-sbva484-1-e | Fast | 50 | 22 | 0.713 | 0.659 | 0.661 | A1×76 A2×22 A3×8 A4×30 A5×30 A6×18 |
| fpu_add | xczu2cg-sbva484-1-e | Slow | 50 | 29 | 0.627 | 0.617 | 0.657 | A1×55 A2×29 A3×8 A4×8 A5×55 A6×8 |
| fpu_add | xczu7ev-ffvc1156-2-e | Fast | 50 | 0 | 0.687 | 0.656 | 0.656 | A1×100 A2×50 A3×50 A4×6 A5×44 |
| fpu_add | xczu7ev-ffvc1156-2-e | Slow | 50 | 0 | 0.675 | 0.650 | 0.650 | A1×100 A2×50 A3×50 A4×6 A5×44 |
| neorv32 | xczu2cg-sbva484-1-e | Fast | 50 | 14 | 0.731 | 0.736 | 0.736 | A1×34 A2×17 A3×10 A4×93 A5×61 A6×44 |
| neorv32 | xczu2cg-sbva484-1-e | Slow | 50 | 12 | 0.716 | 0.724 | 0.724 | A1×29 A2×21 A3×15 A4×86 A5×53 A6×45 |
| neorv32 | xczu7ev-ffvc1156-2-e | Fast | 50 | 0 | 0.693 | 0.658 | 0.658 | A1×92 A2×86 A3×9 A5×93 A6×20 |
| neorv32 | xczu7ev-ffvc1156-2-e | Slow | 50 | 0 | 0.710 | 0.690 | 0.690 | A1×50 A2×94 A3×51 A5×97 A6×8 |
| picorv32 | xczu2cg-sbva484-1-e | Fast | 50 | 6 | 0.760 | 0.734 | 0.736 | A1×75 A2×3 A3×19 A4×20 A5×7 A6×55 |
| picorv32 | xczu2cg-sbva484-1-e | Slow | 50 | 6 | 0.747 | 0.727 | 0.727 | A1×74 A2×4 A3×21 A4×22 A5×7 A6×57 |
| picorv32 | xczu7ev-ffvc1156-2-e | Fast | 50 | 5 | 0.712 | 0.716 | 0.717 | A1×21 A2×17 A3×84 A4×27 A5×84 A6×12 |
| picorv32 | xczu7ev-ffvc1156-2-e | Slow | 50 | 5 | 0.707 | 0.708 | 0.715 | A1×23 A2×17 A3×76 A4×30 A5×71 A6×16 |
| serv | xczu2cg-sbva484-1-e | Fast | 50 | 0 | 0.749 | 0.771 | 0.771 | A1×20 A2×19 A3×21 A4×54 A5×52 A6×43 |
| serv | xczu2cg-sbva484-1-e | Slow | 50 | 0 | 0.749 | 0.768 | 0.768 | A1×39 A2×17 A3×24 A4×39 A5×55 A6×30 |
| serv | xczu7ev-ffvc1156-2-e | Fast | 50 | 0 | 0.722 | 0.693 | 0.693 | A1×61 A2×59 A3×4 A4×19 A5×43 A6×3 |
| serv | xczu7ev-ffvc1156-2-e | Slow | 50 | 0 | 0.732 | 0.710 | 0.710 | A1×27 A2×93 A3×2 A4×18 A5×44 A6×1 |
| sha256 | xczu2cg-sbva484-1-e | Fast | 50 | 50 | 0.632 | 0.619 | nan | A1×100 A2×46 A3×39 A4×107 A5×130 A6×79 |
| sha256 | xczu2cg-sbva484-1-e | Slow | 50 | 50 | 0.611 | 0.599 | nan | A1×94 A2×53 A3×43 A4×109 A5×110 A6×82 |
| sha256 | xczu7ev-ffvc1156-2-e | Fast | 50 | 50 | 0.666 | 0.666 | nan | A1×30 A2×63 A3×59 A4×86 A5×188 A6×75 |
| sha256 | xczu7ev-ffvc1156-2-e | Slow | 50 | 50 | 0.658 | 0.669 | nan | A1×23 A2×65 A3×64 A4×95 A5×165 A6×89 |
| sha512 | xczu2cg-sbva484-1-e | Fast | 50 | 50 | 0.641 | 0.620 | nan | A1×27 A2×148 A3×34 A4×39 A5×128 A6×212 |
| sha512 | xczu2cg-sbva484-1-e | Slow | 50 | 50 | 0.615 | 0.602 | nan | A1×9 A2×195 A3×11 A4×37 A5×140 A6×190 |
| sha512 | xczu7ev-ffvc1156-2-e | Fast | 50 | 50 | 0.670 | 0.676 | nan | A1×26 A2×33 A3×20 A4×108 A5×262 A6×128 |
| sha512 | xczu7ev-ffvc1156-2-e | Slow | 50 | 50 | 0.660 | 0.676 | nan | A1×52 A2×12 A3×16 A4×148 A5×205 A6×146 |
| xgmii_tx | xczu2cg-sbva484-1-e | Fast | 50 | 0 | 0.802 | 0.787 | 0.787 | A1×55 A2×22 A3×22 A4×23 A5×48 A6×20 |
| xgmii_tx | xczu2cg-sbva484-1-e | Slow | 50 | 0 | 0.783 | 0.769 | 0.769 | A1×51 A2×26 A3×26 A4×26 A5×49 A6×16 |
| xgmii_tx | xczu7ev-ffvc1156-2-e | Fast | 50 | 0 | 0.858 | 0.859 | 0.859 | A1×24 A2×30 A3×28 A4×16 A5×44 A6×26 |
| xgmii_tx | xczu7ev-ffvc1156-2-e | Slow | 50 | 0 | 0.890 | 0.884 | 0.884 | A1×17 A2×19 A3×19 A4×6 A5×26 A6×27 |

## Composition factor, before and after the pin correction
r ∈ [0.4737, 0.6667]; dense placements (column, one_per_slice, free); f_path over the design medians.

| part | corner | oscillator chain | f_RO | f_path | ρ | f_RO corrected | f_path corrected | ρ corrected |
|---|---|---|---|---|---|---|---|---|
| xczu2cg-sbva484-1-e | Slow | all styles | 0.328–0.807 | 0.611–0.783 | 0.710–1.179 | 0.194–0.807 | 0.599–0.769 | 0.663–1.190 |
| xczu2cg-sbva484-1-e | Slow | dual (Coutet packing) | 0.483–0.563 | 0.611–0.783 | 0.788–0.980 | 0.399–0.492 | 0.599–0.769 | 0.753–0.957 |
| xczu2cg-sbva484-1-e | Slow | lut1 | 0.527–0.588 | 0.611–0.783 | 0.814–0.990 | 0.575–0.696 | 0.599–0.769 | 0.854–1.080 |
| xczu2cg-sbva484-1-e | Fast | all styles | 0.361–0.818 | 0.616–0.841 | 0.688–1.186 | 0.198–0.818 | 0.599–0.825 | 0.632–1.202 |
| xczu2cg-sbva484-1-e | Fast | dual (Coutet packing) | 0.527–0.597 | 0.616–0.841 | 0.771–0.992 | 0.429–0.514 | 0.599–0.825 | 0.731–0.966 |
| xczu2cg-sbva484-1-e | Fast | lut1 | 0.553–0.612 | 0.616–0.841 | 0.786–0.998 | 0.596–0.722 | 0.599–0.825 | 0.824–1.104 |
| xczu7ev-ffvc1156-2-e | Slow | all styles | 0.335–0.788 | 0.644–0.890 | 0.645–1.130 | 0.251–0.788 | 0.643–0.884 | 0.616–1.130 |
| xczu7ev-ffvc1156-2-e | Slow | dual (Coutet packing) | 0.466–0.555 | 0.644–0.890 | 0.704–0.964 | 0.401–0.501 | 0.643–0.884 | 0.678–0.943 |
| xczu7ev-ffvc1156-2-e | Slow | lut1 | 0.514–0.614 | 0.644–0.890 | 0.729–0.987 | 0.589–0.697 | 0.643–0.884 | 0.775–1.045 |
| xczu7ev-ffvc1156-2-e | Fast | all styles | 0.366–0.802 | 0.616–0.858 | 0.680–1.169 | 0.263–0.802 | 0.616–0.859 | 0.636–1.169 |
| xczu7ev-ffvc1156-2-e | Fast | dual (Coutet packing) | 0.500–0.583 | 0.616–0.858 | 0.744–0.986 | 0.425–0.521 | 0.616–0.859 | 0.706–0.961 |
| xczu7ev-ffvc1156-2-e | Fast | lut1 | 0.545–0.642 | 0.616–0.858 | 0.769–1.021 | 0.616–0.726 | 0.616–0.859 | 0.811–1.093 |

## LUT arc delay by slice output (finding A5)
All LUT arcs on the reported design paths; 'slow' = booked above 2 x the smallest LUT arc of the part/corner.
If the slow class is the output mux, xMUX rows have slow share near 1 and direct rows near 0.

| part | corner | LUT output | arcs | median ns | min ns | max ns | slow share |
|---|---|---|---|---|---|---|---|
| xczu2cg-sbva484-1-e | Fast | direct | 2718 | 0.034 | 0.021 | 0.096 | 0.484 |
| xczu2cg-sbva484-1-e | Fast | intrasite | 80 | 0.067 | 0.045 | 0.112 | 1.000 |
| xczu2cg-sbva484-1-e | Fast | xMUX | 5278 | 0.053 | 0.021 | 0.112 | 0.561 |
| xczu2cg-sbva484-1-e | Slow | direct | 2605 | 0.098 | 0.038 | 0.182 | 0.564 |
| xczu2cg-sbva484-1-e | Slow | intrasite | 86 | 0.085 | 0.080 | 0.205 | 1.000 |
| xczu2cg-sbva484-1-e | Slow | xMUX | 5442 | 0.100 | 0.038 | 0.205 | 0.577 |
| xczu7ev-ffvc1156-2-e | Fast | direct | 2742 | 0.053 | 0.021 | 0.096 | 0.580 |
| xczu7ev-ffvc1156-2-e | Fast | intrasite | 40 | 0.067 | 0.045 | 0.107 | 1.000 |
| xczu7ev-ffvc1156-2-e | Fast | xMUX | 5270 | 0.053 | 0.021 | 0.112 | 0.610 |
| xczu7ev-ffvc1156-2-e | Slow | direct | 2754 | 0.090 | 0.035 | 0.152 | 0.613 |
| xczu7ev-ffvc1156-2-e | Slow | intrasite | 31 | 0.099 | 0.065 | 0.158 | 0.677 |
| xczu7ev-ffvc1156-2-e | Slow | xMUX | 5199 | 0.089 | 0.035 | 0.167 | 0.596 |

## LUT arc delay by input -> output edge (finding A5, edge dependence of the booking)
If the slow class is an edge-dependent arc, its share differs strongly between the four edge pairs.

| part | corner | input -> output edge | arcs | median ns | slow share |
|---|---|---|---|---|---|
| xczu2cg-sbva484-1-e | Fast | f->f | 488 | 0.034 | 0.459 |
| xczu2cg-sbva484-1-e | Fast | f->r | 719 | 0.060 | 0.655 |
| xczu2cg-sbva484-1-e | Fast | r->f | 535 | 0.034 | 0.450 |
| xczu2cg-sbva484-1-e | Fast | r->r | 6334 | 0.052 | 0.540 |
| xczu2cg-sbva484-1-e | Slow | f->f | 528 | 0.066 | 0.462 |
| xczu2cg-sbva484-1-e | Slow | f->r | 705 | 0.142 | 0.722 |
| xczu2cg-sbva484-1-e | Slow | r->f | 491 | 0.064 | 0.487 |
| xczu2cg-sbva484-1-e | Slow | r->r | 6409 | 0.100 | 0.578 |
| xczu7ev-ffvc1156-2-e | Fast | f->f | 475 | 0.061 | 0.874 |
| xczu7ev-ffvc1156-2-e | Fast | f->r | 874 | 0.061 | 0.630 |
| xczu7ev-ffvc1156-2-e | Fast | r->f | 548 | 0.052 | 0.586 |
| xczu7ev-ffvc1156-2-e | Fast | r->r | 6155 | 0.052 | 0.578 |
| xczu7ev-ffvc1156-2-e | Slow | f->f | 575 | 0.099 | 0.831 |
| xczu7ev-ffvc1156-2-e | Slow | f->r | 873 | 0.099 | 0.624 |
| xczu7ev-ffvc1156-2-e | Slow | r->f | 496 | 0.088 | 0.579 |
| xczu7ev-ffvc1156-2-e | Slow | r->r | 6040 | 0.089 | 0.579 |

## Routing-node fit of fan-out-1 nets (Sobas Eq. 3.12, non-negative least squares)

- xczu2cg-sbva484-1-e SlowMin: 147 nets, RMS residual 0.7 ps; INT_INT_SDQ_61_INT_OUT 51 ps, BOUNCE_W_2_FT 33 ps, IMUX 30 ps, INODE_W_3_FT 30 ps, BOUNCE_W_0_FT 28 ps, NN2_W_ 27 ps, BOUNCE_W_15_FT 27 ps, INT_NODE_SDQ_85_INT_OUT 26 ps, INT_NODE_SDQ_51_INT_OUT 25 ps, WW1_W_ 25 ps, INT_NODE_IMUX_62_INT_OUT 25 ps, NN1_W_ 22 ps, BYPASS 20 ps, INT_NODE_IMUX_57_INT_OUT 15 ps, pin_A1 14 ps, INT_NODE_IMUX_47_INT_OUT 14 ps
- xczu2cg-sbva484-1-e Slow: 147 nets, RMS residual 1.0 ps; INT_INT_SDQ_61_INT_OUT 105 ps, NN2_W_ 73 ps, WW1_W_ 59 ps, BOUNCE_W_0_FT 59 ps, BOUNCE_W_2_FT 58 ps, INODE_W_3_FT 57 ps, NN1_W_ 52 ps, BOUNCE_W_15_FT 51 ps, INT_NODE_SDQ_85_INT_OUT 51 ps, INT_NODE_IMUX_62_INT_OUT 50 ps, BYPASS 47 ps, INT_NODE_SDQ_51_INT_OUT 42 ps, IMUX 40 ps, pin_A1 22 ps, INT_NODE_IMUX_57_INT_OUT 20 ps, INODE_W_9_FT 19 ps
- xczu7ev-ffvc1156-2-e SlowMin: 147 nets, RMS residual 0.6 ps; INT_NODE_IMUX_6_INT_OUT 66 ps, INT_INT_SDQ_5_INT_OUT 49 ps, SS2_E_ 32 ps, BOUNCE_E_2_FT 29 ps, IMUX 25 ps, INT_NODE_IMUX_29_INT_OUT 24 ps, BYPASS 23 ps, BOUNCE_E_15_FT 23 ps, SS1_E_ 22 ps, BOUNCE_E_0_FT 21 ps, NN1_E_ 20 ps, INT_NODE_SDQ_39_INT_OUT 18 ps, NN2_E_ 14 ps, INODE_E_9_FT 11 ps, pin_A1 10 ps, INT_NODE_SDQ_37_INT_OUT 10 ps
- xczu7ev-ffvc1156-2-e Slow: 147 nets, RMS residual 0.9 ps; INT_NODE_IMUX_6_INT_OUT 94 ps, INT_INT_SDQ_5_INT_OUT 82 ps, SS2_E_ 52 ps, BOUNCE_E_2_FT 47 ps, NN2_E_ 45 ps, BYPASS 44 ps, INT_NODE_IMUX_29_INT_OUT 43 ps, BOUNCE_E_15_FT 41 ps, SS1_E_ 41 ps, NN1_E_ 40 ps, IMUX 36 ps, BOUNCE_E_0_FT 34 ps, pin_A1 15 ps, INODE_E_9_FT 11 ps, INODE_E_1_FT 10 ps, INODE_E_58_FT 9 ps
