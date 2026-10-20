<!-- study: 20261018T091231Z_resources_res_artix7_big | code f91750d | manifest sha256 fe9a739b2a79 | status complete | analysis code dfa4fe8 -->
# Run 5: input-pin delay separated from routing

## Pin delay relative to A6 (LUT6 chains, identical fixed placements)
dnet: extra delay booked in the net into the LUT; dlut: extra delay booked in the LUT cell.

| part | corner | pin | net ns | LUT ns | dnet ns | dlut ns | total ns | booked as net |
|---|---|---|---|---|---|---|---|---|
| xc7a100tcsg324-1 | Fast | A1 | 0.385 | 0.056 | +0.224 | +0.000 | +0.224 | 1.00 |
| xc7a100tcsg324-1 | Fast | A2 | 0.378 | 0.056 | +0.217 | +0.000 | +0.217 | 1.00 |
| xc7a100tcsg324-1 | Fast | A3 | 0.271 | 0.056 | +0.110 | +0.000 | +0.110 | 1.00 |
| xc7a100tcsg324-1 | Fast | A4 | 0.276 | 0.056 | +0.115 | +0.000 | +0.115 | 1.00 |
| xc7a100tcsg324-1 | Fast | A5 | 0.176 | 0.056 | +0.015 | +0.000 | +0.015 | 1.00 |
| xc7a100tcsg324-1 | Fast | A6 | 0.161 | 0.056 | +0.000 | +0.000 | +0.000 | – |
| xc7a100tcsg324-1 | Slow | A1 | 0.924 | 0.124 | +0.538 | +0.000 | +0.538 | 1.00 |
| xc7a100tcsg324-1 | Slow | A2 | 0.909 | 0.124 | +0.523 | +0.000 | +0.523 | 1.00 |
| xc7a100tcsg324-1 | Slow | A3 | 0.679 | 0.124 | +0.293 | +0.000 | +0.293 | 1.00 |
| xc7a100tcsg324-1 | Slow | A4 | 0.681 | 0.124 | +0.295 | +0.000 | +0.295 | 1.00 |
| xc7a100tcsg324-1 | Slow | A5 | 0.443 | 0.124 | +0.057 | +0.000 | +0.057 | 1.00 |
| xc7a100tcsg324-1 | Slow | A6 | 0.386 | 0.124 | +0.000 | +0.000 | +0.000 | – |
| xc7a100tcsg324-1 | SlowMin | A1 | 0.758 | 0.100 | +0.434 | +0.000 | +0.434 | 1.00 |
| xc7a100tcsg324-1 | SlowMin | A2 | 0.746 | 0.100 | +0.422 | +0.000 | +0.422 | 1.00 |
| xc7a100tcsg324-1 | SlowMin | A3 | 0.558 | 0.100 | +0.235 | +0.000 | +0.235 | 1.00 |
| xc7a100tcsg324-1 | SlowMin | A4 | 0.562 | 0.100 | +0.239 | +0.000 | +0.239 | 1.00 |
| xc7a100tcsg324-1 | SlowMin | A5 | 0.368 | 0.100 | +0.044 | +0.000 | +0.044 | 1.00 |
| xc7a100tcsg324-1 | SlowMin | A6 | 0.323 | 0.100 | +0.000 | +0.000 | +0.000 | – |
| xc7a200tsbg484-1 | Fast | A1 | 0.396 | 0.056 | +0.225 | +0.000 | +0.225 | 1.00 |
| xc7a200tsbg484-1 | Fast | A2 | 0.378 | 0.056 | +0.206 | +0.000 | +0.206 | 1.00 |
| xc7a200tsbg484-1 | Fast | A3 | 0.291 | 0.056 | +0.120 | +0.000 | +0.120 | 1.00 |
| xc7a200tsbg484-1 | Fast | A4 | 0.273 | 0.056 | +0.101 | +0.000 | +0.101 | 1.00 |
| xc7a200tsbg484-1 | Fast | A5 | 0.187 | 0.056 | +0.016 | +0.000 | +0.016 | 1.00 |
| xc7a200tsbg484-1 | Fast | A6 | 0.171 | 0.056 | +0.000 | +0.000 | +0.000 | – |
| xc7a200tsbg484-1 | Slow | A1 | 0.948 | 0.124 | +0.548 | +0.000 | +0.548 | 1.00 |
| xc7a200tsbg484-1 | Slow | A2 | 0.934 | 0.124 | +0.535 | +0.000 | +0.535 | 1.00 |
| xc7a200tsbg484-1 | Slow | A3 | 0.722 | 0.124 | +0.323 | +0.000 | +0.323 | 1.00 |
| xc7a200tsbg484-1 | Slow | A4 | 0.696 | 0.124 | +0.297 | +0.000 | +0.297 | 1.00 |
| xc7a200tsbg484-1 | Slow | A5 | 0.452 | 0.124 | +0.053 | +0.000 | +0.053 | 1.00 |
| xc7a200tsbg484-1 | Slow | A6 | 0.399 | 0.124 | +0.000 | +0.000 | +0.000 | – |
| xc7a200tsbg484-1 | SlowMin | A1 | 0.779 | 0.100 | +0.443 | +0.000 | +0.443 | 1.00 |
| xc7a200tsbg484-1 | SlowMin | A2 | 0.768 | 0.100 | +0.432 | +0.000 | +0.432 | 1.00 |
| xc7a200tsbg484-1 | SlowMin | A3 | 0.596 | 0.100 | +0.260 | +0.000 | +0.260 | 1.00 |
| xc7a200tsbg484-1 | SlowMin | A4 | 0.577 | 0.100 | +0.241 | +0.000 | +0.241 | 1.00 |
| xc7a200tsbg484-1 | SlowMin | A5 | 0.378 | 0.100 | +0.042 | +0.000 | +0.042 | 1.00 |
| xc7a200tsbg484-1 | SlowMin | A6 | 0.336 | 0.100 | +0.000 | +0.000 | +0.000 | – |

Sobas 2023, Table 3.3 (p.118), ZU3EG, relative to A6: A1 90 ps, A2 77 ps, A3 55 ps, A4 48 ps, A5 17 ps.

## Oscillator chains: net share before and after the pin correction
| part | corner | style | locked pin | placement | pins used | LUT ns | net ns | f_RO | f_RO corrected |
|---|---|---|---|---|---|---|---|---|---|
| xc7a100tcsg324-1 | Fast | dual | - | column | A1×3 A2×4 | 0.102 | 0.370 | 0.783 | 0.317 |
| xc7a100tcsg324-1 | Fast | dual | - | free | A1×3 A2×4 | 0.103 | 0.324 | 0.759 | 0.244 |
| xc7a100tcsg324-1 | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.100 | 0.403 | 0.801 | 0.364 |
| xc7a100tcsg324-1 | Fast | lut1 | - | column | A4×2 A5×2 A6×3 | 0.056 | 0.117 | 0.675 | 0.459 |
| xc7a100tcsg324-1 | Fast | lut1 | - | free | A6×7 | 0.056 | 0.084 | 0.599 | 0.599 |
| xc7a100tcsg324-1 | Fast | lut1 | - | one_per_slice | A5×7 | 0.056 | 0.165 | 0.747 | 0.676 |
| xc7a100tcsg324-1 | Fast | lut6 | A1 | column | A1×7 | 0.056 | 0.368 | 0.868 | 0.341 |
| xc7a100tcsg324-1 | Fast | lut6 | A1 | free | A1×7 | 0.056 | 0.297 | 0.841 | 0.207 |
| xc7a100tcsg324-1 | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.056 | 0.401 | 0.877 | 0.388 |
| xc7a100tcsg324-1 | Fast | lut6 | A2 | column | A2×7 | 0.056 | 0.359 | 0.865 | 0.342 |
| xc7a100tcsg324-1 | Fast | lut6 | A2 | free | A2×7 | 0.056 | 0.296 | 0.841 | 0.225 |
| xc7a100tcsg324-1 | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.056 | 0.397 | 0.876 | 0.397 |
| xc7a100tcsg324-1 | Fast | lut6 | A3 | column | A3×7 | 0.056 | 0.286 | 0.836 | 0.515 |
| xc7a100tcsg324-1 | Fast | lut6 | A3 | free | A3×7 | 0.056 | 0.222 | 0.799 | 0.403 |
| xc7a100tcsg324-1 | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.056 | 0.256 | 0.821 | 0.468 |
| xc7a100tcsg324-1 | Fast | lut6 | A4 | column | A4×7 | 0.056 | 0.252 | 0.818 | 0.445 |
| xc7a100tcsg324-1 | Fast | lut6 | A4 | free | A4×7 | 0.056 | 0.203 | 0.784 | 0.340 |
| xc7a100tcsg324-1 | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.056 | 0.300 | 0.843 | 0.519 |
| xc7a100tcsg324-1 | Fast | lut6 | A5 | column | A5×7 | 0.056 | 0.188 | 0.770 | 0.707 |
| xc7a100tcsg324-1 | Fast | lut6 | A5 | free | A5×7 | 0.056 | 0.144 | 0.720 | 0.643 |
| xc7a100tcsg324-1 | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.056 | 0.165 | 0.747 | 0.676 |
| xc7a100tcsg324-1 | Fast | lut6 | A6 | column | A6×7 | 0.056 | 0.133 | 0.704 | 0.704 |
| xc7a100tcsg324-1 | Fast | lut6 | A6 | free | A6×7 | 0.056 | 0.086 | 0.605 | 0.605 |
| xc7a100tcsg324-1 | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.056 | 0.189 | 0.771 | 0.771 |
| xc7a100tcsg324-1 | Slow | dual | - | column | A1×3 A2×4 | 0.253 | 0.894 | 0.779 | 0.318 |
| xc7a100tcsg324-1 | Slow | dual | - | free | A1×3 A2×4 | 0.254 | 0.793 | 0.758 | 0.252 |
| xc7a100tcsg324-1 | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.251 | 0.956 | 0.792 | 0.353 |
| xc7a100tcsg324-1 | Slow | lut1 | - | column | A4×2 A5×2 A6×3 | 0.124 | 0.304 | 0.710 | 0.475 |
| xc7a100tcsg324-1 | Slow | lut1 | - | free | A6×7 | 0.124 | 0.210 | 0.628 | 0.628 |
| xc7a100tcsg324-1 | Slow | lut1 | - | one_per_slice | A5×7 | 0.124 | 0.402 | 0.764 | 0.656 |
| xc7a100tcsg324-1 | Slow | lut6 | A1 | column | A1×7 | 0.124 | 0.903 | 0.879 | 0.355 |
| xc7a100tcsg324-1 | Slow | lut6 | A1 | free | A1×7 | 0.124 | 0.726 | 0.854 | 0.221 |
| xc7a100tcsg324-1 | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.124 | 0.946 | 0.884 | 0.381 |
| xc7a100tcsg324-1 | Slow | lut6 | A2 | column | A2×7 | 0.124 | 0.882 | 0.877 | 0.356 |
| xc7a100tcsg324-1 | Slow | lut6 | A2 | free | A2×7 | 0.124 | 0.717 | 0.853 | 0.231 |
| xc7a100tcsg324-1 | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.124 | 0.937 | 0.883 | 0.390 |
| xc7a100tcsg324-1 | Slow | lut6 | A3 | column | A3×7 | 0.124 | 0.724 | 0.854 | 0.508 |
| xc7a100tcsg324-1 | Slow | lut6 | A3 | free | A3×7 | 0.124 | 0.557 | 0.818 | 0.388 |
| xc7a100tcsg324-1 | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.124 | 0.634 | 0.836 | 0.450 |
| xc7a100tcsg324-1 | Slow | lut6 | A4 | column | A4×7 | 0.124 | 0.647 | 0.839 | 0.456 |
| xc7a100tcsg324-1 | Slow | lut6 | A4 | free | A4×7 | 0.124 | 0.528 | 0.810 | 0.357 |
| xc7a100tcsg324-1 | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.124 | 0.716 | 0.852 | 0.501 |
| xc7a100tcsg324-1 | Slow | lut6 | A5 | column | A5×7 | 0.124 | 0.484 | 0.796 | 0.703 |
| xc7a100tcsg324-1 | Slow | lut6 | A5 | free | A5×7 | 0.124 | 0.362 | 0.745 | 0.628 |
| xc7a100tcsg324-1 | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.124 | 0.402 | 0.764 | 0.656 |
| xc7a100tcsg324-1 | Slow | lut6 | A6 | column | A6×7 | 0.124 | 0.336 | 0.731 | 0.731 |
| xc7a100tcsg324-1 | Slow | lut6 | A6 | free | A6×7 | 0.124 | 0.210 | 0.629 | 0.629 |
| xc7a100tcsg324-1 | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.124 | 0.436 | 0.779 | 0.779 |
| xc7a100tcsg324-1 | SlowMin | dual | - | column | A1×3 A2×4 | 0.204 | 0.733 | 0.782 | 0.326 |
| xc7a100tcsg324-1 | SlowMin | dual | - | free | A1×3 A2×4 | 0.204 | 0.649 | 0.760 | 0.259 |
| xc7a100tcsg324-1 | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.203 | 0.786 | 0.795 | 0.362 |
| xc7a100tcsg324-1 | SlowMin | lut1 | - | column | A4×2 A5×2 A6×3 | 0.100 | 0.251 | 0.715 | 0.485 |
| xc7a100tcsg324-1 | SlowMin | lut1 | - | free | A6×7 | 0.100 | 0.176 | 0.638 | 0.638 |
| xc7a100tcsg324-1 | SlowMin | lut1 | - | one_per_slice | A5×7 | 0.100 | 0.334 | 0.770 | 0.667 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A1 | column | A1×7 | 0.100 | 0.740 | 0.881 | 0.364 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A1 | free | A1×7 | 0.100 | 0.592 | 0.855 | 0.228 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.100 | 0.776 | 0.886 | 0.390 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A2 | column | A2×7 | 0.100 | 0.723 | 0.878 | 0.365 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A2 | free | A2×7 | 0.100 | 0.585 | 0.854 | 0.238 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.100 | 0.769 | 0.885 | 0.399 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A3 | column | A3×7 | 0.100 | 0.596 | 0.856 | 0.519 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A3 | free | A3×7 | 0.100 | 0.457 | 0.820 | 0.398 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.100 | 0.521 | 0.839 | 0.461 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A4 | column | A4×7 | 0.100 | 0.533 | 0.842 | 0.465 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A4 | free | A4×7 | 0.100 | 0.435 | 0.813 | 0.367 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.100 | 0.591 | 0.855 | 0.510 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A5 | column | A5×7 | 0.100 | 0.402 | 0.801 | 0.712 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A5 | free | A5×7 | 0.100 | 0.300 | 0.750 | 0.639 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.100 | 0.334 | 0.770 | 0.667 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A6 | column | A6×7 | 0.100 | 0.282 | 0.738 | 0.738 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A6 | free | A6×7 | 0.100 | 0.177 | 0.638 | 0.638 |
| xc7a100tcsg324-1 | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.100 | 0.365 | 0.785 | 0.785 |
| xc7a200tsbg484-1 | Fast | dual | - | column | A1×3 A2×4 | 0.102 | 0.352 | 0.775 | 0.304 |
| xc7a200tsbg484-1 | Fast | dual | - | free | A1×3 A2×4 | 0.101 | 0.357 | 0.779 | 0.312 |
| xc7a200tsbg484-1 | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.100 | 0.403 | 0.801 | 0.375 |
| xc7a200tsbg484-1 | Fast | lut1 | - | column | A4×2 A5×2 A6×3 | 0.056 | 0.118 | 0.679 | 0.487 |
| xc7a200tsbg484-1 | Fast | lut1 | - | free | A5×1 A6×6 | 0.056 | 0.092 | 0.622 | 0.606 |
| xc7a200tsbg484-1 | Fast | lut1 | - | one_per_slice | A5×7 | 0.056 | 0.180 | 0.763 | 0.696 |
| xc7a200tsbg484-1 | Fast | lut6 | A1 | column | A1×7 | 0.056 | 0.382 | 0.872 | 0.359 |
| xc7a200tsbg484-1 | Fast | lut6 | A1 | free | A1×7 | 0.056 | 0.310 | 0.847 | 0.233 |
| xc7a200tsbg484-1 | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.056 | 0.410 | 0.880 | 0.398 |
| xc7a200tsbg484-1 | Fast | lut6 | A2 | column | A2×7 | 0.056 | 0.382 | 0.872 | 0.402 |
| xc7a200tsbg484-1 | Fast | lut6 | A2 | free | A2×7 | 0.056 | 0.306 | 0.845 | 0.275 |
| xc7a200tsbg484-1 | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.056 | 0.373 | 0.869 | 0.389 |
| xc7a200tsbg484-1 | Fast | lut6 | A3 | column | A3×7 | 0.056 | 0.314 | 0.849 | 0.524 |
| xc7a200tsbg484-1 | Fast | lut6 | A3 | free | A3×7 | 0.056 | 0.214 | 0.792 | 0.348 |
| xc7a200tsbg484-1 | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.056 | 0.269 | 0.828 | 0.459 |
| xc7a200tsbg484-1 | Fast | lut6 | A4 | column | A4×7 | 0.056 | 0.266 | 0.826 | 0.511 |
| xc7a200tsbg484-1 | Fast | lut6 | A4 | free | A4×7 | 0.056 | 0.207 | 0.787 | 0.401 |
| xc7a200tsbg484-1 | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.056 | 0.280 | 0.833 | 0.531 |
| xc7a200tsbg484-1 | Fast | lut6 | A5 | column | A5×7 | 0.056 | 0.194 | 0.776 | 0.713 |
| xc7a200tsbg484-1 | Fast | lut6 | A5 | free | A5×7 | 0.056 | 0.157 | 0.737 | 0.663 |
| xc7a200tsbg484-1 | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.056 | 0.180 | 0.763 | 0.696 |
| xc7a200tsbg484-1 | Fast | lut6 | A6 | column | A6×7 | 0.056 | 0.148 | 0.725 | 0.725 |
| xc7a200tsbg484-1 | Fast | lut6 | A6 | free | A6×7 | 0.056 | 0.089 | 0.613 | 0.613 |
| xc7a200tsbg484-1 | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.056 | 0.195 | 0.777 | 0.777 |
| xc7a200tsbg484-1 | Slow | dual | - | column | A1×3 A2×4 | 0.253 | 0.848 | 0.770 | 0.279 |
| xc7a200tsbg484-1 | Slow | dual | - | free | A1×3 A2×4 | 0.252 | 0.873 | 0.776 | 0.295 |
| xc7a200tsbg484-1 | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.251 | 0.956 | 0.792 | 0.344 |
| xc7a200tsbg484-1 | Slow | lut1 | - | column | A4×2 A5×2 A6×3 | 0.124 | 0.292 | 0.702 | 0.461 |
| xc7a200tsbg484-1 | Slow | lut1 | - | free | A5×1 A6×6 | 0.124 | 0.227 | 0.647 | 0.625 |
| xc7a200tsbg484-1 | Slow | lut1 | - | one_per_slice | A5×7 | 0.124 | 0.417 | 0.771 | 0.673 |
| xc7a200tsbg484-1 | Slow | lut6 | A1 | column | A1×7 | 0.124 | 0.940 | 0.883 | 0.368 |
| xc7a200tsbg484-1 | Slow | lut6 | A1 | free | A1×7 | 0.124 | 0.747 | 0.858 | 0.228 |
| xc7a200tsbg484-1 | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.124 | 0.955 | 0.885 | 0.377 |
| xc7a200tsbg484-1 | Slow | lut6 | A2 | column | A2×7 | 0.124 | 0.935 | 0.883 | 0.378 |
| xc7a200tsbg484-1 | Slow | lut6 | A2 | free | A2×7 | 0.124 | 0.734 | 0.856 | 0.232 |
| xc7a200tsbg484-1 | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.124 | 0.933 | 0.883 | 0.377 |
| xc7a200tsbg484-1 | Slow | lut6 | A3 | column | A3×7 | 0.124 | 0.797 | 0.865 | 0.515 |
| xc7a200tsbg484-1 | Slow | lut6 | A3 | free | A3×7 | 0.124 | 0.539 | 0.813 | 0.326 |
| xc7a200tsbg484-1 | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.124 | 0.647 | 0.839 | 0.421 |
| xc7a200tsbg484-1 | Slow | lut6 | A4 | column | A4×7 | 0.124 | 0.671 | 0.844 | 0.470 |
| xc7a200tsbg484-1 | Slow | lut6 | A4 | free | A4×7 | 0.124 | 0.528 | 0.810 | 0.354 |
| xc7a200tsbg484-1 | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.124 | 0.722 | 0.853 | 0.502 |
| xc7a200tsbg484-1 | Slow | lut6 | A5 | column | A5×7 | 0.124 | 0.487 | 0.797 | 0.711 |
| xc7a200tsbg484-1 | Slow | lut6 | A5 | free | A5×7 | 0.124 | 0.393 | 0.760 | 0.658 |
| xc7a200tsbg484-1 | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.124 | 0.417 | 0.771 | 0.673 |
| xc7a200tsbg484-1 | Slow | lut6 | A6 | column | A6×7 | 0.124 | 0.355 | 0.741 | 0.741 |
| xc7a200tsbg484-1 | Slow | lut6 | A6 | free | A6×7 | 0.124 | 0.220 | 0.640 | 0.640 |
| xc7a200tsbg484-1 | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.124 | 0.443 | 0.781 | 0.781 |
| xc7a200tsbg484-1 | SlowMin | dual | - | column | A1×3 A2×4 | 0.204 | 0.696 | 0.773 | 0.288 |
| xc7a200tsbg484-1 | SlowMin | dual | - | free | A1×3 A2×4 | 0.203 | 0.716 | 0.779 | 0.304 |
| xc7a200tsbg484-1 | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.203 | 0.786 | 0.795 | 0.353 |
| xc7a200tsbg484-1 | SlowMin | lut1 | - | column | A4×2 A5×2 A6×3 | 0.100 | 0.242 | 0.708 | 0.471 |
| xc7a200tsbg484-1 | SlowMin | lut1 | - | free | A5×1 A6×6 | 0.100 | 0.190 | 0.655 | 0.635 |
| xc7a200tsbg484-1 | SlowMin | lut1 | - | one_per_slice | A5×7 | 0.100 | 0.349 | 0.777 | 0.684 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A1 | column | A1×7 | 0.100 | 0.773 | 0.885 | 0.378 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A1 | free | A1×7 | 0.100 | 0.609 | 0.859 | 0.234 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.100 | 0.785 | 0.887 | 0.386 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A2 | column | A2×7 | 0.100 | 0.768 | 0.885 | 0.388 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A2 | free | A2×7 | 0.100 | 0.600 | 0.857 | 0.240 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.100 | 0.767 | 0.885 | 0.387 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A3 | column | A3×7 | 0.100 | 0.657 | 0.868 | 0.525 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A3 | free | A3×7 | 0.100 | 0.441 | 0.815 | 0.335 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.100 | 0.534 | 0.842 | 0.432 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A4 | column | A4×7 | 0.100 | 0.554 | 0.847 | 0.479 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A4 | free | A4×7 | 0.100 | 0.435 | 0.813 | 0.363 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.100 | 0.599 | 0.857 | 0.513 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A5 | column | A5×7 | 0.100 | 0.407 | 0.803 | 0.720 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A5 | free | A5×7 | 0.100 | 0.327 | 0.766 | 0.667 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.100 | 0.349 | 0.777 | 0.684 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A6 | column | A6×7 | 0.100 | 0.300 | 0.750 | 0.750 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A6 | free | A6×7 | 0.100 | 0.185 | 0.649 | 0.649 |
| xc7a200tsbg484-1 | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.100 | 0.372 | 0.788 | 0.788 |

## Designs: median of the 50 worst paths (DSP/BRAM paths excluded)
| design | part | corner | paths | with CARRY | f_path | f_path corrected | corrected, LUT-only paths | LUT input pins on these paths |
|---|---|---|---|---|---|---|---|---|
| aes | xc7a100tcsg324-1 | Fast | 50 | 0 | 0.842 | 0.644 | 0.644 | A1×139 A2×24 A3×29 A4×40 A5×90 A6×109 |
| aes | xc7a100tcsg324-1 | Slow | 50 | 0 | 0.833 | 0.585 | 0.585 | A1×167 A2×18 A3×20 A4×24 A5×98 A6×123 |
| aes | xc7a200tsbg484-1 | Fast | 50 | 0 | 0.850 | 0.695 | 0.695 | A1×76 A2×12 A3×40 A4×57 A5×90 A6×157 |
| aes | xc7a200tsbg484-1 | Slow | 50 | 0 | 0.834 | 0.642 | 0.642 | A1×76 A2×34 A3×37 A4×62 A5×82 A6×159 |
| biriscv | xc7a100tcsg324-1 | Fast | 50 | 50 | 0.796 | 0.642 | nan | A1×125 A2×50 A3×78 A4×99 A5×192 A6×340 |
| biriscv | xc7a100tcsg324-1 | Slow | 50 | 50 | 0.769 | 0.569 | nan | A1×109 A2×39 A3×109 A4×175 A5×200 A6×261 |
| biriscv | xc7a200tsbg484-1 | Fast | 50 | 50 | 0.744 | 0.696 | nan | A1×8 A2×2 A3×52 A4×97 A5×308 A6×362 |
| biriscv | xc7a200tsbg484-1 | Slow | 50 | 50 | 0.748 | 0.603 | nan | A1×105 A2×27 A3×80 A4×101 A5×178 A6×398 |
| blake2s | xc7a100tcsg324-1 | Fast | 50 | 50 | 0.631 | 0.589 | nan | A1×3 A2×2 A3×39 A4×38 A5×178 A6×329 |
| blake2s | xc7a100tcsg324-1 | Slow | 50 | 50 | 0.576 | 0.495 | nan | A1×29 A3×44 A4×69 A5×188 A6×236 |
| blake2s | xc7a200tsbg484-1 | Fast | 50 | 50 | 0.630 | 0.587 | nan | A1×15 A2×38 A4×54 A5×87 A6×385 |
| blake2s | xc7a200tsbg484-1 | Slow | 50 | 50 | 0.589 | 0.532 | nan | A1×28 A2×24 A3×25 A4×10 A5×188 A6×309 |
| chacha | xc7a100tcsg324-1 | Fast | 50 | 49 | 0.510 | 0.467 | 0.872 | A1×13 A2×37 A3×4 A4×4 A5×79 A6×221 |
| chacha | xc7a100tcsg324-1 | Slow | 50 | 50 | 0.451 | 0.406 | nan | A1×43 A2×7 A3×4 A4×4 A5×81 A6×237 |
| chacha | xc7a200tsbg484-1 | Fast | 50 | 50 | 0.498 | 0.451 | nan | A1×50 A4×3 A5×88 A6×233 |
| chacha | xc7a200tsbg484-1 | Slow | 50 | 50 | 0.461 | 0.409 | nan | A1×50 A4×4 A5×92 A6×234 |
| fpu_add | xc7a100tcsg324-1 | Fast | 50 | 19 | 0.766 | 0.571 | 0.633 | A1×31 A2×53 A3×12 A4×22 A5×19 A6×44 |
| fpu_add | xc7a100tcsg324-1 | Slow | 50 | 27 | 0.427 | 0.255 | 0.598 | A1×28 A2×53 A3×1 A4×23 A5×19 A6×44 |
| fpu_add | xc7a200tsbg484-1 | Fast | 50 | 19 | 0.776 | 0.640 | 0.647 | A1×21 A2×29 A3×52 A4×30 A5×26 A6×29 |
| fpu_add | xc7a200tsbg484-1 | Slow | 50 | 27 | 0.464 | 0.291 | 0.564 | A1×30 A2×50 A3×40 A4×6 A5×27 A6×16 |
| neorv32 | xc7a100tcsg324-1 | Fast | 39 | 0 | 0.945 | 0.945 | 0.945 | A1×3 A4×6 A5×6 |
| neorv32 | xc7a100tcsg324-1 | Slow | 29 | 0 | 0.781 | 0.600 | 0.600 | A1×23 A4×46 A5×46 |
| neorv32 | xc7a200tsbg484-1 | Fast | 50 | 0 | 0.951 | 0.951 | 0.951 |  |
| neorv32 | xc7a200tsbg484-1 | Slow | 33 | 0 | 0.936 | 0.936 | 0.936 | A1×2 A3×4 A4×2 A5×2 |
| picorv32 | xc7a100tcsg324-1 | Fast | 50 | 0 | 0.760 | 0.559 | 0.559 | A1×41 A2×40 A3×2 A4×60 A5×64 A6×39 |
| picorv32 | xc7a100tcsg324-1 | Slow | 50 | 0 | 0.742 | 0.509 | 0.509 | A1×43 A2×43 A3×4 A4×62 A5×65 A6×33 |
| picorv32 | xc7a200tsbg484-1 | Fast | 50 | 9 | 0.761 | 0.701 | 0.706 | A1×34 A3×16 A4×39 A5×45 A6×33 |
| picorv32 | xc7a200tsbg484-1 | Slow | 50 | 4 | 0.744 | 0.571 | 0.572 | A1×8 A3×64 A4×55 A5×62 A6×33 |
| serv | xc7a100tcsg324-1 | Fast | 50 | 0 | 0.757 | 0.578 | 0.578 | A1×3 A2×37 A3×40 A4×30 A5×102 A6×18 |
| serv | xc7a100tcsg324-1 | Slow | 50 | 0 | 0.745 | 0.529 | 0.529 | A1×48 A2×8 A3×42 A4×16 A5×84 A6×32 |
| serv | xc7a200tsbg484-1 | Fast | 50 | 0 | 0.760 | 0.675 | 0.675 | A1×15 A3×43 A4×13 A5×128 A6×28 |
| serv | xc7a200tsbg484-1 | Slow | 50 | 0 | 0.743 | 0.635 | 0.635 | A1×16 A3×44 A4×19 A5×119 A6×28 |
| sha256 | xc7a100tcsg324-1 | Fast | 50 | 50 | 0.564 | 0.454 | nan | A1×92 A3×4 A4×8 A5×73 A6×219 |
| sha256 | xc7a100tcsg324-1 | Slow | 50 | 50 | 0.537 | 0.421 | nan | A1×98 A2×1 A3×2 A4×14 A5×92 A6×247 |
| sha256 | xc7a200tsbg484-1 | Fast | 50 | 50 | 0.599 | 0.534 | nan | A3×5 A4×110 A5×118 A6×139 |
| sha256 | xc7a200tsbg484-1 | Slow | 50 | 50 | 0.535 | 0.411 | nan | A1×32 A2×12 A3×46 A4×64 A5×235 A6×99 |
| sha512 | xc7a100tcsg324-1 | Fast | 50 | 49 | 0.551 | 0.466 | 0.867 | A1×43 A2×15 A3×1 A4×54 A5×210 A6×112 |
| sha512 | xc7a100tcsg324-1 | Slow | 50 | 50 | 0.522 | 0.416 | nan | A1×50 A3×9 A4×72 A5×263 A6×152 |
| sha512 | xc7a200tsbg484-1 | Fast | 50 | 50 | 0.581 | 0.485 | nan | A1×20 A2×33 A3×3 A4×68 A5×84 A6×180 |
| sha512 | xc7a200tsbg484-1 | Slow | 50 | 50 | 0.558 | 0.445 | nan | A1×35 A2×35 A3×10 A4×79 A5×117 A6×186 |
| xgmii_tx | xc7a100tcsg324-1 | Fast | 50 | 0 | 0.774 | 0.628 | 0.628 | A1×27 A2×12 A3×16 A4×40 A5×68 A6×78 |
| xgmii_tx | xc7a100tcsg324-1 | Slow | 50 | 0 | 0.756 | 0.578 | 0.578 | A1×31 A2×17 A3×20 A4×42 A5×63 A6×69 |
| xgmii_tx | xc7a200tsbg484-1 | Fast | 50 | 0 | 0.772 | 0.683 | 0.683 | A1×16 A2×11 A3×22 A4×45 A5×60 A6×72 |
| xgmii_tx | xc7a200tsbg484-1 | Slow | 50 | 0 | 0.746 | 0.603 | 0.603 | A1×22 A2×13 A3×24 A4×44 A5×58 A6×68 |

## Composition factor, before and after the pin correction
r ∈ [0.4737, 0.6667]; dense placements (column, one_per_slice, free); f_path over the design medians.

| part | corner | oscillator chain | f_RO | f_path | ρ | f_RO corrected | f_path corrected | ρ corrected |
|---|---|---|---|---|---|---|---|---|
| xc7a100tcsg324-1 | Slow | all styles | 0.628–0.884 | 0.427–0.833 | 0.839–1.450 | 0.221–0.779 | 0.255–0.600 | 0.774–1.467 |
| xc7a100tcsg324-1 | Slow | dual (Coutet packing) | 0.758–0.792 | 0.427–0.833 | 0.934–1.329 | 0.252–0.353 | 0.255–0.600 | 0.789–1.063 |
| xc7a100tcsg324-1 | Slow | lut1 | 0.628–0.764 | 0.427–0.833 | 0.839–1.297 | 0.475–0.656 | 0.255–0.600 | 0.913–1.323 |
| xc7a100tcsg324-1 | Fast | all styles | 0.599–0.877 | 0.510–0.945 | 0.734–1.359 | 0.207–0.771 | 0.454–0.945 | 0.564–1.281 |
| xc7a100tcsg324-1 | Fast | dual (Coutet packing) | 0.759–0.801 | 0.510–0.945 | 0.837–1.265 | 0.244–0.364 | 0.454–0.945 | 0.577–0.966 |
| xc7a100tcsg324-1 | Fast | lut1 | 0.599–0.747 | 0.510–0.945 | 0.734–1.205 | 0.459–0.676 | 0.454–0.945 | 0.663–1.182 |
| xc7a200tsbg484-1 | Slow | all styles | 0.640–0.885 | 0.461–0.936 | 0.765–1.418 | 0.228–0.781 | 0.291–0.936 | 0.576–1.439 |
| xc7a200tsbg484-1 | Slow | dual (Coutet packing) | 0.770–0.792 | 0.461–0.936 | 0.853–1.298 | 0.279–0.344 | 0.291–0.936 | 0.595–1.034 |
| xc7a200tsbg484-1 | Slow | lut1 | 0.647–0.771 | 0.461–0.936 | 0.769–1.274 | 0.461–0.673 | 0.291–0.936 | 0.670–1.312 |
| xc7a200tsbg484-1 | Fast | all styles | 0.613–0.880 | 0.498–0.951 | 0.737–1.374 | 0.233–0.777 | 0.451–0.951 | 0.569–1.290 |
| xc7a200tsbg484-1 | Fast | dual (Coutet packing) | 0.775–0.801 | 0.498–0.951 | 0.844–1.276 | 0.304–0.375 | 0.451–0.951 | 0.595–0.971 |
| xc7a200tsbg484-1 | Fast | lut1 | 0.622–0.763 | 0.498–0.951 | 0.742–1.233 | 0.487–0.696 | 0.451–0.951 | 0.672–1.203 |

## LUT arc delay by slice output (finding A5)
All LUT arcs on the reported design paths; 'slow' = booked above 2 x the smallest LUT arc of the part/corner.
If the slow class is the output mux, xMUX rows have slow share near 1 and direct rows near 0.

| part | corner | LUT output | arcs | median ns | min ns | max ns | slow share |
|---|---|---|---|---|---|---|---|
| xc7a100tcsg324-1 | Fast | direct | 4841 | 0.056 | 0.056 | 0.148 | 0.334 |
| xc7a100tcsg324-1 | Fast | intrasite | 1876 | 0.056 | 0.052 | 0.148 | 0.217 |
| xc7a100tcsg324-1 | Fast | xMUX | 755 | 0.059 | 0.052 | 0.144 | 0.176 |
| xc7a100tcsg324-1 | Slow | direct | 5207 | 0.124 | 0.124 | 0.348 | 0.336 |
| xc7a100tcsg324-1 | Slow | intrasite | 2123 | 0.124 | 0.118 | 0.355 | 0.236 |
| xc7a100tcsg324-1 | Slow | xMUX | 829 | 0.152 | 0.116 | 0.360 | 0.245 |
| xc7a200tsbg484-1 | Fast | direct | 4975 | 0.056 | 0.056 | 0.148 | 0.319 |
| xc7a200tsbg484-1 | Fast | intrasite | 1785 | 0.056 | 0.053 | 0.147 | 0.262 |
| xc7a200tsbg484-1 | Fast | xMUX | 546 | 0.060 | 0.052 | 0.144 | 0.234 |
| xc7a200tsbg484-1 | Slow | direct | 5516 | 0.124 | 0.124 | 0.355 | 0.314 |
| xc7a200tsbg484-1 | Slow | intrasite | 1803 | 0.124 | 0.118 | 0.348 | 0.228 |
| xc7a200tsbg484-1 | Slow | xMUX | 631 | 0.152 | 0.116 | 0.355 | 0.184 |

## LUT arc delay by input -> output edge (finding A5, edge dependence of the booking)
If the slow class is an edge-dependent arc, its share differs strongly between the four edge pairs.

| part | corner | input -> output edge | arcs | median ns | slow share |
|---|---|---|---|---|---|
| xc7a100tcsg324-1 | Fast | f->f | 435 | 0.056 | 0.202 |
| xc7a100tcsg324-1 | Fast | f->r | 872 | 0.056 | 0.197 |
| xc7a100tcsg324-1 | Fast | r->f | 645 | 0.056 | 0.468 |
| xc7a100tcsg324-1 | Fast | r->r | 5520 | 0.056 | 0.289 |
| xc7a100tcsg324-1 | Slow | f->f | 707 | 0.124 | 0.151 |
| xc7a100tcsg324-1 | Slow | f->r | 857 | 0.124 | 0.233 |
| xc7a100tcsg324-1 | Slow | r->f | 589 | 0.299 | 0.509 |
| xc7a100tcsg324-1 | Slow | r->r | 6006 | 0.124 | 0.308 |
| xc7a200tsbg484-1 | Fast | f->f | 322 | 0.056 | 0.394 |
| xc7a200tsbg484-1 | Fast | f->r | 853 | 0.056 | 0.203 |
| xc7a200tsbg484-1 | Fast | r->f | 582 | 0.056 | 0.359 |
| xc7a200tsbg484-1 | Fast | r->r | 5549 | 0.056 | 0.302 |
| xc7a200tsbg484-1 | Slow | f->f | 349 | 0.153 | 0.232 |
| xc7a200tsbg484-1 | Slow | f->r | 824 | 0.124 | 0.184 |
| xc7a200tsbg484-1 | Slow | r->f | 568 | 0.124 | 0.324 |
| xc7a200tsbg484-1 | Slow | r->r | 6209 | 0.124 | 0.297 |

## Routing-node fit of fan-out-1 nets (Sobas Eq. 3.12, non-negative least squares)

- xc7a100tcsg324-1 SlowMin: 147 nets, RMS residual 1.2 ps; pin_A1 413 ps, pin_A2 406 ps, pin_A3 276 ps, pin_A4 225 ps, FAN_ALT 159 ps, BYP_ALT 159 ps, GFAN 155 ps, NW2 127 ps, SR1 126 ps, IMUX 121 ps, SW2 119 ps, NR1 118 ps, NL1 118 ps, SL1 117 ps, WL1 115 ps, NN2 114 ps
- xc7a100tcsg324-1 Slow: 147 nets, RMS residual 1.6 ps; pin_A1 513 ps, pin_A2 503 ps, pin_A3 342 ps, pin_A4 278 ps, FAN_ALT 190 ps, BYP_ALT 190 ps, GFAN 186 ps, NW2 151 ps, SR1 150 ps, IMUX 145 ps, SW2 143 ps, NL1 141 ps, NR1 141 ps, SL1 139 ps, NN2 136 ps, WL1 135 ps
- xc7a200tsbg484-1 SlowMin: 147 nets, RMS residual 2.7 ps; pin_A1 415 ps, pin_A2 401 ps, pin_A3 278 ps, pin_A4 226 ps, SE2 189 ps, NE2 187 ps, ER1 167 ps, EL1 166 ps, BYP_ALT 158 ps, FAN_ALT 155 ps, SR1 121 ps, SS2 120 ps, NR1 118 ps, NN2 118 ps, NL1 118 ps, SL1 116 ps
- xc7a200tsbg484-1 Slow: 147 nets, RMS residual 2.7 ps; pin_A1 515 ps, pin_A2 498 ps, pin_A3 345 ps, pin_A4 280 ps, BYP_ALT 189 ps, FAN_ALT 186 ps, WW2 173 ps, NW2 169 ps, SE2 157 ps, NE2 155 ps, SR1 144 ps, SS2 143 ps, NL1 141 ps, NR1 141 ps, NN2 140 ps, SL1 139 ps
