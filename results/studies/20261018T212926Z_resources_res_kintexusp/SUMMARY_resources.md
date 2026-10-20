<!-- study: 20261018T212926Z_resources_res_kintexusp | code dfa4fe8 | manifest sha256 9c6c73b49cf6 | status complete | analysis code dfa4fe8 -->
# Run 5: input-pin delay separated from routing

## Pin delay relative to A6 (LUT6 chains, identical fixed placements)
dnet: extra delay booked in the net into the LUT; dlut: extra delay booked in the LUT cell.

| part | corner | pin | net ns | LUT ns | dnet ns | dlut ns | total ns | booked as net |
|---|---|---|---|---|---|---|---|---|
| xcku3p-ffva676-1-e | Fast | A1 | 0.102 | 0.093 | +0.024 | +0.072 | +0.097 | 0.25 |
| xcku3p-ffva676-1-e | Fast | A2 | 0.093 | 0.077 | +0.015 | +0.056 | +0.071 | 0.21 |
| xcku3p-ffva676-1-e | Fast | A3 | 0.086 | 0.061 | +0.008 | +0.040 | +0.048 | 0.17 |
| xcku3p-ffva676-1-e | Fast | A4 | 0.061 | 0.052 | -0.018 | +0.031 | +0.013 | -1.33 |
| xcku3p-ffva676-1-e | Fast | A5 | 0.082 | 0.034 | +0.004 | +0.013 | +0.016 | 0.23 |
| xcku3p-ffva676-1-e | Fast | A6 | 0.078 | 0.021 | +0.000 | +0.000 | +0.000 | – |
| xcku3p-ffva676-1-e | Slow | A1 | 0.175 | 0.177 | +0.037 | +0.138 | +0.175 | 0.21 |
| xcku3p-ffva676-1-e | Slow | A2 | 0.160 | 0.149 | +0.022 | +0.110 | +0.132 | 0.17 |
| xcku3p-ffva676-1-e | Slow | A3 | 0.151 | 0.115 | +0.013 | +0.076 | +0.089 | 0.15 |
| xcku3p-ffva676-1-e | Slow | A4 | 0.106 | 0.099 | -0.032 | +0.060 | +0.028 | -1.13 |
| xcku3p-ffva676-1-e | Slow | A5 | 0.143 | 0.063 | +0.005 | +0.024 | +0.029 | 0.17 |
| xcku3p-ffva676-1-e | Slow | A6 | 0.138 | 0.039 | +0.000 | +0.000 | +0.000 | – |
| xcku3p-ffva676-1-e | SlowMin | A1 | 0.100 | 0.115 | +0.018 | +0.088 | +0.106 | 0.17 |
| xcku3p-ffva676-1-e | SlowMin | A2 | 0.091 | 0.100 | +0.009 | +0.073 | +0.081 | 0.11 |
| xcku3p-ffva676-1-e | SlowMin | A3 | 0.089 | 0.081 | +0.007 | +0.054 | +0.061 | 0.12 |
| xcku3p-ffva676-1-e | SlowMin | A4 | 0.065 | 0.070 | -0.017 | +0.043 | +0.026 | -0.67 |
| xcku3p-ffva676-1-e | SlowMin | A5 | 0.083 | 0.044 | +0.001 | +0.016 | +0.017 | 0.04 |
| xcku3p-ffva676-1-e | SlowMin | A6 | 0.082 | 0.028 | +0.000 | +0.000 | +0.000 | – |
| xcku5p-ffvb676-1-e | Fast | A1 | 0.102 | 0.093 | +0.023 | +0.072 | +0.096 | 0.24 |
| xcku5p-ffvb676-1-e | Fast | A2 | 0.093 | 0.077 | +0.014 | +0.056 | +0.070 | 0.20 |
| xcku5p-ffvb676-1-e | Fast | A3 | 0.086 | 0.061 | +0.007 | +0.040 | +0.047 | 0.15 |
| xcku5p-ffvb676-1-e | Fast | A4 | 0.061 | 0.052 | -0.019 | +0.031 | +0.012 | -1.49 |
| xcku5p-ffvb676-1-e | Fast | A5 | 0.082 | 0.034 | +0.003 | +0.013 | +0.016 | 0.19 |
| xcku5p-ffvb676-1-e | Fast | A6 | 0.079 | 0.021 | +0.000 | +0.000 | +0.000 | – |
| xcku5p-ffvb676-1-e | Slow | A1 | 0.175 | 0.177 | +0.035 | +0.138 | +0.173 | 0.20 |
| xcku5p-ffvb676-1-e | Slow | A2 | 0.160 | 0.149 | +0.020 | +0.110 | +0.130 | 0.15 |
| xcku5p-ffvb676-1-e | Slow | A3 | 0.151 | 0.115 | +0.011 | +0.076 | +0.087 | 0.13 |
| xcku5p-ffvb676-1-e | Slow | A4 | 0.106 | 0.099 | -0.034 | +0.060 | +0.026 | -1.28 |
| xcku5p-ffvb676-1-e | Slow | A5 | 0.143 | 0.063 | +0.003 | +0.024 | +0.027 | 0.12 |
| xcku5p-ffvb676-1-e | Slow | A6 | 0.140 | 0.039 | +0.000 | +0.000 | +0.000 | – |
| xcku5p-ffvb676-1-e | SlowMin | A1 | 0.100 | 0.115 | +0.018 | +0.088 | +0.105 | 0.17 |
| xcku5p-ffvb676-1-e | SlowMin | A2 | 0.091 | 0.100 | +0.008 | +0.073 | +0.081 | 0.10 |
| xcku5p-ffvb676-1-e | SlowMin | A3 | 0.089 | 0.081 | +0.006 | +0.054 | +0.060 | 0.10 |
| xcku5p-ffvb676-1-e | SlowMin | A4 | 0.065 | 0.070 | -0.018 | +0.043 | +0.025 | -0.72 |
| xcku5p-ffvb676-1-e | SlowMin | A5 | 0.083 | 0.044 | +0.000 | +0.016 | +0.016 | 0.00 |
| xcku5p-ffvb676-1-e | SlowMin | A6 | 0.083 | 0.028 | +0.000 | +0.000 | +0.000 | – |

Sobas 2023, Table 3.3 (p.118), ZU3EG, relative to A6: A1 90 ps, A2 77 ps, A3 55 ps, A4 48 ps, A5 17 ps.

## Oscillator chains: net share before and after the pin correction
| part | corner | style | locked pin | placement | pins used | LUT ns | net ns | f_RO | f_RO corrected |
|---|---|---|---|---|---|---|---|---|---|
| xcku3p-ffva676-1-e | Fast | dual | - | column | A1×3 A2×4 | 0.090 | 0.118 | 0.567 | 0.476 |
| xcku3p-ffva676-1-e | Fast | dual | - | free | A1×3 A2×4 | 0.090 | 0.100 | 0.527 | 0.427 |
| xcku3p-ffva676-1-e | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.091 | 0.135 | 0.597 | 0.513 |
| xcku3p-ffva676-1-e | Fast | lut1 | - | column | A4×2 A5×3 A6×2 | 0.035 | 0.043 | 0.553 | 0.596 |
| xcku3p-ffva676-1-e | Fast | lut1 | - | free | A6×7 | 0.021 | 0.055 | 0.723 | 0.723 |
| xcku3p-ffva676-1-e | Fast | lut1 | - | one_per_slice | A4×6 A6×1 | 0.048 | 0.068 | 0.589 | 0.720 |
| xcku3p-ffva676-1-e | Fast | lut6 | A1 | column | A1×7 | 0.093 | 0.091 | 0.495 | 0.363 |
| xcku3p-ffva676-1-e | Fast | lut6 | A1 | free | A1×7 | 0.092 | 0.053 | 0.365 | 0.199 |
| xcku3p-ffva676-1-e | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.094 | 0.114 | 0.548 | 0.432 |
| xcku3p-ffva676-1-e | Fast | lut6 | A2 | column | A2×7 | 0.076 | 0.082 | 0.517 | 0.421 |
| xcku3p-ffva676-1-e | Fast | lut6 | A2 | free | A2×7 | 0.076 | 0.045 | 0.369 | 0.244 |
| xcku3p-ffva676-1-e | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.077 | 0.105 | 0.577 | 0.494 |
| xcku3p-ffva676-1-e | Fast | lut6 | A3 | column | A3×7 | 0.060 | 0.078 | 0.565 | 0.508 |
| xcku3p-ffva676-1-e | Fast | lut6 | A3 | free | A3×7 | 0.060 | 0.047 | 0.435 | 0.361 |
| xcku3p-ffva676-1-e | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.061 | 0.094 | 0.606 | 0.555 |
| xcku3p-ffva676-1-e | Fast | lut6 | A4 | column | A4×7 | 0.052 | 0.057 | 0.524 | 0.686 |
| xcku3p-ffva676-1-e | Fast | lut6 | A4 | free | A4×7 | 0.052 | 0.050 | 0.488 | 0.661 |
| xcku3p-ffva676-1-e | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.052 | 0.064 | 0.552 | 0.704 |
| xcku3p-ffva676-1-e | Fast | lut6 | A5 | column | A5×7 | 0.033 | 0.069 | 0.676 | 0.639 |
| xcku3p-ffva676-1-e | Fast | lut6 | A5 | free | A5×7 | 0.033 | 0.049 | 0.595 | 0.549 |
| xcku3p-ffva676-1-e | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.034 | 0.095 | 0.736 | 0.707 |
| xcku3p-ffva676-1-e | Fast | lut6 | A6 | column | A6×7 | 0.021 | 0.063 | 0.749 | 0.749 |
| xcku3p-ffva676-1-e | Fast | lut6 | A6 | free | A6×7 | 0.021 | 0.041 | 0.663 | 0.663 |
| xcku3p-ffva676-1-e | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.021 | 0.094 | 0.817 | 0.817 |
| xcku3p-ffva676-1-e | Slow | dual | - | column | A1×3 A2×4 | 0.171 | 0.191 | 0.528 | 0.450 |
| xcku3p-ffva676-1-e | Slow | dual | - | free | A1×3 A2×4 | 0.170 | 0.159 | 0.483 | 0.397 |
| xcku3p-ffva676-1-e | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.171 | 0.221 | 0.563 | 0.490 |
| xcku3p-ffva676-1-e | Slow | lut1 | - | column | A4×2 A5×3 A6×2 | 0.066 | 0.074 | 0.528 | 0.577 |
| xcku3p-ffva676-1-e | Slow | lut1 | - | free | A6×7 | 0.038 | 0.095 | 0.712 | 0.712 |
| xcku3p-ffva676-1-e | Slow | lut1 | - | one_per_slice | A4×6 A6×1 | 0.091 | 0.119 | 0.565 | 0.695 |
| xcku3p-ffva676-1-e | Slow | lut6 | A1 | column | A1×7 | 0.176 | 0.156 | 0.471 | 0.359 |
| xcku3p-ffva676-1-e | Slow | lut6 | A1 | free | A1×7 | 0.176 | 0.088 | 0.333 | 0.193 |
| xcku3p-ffva676-1-e | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.179 | 0.193 | 0.519 | 0.420 |
| xcku3p-ffva676-1-e | Slow | lut6 | A2 | column | A2×7 | 0.148 | 0.141 | 0.488 | 0.412 |
| xcku3p-ffva676-1-e | Slow | lut6 | A2 | free | A2×7 | 0.148 | 0.073 | 0.331 | 0.232 |
| xcku3p-ffva676-1-e | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.150 | 0.178 | 0.543 | 0.476 |
| xcku3p-ffva676-1-e | Slow | lut6 | A3 | column | A3×7 | 0.115 | 0.137 | 0.544 | 0.492 |
| xcku3p-ffva676-1-e | Slow | lut6 | A3 | free | A3×7 | 0.114 | 0.081 | 0.414 | 0.348 |
| xcku3p-ffva676-1-e | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.116 | 0.165 | 0.587 | 0.541 |
| xcku3p-ffva676-1-e | Slow | lut6 | A4 | column | A4×7 | 0.099 | 0.101 | 0.505 | 0.664 |
| xcku3p-ffva676-1-e | Slow | lut6 | A4 | free | A4×7 | 0.099 | 0.085 | 0.462 | 0.635 |
| xcku3p-ffva676-1-e | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.100 | 0.111 | 0.526 | 0.677 |
| xcku3p-ffva676-1-e | Slow | lut6 | A5 | column | A5×7 | 0.063 | 0.122 | 0.660 | 0.633 |
| xcku3p-ffva676-1-e | Slow | lut6 | A5 | free | A5×7 | 0.063 | 0.082 | 0.567 | 0.532 |
| xcku3p-ffva676-1-e | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.064 | 0.164 | 0.719 | 0.697 |
| xcku3p-ffva676-1-e | Slow | lut6 | A6 | column | A6×7 | 0.039 | 0.109 | 0.738 | 0.738 |
| xcku3p-ffva676-1-e | Slow | lut6 | A6 | free | A6×7 | 0.039 | 0.071 | 0.646 | 0.646 |
| xcku3p-ffva676-1-e | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.040 | 0.167 | 0.806 | 0.806 |
| xcku3p-ffva676-1-e | SlowMin | dual | - | column | A1×3 A2×4 | 0.107 | 0.112 | 0.513 | 0.455 |
| xcku3p-ffva676-1-e | SlowMin | dual | - | free | A1×3 A2×4 | 0.106 | 0.097 | 0.478 | 0.416 |
| xcku3p-ffva676-1-e | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.106 | 0.130 | 0.551 | 0.497 |
| xcku3p-ffva676-1-e | SlowMin | lut1 | - | column | A4×2 A5×3 A6×2 | 0.046 | 0.048 | 0.510 | 0.558 |
| xcku3p-ffva676-1-e | SlowMin | lut1 | - | free | A6×7 | 0.027 | 0.055 | 0.669 | 0.669 |
| xcku3p-ffva676-1-e | SlowMin | lut1 | - | one_per_slice | A4×6 A6×1 | 0.065 | 0.072 | 0.526 | 0.633 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A1 | column | A1×7 | 0.114 | 0.093 | 0.449 | 0.360 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A1 | free | A1×7 | 0.114 | 0.057 | 0.332 | 0.226 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.116 | 0.108 | 0.482 | 0.401 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A2 | column | A2×7 | 0.100 | 0.082 | 0.450 | 0.402 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A2 | free | A2×7 | 0.100 | 0.048 | 0.323 | 0.265 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.101 | 0.100 | 0.498 | 0.455 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A3 | column | A3×7 | 0.081 | 0.081 | 0.503 | 0.459 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A3 | free | A3×7 | 0.080 | 0.051 | 0.388 | 0.335 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.082 | 0.097 | 0.542 | 0.503 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A4 | column | A4×7 | 0.070 | 0.062 | 0.472 | 0.602 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A4 | free | A4×7 | 0.070 | 0.053 | 0.433 | 0.573 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.071 | 0.068 | 0.489 | 0.613 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A5 | column | A5×7 | 0.043 | 0.072 | 0.625 | 0.619 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A5 | free | A5×7 | 0.043 | 0.051 | 0.540 | 0.532 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.044 | 0.094 | 0.681 | 0.676 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A6 | column | A6×7 | 0.027 | 0.067 | 0.711 | 0.711 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A6 | free | A6×7 | 0.027 | 0.045 | 0.623 | 0.623 |
| xcku3p-ffva676-1-e | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.028 | 0.098 | 0.777 | 0.777 |
| xcku5p-ffvb676-1-e | Fast | dual | - | column | A1×3 A2×4 | 0.090 | 0.118 | 0.567 | 0.480 |
| xcku5p-ffvb676-1-e | Fast | dual | - | free | A1×3 A2×4 | 0.090 | 0.101 | 0.528 | 0.434 |
| xcku5p-ffvb676-1-e | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.091 | 0.135 | 0.597 | 0.517 |
| xcku5p-ffvb676-1-e | Fast | lut1 | - | column | A4×2 A5×3 A6×2 | 0.035 | 0.043 | 0.553 | 0.604 |
| xcku5p-ffvb676-1-e | Fast | lut1 | - | free | A6×7 | 0.021 | 0.038 | 0.642 | 0.642 |
| xcku5p-ffvb676-1-e | Fast | lut1 | - | one_per_slice | A4×6 A6×1 | 0.048 | 0.068 | 0.589 | 0.726 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A1 | column | A1×7 | 0.093 | 0.091 | 0.495 | 0.368 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A1 | free | A1×7 | 0.092 | 0.051 | 0.355 | 0.192 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.094 | 0.114 | 0.548 | 0.436 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A2 | column | A2×7 | 0.076 | 0.082 | 0.517 | 0.427 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A2 | free | A2×7 | 0.076 | 0.045 | 0.369 | 0.251 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.077 | 0.105 | 0.577 | 0.499 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A3 | column | A3×7 | 0.060 | 0.078 | 0.565 | 0.514 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A3 | free | A3×7 | 0.060 | 0.047 | 0.435 | 0.369 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.061 | 0.094 | 0.606 | 0.561 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A4 | column | A4×7 | 0.052 | 0.057 | 0.524 | 0.694 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A4 | free | A4×7 | 0.052 | 0.050 | 0.488 | 0.669 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.052 | 0.064 | 0.552 | 0.712 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A5 | column | A5×7 | 0.033 | 0.069 | 0.676 | 0.647 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A5 | free | A5×7 | 0.033 | 0.041 | 0.552 | 0.512 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.034 | 0.095 | 0.736 | 0.714 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A6 | column | A6×7 | 0.021 | 0.064 | 0.754 | 0.754 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A6 | free | A6×7 | 0.021 | 0.045 | 0.683 | 0.683 |
| xcku5p-ffvb676-1-e | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.021 | 0.094 | 0.817 | 0.817 |
| xcku5p-ffvb676-1-e | Slow | dual | - | column | A1×3 A2×4 | 0.171 | 0.191 | 0.528 | 0.455 |
| xcku5p-ffvb676-1-e | Slow | dual | - | free | A1×3 A2×4 | 0.170 | 0.159 | 0.484 | 0.404 |
| xcku5p-ffvb676-1-e | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.171 | 0.221 | 0.563 | 0.495 |
| xcku5p-ffvb676-1-e | Slow | lut1 | - | column | A4×2 A5×3 A6×2 | 0.066 | 0.074 | 0.528 | 0.587 |
| xcku5p-ffvb676-1-e | Slow | lut1 | - | free | A6×7 | 0.039 | 0.064 | 0.623 | 0.623 |
| xcku5p-ffvb676-1-e | Slow | lut1 | - | one_per_slice | A4×6 A6×1 | 0.091 | 0.119 | 0.565 | 0.703 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A1 | column | A1×7 | 0.176 | 0.156 | 0.471 | 0.365 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A1 | free | A1×7 | 0.177 | 0.083 | 0.319 | 0.184 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.179 | 0.193 | 0.519 | 0.425 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A2 | column | A2×7 | 0.148 | 0.141 | 0.488 | 0.419 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A2 | free | A2×7 | 0.148 | 0.073 | 0.331 | 0.241 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.150 | 0.178 | 0.543 | 0.481 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A3 | column | A3×7 | 0.115 | 0.137 | 0.544 | 0.499 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A3 | free | A3×7 | 0.114 | 0.081 | 0.414 | 0.357 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.116 | 0.165 | 0.587 | 0.548 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A4 | column | A4×7 | 0.099 | 0.101 | 0.505 | 0.674 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A4 | free | A4×7 | 0.099 | 0.086 | 0.464 | 0.647 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.100 | 0.111 | 0.526 | 0.686 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A5 | column | A5×7 | 0.063 | 0.122 | 0.660 | 0.643 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A5 | free | A5×7 | 0.063 | 0.069 | 0.522 | 0.498 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.064 | 0.164 | 0.719 | 0.706 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A6 | column | A6×7 | 0.039 | 0.113 | 0.745 | 0.745 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A6 | free | A6×7 | 0.039 | 0.078 | 0.668 | 0.668 |
| xcku5p-ffvb676-1-e | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.040 | 0.167 | 0.806 | 0.806 |
| xcku5p-ffvb676-1-e | SlowMin | dual | - | column | A1×3 A2×4 | 0.107 | 0.112 | 0.513 | 0.458 |
| xcku5p-ffvb676-1-e | SlowMin | dual | - | free | A1×3 A2×4 | 0.106 | 0.100 | 0.484 | 0.426 |
| xcku5p-ffvb676-1-e | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.106 | 0.130 | 0.551 | 0.501 |
| xcku5p-ffvb676-1-e | SlowMin | lut1 | - | column | A4×2 A5×3 A6×2 | 0.046 | 0.048 | 0.510 | 0.564 |
| xcku5p-ffvb676-1-e | SlowMin | lut1 | - | free | A6×7 | 0.027 | 0.042 | 0.609 | 0.609 |
| xcku5p-ffvb676-1-e | SlowMin | lut1 | - | one_per_slice | A4×6 A6×1 | 0.065 | 0.072 | 0.526 | 0.638 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A1 | column | A1×7 | 0.114 | 0.093 | 0.449 | 0.364 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A1 | free | A1×7 | 0.115 | 0.055 | 0.322 | 0.219 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.116 | 0.108 | 0.482 | 0.404 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A2 | column | A2×7 | 0.100 | 0.082 | 0.450 | 0.406 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A2 | free | A2×7 | 0.100 | 0.048 | 0.323 | 0.270 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.101 | 0.100 | 0.498 | 0.458 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A3 | column | A3×7 | 0.081 | 0.081 | 0.503 | 0.464 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A3 | free | A3×7 | 0.080 | 0.051 | 0.388 | 0.340 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.082 | 0.097 | 0.542 | 0.507 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A4 | column | A4×7 | 0.070 | 0.062 | 0.472 | 0.607 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A4 | free | A4×7 | 0.070 | 0.053 | 0.433 | 0.579 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.071 | 0.068 | 0.489 | 0.618 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A5 | column | A5×7 | 0.043 | 0.072 | 0.625 | 0.625 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A5 | free | A5×7 | 0.043 | 0.044 | 0.506 | 0.506 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.044 | 0.094 | 0.681 | 0.681 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A6 | column | A6×7 | 0.027 | 0.068 | 0.715 | 0.715 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A6 | free | A6×7 | 0.027 | 0.048 | 0.639 | 0.639 |
| xcku5p-ffvb676-1-e | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.028 | 0.098 | 0.777 | 0.777 |

## Designs: median of the 50 worst paths (DSP/BRAM paths excluded)
| design | part | corner | paths | with CARRY | f_path | f_path corrected | corrected, LUT-only paths | LUT input pins on these paths |
|---|---|---|---|---|---|---|---|---|
| aes | xcku3p-ffva676-1-e | Fast | 50 | 0 | 0.800 | 0.781 | 0.781 | A1×86 A2×95 A3×46 A4×64 A5×101 A6×35 |
| aes | xcku3p-ffva676-1-e | Slow | 50 | 0 | 0.787 | 0.785 | 0.785 | A1×79 A2×86 A3×33 A4×105 A5×79 A6×54 |
| aes | xcku5p-ffvb676-1-e | Fast | 50 | 0 | 0.800 | 0.783 | 0.783 | A1×86 A2×95 A3×46 A4×64 A5×101 A6×35 |
| aes | xcku5p-ffvb676-1-e | Slow | 50 | 0 | 0.787 | 0.787 | 0.787 | A1×79 A2×86 A3×33 A4×105 A5×79 A6×54 |
| biriscv | xcku3p-ffva676-1-e | Fast | 50 | 50 | 0.744 | 0.735 | nan | A1×109 A2×145 A3×112 A4×230 A5×94 A6×64 |
| biriscv | xcku3p-ffva676-1-e | Slow | 50 | 50 | 0.733 | 0.727 | nan | A1×86 A2×112 A3×165 A4×230 A5×105 A6×71 |
| biriscv | xcku5p-ffvb676-1-e | Fast | 50 | 50 | 0.744 | 0.737 | nan | A1×109 A2×145 A3×112 A4×230 A5×94 A6×64 |
| biriscv | xcku5p-ffvb676-1-e | Slow | 50 | 50 | 0.733 | 0.730 | nan | A1×86 A2×112 A3×165 A4×230 A5×105 A6×71 |
| blake2s | xcku3p-ffva676-1-e | Fast | 50 | 50 | 0.640 | 0.640 | nan | A1×52 A2×140 A3×19 A4×203 A5×43 A6×82 |
| blake2s | xcku3p-ffva676-1-e | Slow | 50 | 50 | 0.635 | 0.638 | nan | A1×60 A2×131 A3×25 A4×199 A5×57 A6×76 |
| blake2s | xcku5p-ffvb676-1-e | Fast | 50 | 50 | 0.640 | 0.642 | nan | A1×52 A2×140 A3×19 A4×203 A5×43 A6×82 |
| blake2s | xcku5p-ffvb676-1-e | Slow | 50 | 50 | 0.635 | 0.641 | nan | A1×60 A2×131 A3×25 A4×199 A5×57 A6×76 |
| chacha | xcku3p-ffva676-1-e | Fast | 50 | 50 | 0.599 | 0.585 | nan | A1×55 A2×8 A3×60 A4×20 A5×178 A6×68 |
| chacha | xcku3p-ffva676-1-e | Slow | 50 | 50 | 0.599 | 0.588 | nan | A1×63 A2×6 A3×78 A4×14 A5×198 A6×31 |
| chacha | xcku5p-ffvb676-1-e | Fast | 50 | 50 | 0.599 | 0.587 | nan | A1×55 A2×8 A3×60 A4×20 A5×178 A6×68 |
| chacha | xcku5p-ffvb676-1-e | Slow | 50 | 50 | 0.599 | 0.590 | nan | A1×63 A2×6 A3×78 A4×14 A5×198 A6×31 |
| fpu_add | xcku3p-ffva676-1-e | Fast | 50 | 20 | 0.722 | 0.677 | 0.682 | A1×60 A2×40 A3×30 A4×4 A5×30 A6×26 |
| fpu_add | xcku3p-ffva676-1-e | Slow | 50 | 25 | 0.641 | 0.620 | 0.668 | A1×50 A2×50 A3×25 A4×4 A5×25 A6×21 |
| fpu_add | xcku5p-ffvb676-1-e | Fast | 50 | 20 | 0.722 | 0.679 | 0.685 | A1×60 A2×40 A3×30 A4×4 A5×30 A6×26 |
| fpu_add | xcku5p-ffvb676-1-e | Slow | 50 | 25 | 0.641 | 0.622 | 0.671 | A1×50 A2×50 A3×25 A4×4 A5×25 A6×21 |
| neorv32 | xcku3p-ffva676-1-e | Fast | 50 | 1 | 0.751 | 0.747 | 0.748 | A1×44 A2×5 A3×54 A4×87 A5×53 A6×55 |
| neorv32 | xcku3p-ffva676-1-e | Slow | 50 | 0 | 0.733 | 0.736 | 0.736 | A1×50 A2×4 A3×54 A4×90 A5×51 A6×51 |
| neorv32 | xcku5p-ffvb676-1-e | Fast | 50 | 1 | 0.751 | 0.750 | 0.750 | A1×44 A2×5 A3×54 A4×87 A5×53 A6×55 |
| neorv32 | xcku5p-ffvb676-1-e | Slow | 50 | 0 | 0.733 | 0.739 | 0.739 | A1×50 A2×4 A3×54 A4×90 A5×51 A6×51 |
| picorv32 | xcku3p-ffva676-1-e | Fast | 50 | 20 | 0.730 | 0.710 | 0.738 | A1×11 A2×28 A3×31 A4×40 A5×53 A6×25 |
| picorv32 | xcku3p-ffva676-1-e | Slow | 50 | 17 | 0.714 | 0.711 | 0.720 | A1×11 A2×56 A3×30 A4×28 A5×36 A6×26 |
| picorv32 | xcku5p-ffvb676-1-e | Fast | 50 | 20 | 0.730 | 0.713 | 0.741 | A1×11 A2×28 A3×31 A4×40 A5×53 A6×25 |
| picorv32 | xcku5p-ffvb676-1-e | Slow | 50 | 17 | 0.714 | 0.715 | 0.724 | A1×11 A2×56 A3×30 A4×28 A5×36 A6×26 |
| serv | xcku3p-ffva676-1-e | Fast | 50 | 0 | 0.733 | 0.733 | 0.733 | A1×5 A2×30 A3×14 A4×46 A5×75 A6×44 |
| serv | xcku3p-ffva676-1-e | Slow | 50 | 0 | 0.719 | 0.723 | 0.723 | A1×5 A2×35 A3×10 A4×46 A5×71 A6×48 |
| serv | xcku5p-ffvb676-1-e | Fast | 50 | 0 | 0.733 | 0.737 | 0.737 | A1×5 A2×30 A3×14 A4×46 A5×75 A6×44 |
| serv | xcku5p-ffvb676-1-e | Slow | 50 | 0 | 0.719 | 0.727 | 0.727 | A1×5 A2×35 A3×10 A4×46 A5×71 A6×48 |
| sha256 | xcku3p-ffva676-1-e | Fast | 50 | 50 | 0.657 | 0.650 | nan | A1×50 A2×25 A3×54 A4×57 A5×126 A6×188 |
| sha256 | xcku3p-ffva676-1-e | Slow | 50 | 50 | 0.644 | 0.638 | nan | A1×50 A2×45 A3×54 A4×61 A5×120 A6×170 |
| sha256 | xcku5p-ffvb676-1-e | Fast | 50 | 50 | 0.657 | 0.652 | nan | A1×50 A2×25 A3×54 A4×57 A5×126 A6×188 |
| sha256 | xcku5p-ffvb676-1-e | Slow | 50 | 50 | 0.644 | 0.640 | nan | A1×50 A2×45 A3×54 A4×61 A5×120 A6×170 |
| sha512 | xcku3p-ffva676-1-e | Fast | 50 | 50 | 0.686 | 0.680 | nan | A1×50 A2×39 A3×2 A4×85 A5×167 A6×187 |
| sha512 | xcku3p-ffva676-1-e | Slow | 50 | 50 | 0.659 | 0.650 | nan | A1×35 A2×118 A3×17 A4×74 A5×143 A6×168 |
| sha512 | xcku5p-ffvb676-1-e | Fast | 50 | 50 | 0.686 | 0.682 | nan | A1×50 A2×39 A3×2 A4×85 A5×167 A6×187 |
| sha512 | xcku5p-ffvb676-1-e | Slow | 50 | 50 | 0.659 | 0.652 | nan | A1×35 A2×118 A3×17 A4×74 A5×143 A6×168 |
| xgmii_tx | xcku3p-ffva676-1-e | Fast | 50 | 0 | 0.813 | 0.796 | 0.796 | A1×46 A2×21 A3×28 A4×29 A5×42 A6×42 |
| xgmii_tx | xcku3p-ffva676-1-e | Slow | 50 | 0 | 0.799 | 0.787 | 0.787 | A1×44 A2×25 A3×27 A4×31 A5×40 A6×36 |
| xgmii_tx | xcku5p-ffvb676-1-e | Fast | 50 | 0 | 0.813 | 0.798 | 0.798 | A1×46 A2×21 A3×28 A4×29 A5×42 A6×42 |
| xgmii_tx | xcku5p-ffvb676-1-e | Slow | 50 | 0 | 0.799 | 0.789 | 0.789 | A1×44 A2×25 A3×27 A4×31 A5×40 A6×36 |

## Composition factor, before and after the pin correction
r ∈ [0.4737, 0.6667]; dense placements (column, one_per_slice, free); f_path over the design medians.

| part | corner | oscillator chain | f_RO | f_path | ρ | f_RO corrected | f_path corrected | ρ corrected |
|---|---|---|---|---|---|---|---|---|
| xcku3p-ffva676-1-e | Slow | all styles | 0.331–0.806 | 0.599–0.799 | 0.702–1.189 | 0.193–0.806 | 0.588–0.787 | 0.652–1.200 |
| xcku3p-ffva676-1-e | Slow | dual (Coutet packing) | 0.483–0.563 | 0.599–0.799 | 0.777–0.985 | 0.397–0.490 | 0.588–0.787 | 0.740–0.961 |
| xcku3p-ffva676-1-e | Slow | lut1 | 0.528–0.712 | 0.599–0.799 | 0.802–1.095 | 0.577–0.712 | 0.588–0.787 | 0.841–1.104 |
| xcku3p-ffva676-1-e | Fast | all styles | 0.365–0.817 | 0.599–0.813 | 0.708–1.201 | 0.199–0.817 | 0.585–0.796 | 0.649–1.214 |
| xcku3p-ffva676-1-e | Fast | dual (Coutet packing) | 0.527–0.597 | 0.599–0.813 | 0.791–0.999 | 0.427–0.513 | 0.585–0.796 | 0.750–0.971 |
| xcku3p-ffva676-1-e | Fast | lut1 | 0.553–0.723 | 0.599–0.813 | 0.807–1.105 | 0.596–0.723 | 0.585–0.796 | 0.847–1.117 |
| xcku5p-ffvb676-1-e | Slow | all styles | 0.319–0.806 | 0.599–0.799 | 0.696–1.189 | 0.184–0.806 | 0.590–0.789 | 0.647–1.198 |
| xcku5p-ffvb676-1-e | Slow | dual (Coutet packing) | 0.484–0.563 | 0.599–0.799 | 0.777–0.985 | 0.404–0.495 | 0.590–0.789 | 0.742–0.962 |
| xcku5p-ffvb676-1-e | Slow | lut1 | 0.528–0.623 | 0.599–0.799 | 0.802–1.018 | 0.587–0.703 | 0.590–0.789 | 0.846–1.094 |
| xcku5p-ffvb676-1-e | Fast | all styles | 0.355–0.817 | 0.599–0.813 | 0.703–1.201 | 0.192–0.817 | 0.587–0.798 | 0.646–1.213 |
| xcku5p-ffvb676-1-e | Fast | dual (Coutet packing) | 0.528–0.597 | 0.599–0.813 | 0.792–0.999 | 0.434–0.517 | 0.587–0.798 | 0.752–0.972 |
| xcku5p-ffvb676-1-e | Fast | lut1 | 0.553–0.642 | 0.599–0.813 | 0.807–1.034 | 0.604–0.726 | 0.587–0.798 | 0.851–1.119 |

## LUT arc delay by slice output (finding A5)
All LUT arcs on the reported design paths; 'slow' = booked above 2 x the smallest LUT arc of the part/corner.
If the slow class is the output mux, xMUX rows have slow share near 1 and direct rows near 0.

| part | corner | LUT output | arcs | median ns | min ns | max ns | slow share |
|---|---|---|---|---|---|---|---|
| xcku3p-ffva676-1-e | Fast | direct | 2506 | 0.052 | 0.021 | 0.096 | 0.530 |
| xcku3p-ffva676-1-e | Fast | intrasite | 74 | 0.091 | 0.046 | 0.112 | 1.000 |
| xcku3p-ffva676-1-e | Fast | xMUX | 5405 | 0.053 | 0.021 | 0.112 | 0.664 |
| xcku3p-ffva676-1-e | Slow | direct | 2515 | 0.099 | 0.038 | 0.182 | 0.585 |
| xcku3p-ffva676-1-e | Slow | intrasite | 73 | 0.166 | 0.080 | 0.205 | 1.000 |
| xcku3p-ffva676-1-e | Slow | xMUX | 5466 | 0.100 | 0.038 | 0.202 | 0.670 |
| xcku5p-ffvb676-1-e | Fast | direct | 2506 | 0.052 | 0.021 | 0.096 | 0.530 |
| xcku5p-ffvb676-1-e | Fast | intrasite | 74 | 0.091 | 0.046 | 0.112 | 1.000 |
| xcku5p-ffvb676-1-e | Fast | xMUX | 5405 | 0.053 | 0.021 | 0.112 | 0.664 |
| xcku5p-ffvb676-1-e | Slow | direct | 2515 | 0.099 | 0.038 | 0.182 | 0.585 |
| xcku5p-ffvb676-1-e | Slow | intrasite | 73 | 0.166 | 0.080 | 0.205 | 1.000 |
| xcku5p-ffvb676-1-e | Slow | xMUX | 5466 | 0.100 | 0.038 | 0.202 | 0.670 |

## LUT arc delay by input -> output edge (finding A5, edge dependence of the booking)
If the slow class is an edge-dependent arc, its share differs strongly between the four edge pairs.

| part | corner | input -> output edge | arcs | median ns | slow share |
|---|---|---|---|---|---|
| xcku3p-ffva676-1-e | Fast | f->f | 363 | 0.072 | 0.807 |
| xcku3p-ffva676-1-e | Fast | f->r | 794 | 0.053 | 0.772 |
| xcku3p-ffva676-1-e | Fast | r->f | 581 | 0.061 | 0.737 |
| xcku3p-ffva676-1-e | Fast | r->r | 6247 | 0.052 | 0.586 |
| xcku3p-ffva676-1-e | Slow | f->f | 324 | 0.127 | 0.852 |
| xcku3p-ffva676-1-e | Slow | f->r | 779 | 0.100 | 0.770 |
| xcku3p-ffva676-1-e | Slow | r->f | 603 | 0.116 | 0.746 |
| xcku3p-ffva676-1-e | Slow | r->r | 6348 | 0.100 | 0.611 |
| xcku5p-ffvb676-1-e | Fast | f->f | 363 | 0.072 | 0.807 |
| xcku5p-ffvb676-1-e | Fast | f->r | 794 | 0.053 | 0.772 |
| xcku5p-ffvb676-1-e | Fast | r->f | 581 | 0.061 | 0.737 |
| xcku5p-ffvb676-1-e | Fast | r->r | 6247 | 0.052 | 0.586 |
| xcku5p-ffvb676-1-e | Slow | f->f | 324 | 0.127 | 0.852 |
| xcku5p-ffvb676-1-e | Slow | f->r | 779 | 0.100 | 0.770 |
| xcku5p-ffvb676-1-e | Slow | r->f | 603 | 0.116 | 0.746 |
| xcku5p-ffvb676-1-e | Slow | r->r | 6348 | 0.100 | 0.611 |

## Routing-node fit of fan-out-1 nets (Sobas Eq. 3.12, non-negative least squares)

- xcku3p-ffva676-1-e SlowMin: 147 nets, RMS residual 0.6 ps; INT_INT_SDQ_61_INT_OUT 49 ps, INT_NODE_IMUX_59_INT_OUT 33 ps, INODE_W_58_FT 31 ps, BOUNCE_W_0_FT 31 ps, INT_NODE_SDQ_42_INT_OUT 27 ps, BOUNCE_W_15_FT 27 ps, IMUX 27 ps, INT_NODE_IMUX_3_INT_OUT 27 ps, INT_NODE_IMUX_2_INT_OUT 25 ps, INT_INT_SDQ_7_INT_OUT 24 ps, SS1_E_ 23 ps, BYPASS 23 ps, INT_NODE_SDQ_51_INT_OUT 22 ps, INT_NODE_IMUX_62_INT_OUT 21 ps, NN1_E_ 19 ps, WW1_W_ 18 ps
- xcku3p-ffva676-1-e Slow: 147 nets, RMS residual 0.8 ps; INT_INT_SDQ_61_INT_OUT 95 ps, INT_NODE_IMUX_59_INT_OUT 75 ps, INT_NODE_IMUX_2_INT_OUT 69 ps, INT_NODE_SDQ_42_INT_OUT 64 ps, BOUNCE_W_0_FT 62 ps, CLE_CLE_M_SITE_0_D_O 61 ps, INT_NODE_IMUX_62_INT_OUT 58 ps, INT_NODE_SDQ_48_INT_OUT 58 ps, SS1_E_ 53 ps, BOUNCE_E_15_FT 51 ps, NN1_E_ 51 ps, BOUNCE_W_15_FT 51 ps, BYPASS 46 ps, IMUX 37 ps, BOUNCE_W_2_FT 36 ps, INT_INT_SDQ_7_INT_OUT 35 ps
- xcku5p-ffvb676-1-e SlowMin: 147 nets, RMS residual 0.6 ps; INT_INT_SDQ_61_INT_OUT 49 ps, INT_NODE_IMUX_62_INT_OUT 35 ps, INODE_W_58_FT 32 ps, BOUNCE_E_15_FT 27 ps, NN1_W_ 27 ps, IMUX 27 ps, BOUNCE_W_0_FT 27 ps, BOUNCE_W_15_FT 26 ps, NN2_W_ 24 ps, BYPASS 22 ps, SS1_E_ 21 ps, INT_NODE_SDQ_21_INT_OUT 21 ps, INT_NODE_IMUX_27_INT_OUT 20 ps, NN1_E_ 19 ps, INT_NODE_IMUX_59_INT_OUT 17 ps, INT_NODE_SDQ_51_INT_OUT 15 ps
- xcku5p-ffvb676-1-e Slow: 147 nets, RMS residual 0.8 ps; INT_INT_SDQ_61_INT_OUT 90 ps, INT_NODE_IMUX_59_INT_OUT 81 ps, INT_NODE_IMUX_62_INT_OUT 66 ps, INT_NODE_IMUX_27_INT_OUT 63 ps, INODE_W_58_FT 58 ps, EE1_E_ 55 ps, BOUNCE_W_0_FT 54 ps, BOUNCE_E_15_FT 52 ps, BOUNCE_W_15_FT 49 ps, SS1_E_ 48 ps, BYPASS 48 ps, NN1_E_ 45 ps, INT_NODE_SDQ_69_INT_OUT 44 ps, INT_NODE_SDQ_48_INT_OUT 38 ps, IMUX 36 ps, INT_NODE_SDQ_51_INT_OUT 29 ps
