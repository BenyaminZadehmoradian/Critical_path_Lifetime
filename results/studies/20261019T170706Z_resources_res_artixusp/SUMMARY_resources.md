<!-- study: 20261019T170706Z_resources_res_artixusp | code 6be4327 | manifest sha256 8a361a9a3b35 | status complete | analysis code 6be4327 -->
# Run 5: input-pin delay separated from routing

## Pin delay relative to A6 (LUT6 chains, identical fixed placements)
dnet: extra delay booked in the net into the LUT; dlut: extra delay booked in the LUT cell.

| part | corner | pin | net ns | LUT ns | dnet ns | dlut ns | total ns | booked as net |
|---|---|---|---|---|---|---|---|---|
| xcau10p-sbvb484-1-e | Fast | A1 | 0.102 | 0.093 | +0.009 | +0.072 | +0.081 | 0.11 |
| xcau10p-sbvb484-1-e | Fast | A2 | 0.093 | 0.077 | -0.000 | +0.056 | +0.056 | -0.00 |
| xcau10p-sbvb484-1-e | Fast | A3 | 0.088 | 0.061 | -0.006 | +0.040 | +0.034 | -0.17 |
| xcau10p-sbvb484-1-e | Fast | A4 | 0.061 | 0.052 | -0.033 | +0.031 | -0.002 | 18.36 |
| xcau10p-sbvb484-1-e | Fast | A5 | 0.082 | 0.034 | -0.011 | +0.013 | +0.001 | -8.78 |
| xcau10p-sbvb484-1-e | Fast | A6 | 0.093 | 0.021 | +0.000 | +0.000 | +0.000 | – |
| xcau10p-sbvb484-1-e | Slow | A1 | 0.174 | 0.177 | +0.014 | +0.138 | +0.152 | 0.09 |
| xcau10p-sbvb484-1-e | Slow | A2 | 0.160 | 0.149 | +0.001 | +0.110 | +0.111 | 0.01 |
| xcau10p-sbvb484-1-e | Slow | A3 | 0.153 | 0.115 | -0.006 | +0.076 | +0.070 | -0.08 |
| xcau10p-sbvb484-1-e | Slow | A4 | 0.106 | 0.099 | -0.053 | +0.060 | +0.007 | -7.96 |
| xcau10p-sbvb484-1-e | Slow | A5 | 0.143 | 0.063 | -0.017 | +0.024 | +0.007 | -2.20 |
| xcau10p-sbvb484-1-e | Slow | A6 | 0.159 | 0.039 | +0.000 | +0.000 | +0.000 | – |
| xcau10p-sbvb484-1-e | SlowMin | A1 | 0.100 | 0.115 | +0.005 | +0.088 | +0.093 | 0.06 |
| xcau10p-sbvb484-1-e | SlowMin | A2 | 0.091 | 0.100 | -0.004 | +0.073 | +0.069 | -0.06 |
| xcau10p-sbvb484-1-e | SlowMin | A3 | 0.091 | 0.081 | -0.004 | +0.054 | +0.050 | -0.08 |
| xcau10p-sbvb484-1-e | SlowMin | A4 | 0.065 | 0.070 | -0.030 | +0.043 | +0.013 | -2.29 |
| xcau10p-sbvb484-1-e | SlowMin | A5 | 0.083 | 0.044 | -0.012 | +0.016 | +0.004 | -2.86 |
| xcau10p-sbvb484-1-e | SlowMin | A6 | 0.095 | 0.028 | +0.000 | +0.000 | +0.000 | – |
| xcau15p-sbvb484-1-e | Fast | A1 | 0.102 | 0.093 | +0.009 | +0.072 | +0.081 | 0.11 |
| xcau15p-sbvb484-1-e | Fast | A2 | 0.093 | 0.077 | -0.000 | +0.056 | +0.056 | -0.00 |
| xcau15p-sbvb484-1-e | Fast | A3 | 0.088 | 0.061 | -0.006 | +0.040 | +0.034 | -0.17 |
| xcau15p-sbvb484-1-e | Fast | A4 | 0.061 | 0.052 | -0.033 | +0.031 | -0.002 | 18.36 |
| xcau15p-sbvb484-1-e | Fast | A5 | 0.082 | 0.034 | -0.011 | +0.013 | +0.001 | -8.78 |
| xcau15p-sbvb484-1-e | Fast | A6 | 0.093 | 0.021 | +0.000 | +0.000 | +0.000 | – |
| xcau15p-sbvb484-1-e | Slow | A1 | 0.174 | 0.177 | +0.014 | +0.138 | +0.152 | 0.09 |
| xcau15p-sbvb484-1-e | Slow | A2 | 0.160 | 0.149 | +0.001 | +0.110 | +0.111 | 0.01 |
| xcau15p-sbvb484-1-e | Slow | A3 | 0.153 | 0.115 | -0.006 | +0.076 | +0.070 | -0.08 |
| xcau15p-sbvb484-1-e | Slow | A4 | 0.106 | 0.099 | -0.053 | +0.060 | +0.007 | -7.96 |
| xcau15p-sbvb484-1-e | Slow | A5 | 0.143 | 0.063 | -0.017 | +0.024 | +0.007 | -2.20 |
| xcau15p-sbvb484-1-e | Slow | A6 | 0.159 | 0.039 | +0.000 | +0.000 | +0.000 | – |
| xcau15p-sbvb484-1-e | SlowMin | A1 | 0.100 | 0.115 | +0.005 | +0.088 | +0.093 | 0.06 |
| xcau15p-sbvb484-1-e | SlowMin | A2 | 0.091 | 0.100 | -0.004 | +0.073 | +0.069 | -0.06 |
| xcau15p-sbvb484-1-e | SlowMin | A3 | 0.091 | 0.081 | -0.004 | +0.054 | +0.050 | -0.08 |
| xcau15p-sbvb484-1-e | SlowMin | A4 | 0.065 | 0.070 | -0.030 | +0.043 | +0.013 | -2.29 |
| xcau15p-sbvb484-1-e | SlowMin | A5 | 0.083 | 0.044 | -0.012 | +0.016 | +0.004 | -2.86 |
| xcau15p-sbvb484-1-e | SlowMin | A6 | 0.095 | 0.028 | +0.000 | +0.000 | +0.000 | – |

Sobas 2023, Table 3.3 (p.118), ZU3EG, relative to A6: A1 90 ps, A2 77 ps, A3 55 ps, A4 48 ps, A5 17 ps.

## Oscillator chains: net share before and after the pin correction
| part | corner | style | locked pin | placement | pins used | LUT ns | net ns | f_RO | f_RO corrected |
|---|---|---|---|---|---|---|---|---|---|
| xcau10p-sbvb484-1-e | Fast | dual | - | column | A1×3 A2×4 | 0.090 | 0.118 | 0.567 | 0.549 |
| xcau10p-sbvb484-1-e | Fast | dual | - | free | A1×3 A2×4 | 0.090 | 0.100 | 0.527 | 0.507 |
| xcau10p-sbvb484-1-e | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.091 | 0.135 | 0.597 | 0.580 |
| xcau10p-sbvb484-1-e | Fast | lut1 | - | column | A4×2 A5×3 A6×2 | 0.035 | 0.043 | 0.553 | 0.734 |
| xcau10p-sbvb484-1-e | Fast | lut1 | - | free | A5×1 A6×6 | 0.023 | 0.039 | 0.630 | 0.656 |
| xcau10p-sbvb484-1-e | Fast | lut1 | - | one_per_slice | A4×6 A6×1 | 0.048 | 0.068 | 0.589 | 0.832 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A1 | column | A1×7 | 0.093 | 0.091 | 0.494 | 0.445 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A1 | free | A1×7 | 0.092 | 0.059 | 0.390 | 0.331 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.094 | 0.114 | 0.548 | 0.505 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A2 | column | A2×7 | 0.076 | 0.082 | 0.517 | 0.517 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A2 | free | A2×7 | 0.076 | 0.052 | 0.406 | 0.407 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.077 | 0.105 | 0.577 | 0.577 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A3 | column | A3×7 | 0.060 | 0.081 | 0.573 | 0.614 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A3 | free | A3×7 | 0.060 | 0.047 | 0.437 | 0.491 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.061 | 0.094 | 0.607 | 0.645 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A4 | column | A4×7 | 0.052 | 0.057 | 0.524 | 0.824 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A4 | free | A4×7 | 0.052 | 0.045 | 0.461 | 0.798 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.052 | 0.064 | 0.552 | 0.834 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A5 | column | A5×7 | 0.033 | 0.069 | 0.676 | 0.787 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A5 | free | A5×7 | 0.033 | 0.054 | 0.621 | 0.750 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.034 | 0.095 | 0.736 | 0.824 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A6 | column | A6×7 | 0.021 | 0.071 | 0.771 | 0.771 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A6 | free | A6×7 | 0.021 | 0.042 | 0.664 | 0.664 |
| xcau10p-sbvb484-1-e | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.021 | 0.116 | 0.847 | 0.847 |
| xcau10p-sbvb484-1-e | Slow | dual | - | column | A1×3 A2×4 | 0.171 | 0.191 | 0.528 | 0.510 |
| xcau10p-sbvb484-1-e | Slow | dual | - | free | A1×3 A2×4 | 0.170 | 0.159 | 0.483 | 0.463 |
| xcau10p-sbvb484-1-e | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.171 | 0.221 | 0.563 | 0.546 |
| xcau10p-sbvb484-1-e | Slow | lut1 | - | column | A4×2 A5×3 A6×2 | 0.066 | 0.074 | 0.527 | 0.687 |
| xcau10p-sbvb484-1-e | Slow | lut1 | - | free | A5×1 A6×6 | 0.042 | 0.065 | 0.607 | 0.629 |
| xcau10p-sbvb484-1-e | Slow | lut1 | - | one_per_slice | A4×6 A6×1 | 0.091 | 0.119 | 0.565 | 0.783 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A1 | column | A1×7 | 0.176 | 0.154 | 0.467 | 0.423 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A1 | free | A1×7 | 0.177 | 0.099 | 0.359 | 0.307 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.179 | 0.193 | 0.519 | 0.481 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A2 | column | A2×7 | 0.148 | 0.142 | 0.489 | 0.486 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A2 | free | A2×7 | 0.148 | 0.087 | 0.371 | 0.368 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.150 | 0.178 | 0.543 | 0.541 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A3 | column | A3×7 | 0.115 | 0.142 | 0.553 | 0.575 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A3 | free | A3×7 | 0.115 | 0.081 | 0.415 | 0.444 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.116 | 0.165 | 0.588 | 0.608 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A4 | column | A4×7 | 0.099 | 0.101 | 0.504 | 0.772 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A4 | free | A4×7 | 0.099 | 0.077 | 0.438 | 0.741 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.100 | 0.111 | 0.526 | 0.779 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A5 | column | A5×7 | 0.063 | 0.121 | 0.660 | 0.750 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A5 | free | A5×7 | 0.063 | 0.094 | 0.598 | 0.703 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.064 | 0.164 | 0.719 | 0.792 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A6 | column | A6×7 | 0.039 | 0.119 | 0.756 | 0.756 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A6 | free | A6×7 | 0.039 | 0.072 | 0.650 | 0.650 |
| xcau10p-sbvb484-1-e | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.040 | 0.199 | 0.833 | 0.833 |
| xcau10p-sbvb484-1-e | SlowMin | dual | - | column | A1×3 A2×4 | 0.107 | 0.112 | 0.513 | 0.513 |
| xcau10p-sbvb484-1-e | SlowMin | dual | - | free | A1×3 A2×4 | 0.106 | 0.097 | 0.478 | 0.478 |
| xcau10p-sbvb484-1-e | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.106 | 0.130 | 0.551 | 0.551 |
| xcau10p-sbvb484-1-e | SlowMin | lut1 | - | column | A4×2 A5×3 A6×2 | 0.046 | 0.048 | 0.511 | 0.655 |
| xcau10p-sbvb484-1-e | SlowMin | lut1 | - | free | A5×1 A6×6 | 0.029 | 0.043 | 0.595 | 0.619 |
| xcau10p-sbvb484-1-e | SlowMin | lut1 | - | one_per_slice | A4×6 A6×1 | 0.065 | 0.072 | 0.526 | 0.712 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A1 | column | A1×7 | 0.114 | 0.093 | 0.448 | 0.422 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A1 | free | A1×7 | 0.115 | 0.062 | 0.349 | 0.318 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.116 | 0.108 | 0.482 | 0.458 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A2 | column | A2×7 | 0.100 | 0.082 | 0.451 | 0.473 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A2 | free | A2×7 | 0.099 | 0.054 | 0.353 | 0.378 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.101 | 0.100 | 0.498 | 0.517 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A3 | column | A3×7 | 0.081 | 0.085 | 0.513 | 0.537 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A3 | free | A3×7 | 0.080 | 0.051 | 0.388 | 0.418 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.082 | 0.097 | 0.542 | 0.565 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A4 | column | A4×7 | 0.070 | 0.063 | 0.474 | 0.698 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A4 | free | A4×7 | 0.070 | 0.049 | 0.413 | 0.663 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.071 | 0.068 | 0.489 | 0.703 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A5 | column | A5×7 | 0.043 | 0.072 | 0.626 | 0.729 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A5 | free | A5×7 | 0.043 | 0.057 | 0.567 | 0.686 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.044 | 0.094 | 0.681 | 0.767 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A6 | column | A6×7 | 0.027 | 0.072 | 0.727 | 0.727 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A6 | free | A6×7 | 0.027 | 0.045 | 0.622 | 0.622 |
| xcau10p-sbvb484-1-e | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.028 | 0.118 | 0.808 | 0.808 |
| xcau15p-sbvb484-1-e | Fast | dual | - | column | A1×3 A2×4 | 0.090 | 0.118 | 0.567 | 0.549 |
| xcau15p-sbvb484-1-e | Fast | dual | - | free | A1×3 A2×4 | 0.090 | 0.100 | 0.527 | 0.507 |
| xcau15p-sbvb484-1-e | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.091 | 0.135 | 0.597 | 0.580 |
| xcau15p-sbvb484-1-e | Fast | lut1 | - | column | A4×2 A5×3 A6×2 | 0.035 | 0.043 | 0.553 | 0.734 |
| xcau15p-sbvb484-1-e | Fast | lut1 | - | free | A5×1 A6×6 | 0.023 | 0.039 | 0.630 | 0.656 |
| xcau15p-sbvb484-1-e | Fast | lut1 | - | one_per_slice | A4×6 A6×1 | 0.048 | 0.068 | 0.589 | 0.832 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A1 | column | A1×7 | 0.093 | 0.091 | 0.494 | 0.445 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A1 | free | A1×7 | 0.092 | 0.059 | 0.390 | 0.331 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.094 | 0.114 | 0.548 | 0.505 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A2 | column | A2×7 | 0.076 | 0.082 | 0.517 | 0.517 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A2 | free | A2×7 | 0.076 | 0.052 | 0.406 | 0.407 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.077 | 0.105 | 0.577 | 0.577 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A3 | column | A3×7 | 0.060 | 0.081 | 0.573 | 0.614 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A3 | free | A3×7 | 0.060 | 0.047 | 0.437 | 0.491 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.061 | 0.094 | 0.607 | 0.645 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A4 | column | A4×7 | 0.052 | 0.057 | 0.524 | 0.824 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A4 | free | A4×7 | 0.052 | 0.045 | 0.461 | 0.798 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.052 | 0.064 | 0.552 | 0.834 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A5 | column | A5×7 | 0.033 | 0.069 | 0.676 | 0.787 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A5 | free | A5×7 | 0.033 | 0.054 | 0.621 | 0.750 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.034 | 0.095 | 0.736 | 0.824 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A6 | column | A6×7 | 0.021 | 0.071 | 0.771 | 0.771 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A6 | free | A6×7 | 0.021 | 0.042 | 0.664 | 0.664 |
| xcau15p-sbvb484-1-e | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.021 | 0.116 | 0.847 | 0.847 |
| xcau15p-sbvb484-1-e | Slow | dual | - | column | A1×3 A2×4 | 0.171 | 0.191 | 0.528 | 0.510 |
| xcau15p-sbvb484-1-e | Slow | dual | - | free | A1×3 A2×4 | 0.170 | 0.159 | 0.483 | 0.463 |
| xcau15p-sbvb484-1-e | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.171 | 0.221 | 0.563 | 0.546 |
| xcau15p-sbvb484-1-e | Slow | lut1 | - | column | A4×2 A5×3 A6×2 | 0.066 | 0.074 | 0.527 | 0.687 |
| xcau15p-sbvb484-1-e | Slow | lut1 | - | free | A5×1 A6×6 | 0.042 | 0.065 | 0.607 | 0.629 |
| xcau15p-sbvb484-1-e | Slow | lut1 | - | one_per_slice | A4×6 A6×1 | 0.091 | 0.119 | 0.565 | 0.783 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A1 | column | A1×7 | 0.176 | 0.154 | 0.467 | 0.423 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A1 | free | A1×7 | 0.177 | 0.099 | 0.359 | 0.307 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.179 | 0.193 | 0.519 | 0.481 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A2 | column | A2×7 | 0.148 | 0.142 | 0.489 | 0.486 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A2 | free | A2×7 | 0.148 | 0.087 | 0.371 | 0.368 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.150 | 0.178 | 0.543 | 0.541 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A3 | column | A3×7 | 0.115 | 0.142 | 0.553 | 0.575 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A3 | free | A3×7 | 0.115 | 0.081 | 0.415 | 0.444 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.116 | 0.165 | 0.588 | 0.608 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A4 | column | A4×7 | 0.099 | 0.101 | 0.504 | 0.772 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A4 | free | A4×7 | 0.099 | 0.077 | 0.438 | 0.741 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.100 | 0.111 | 0.526 | 0.779 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A5 | column | A5×7 | 0.063 | 0.121 | 0.660 | 0.750 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A5 | free | A5×7 | 0.063 | 0.094 | 0.598 | 0.703 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.064 | 0.164 | 0.719 | 0.792 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A6 | column | A6×7 | 0.039 | 0.119 | 0.756 | 0.756 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A6 | free | A6×7 | 0.039 | 0.072 | 0.650 | 0.650 |
| xcau15p-sbvb484-1-e | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.040 | 0.199 | 0.833 | 0.833 |
| xcau15p-sbvb484-1-e | SlowMin | dual | - | column | A1×3 A2×4 | 0.107 | 0.112 | 0.513 | 0.513 |
| xcau15p-sbvb484-1-e | SlowMin | dual | - | free | A1×3 A2×4 | 0.106 | 0.097 | 0.478 | 0.478 |
| xcau15p-sbvb484-1-e | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.106 | 0.130 | 0.551 | 0.551 |
| xcau15p-sbvb484-1-e | SlowMin | lut1 | - | column | A4×2 A5×3 A6×2 | 0.046 | 0.048 | 0.511 | 0.655 |
| xcau15p-sbvb484-1-e | SlowMin | lut1 | - | free | A5×1 A6×6 | 0.029 | 0.043 | 0.595 | 0.619 |
| xcau15p-sbvb484-1-e | SlowMin | lut1 | - | one_per_slice | A4×6 A6×1 | 0.065 | 0.072 | 0.526 | 0.712 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A1 | column | A1×7 | 0.114 | 0.093 | 0.448 | 0.422 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A1 | free | A1×7 | 0.115 | 0.062 | 0.349 | 0.318 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.116 | 0.108 | 0.482 | 0.458 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A2 | column | A2×7 | 0.100 | 0.082 | 0.451 | 0.473 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A2 | free | A2×7 | 0.099 | 0.054 | 0.353 | 0.378 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.101 | 0.100 | 0.498 | 0.517 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A3 | column | A3×7 | 0.081 | 0.085 | 0.513 | 0.537 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A3 | free | A3×7 | 0.080 | 0.051 | 0.388 | 0.418 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.082 | 0.097 | 0.542 | 0.565 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A4 | column | A4×7 | 0.070 | 0.063 | 0.474 | 0.698 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A4 | free | A4×7 | 0.070 | 0.049 | 0.413 | 0.663 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.071 | 0.068 | 0.489 | 0.703 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A5 | column | A5×7 | 0.043 | 0.072 | 0.626 | 0.729 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A5 | free | A5×7 | 0.043 | 0.057 | 0.567 | 0.686 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.044 | 0.094 | 0.681 | 0.767 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A6 | column | A6×7 | 0.027 | 0.072 | 0.727 | 0.727 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A6 | free | A6×7 | 0.027 | 0.045 | 0.622 | 0.622 |
| xcau15p-sbvb484-1-e | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.028 | 0.118 | 0.808 | 0.808 |

## Designs: median of the 50 worst paths (DSP/BRAM paths excluded)
| design | part | corner | paths | with CARRY | f_path | f_path corrected | corrected, LUT-only paths | LUT input pins on these paths |
|---|---|---|---|---|---|---|---|---|
| aes | xcau10p-sbvb484-1-e | Fast | 50 | 0 | 0.782 | 0.784 | 0.784 | A1×138 A2×64 A3×53 A4×37 A5×49 A6×63 |
| aes | xcau10p-sbvb484-1-e | Slow | 50 | 0 | 0.757 | 0.760 | 0.760 | A1×144 A2×64 A3×56 A4×34 A5×50 A6×62 |
| aes | xcau15p-sbvb484-1-e | Fast | 50 | 0 | 0.782 | 0.784 | 0.784 | A1×138 A2×64 A3×53 A4×37 A5×49 A6×63 |
| aes | xcau15p-sbvb484-1-e | Slow | 50 | 0 | 0.757 | 0.760 | 0.760 | A1×144 A2×64 A3×56 A4×34 A5×50 A6×62 |
| biriscv | xcau10p-sbvb484-1-e | Fast | 50 | 50 | 0.743 | 0.759 | nan | A1×64 A2×152 A3×128 A4×64 A5×215 A6×158 |
| biriscv | xcau10p-sbvb484-1-e | Slow | 50 | 50 | 0.715 | 0.740 | nan | A1×27 A2×157 A3×138 A4×124 A5×214 A6×148 |
| biriscv | xcau15p-sbvb484-1-e | Fast | 50 | 50 | 0.743 | 0.759 | nan | A1×64 A2×152 A3×128 A4×64 A5×215 A6×158 |
| biriscv | xcau15p-sbvb484-1-e | Slow | 50 | 50 | 0.715 | 0.740 | nan | A1×27 A2×157 A3×138 A4×124 A5×214 A6×148 |
| blake2s | xcau10p-sbvb484-1-e | Fast | 50 | 50 | 0.653 | 0.674 | nan | A1×7 A2×81 A3×126 A4×51 A5×192 A6×98 |
| blake2s | xcau10p-sbvb484-1-e | Slow | 50 | 50 | 0.650 | 0.669 | nan | A1×47 A2×81 A3×89 A4×81 A5×143 A6×130 |
| blake2s | xcau15p-sbvb484-1-e | Fast | 50 | 50 | 0.653 | 0.674 | nan | A1×7 A2×81 A3×126 A4×51 A5×192 A6×98 |
| blake2s | xcau15p-sbvb484-1-e | Slow | 50 | 50 | 0.650 | 0.669 | nan | A1×47 A2×81 A3×89 A4×81 A5×143 A6×130 |
| chacha | xcau10p-sbvb484-1-e | Fast | 50 | 50 | 0.590 | 0.604 | nan | A1×66 A2×43 A3×73 A4×58 A5×89 A6×69 |
| chacha | xcau10p-sbvb484-1-e | Slow | 50 | 50 | 0.585 | 0.600 | nan | A1×81 A2×36 A3×85 A4×46 A5×75 A6×75 |
| chacha | xcau15p-sbvb484-1-e | Fast | 50 | 50 | 0.590 | 0.604 | nan | A1×66 A2×43 A3×73 A4×58 A5×89 A6×69 |
| chacha | xcau15p-sbvb484-1-e | Slow | 50 | 50 | 0.585 | 0.600 | nan | A1×81 A2×36 A3×85 A4×46 A5×75 A6×75 |
| fpu_add | xcau10p-sbvb484-1-e | Fast | 50 | 26 | 0.660 | 0.660 | 0.777 | A1×32 A2×24 A3×4 A4×23 A5×50 A6×47 |
| fpu_add | xcau10p-sbvb484-1-e | Slow | 50 | 38 | 0.646 | 0.671 | 0.761 | A1×28 A2×12 A3×8 A4×30 A5×50 A6×24 |
| fpu_add | xcau15p-sbvb484-1-e | Fast | 50 | 26 | 0.660 | 0.660 | 0.777 | A1×32 A2×24 A3×4 A4×23 A5×50 A6×47 |
| fpu_add | xcau15p-sbvb484-1-e | Slow | 50 | 38 | 0.646 | 0.671 | 0.761 | A1×28 A2×12 A3×8 A4×30 A5×50 A6×24 |
| neorv32 | xcau10p-sbvb484-1-e | Fast | 50 | 15 | 0.790 | 0.819 | 0.835 | A1×27 A2×64 A3×17 A4×43 A5×62 A6×30 |
| neorv32 | xcau10p-sbvb484-1-e | Slow | 50 | 12 | 0.780 | 0.813 | 0.814 | A1×22 A2×71 A3×14 A4×47 A5×58 A6×33 |
| neorv32 | xcau15p-sbvb484-1-e | Fast | 50 | 15 | 0.790 | 0.819 | 0.835 | A1×27 A2×64 A3×17 A4×43 A5×62 A6×30 |
| neorv32 | xcau15p-sbvb484-1-e | Slow | 50 | 12 | 0.780 | 0.813 | 0.814 | A1×22 A2×71 A3×14 A4×47 A5×58 A6×33 |
| picorv32 | xcau10p-sbvb484-1-e | Fast | 50 | 1 | 0.769 | 0.812 | 0.813 | A1×51 A2×10 A3×11 A4×56 A5×85 A6×28 |
| picorv32 | xcau10p-sbvb484-1-e | Slow | 50 | 1 | 0.755 | 0.792 | 0.793 | A1×51 A2×10 A3×10 A4×58 A5×80 A6×32 |
| picorv32 | xcau15p-sbvb484-1-e | Fast | 50 | 1 | 0.769 | 0.812 | 0.813 | A1×51 A2×10 A3×11 A4×56 A5×85 A6×28 |
| picorv32 | xcau15p-sbvb484-1-e | Slow | 50 | 1 | 0.755 | 0.792 | 0.793 | A1×51 A2×10 A3×10 A4×58 A5×80 A6×32 |
| serv | xcau10p-sbvb484-1-e | Fast | 50 | 0 | 0.705 | 0.718 | 0.718 | A1×6 A2×68 A3×55 A4×18 A5×45 A6×20 |
| serv | xcau10p-sbvb484-1-e | Slow | 50 | 0 | 0.692 | 0.699 | 0.699 | A1×6 A2×69 A3×58 A4×19 A5×42 A6×17 |
| serv | xcau15p-sbvb484-1-e | Fast | 50 | 0 | 0.705 | 0.718 | 0.718 | A1×6 A2×68 A3×55 A4×18 A5×45 A6×20 |
| serv | xcau15p-sbvb484-1-e | Slow | 50 | 0 | 0.692 | 0.699 | 0.699 | A1×6 A2×69 A3×58 A4×19 A5×42 A6×17 |
| sha256 | xcau10p-sbvb484-1-e | Fast | 50 | 49 | 0.737 | 0.756 | 0.909 | A1×54 A2×36 A3×25 A4×54 A5×164 A6×135 |
| sha256 | xcau10p-sbvb484-1-e | Slow | 50 | 48 | 0.729 | 0.741 | 0.895 | A1×56 A2×36 A3×52 A4×19 A5×168 A6×124 |
| sha256 | xcau15p-sbvb484-1-e | Fast | 50 | 49 | 0.737 | 0.756 | 0.909 | A1×54 A2×36 A3×25 A4×54 A5×164 A6×135 |
| sha256 | xcau15p-sbvb484-1-e | Slow | 50 | 48 | 0.729 | 0.741 | 0.895 | A1×56 A2×36 A3×52 A4×19 A5×168 A6×124 |
| sha512 | xcau10p-sbvb484-1-e | Fast | 50 | 50 | 0.644 | 0.667 | nan | A2×42 A3×155 A4×69 A5×128 A6×186 |
| sha512 | xcau10p-sbvb484-1-e | Slow | 50 | 50 | 0.632 | 0.654 | nan | A2×42 A3×155 A4×99 A5×125 A6×157 |
| sha512 | xcau15p-sbvb484-1-e | Fast | 50 | 50 | 0.644 | 0.667 | nan | A2×42 A3×155 A4×69 A5×128 A6×186 |
| sha512 | xcau15p-sbvb484-1-e | Slow | 50 | 50 | 0.632 | 0.654 | nan | A2×42 A3×155 A4×99 A5×125 A6×157 |
| xgmii_tx | xcau10p-sbvb484-1-e | Fast | 50 | 0 | 0.778 | 0.809 | 0.809 | A1×19 A2×30 A3×44 A4×41 A5×63 A6×30 |
| xgmii_tx | xcau10p-sbvb484-1-e | Slow | 50 | 0 | 0.754 | 0.781 | 0.781 | A1×16 A2×33 A3×51 A4×46 A5×57 A6×20 |
| xgmii_tx | xcau15p-sbvb484-1-e | Fast | 50 | 0 | 0.778 | 0.809 | 0.809 | A1×19 A2×30 A3×44 A4×41 A5×63 A6×30 |
| xgmii_tx | xcau15p-sbvb484-1-e | Slow | 50 | 0 | 0.754 | 0.781 | 0.781 | A1×16 A2×33 A3×51 A4×46 A5×57 A6×20 |

## Composition factor, before and after the pin correction
r ∈ [0.4737, 0.6667]; dense placements (column, one_per_slice, free); f_path over the design medians.

| part | corner | oscillator chain | f_RO | f_path | ρ | f_RO corrected | f_path corrected | ρ corrected |
|---|---|---|---|---|---|---|---|---|
| xcau10p-sbvb484-1-e | Slow | all styles | 0.359–0.833 | 0.585–0.780 | 0.727–1.232 | 0.307–0.833 | 0.600–0.813 | 0.682–1.218 |
| xcau10p-sbvb484-1-e | Slow | dual (Coutet packing) | 0.483–0.563 | 0.585–0.780 | 0.791–0.991 | 0.463–0.546 | 0.600–0.813 | 0.757–0.978 |
| xcau10p-sbvb484-1-e | Slow | lut1 | 0.527–0.607 | 0.585–0.780 | 0.816–1.017 | 0.629–0.783 | 0.600–0.813 | 0.855–1.164 |
| xcau10p-sbvb484-1-e | Fast | all styles | 0.390–0.847 | 0.590–0.790 | 0.735–1.244 | 0.331–0.847 | 0.604–0.819 | 0.689–1.231 |
| xcau10p-sbvb484-1-e | Fast | dual (Coutet packing) | 0.527–0.597 | 0.590–0.790 | 0.808–1.005 | 0.507–0.580 | 0.604–0.819 | 0.776–0.990 |
| xcau10p-sbvb484-1-e | Fast | lut1 | 0.553–0.630 | 0.590–0.790 | 0.824–1.031 | 0.656–0.832 | 0.604–0.819 | 0.869–1.213 |
| xcau15p-sbvb484-1-e | Slow | all styles | 0.359–0.833 | 0.585–0.780 | 0.727–1.232 | 0.307–0.833 | 0.600–0.813 | 0.682–1.218 |
| xcau15p-sbvb484-1-e | Slow | dual (Coutet packing) | 0.483–0.563 | 0.585–0.780 | 0.791–0.991 | 0.463–0.546 | 0.600–0.813 | 0.757–0.978 |
| xcau15p-sbvb484-1-e | Slow | lut1 | 0.527–0.607 | 0.585–0.780 | 0.816–1.017 | 0.629–0.783 | 0.600–0.813 | 0.855–1.164 |
| xcau15p-sbvb484-1-e | Fast | all styles | 0.390–0.847 | 0.590–0.790 | 0.735–1.244 | 0.331–0.847 | 0.604–0.819 | 0.689–1.231 |
| xcau15p-sbvb484-1-e | Fast | dual (Coutet packing) | 0.527–0.597 | 0.590–0.790 | 0.808–1.005 | 0.507–0.580 | 0.604–0.819 | 0.776–0.990 |
| xcau15p-sbvb484-1-e | Fast | lut1 | 0.553–0.630 | 0.590–0.790 | 0.824–1.031 | 0.656–0.832 | 0.604–0.819 | 0.869–1.213 |

## LUT arc delay by slice output (finding A5)
All LUT arcs on the reported design paths; 'slow' = booked above 2 x the smallest LUT arc of the part/corner.
If the slow class is the output mux, xMUX rows have slow share near 1 and direct rows near 0.

| part | corner | LUT output | arcs | median ns | min ns | max ns | slow share |
|---|---|---|---|---|---|---|---|
| xcau10p-sbvb484-1-e | Fast | direct | 2738 | 0.052 | 0.021 | 0.096 | 0.537 |
| xcau10p-sbvb484-1-e | Fast | intrasite | 80 | 0.049 | 0.045 | 0.112 | 1.000 |
| xcau10p-sbvb484-1-e | Fast | xMUX | 5231 | 0.053 | 0.021 | 0.112 | 0.607 |
| xcau10p-sbvb484-1-e | Slow | direct | 2608 | 0.100 | 0.038 | 0.182 | 0.559 |
| xcau10p-sbvb484-1-e | Slow | intrasite | 82 | 0.085 | 0.080 | 0.205 | 1.000 |
| xcau10p-sbvb484-1-e | Slow | xMUX | 5412 | 0.100 | 0.038 | 0.205 | 0.623 |
| xcau15p-sbvb484-1-e | Fast | direct | 2738 | 0.052 | 0.021 | 0.096 | 0.537 |
| xcau15p-sbvb484-1-e | Fast | intrasite | 80 | 0.049 | 0.045 | 0.112 | 1.000 |
| xcau15p-sbvb484-1-e | Fast | xMUX | 5231 | 0.053 | 0.021 | 0.112 | 0.607 |
| xcau15p-sbvb484-1-e | Slow | direct | 2608 | 0.100 | 0.038 | 0.182 | 0.559 |
| xcau15p-sbvb484-1-e | Slow | intrasite | 82 | 0.085 | 0.080 | 0.205 | 1.000 |
| xcau15p-sbvb484-1-e | Slow | xMUX | 5412 | 0.100 | 0.038 | 0.205 | 0.623 |

## LUT arc delay by input -> output edge (finding A5, edge dependence of the booking)
If the slow class is an edge-dependent arc, its share differs strongly between the four edge pairs.

| part | corner | input -> output edge | arcs | median ns | slow share |
|---|---|---|---|---|---|
| xcau10p-sbvb484-1-e | Fast | f->f | 500 | 0.061 | 0.694 |
| xcau10p-sbvb484-1-e | Fast | f->r | 791 | 0.053 | 0.614 |
| xcau10p-sbvb484-1-e | Fast | r->f | 581 | 0.060 | 0.577 |
| xcau10p-sbvb484-1-e | Fast | r->r | 6177 | 0.052 | 0.576 |
| xcau10p-sbvb484-1-e | Slow | f->f | 493 | 0.126 | 0.777 |
| xcau10p-sbvb484-1-e | Slow | f->r | 850 | 0.100 | 0.644 |
| xcau10p-sbvb484-1-e | Slow | r->f | 578 | 0.098 | 0.510 |
| xcau10p-sbvb484-1-e | Slow | r->r | 6181 | 0.100 | 0.597 |
| xcau15p-sbvb484-1-e | Fast | f->f | 500 | 0.061 | 0.694 |
| xcau15p-sbvb484-1-e | Fast | f->r | 791 | 0.053 | 0.614 |
| xcau15p-sbvb484-1-e | Fast | r->f | 581 | 0.060 | 0.577 |
| xcau15p-sbvb484-1-e | Fast | r->r | 6177 | 0.052 | 0.576 |
| xcau15p-sbvb484-1-e | Slow | f->f | 493 | 0.126 | 0.777 |
| xcau15p-sbvb484-1-e | Slow | f->r | 850 | 0.100 | 0.644 |
| xcau15p-sbvb484-1-e | Slow | r->f | 578 | 0.098 | 0.510 |
| xcau15p-sbvb484-1-e | Slow | r->r | 6181 | 0.100 | 0.597 |

## Routing-node fit of fan-out-1 nets (Sobas Eq. 3.12, non-negative least squares)

- xcau10p-sbvb484-1-e SlowMin: 147 nets, RMS residual 0.6 ps; INT_INT_SDQ_60_INT_OUT 48 ps, INT_INT_SDQ_61_INT_OUT 46 ps, BOUNCE_W_0_FT 32 ps, BOUNCE_E_15_FT 32 ps, INT_NODE_IMUX_62_INT_OUT 32 ps, INT_NODE_IMUX_27_INT_OUT 31 ps, IMUX 30 ps, INT_NODE_IMUX_59_INT_OUT 28 ps, INT_NODE_SDQ_40_INT_OUT 26 ps, INT_NODE_SDQ_48_INT_OUT 24 ps, INT_NODE_SDQ_37_INT_OUT 24 ps, CLE_CLE_M_SITE_0_G_O 24 ps, BYPASS 22 ps, INT_NODE_IMUX_11_INT_OUT 20 ps, NN2_E_ 20 ps, INT_NODE_SDQ_69_INT_OUT 19 ps
- xcau10p-sbvb484-1-e Slow: 147 nets, RMS residual 0.8 ps; INT_INT_SDQ_60_INT_OUT 100 ps, INT_INT_SDQ_61_INT_OUT 91 ps, CLE_CLE_M_SITE_0_G_O 65 ps, INT_NODE_IMUX_62_INT_OUT 61 ps, INT_NODE_IMUX_27_INT_OUT 59 ps, NN2_E_ 59 ps, NN1_W_ 58 ps, BOUNCE_E_15_FT 58 ps, INT_NODE_SDQ_40_INT_OUT 57 ps, INT_NODE_IMUX_11_INT_OUT 57 ps, BOUNCE_W_15_FT 56 ps, BOUNCE_W_0_FT 54 ps, INT_NODE_SDQ_37_INT_OUT 52 ps, NN1_E_ 50 ps, BYPASS 48 ps, INT_NODE_IMUX_59_INT_OUT 48 ps
- xcau15p-sbvb484-1-e SlowMin: 147 nets, RMS residual 0.6 ps; INT_INT_SDQ_60_INT_OUT 48 ps, INT_INT_SDQ_61_INT_OUT 46 ps, BOUNCE_W_0_FT 32 ps, BOUNCE_E_15_FT 32 ps, INT_NODE_IMUX_62_INT_OUT 32 ps, INT_NODE_IMUX_27_INT_OUT 31 ps, IMUX 30 ps, INT_NODE_IMUX_59_INT_OUT 28 ps, INT_NODE_SDQ_40_INT_OUT 26 ps, INT_NODE_SDQ_48_INT_OUT 24 ps, INT_NODE_SDQ_37_INT_OUT 24 ps, CLE_CLE_M_SITE_0_G_O 24 ps, BYPASS 22 ps, INT_NODE_IMUX_11_INT_OUT 20 ps, NN2_E_ 20 ps, INT_NODE_SDQ_69_INT_OUT 19 ps
- xcau15p-sbvb484-1-e Slow: 147 nets, RMS residual 0.8 ps; INT_INT_SDQ_60_INT_OUT 100 ps, INT_INT_SDQ_61_INT_OUT 91 ps, CLE_CLE_M_SITE_0_G_O 65 ps, INT_NODE_IMUX_62_INT_OUT 61 ps, INT_NODE_IMUX_27_INT_OUT 59 ps, NN2_E_ 59 ps, NN1_W_ 58 ps, BOUNCE_E_15_FT 58 ps, INT_NODE_SDQ_40_INT_OUT 57 ps, INT_NODE_IMUX_11_INT_OUT 57 ps, BOUNCE_W_15_FT 56 ps, BOUNCE_W_0_FT 54 ps, INT_NODE_SDQ_37_INT_OUT 52 ps, NN1_E_ 50 ps, BYPASS 48 ps, INT_NODE_IMUX_59_INT_OUT 48 ps
