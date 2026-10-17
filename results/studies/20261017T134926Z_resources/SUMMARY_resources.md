<!-- study: 20261017T134926Z_resources | code 2436ade | manifest sha256 fe9e2ce599d5 | status complete_with_errors | analysis code c37a49a -->
# Run 5: input-pin delay separated from routing

**Errors in run_info.txt:**
- `ERROR: can't use empty string as operand of "-"`
- `ERROR: can't use empty string as operand of "-"`

## Pin delay relative to A6 (LUT6 chains, identical fixed placements)
dnet: extra delay booked in the net into the LUT; dlut: extra delay booked in the LUT cell.

| part | corner | pin | net ns | LUT ns | dnet ns | dlut ns | total ns | booked as net |
|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | Fast | A1 | 0.375 | 0.056 | +0.218 | +0.000 | +0.218 | 1.00 |
| xc7a35tcpg236-1 | Fast | A2 | 0.364 | 0.056 | +0.206 | +0.000 | +0.206 | 1.00 |
| xc7a35tcpg236-1 | Fast | A3 | 0.269 | 0.056 | +0.112 | +0.000 | +0.112 | 1.00 |
| xc7a35tcpg236-1 | Fast | A4 | 0.251 | 0.056 | +0.093 | +0.000 | +0.093 | 1.00 |
| xc7a35tcpg236-1 | Fast | A5 | 0.173 | 0.056 | +0.016 | +0.000 | +0.016 | 1.00 |
| xc7a35tcpg236-1 | Fast | A6 | 0.158 | 0.056 | +0.000 | +0.000 | +0.000 | – |
| xc7a35tcpg236-1 | Slow | A1 | 0.898 | 0.124 | +0.528 | +0.000 | +0.528 | 1.00 |
| xc7a35tcpg236-1 | Slow | A2 | 0.903 | 0.124 | +0.533 | +0.000 | +0.533 | 1.00 |
| xc7a35tcpg236-1 | Slow | A3 | 0.673 | 0.124 | +0.303 | +0.000 | +0.303 | 1.00 |
| xc7a35tcpg236-1 | Slow | A4 | 0.652 | 0.124 | +0.282 | +0.000 | +0.282 | 1.00 |
| xc7a35tcpg236-1 | Slow | A5 | 0.431 | 0.124 | +0.061 | +0.000 | +0.061 | 1.00 |
| xc7a35tcpg236-1 | Slow | A6 | 0.370 | 0.124 | +0.000 | +0.000 | +0.000 | – |
| xc7a35tcpg236-1 | SlowMin | A1 | 0.736 | 0.100 | +0.425 | +0.000 | +0.425 | 1.00 |
| xc7a35tcpg236-1 | SlowMin | A2 | 0.741 | 0.100 | +0.431 | +0.000 | +0.431 | 1.00 |
| xc7a35tcpg236-1 | SlowMin | A3 | 0.553 | 0.100 | +0.243 | +0.000 | +0.243 | 1.00 |
| xc7a35tcpg236-1 | SlowMin | A4 | 0.538 | 0.100 | +0.228 | +0.000 | +0.228 | 1.00 |
| xc7a35tcpg236-1 | SlowMin | A5 | 0.358 | 0.100 | +0.047 | +0.000 | +0.047 | 1.00 |
| xc7a35tcpg236-1 | SlowMin | A6 | 0.310 | 0.100 | +0.000 | +0.000 | +0.000 | – |
| xczu3eg-sbva484-1-i | Fast | A1 | 0.102 | 0.093 | +0.024 | +0.072 | +0.096 | 0.25 |
| xczu3eg-sbva484-1-i | Fast | A2 | 0.093 | 0.077 | +0.015 | +0.056 | +0.071 | 0.21 |
| xczu3eg-sbva484-1-i | Fast | A3 | 0.086 | 0.061 | +0.007 | +0.040 | +0.047 | 0.15 |
| xczu3eg-sbva484-1-i | Fast | A4 | 0.061 | 0.052 | -0.018 | +0.031 | +0.013 | -1.37 |
| xczu3eg-sbva484-1-i | Fast | A5 | 0.082 | 0.034 | +0.004 | +0.013 | +0.016 | 0.22 |
| xczu3eg-sbva484-1-i | Fast | A6 | 0.079 | 0.021 | +0.000 | +0.000 | +0.000 | – |
| xczu3eg-sbva484-1-i | Slow | A1 | 0.173 | 0.177 | +0.035 | +0.138 | +0.173 | 0.20 |
| xczu3eg-sbva484-1-i | Slow | A2 | 0.160 | 0.149 | +0.022 | +0.110 | +0.132 | 0.17 |
| xczu3eg-sbva484-1-i | Slow | A3 | 0.150 | 0.115 | +0.012 | +0.076 | +0.088 | 0.14 |
| xczu3eg-sbva484-1-i | Slow | A4 | 0.106 | 0.099 | -0.032 | +0.060 | +0.028 | -1.14 |
| xczu3eg-sbva484-1-i | Slow | A5 | 0.143 | 0.063 | +0.005 | +0.024 | +0.029 | 0.17 |
| xczu3eg-sbva484-1-i | Slow | A6 | 0.138 | 0.039 | +0.000 | +0.000 | +0.000 | – |
| xczu3eg-sbva484-1-i | SlowMin | A1 | 0.100 | 0.115 | +0.018 | +0.088 | +0.105 | 0.17 |
| xczu3eg-sbva484-1-i | SlowMin | A2 | 0.091 | 0.100 | +0.009 | +0.073 | +0.081 | 0.10 |
| xczu3eg-sbva484-1-i | SlowMin | A3 | 0.090 | 0.081 | +0.007 | +0.054 | +0.061 | 0.12 |
| xczu3eg-sbva484-1-i | SlowMin | A4 | 0.065 | 0.070 | -0.017 | +0.043 | +0.025 | -0.68 |
| xczu3eg-sbva484-1-i | SlowMin | A5 | 0.083 | 0.044 | +0.001 | +0.016 | +0.017 | 0.03 |
| xczu3eg-sbva484-1-i | SlowMin | A6 | 0.082 | 0.028 | +0.000 | +0.000 | +0.000 | – |

Sobas 2023, Table 3.3 (p.118), ZU3EG, relative to A6: A1 90 ps, A2 77 ps, A3 55 ps, A4 48 ps, A5 17 ps.
- xczu3eg-sbva484-1-i Fast: this run A1 96, A2 70, A3 47, A4 13, A5 16 ps; correlation with Table 3.3 0.92.
- xczu3eg-sbva484-1-i Slow: this run A1 173, A2 132, A3 88, A4 28, A5 29 ps; correlation with Table 3.3 0.93.
- xczu3eg-sbva484-1-i SlowMin: this run A1 105, A2 81, A3 61, A4 25, A5 17 ps; correlation with Table 3.3 0.96.

## Oscillator chains: net share before and after the pin correction
| part | corner | style | locked pin | placement | pins used | LUT ns | net ns | f_RO | f_RO corrected |
|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | Fast | dual | - | column | A1×3 A2×4 | 0.102 | 0.355 | 0.776 | 0.315 |
| xc7a35tcpg236-1 | Fast | dual | - | free | A1×3 A2×4 | 0.105 | 0.340 | 0.765 | 0.289 |
| xc7a35tcpg236-1 | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.100 | 0.398 | 0.799 | 0.376 |
| xc7a35tcpg236-1 | Fast | lut1 | - | column | A4×1 A5×2 A6×4 | 0.056 | 0.115 | 0.672 | 0.567 |
| xc7a35tcpg236-1 | Fast | lut1 | - | free | A6×7 | 0.056 | 0.080 | 0.589 | 0.589 |
| xc7a35tcpg236-1 | Fast | lut1 | - | one_per_slice | A5×7 | 0.056 | 0.165 | 0.747 | 0.675 |
| xc7a35tcpg236-1 | Fast | lut6 | A1 | column | A1×7 | 0.056 | 0.349 | 0.862 | 0.325 |
| xc7a35tcpg236-1 | Fast | lut6 | A1 | free | A1×7 | 0.056 | 0.296 | 0.841 | 0.224 |
| xc7a35tcpg236-1 | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.056 | 0.401 | 0.877 | 0.401 |
| xc7a35tcpg236-1 | Fast | lut6 | A2 | column | A2×7 | 0.056 | 0.355 | 0.864 | 0.361 |
| xc7a35tcpg236-1 | Fast | lut6 | A2 | free | A2×7 | 0.056 | 0.297 | 0.841 | 0.257 |
| xc7a35tcpg236-1 | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.056 | 0.373 | 0.869 | 0.389 |
| xc7a35tcpg236-1 | Fast | lut6 | A3 | column | A3×7 | 0.056 | 0.283 | 0.835 | 0.505 |
| xc7a35tcpg236-1 | Fast | lut6 | A3 | free | A3×7 | 0.056 | 0.230 | 0.804 | 0.413 |
| xc7a35tcpg236-1 | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.056 | 0.256 | 0.821 | 0.462 |
| xc7a35tcpg236-1 | Fast | lut6 | A4 | column | A4×7 | 0.056 | 0.234 | 0.807 | 0.485 |
| xc7a35tcpg236-1 | Fast | lut6 | A4 | free | A4×7 | 0.056 | 0.201 | 0.782 | 0.420 |
| xc7a35tcpg236-1 | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.056 | 0.268 | 0.827 | 0.539 |
| xc7a35tcpg236-1 | Fast | lut6 | A5 | column | A5×7 | 0.056 | 0.182 | 0.764 | 0.698 |
| xc7a35tcpg236-1 | Fast | lut6 | A5 | free | A5×7 | 0.056 | 0.155 | 0.734 | 0.660 |
| xc7a35tcpg236-1 | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.056 | 0.165 | 0.747 | 0.675 |
| xc7a35tcpg236-1 | Fast | lut6 | A6 | column | A6×7 | 0.056 | 0.126 | 0.693 | 0.693 |
| xc7a35tcpg236-1 | Fast | lut6 | A6 | free | A6×7 | 0.056 | 0.080 | 0.589 | 0.589 |
| xc7a35tcpg236-1 | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.056 | 0.189 | 0.771 | 0.771 |
| xc7a35tcpg236-1 | Slow | dual | - | column | A1×3 A2×4 | 0.253 | 0.865 | 0.774 | 0.299 |
| xc7a35tcpg236-1 | Slow | dual | - | free | A1×3 A2×4 | 0.258 | 0.808 | 0.758 | 0.260 |
| xc7a35tcpg236-1 | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.251 | 0.951 | 0.791 | 0.350 |
| xc7a35tcpg236-1 | Slow | lut1 | - | column | A4×1 A5×2 A6×4 | 0.124 | 0.288 | 0.699 | 0.560 |
| xc7a35tcpg236-1 | Slow | lut1 | - | free | A6×7 | 0.124 | 0.201 | 0.619 | 0.619 |
| xc7a35tcpg236-1 | Slow | lut1 | - | one_per_slice | A5×7 | 0.124 | 0.402 | 0.764 | 0.649 |
| xc7a35tcpg236-1 | Slow | lut6 | A1 | column | A1×7 | 0.124 | 0.850 | 0.873 | 0.330 |
| xc7a35tcpg236-1 | Slow | lut6 | A1 | free | A1×7 | 0.124 | 0.727 | 0.854 | 0.234 |
| xc7a35tcpg236-1 | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.124 | 0.946 | 0.884 | 0.391 |
| xc7a35tcpg236-1 | Slow | lut6 | A2 | column | A2×7 | 0.124 | 0.873 | 0.876 | 0.341 |
| xc7a35tcpg236-1 | Slow | lut6 | A2 | free | A2×7 | 0.124 | 0.718 | 0.853 | 0.220 |
| xc7a35tcpg236-1 | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.124 | 0.933 | 0.883 | 0.378 |
| xc7a35tcpg236-1 | Slow | lut6 | A3 | column | A3×7 | 0.124 | 0.712 | 0.852 | 0.489 |
| xc7a35tcpg236-1 | Slow | lut6 | A3 | free | A3×7 | 0.124 | 0.586 | 0.825 | 0.398 |
| xc7a35tcpg236-1 | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.124 | 0.634 | 0.836 | 0.437 |
| xc7a35tcpg236-1 | Slow | lut6 | A4 | column | A4×7 | 0.124 | 0.594 | 0.827 | 0.434 |
| xc7a35tcpg236-1 | Slow | lut6 | A4 | free | A4×7 | 0.124 | 0.513 | 0.805 | 0.363 |
| xc7a35tcpg236-1 | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.124 | 0.710 | 0.851 | 0.513 |
| xc7a35tcpg236-1 | Slow | lut6 | A5 | column | A5×7 | 0.124 | 0.459 | 0.787 | 0.683 |
| xc7a35tcpg236-1 | Slow | lut6 | A5 | free | A5×7 | 0.124 | 0.385 | 0.757 | 0.638 |
| xc7a35tcpg236-1 | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.124 | 0.402 | 0.764 | 0.649 |
| xc7a35tcpg236-1 | Slow | lut6 | A6 | column | A6×7 | 0.124 | 0.304 | 0.710 | 0.710 |
| xc7a35tcpg236-1 | Slow | lut6 | A6 | free | A6×7 | 0.124 | 0.201 | 0.619 | 0.619 |
| xc7a35tcpg236-1 | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.124 | 0.436 | 0.779 | 0.779 |
| xc7a35tcpg236-1 | SlowMin | dual | - | column | A1×3 A2×4 | 0.204 | 0.709 | 0.777 | 0.307 |
| xc7a35tcpg236-1 | SlowMin | dual | - | free | A1×3 A2×4 | 0.208 | 0.644 | 0.756 | 0.253 |
| xc7a35tcpg236-1 | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.203 | 0.781 | 0.794 | 0.358 |
| xc7a35tcpg236-1 | SlowMin | lut1 | - | column | A4×1 A5×2 A6×4 | 0.100 | 0.240 | 0.706 | 0.570 |
| xc7a35tcpg236-1 | SlowMin | lut1 | - | free | A6×7 | 0.100 | 0.169 | 0.629 | 0.629 |
| xc7a35tcpg236-1 | SlowMin | lut1 | - | one_per_slice | A5×7 | 0.100 | 0.334 | 0.770 | 0.661 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A1 | column | A1×7 | 0.100 | 0.695 | 0.874 | 0.339 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A1 | free | A1×7 | 0.100 | 0.592 | 0.856 | 0.241 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.100 | 0.776 | 0.886 | 0.400 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A2 | column | A2×7 | 0.100 | 0.716 | 0.877 | 0.349 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A2 | free | A2×7 | 0.100 | 0.586 | 0.854 | 0.226 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.100 | 0.767 | 0.885 | 0.387 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A3 | column | A3×7 | 0.100 | 0.585 | 0.854 | 0.500 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A3 | free | A3×7 | 0.100 | 0.467 | 0.824 | 0.395 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.100 | 0.521 | 0.839 | 0.448 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A4 | column | A4×7 | 0.100 | 0.489 | 0.830 | 0.443 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A4 | free | A4×7 | 0.100 | 0.422 | 0.808 | 0.372 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.100 | 0.587 | 0.854 | 0.523 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A5 | column | A5×7 | 0.100 | 0.381 | 0.792 | 0.694 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A5 | free | A5×7 | 0.100 | 0.320 | 0.762 | 0.650 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.100 | 0.334 | 0.770 | 0.661 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A6 | column | A6×7 | 0.100 | 0.255 | 0.719 | 0.719 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A6 | free | A6×7 | 0.100 | 0.169 | 0.629 | 0.629 |
| xc7a35tcpg236-1 | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.100 | 0.365 | 0.785 | 0.785 |
| xczu3eg-sbva484-1-i | Fast | dual | - | column | A1×3 A2×4 | 0.090 | 0.118 | 0.567 | 0.478 |
| xczu3eg-sbva484-1-i | Fast | dual | - | free | A1×3 A2×4 | 0.090 | 0.100 | 0.527 | 0.429 |
| xczu3eg-sbva484-1-i | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.091 | 0.135 | 0.597 | 0.514 |
| xczu3eg-sbva484-1-i | Fast | lut1 | - | column | A4×2 A5×3 A6×2 | 0.035 | 0.043 | 0.553 | 0.598 |
| xczu3eg-sbva484-1-i | Fast | lut1 | - | free | A5×2 A6×5 | 0.025 | 0.039 | 0.612 | 0.596 |
| xczu3eg-sbva484-1-i | Fast | lut1 | - | one_per_slice | A4×6 A6×1 | 0.048 | 0.068 | 0.589 | 0.722 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A1 | column | A1×7 | 0.093 | 0.090 | 0.493 | 0.364 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A1 | free | A1×7 | 0.093 | 0.052 | 0.361 | 0.198 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.094 | 0.114 | 0.548 | 0.434 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A2 | column | A2×7 | 0.076 | 0.082 | 0.517 | 0.423 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A2 | free | A2×7 | 0.076 | 0.047 | 0.380 | 0.260 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.077 | 0.105 | 0.577 | 0.496 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A3 | column | A3×7 | 0.060 | 0.077 | 0.560 | 0.509 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A3 | free | A3×7 | 0.061 | 0.050 | 0.454 | 0.391 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.061 | 0.094 | 0.607 | 0.562 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A4 | column | A4×7 | 0.052 | 0.057 | 0.524 | 0.688 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A4 | free | A4×7 | 0.052 | 0.048 | 0.476 | 0.656 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.052 | 0.064 | 0.552 | 0.706 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A5 | column | A5×7 | 0.033 | 0.069 | 0.676 | 0.642 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A5 | free | A5×7 | 0.033 | 0.049 | 0.593 | 0.550 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.034 | 0.095 | 0.736 | 0.709 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A6 | column | A6×7 | 0.021 | 0.063 | 0.750 | 0.750 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A6 | free | A6×7 | 0.021 | 0.043 | 0.671 | 0.671 |
| xczu3eg-sbva484-1-i | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.021 | 0.094 | 0.818 | 0.818 |
| xczu3eg-sbva484-1-i | Slow | dual | - | column | A1×3 A2×4 | 0.171 | 0.191 | 0.529 | 0.452 |
| xczu3eg-sbva484-1-i | Slow | dual | - | free | A1×3 A2×4 | 0.170 | 0.159 | 0.483 | 0.399 |
| xczu3eg-sbva484-1-i | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.171 | 0.221 | 0.563 | 0.492 |
| xczu3eg-sbva484-1-i | Slow | lut1 | - | column | A4×2 A5×3 A6×2 | 0.066 | 0.074 | 0.527 | 0.578 |
| xczu3eg-sbva484-1-i | Slow | lut1 | - | free | A5×2 A6×5 | 0.046 | 0.066 | 0.588 | 0.575 |
| xczu3eg-sbva484-1-i | Slow | lut1 | - | one_per_slice | A4×6 A6×1 | 0.091 | 0.119 | 0.565 | 0.696 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A1 | column | A1×7 | 0.176 | 0.153 | 0.465 | 0.358 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A1 | free | A1×7 | 0.177 | 0.086 | 0.328 | 0.194 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.179 | 0.193 | 0.519 | 0.425 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A2 | column | A2×7 | 0.148 | 0.142 | 0.489 | 0.413 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A2 | free | A2×7 | 0.149 | 0.077 | 0.342 | 0.245 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.150 | 0.178 | 0.543 | 0.476 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A3 | column | A3×7 | 0.115 | 0.135 | 0.541 | 0.492 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A3 | free | A3×7 | 0.115 | 0.085 | 0.425 | 0.363 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.116 | 0.165 | 0.588 | 0.544 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A4 | column | A4×7 | 0.099 | 0.101 | 0.504 | 0.665 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A4 | free | A4×7 | 0.099 | 0.080 | 0.448 | 0.627 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.100 | 0.111 | 0.526 | 0.678 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A5 | column | A5×7 | 0.063 | 0.121 | 0.660 | 0.634 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A5 | free | A5×7 | 0.063 | 0.083 | 0.567 | 0.534 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.064 | 0.164 | 0.719 | 0.698 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A6 | column | A6×7 | 0.039 | 0.109 | 0.738 | 0.738 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A6 | free | A6×7 | 0.039 | 0.074 | 0.655 | 0.655 |
| xczu3eg-sbva484-1-i | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.040 | 0.167 | 0.807 | 0.807 |
| xczu3eg-sbva484-1-i | SlowMin | dual | - | column | A1×3 A2×4 | 0.107 | 0.113 | 0.514 | 0.457 |
| xczu3eg-sbva484-1-i | SlowMin | dual | - | free | A1×3 A2×4 | 0.106 | 0.097 | 0.478 | 0.417 |
| xczu3eg-sbva484-1-i | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.106 | 0.130 | 0.551 | 0.499 |
| xczu3eg-sbva484-1-i | SlowMin | lut1 | - | column | A4×2 A5×3 A6×2 | 0.046 | 0.048 | 0.511 | 0.561 |
| xczu3eg-sbva484-1-i | SlowMin | lut1 | - | free | A5×2 A6×5 | 0.032 | 0.043 | 0.574 | 0.572 |
| xczu3eg-sbva484-1-i | SlowMin | lut1 | - | one_per_slice | A4×6 A6×1 | 0.065 | 0.072 | 0.526 | 0.634 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A1 | column | A1×7 | 0.114 | 0.092 | 0.447 | 0.361 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A1 | free | A1×7 | 0.114 | 0.057 | 0.332 | 0.230 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.116 | 0.108 | 0.482 | 0.403 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A2 | column | A2×7 | 0.100 | 0.082 | 0.451 | 0.404 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A2 | free | A2×7 | 0.100 | 0.052 | 0.343 | 0.288 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.101 | 0.100 | 0.498 | 0.455 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A3 | column | A3×7 | 0.081 | 0.082 | 0.505 | 0.461 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A3 | free | A3×7 | 0.080 | 0.055 | 0.406 | 0.353 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.082 | 0.097 | 0.542 | 0.502 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A4 | column | A4×7 | 0.070 | 0.063 | 0.474 | 0.604 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A4 | free | A4×7 | 0.069 | 0.051 | 0.424 | 0.568 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.071 | 0.068 | 0.489 | 0.613 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A5 | column | A5×7 | 0.043 | 0.072 | 0.626 | 0.621 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A5 | free | A5×7 | 0.043 | 0.053 | 0.550 | 0.544 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.044 | 0.094 | 0.681 | 0.677 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A6 | column | A6×7 | 0.027 | 0.067 | 0.712 | 0.712 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A6 | free | A6×7 | 0.027 | 0.048 | 0.638 | 0.638 |
| xczu3eg-sbva484-1-i | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.028 | 0.098 | 0.778 | 0.778 |

## Designs: median of the 50 worst paths (DSP/BRAM paths excluded)
| design | part | corner | paths | with CARRY | f_path | f_path corrected | corrected, LUT-only paths | LUT input pins on these paths |
|---|---|---|---|---|---|---|---|---|
| aes | xc7a35tcpg236-1 | Fast | 50 | 0 | 0.844 | 0.701 | 0.701 | A1×27 A2×70 A3×23 A4×73 A5×79 A6×178 |
| aes | xc7a35tcpg236-1 | Slow | 50 | 0 | 0.829 | 0.612 | 0.612 | A1×27 A2×85 A3×54 A4×57 A5×85 A6×142 |
| aes | xczu3eg-sbva484-1-i | Fast | 50 | 0 | 0.841 | 0.825 | 0.825 | A1×51 A2×77 A3×33 A4×74 A5×83 A6×28 |
| aes | xczu3eg-sbva484-1-i | Slow | 50 | 0 | 0.753 | 0.738 | 0.738 | A1×95 A2×85 A3×32 A4×77 A5×111 A6×12 |
| biriscv | xc7a35tcpg236-1 | Fast | 50 | 50 | 0.775 | 0.707 | nan | A1×128 A2×51 A3×67 A4×100 A5×229 A6×304 |
| biriscv | xc7a35tcpg236-1 | Slow | 50 | 50 | 0.792 | 0.520 | nan | A1×173 A2×59 A3×67 A4×120 A5×274 A6×197 |
| biriscv | xczu3eg-sbva484-1-i | Fast | 50 | 50 | 0.745 | 0.719 | nan | A1×68 A2×214 A3×42 A4×90 A5×245 A6×116 |
| biriscv | xczu3eg-sbva484-1-i | Slow | 50 | 50 | 0.728 | 0.708 | nan | A1×68 A2×227 A3×60 A4×101 A5×233 A6×86 |
| blake2s | xc7a35tcpg236-1 | Fast | 50 | 50 | 0.598 | 0.582 | nan | A2×16 A3×2 A4×20 A5×196 A6×366 |
| blake2s | xc7a35tcpg236-1 | Slow | 50 | 50 | 0.568 | 0.468 | nan | A1×30 A2×70 A3×2 A4×49 A5×137 A6×306 |
| blake2s | xczu3eg-sbva484-1-i | Fast | 50 | 50 | 0.637 | 0.623 | nan | A1×75 A2×65 A3×49 A4×55 A5×239 A6×99 |
| blake2s | xczu3eg-sbva484-1-i | Slow | 50 | 50 | 0.649 | 0.649 | nan | A1×63 A2×43 A3×72 A4×101 A5×219 A6×90 |
| chacha | xc7a35tcpg236-1 | Fast | 50 | 50 | 0.532 | 0.492 | nan | A1×13 A2×37 A3×2 A4×5 A5×100 A6×229 |
| chacha | xc7a35tcpg236-1 | Slow | 50 | 50 | 0.478 | 0.427 | nan | A1×21 A2×29 A3×1 A4×5 A5×89 A6×231 |
| chacha | xczu3eg-sbva484-1-i | Fast | 50 | 50 | 0.616 | 0.599 | nan | A1×97 A2×10 A3×54 A4×16 A5×78 A6×145 |
| chacha | xczu3eg-sbva484-1-i | Slow | 50 | 50 | 0.620 | 0.607 | nan | A1×96 A2×10 A3×55 A4×16 A5×80 A6×143 |
| fpu_add | xc7a35tcpg236-1 | Fast | 50 | 19 | 0.799 | 0.710 | 0.720 | A1×38 A2×32 A4×2 A5×65 A6×46 |
| fpu_add | xc7a35tcpg236-1 | Slow | 50 | 32 | 0.442 | 0.273 | 0.566 | A1×77 A2×14 A3×5 A4×2 A5×31 A6×24 |
| fpu_add | xczu3eg-sbva484-1-i | Fast | 50 | 22 | 0.713 | 0.659 | 0.661 | A1×76 A2×22 A3×8 A4×30 A5×30 A6×18 |
| fpu_add | xczu3eg-sbva484-1-i | Slow | 50 | 29 | 0.627 | 0.617 | 0.657 | A1×55 A2×29 A3×8 A4×8 A5×55 A6×8 |
| picorv32 | xc7a35tcpg236-1 | Fast | 50 | 1 | 0.794 | 0.661 | 0.661 | A2×50 A3×2 A4×59 A5×116 A6×22 |
| picorv32 | xc7a35tcpg236-1 | Slow | 50 | 2 | 0.767 | 0.505 | 0.504 | A2×98 A3×2 A4×62 A5×72 A6×14 |
| picorv32 | xczu3eg-sbva484-1-i | Fast | 50 | 6 | 0.760 | 0.734 | 0.736 | A1×75 A2×3 A3×19 A4×20 A5×7 A6×55 |
| picorv32 | xczu3eg-sbva484-1-i | Slow | 50 | 6 | 0.747 | 0.727 | 0.727 | A1×74 A2×4 A3×21 A4×22 A5×7 A6×57 |
| serv | xc7a35tcpg236-1 | Fast | 50 | 0 | 0.751 | 0.575 | 0.575 | A2×42 A3×53 A4×19 A5×89 A6×9 |
| serv | xc7a35tcpg236-1 | Slow | 50 | 0 | 0.731 | 0.514 | 0.514 | A2×40 A3×54 A4×19 A5×96 A6×9 |
| serv | xczu3eg-sbva484-1-i | Fast | 50 | 0 | 0.749 | 0.771 | 0.771 | A1×20 A2×19 A3×21 A4×54 A5×52 A6×43 |
| serv | xczu3eg-sbva484-1-i | Slow | 50 | 0 | 0.749 | 0.768 | 0.768 | A1×39 A2×17 A3×24 A4×39 A5×55 A6×30 |
| sha256 | xc7a35tcpg236-1 | Fast | 50 | 50 | 0.630 | 0.566 | nan | A2×38 A3×12 A4×62 A5×62 A6×237 |
| sha256 | xc7a35tcpg236-1 | Slow | 50 | 50 | 0.574 | 0.471 | nan | A2×38 A3×50 A4×66 A5×65 A6×200 |
| sha256 | xczu3eg-sbva484-1-i | Fast | 50 | 50 | 0.632 | 0.619 | nan | A1×100 A2×46 A3×39 A4×107 A5×130 A6×79 |
| sha256 | xczu3eg-sbva484-1-i | Slow | 50 | 50 | 0.611 | 0.599 | nan | A1×94 A2×53 A3×43 A4×109 A5×110 A6×82 |
| sha512 | xc7a35tcpg236-1 | Fast | 50 | 50 | 0.567 | 0.544 | nan | A4×31 A5×197 A6×308 |
| sha512 | xc7a35tcpg236-1 | Slow | 50 | 50 | 0.537 | 0.490 | nan | A1×16 A4×51 A5×215 A6×212 |
| sha512 | xczu3eg-sbva484-1-i | Fast | 50 | 50 | 0.641 | 0.620 | nan | A1×27 A2×148 A3×34 A4×39 A5×128 A6×212 |
| sha512 | xczu3eg-sbva484-1-i | Slow | 50 | 50 | 0.615 | 0.602 | nan | A1×9 A2×195 A3×11 A4×37 A5×140 A6×190 |
| xgmii_tx | xc7a35tcpg236-1 | Fast | 50 | 0 | 0.792 | 0.698 | 0.698 | A1×21 A2×13 A3×20 A4×42 A5×55 A6×59 |
| xgmii_tx | xc7a35tcpg236-1 | Slow | 50 | 0 | 0.750 | 0.568 | 0.568 | A1×25 A2×21 A3×19 A4×53 A5×61 A6×66 |
| xgmii_tx | xczu3eg-sbva484-1-i | Fast | 50 | 0 | 0.802 | 0.787 | 0.787 | A1×55 A2×22 A3×22 A4×23 A5×48 A6×20 |
| xgmii_tx | xczu3eg-sbva484-1-i | Slow | 50 | 0 | 0.783 | 0.769 | 0.769 | A1×51 A2×26 A3×26 A4×26 A5×49 A6×16 |

## Composition factor, before and after the pin correction
r ∈ [0.4737, 0.6667]; dense placements (column, one_per_slice, free); f_path over the design medians.

| part | corner | oscillator chain | f_RO | f_path | ρ | f_RO corrected | f_path corrected | ρ corrected |
|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | Slow | all styles | 0.619–0.884 | 0.442–0.829 | 0.836–1.435 | 0.220–0.779 | 0.273–0.612 | 0.766–1.451 |
| xc7a35tcpg236-1 | Slow | dual (Coutet packing) | 0.758–0.791 | 0.442–0.829 | 0.938–1.314 | 0.260–0.350 | 0.273–0.612 | 0.785–1.050 |
| xc7a35tcpg236-1 | Slow | lut1 | 0.619–0.764 | 0.442–0.829 | 0.836–1.284 | 0.560–0.649 | 0.273–0.612 | 0.961–1.301 |
| xc7a35tcpg236-1 | Fast | all styles | 0.589–0.877 | 0.532–0.844 | 0.805–1.338 | 0.224–0.771 | 0.492–0.710 | 0.710–1.248 |
| xc7a35tcpg236-1 | Fast | dual (Coutet packing) | 0.765–0.799 | 0.532–0.844 | 0.930–1.243 | 0.289–0.376 | 0.492–0.710 | 0.739–0.956 |
| xc7a35tcpg236-1 | Fast | lut1 | 0.589–0.747 | 0.532–0.844 | 0.805–1.186 | 0.567–0.675 | 0.492–0.710 | 0.893–1.150 |
| xczu3eg-sbva484-1-i | Slow | all styles | 0.328–0.807 | 0.611–0.783 | 0.710–1.179 | 0.194–0.807 | 0.599–0.769 | 0.663–1.190 |
| xczu3eg-sbva484-1-i | Slow | dual (Coutet packing) | 0.483–0.563 | 0.611–0.783 | 0.788–0.980 | 0.399–0.492 | 0.599–0.769 | 0.753–0.957 |
| xczu3eg-sbva484-1-i | Slow | lut1 | 0.527–0.588 | 0.611–0.783 | 0.814–0.990 | 0.575–0.696 | 0.599–0.769 | 0.854–1.080 |
| xczu3eg-sbva484-1-i | Fast | all styles | 0.361–0.818 | 0.616–0.841 | 0.688–1.186 | 0.198–0.818 | 0.599–0.825 | 0.632–1.202 |
| xczu3eg-sbva484-1-i | Fast | dual (Coutet packing) | 0.527–0.597 | 0.616–0.841 | 0.771–0.992 | 0.429–0.514 | 0.599–0.825 | 0.731–0.966 |
| xczu3eg-sbva484-1-i | Fast | lut1 | 0.553–0.612 | 0.616–0.841 | 0.786–0.998 | 0.596–0.722 | 0.599–0.825 | 0.824–1.104 |

## LUT arc delay by slice output (finding A5)
All LUT arcs on the reported design paths; 'slow' = booked above 2 x the smallest LUT arc of the part/corner.
If the slow class is the output mux, xMUX rows have slow share near 1 and direct rows near 0.

| part | corner | LUT output | arcs | median ns | min ns | max ns | slow share |
|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | Fast | direct | 5318 | 0.056 | 0.056 | 0.148 | 0.305 |
| xc7a35tcpg236-1 | Fast | intrasite | 1944 | 0.056 | 0.052 | 0.148 | 0.235 |
| xc7a35tcpg236-1 | Fast | xMUX | 412 | 0.055 | 0.052 | 0.140 | 0.049 |
| xc7a35tcpg236-1 | Slow | direct | 5277 | 0.124 | 0.124 | 0.355 | 0.308 |
| xc7a35tcpg236-1 | Slow | intrasite | 1951 | 0.124 | 0.116 | 0.355 | 0.262 |
| xc7a35tcpg236-1 | Slow | xMUX | 429 | 0.150 | 0.116 | 0.361 | 0.207 |
| xczu3eg-sbva484-1-i | Fast | direct | 2661 | 0.034 | 0.021 | 0.096 | 0.475 |
| xczu3eg-sbva484-1-i | Fast | intrasite | 79 | 0.067 | 0.045 | 0.112 | 1.000 |
| xczu3eg-sbva484-1-i | Fast | xMUX | 4826 | 0.053 | 0.021 | 0.112 | 0.551 |
| xczu3eg-sbva484-1-i | Slow | direct | 2543 | 0.098 | 0.038 | 0.182 | 0.554 |
| xczu3eg-sbva484-1-i | Slow | intrasite | 85 | 0.085 | 0.080 | 0.205 | 1.000 |
| xczu3eg-sbva484-1-i | Slow | xMUX | 5021 | 0.100 | 0.038 | 0.205 | 0.569 |

## LUT arc delay by input -> output edge (finding A5, edge dependence of the booking)
If the slow class is an edge-dependent arc, its share differs strongly between the four edge pairs.

| part | corner | input -> output edge | arcs | median ns | slow share |
|---|---|---|---|---|---|
| xc7a35tcpg236-1 | Fast | f->f | 608 | 0.056 | 0.113 |
| xc7a35tcpg236-1 | Fast | f->r | 814 | 0.056 | 0.134 |
| xc7a35tcpg236-1 | Fast | r->f | 517 | 0.056 | 0.433 |
| xc7a35tcpg236-1 | Fast | r->r | 5735 | 0.056 | 0.296 |
| xc7a35tcpg236-1 | Slow | f->f | 526 | 0.124 | 0.133 |
| xc7a35tcpg236-1 | Slow | f->r | 852 | 0.124 | 0.212 |
| xc7a35tcpg236-1 | Slow | r->f | 521 | 0.124 | 0.386 |
| xc7a35tcpg236-1 | Slow | r->r | 5758 | 0.124 | 0.308 |
| xczu3eg-sbva484-1-i | Fast | f->f | 460 | 0.034 | 0.426 |
| xczu3eg-sbva484-1-i | Fast | f->r | 697 | 0.060 | 0.659 |
| xczu3eg-sbva484-1-i | Fast | r->f | 519 | 0.034 | 0.437 |
| xczu3eg-sbva484-1-i | Fast | r->r | 5890 | 0.052 | 0.530 |
| xczu3eg-sbva484-1-i | Slow | f->f | 473 | 0.064 | 0.400 |
| xczu3eg-sbva484-1-i | Slow | f->r | 676 | 0.147 | 0.738 |
| xczu3eg-sbva484-1-i | Slow | r->f | 478 | 0.064 | 0.477 |
| xczu3eg-sbva484-1-i | Slow | r->r | 6022 | 0.100 | 0.570 |

## Routing-node fit of fan-out-1 nets (Sobas Eq. 3.12, non-negative least squares)

- xc7a35tcpg236-1 SlowMin: 147 nets, RMS residual 4.1 ps; pin_A1 411 ps, pin_A2 404 ps, pin_A3 276 ps, pin_A4 224 ps, NW2 170 ps, FAN_ALT 161 ps, BYP_ALT 160 ps, GFAN 154 ps, WL1 154 ps, WR1 143 ps, SS2 121 ps, NL1 120 ps, NR1 118 ps, SL1 116 ps, SR1 111 ps, NE2 92 ps
- xc7a35tcpg236-1 Slow: 147 nets, RMS residual 2.6 ps; pin_A1 512 ps, pin_A2 500 ps, pin_A3 341 ps, pin_A4 276 ps, FAN_ALT 192 ps, BYP_ALT 190 ps, GFAN 185 ps, NW2 165 ps, SE2 158 ps, NE2 154 ps, SR1 153 ps, IMUX 149 ps, SS2 144 ps, NL1 141 ps, SL1 140 ps, NR1 140 ps
- xczu3eg-sbva484-1-i SlowMin: 147 nets, RMS residual 0.7 ps; INT_INT_SDQ_61_INT_OUT 51 ps, NN2_W_ 37 ps, BOUNCE_W_2_FT 33 ps, IMUX 30 ps, INODE_W_3_FT 30 ps, BOUNCE_W_0_FT 28 ps, BOUNCE_W_15_FT 27 ps, INT_NODE_SDQ_85_INT_OUT 26 ps, INT_NODE_SDQ_51_INT_OUT 25 ps, WW1_W_ 25 ps, INT_NODE_IMUX_62_INT_OUT 25 ps, NN1_W_ 22 ps, BYPASS 20 ps, INT_NODE_IMUX_57_INT_OUT 15 ps, pin_A1 14 ps, INT_NODE_IMUX_47_INT_OUT 14 ps
- xczu3eg-sbva484-1-i Slow: 147 nets, RMS residual 1.0 ps; INT_INT_SDQ_61_INT_OUT 105 ps, NN2_W_ 73 ps, WW1_W_ 59 ps, BOUNCE_W_0_FT 59 ps, BOUNCE_W_2_FT 58 ps, INODE_W_3_FT 57 ps, NN1_W_ 52 ps, BOUNCE_W_15_FT 51 ps, INT_NODE_SDQ_85_INT_OUT 51 ps, INT_NODE_IMUX_62_INT_OUT 50 ps, BYPASS 47 ps, INT_NODE_SDQ_51_INT_OUT 42 ps, IMUX 40 ps, pin_A1 22 ps, INT_NODE_IMUX_57_INT_OUT 20 ps, INODE_W_9_FT 19 ps
