<!-- study: 20261018T153535Z_resources_res_kintex7 | code dfa4fe8 | manifest sha256 98e1a0e26301 | status complete | analysis code dfa4fe8 -->
# Run 5: input-pin delay separated from routing

## Pin delay relative to A6 (LUT6 chains, identical fixed placements)
dnet: extra delay booked in the net into the LUT; dlut: extra delay booked in the LUT cell.

| part | corner | pin | net ns | LUT ns | dnet ns | dlut ns | total ns | booked as net |
|---|---|---|---|---|---|---|---|---|
| xc7k160tfbg484-1 | Fast | A1 | 0.330 | 0.035 | +0.175 | +0.000 | +0.175 | 1.00 |
| xc7k160tfbg484-1 | Fast | A2 | 0.331 | 0.035 | +0.176 | +0.000 | +0.176 | 1.00 |
| xc7k160tfbg484-1 | Fast | A3 | 0.242 | 0.035 | +0.086 | +0.000 | +0.086 | 1.00 |
| xc7k160tfbg484-1 | Fast | A4 | 0.242 | 0.035 | +0.087 | +0.000 | +0.087 | 1.00 |
| xc7k160tfbg484-1 | Fast | A5 | 0.166 | 0.035 | +0.010 | +0.000 | +0.010 | 1.00 |
| xc7k160tfbg484-1 | Fast | A6 | 0.155 | 0.035 | +0.000 | +0.000 | +0.000 | – |
| xc7k160tfbg484-1 | Slow | A1 | 0.663 | 0.053 | +0.354 | +0.000 | +0.354 | 1.00 |
| xc7k160tfbg484-1 | Slow | A2 | 0.660 | 0.053 | +0.351 | +0.000 | +0.351 | 1.00 |
| xc7k160tfbg484-1 | Slow | A3 | 0.504 | 0.053 | +0.195 | +0.000 | +0.195 | 1.00 |
| xc7k160tfbg484-1 | Slow | A4 | 0.497 | 0.053 | +0.188 | +0.000 | +0.188 | 1.00 |
| xc7k160tfbg484-1 | Slow | A5 | 0.334 | 0.053 | +0.025 | +0.000 | +0.025 | 1.00 |
| xc7k160tfbg484-1 | Slow | A6 | 0.309 | 0.053 | +0.000 | +0.000 | +0.000 | – |
| xc7k160tfbg484-1 | SlowMin | A1 | 0.543 | 0.042 | +0.285 | +0.000 | +0.285 | 1.00 |
| xc7k160tfbg484-1 | SlowMin | A2 | 0.540 | 0.042 | +0.282 | +0.000 | +0.282 | 1.00 |
| xc7k160tfbg484-1 | SlowMin | A3 | 0.415 | 0.042 | +0.157 | +0.000 | +0.157 | 1.00 |
| xc7k160tfbg484-1 | SlowMin | A4 | 0.409 | 0.042 | +0.151 | +0.000 | +0.151 | 1.00 |
| xc7k160tfbg484-1 | SlowMin | A5 | 0.278 | 0.042 | +0.020 | +0.000 | +0.020 | 1.00 |
| xc7k160tfbg484-1 | SlowMin | A6 | 0.258 | 0.042 | +0.000 | +0.000 | +0.000 | – |
| xc7k70tfbg484-1 | Fast | A1 | 0.339 | 0.035 | +0.183 | +0.000 | +0.183 | 1.00 |
| xc7k70tfbg484-1 | Fast | A2 | 0.339 | 0.035 | +0.183 | +0.000 | +0.183 | 1.00 |
| xc7k70tfbg484-1 | Fast | A3 | 0.249 | 0.035 | +0.093 | +0.000 | +0.093 | 1.00 |
| xc7k70tfbg484-1 | Fast | A4 | 0.247 | 0.035 | +0.091 | +0.000 | +0.091 | 1.00 |
| xc7k70tfbg484-1 | Fast | A5 | 0.161 | 0.035 | +0.005 | +0.000 | +0.005 | 1.00 |
| xc7k70tfbg484-1 | Fast | A6 | 0.156 | 0.035 | +0.000 | +0.000 | +0.000 | – |
| xc7k70tfbg484-1 | Slow | A1 | 0.662 | 0.053 | +0.350 | +0.000 | +0.350 | 1.00 |
| xc7k70tfbg484-1 | Slow | A2 | 0.659 | 0.053 | +0.347 | +0.000 | +0.347 | 1.00 |
| xc7k70tfbg484-1 | Slow | A3 | 0.519 | 0.053 | +0.207 | +0.000 | +0.207 | 1.00 |
| xc7k70tfbg484-1 | Slow | A4 | 0.509 | 0.053 | +0.197 | +0.000 | +0.197 | 1.00 |
| xc7k70tfbg484-1 | Slow | A5 | 0.340 | 0.053 | +0.028 | +0.000 | +0.028 | 1.00 |
| xc7k70tfbg484-1 | Slow | A6 | 0.312 | 0.053 | +0.000 | +0.000 | +0.000 | – |
| xc7k70tfbg484-1 | SlowMin | A1 | 0.543 | 0.042 | +0.284 | +0.000 | +0.284 | 1.00 |
| xc7k70tfbg484-1 | SlowMin | A2 | 0.541 | 0.042 | +0.281 | +0.000 | +0.281 | 1.00 |
| xc7k70tfbg484-1 | SlowMin | A3 | 0.426 | 0.042 | +0.167 | +0.000 | +0.167 | 1.00 |
| xc7k70tfbg484-1 | SlowMin | A4 | 0.419 | 0.042 | +0.159 | +0.000 | +0.159 | 1.00 |
| xc7k70tfbg484-1 | SlowMin | A5 | 0.281 | 0.042 | +0.022 | +0.000 | +0.022 | 1.00 |
| xc7k70tfbg484-1 | SlowMin | A6 | 0.259 | 0.042 | +0.000 | +0.000 | +0.000 | – |

Sobas 2023, Table 3.3 (p.118), ZU3EG, relative to A6: A1 90 ps, A2 77 ps, A3 55 ps, A4 48 ps, A5 17 ps.

## Oscillator chains: net share before and after the pin correction
| part | corner | style | locked pin | placement | pins used | LUT ns | net ns | f_RO | f_RO corrected |
|---|---|---|---|---|---|---|---|---|---|
| xc7k160tfbg484-1 | Fast | dual | - | column | A1×3 A2×4 | 0.066 | 0.295 | 0.817 | 0.331 |
| xc7k160tfbg484-1 | Fast | dual | - | free | A1×3 A2×4 | 0.066 | 0.275 | 0.806 | 0.292 |
| xc7k160tfbg484-1 | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.065 | 0.334 | 0.837 | 0.398 |
| xc7k160tfbg484-1 | Fast | lut1 | - | column | A4×2 A5×2 A6×3 | 0.035 | 0.105 | 0.749 | 0.550 |
| xc7k160tfbg484-1 | Fast | lut1 | - | free | A5×2 A6×5 | 0.035 | 0.085 | 0.708 | 0.683 |
| xc7k160tfbg484-1 | Fast | lut1 | - | one_per_slice | A5×7 | 0.035 | 0.154 | 0.815 | 0.760 |
| xc7k160tfbg484-1 | Fast | lut6 | A1 | column | A1×7 | 0.035 | 0.321 | 0.902 | 0.411 |
| xc7k160tfbg484-1 | Fast | lut6 | A1 | free | A1×7 | 0.035 | 0.251 | 0.877 | 0.266 |
| xc7k160tfbg484-1 | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.035 | 0.339 | 0.906 | 0.439 |
| xc7k160tfbg484-1 | Fast | lut6 | A2 | column | A2×7 | 0.035 | 0.324 | 0.902 | 0.413 |
| xc7k160tfbg484-1 | Fast | lut6 | A2 | free | A2×7 | 0.035 | 0.254 | 0.879 | 0.271 |
| xc7k160tfbg484-1 | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.035 | 0.338 | 0.906 | 0.435 |
| xc7k160tfbg484-1 | Fast | lut6 | A3 | column | A3×7 | 0.035 | 0.265 | 0.883 | 0.596 |
| xc7k160tfbg484-1 | Fast | lut6 | A3 | free | A3×7 | 0.035 | 0.190 | 0.844 | 0.460 |
| xc7k160tfbg484-1 | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.035 | 0.218 | 0.862 | 0.520 |
| xc7k160tfbg484-1 | Fast | lut6 | A4 | column | A4×7 | 0.035 | 0.232 | 0.869 | 0.542 |
| xc7k160tfbg484-1 | Fast | lut6 | A4 | free | A4×7 | 0.035 | 0.174 | 0.833 | 0.417 |
| xc7k160tfbg484-1 | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.035 | 0.253 | 0.878 | 0.576 |
| xc7k160tfbg484-1 | Fast | lut6 | A5 | column | A5×7 | 0.035 | 0.177 | 0.835 | 0.786 |
| xc7k160tfbg484-1 | Fast | lut6 | A5 | free | A5×7 | 0.035 | 0.130 | 0.788 | 0.724 |
| xc7k160tfbg484-1 | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.035 | 0.154 | 0.815 | 0.760 |
| xc7k160tfbg484-1 | Fast | lut6 | A6 | column | A6×7 | 0.035 | 0.138 | 0.798 | 0.798 |
| xc7k160tfbg484-1 | Fast | lut6 | A6 | free | A6×7 | 0.035 | 0.092 | 0.725 | 0.725 |
| xc7k160tfbg484-1 | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.035 | 0.172 | 0.831 | 0.831 |
| xc7k160tfbg484-1 | Slow | dual | - | column | A1×3 A2×4 | 0.124 | 0.594 | 0.828 | 0.337 |
| xc7k160tfbg484-1 | Slow | dual | - | free | A1×3 A2×4 | 0.125 | 0.558 | 0.817 | 0.301 |
| xc7k160tfbg484-1 | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.124 | 0.671 | 0.844 | 0.401 |
| xc7k160tfbg484-1 | Slow | lut1 | - | column | A4×2 A5×2 A6×3 | 0.053 | 0.217 | 0.804 | 0.578 |
| xc7k160tfbg484-1 | Slow | lut1 | - | free | A5×2 A6×5 | 0.053 | 0.176 | 0.769 | 0.738 |
| xc7k160tfbg484-1 | Slow | lut1 | - | one_per_slice | A5×7 | 0.053 | 0.304 | 0.852 | 0.781 |
| xc7k160tfbg484-1 | Slow | lut6 | A1 | column | A1×7 | 0.053 | 0.657 | 0.925 | 0.427 |
| xc7k160tfbg484-1 | Slow | lut6 | A1 | free | A1×7 | 0.053 | 0.508 | 0.906 | 0.275 |
| xc7k160tfbg484-1 | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.053 | 0.668 | 0.926 | 0.436 |
| xc7k160tfbg484-1 | Slow | lut6 | A2 | column | A2×7 | 0.053 | 0.655 | 0.925 | 0.429 |
| xc7k160tfbg484-1 | Slow | lut6 | A2 | free | A2×7 | 0.053 | 0.502 | 0.905 | 0.271 |
| xc7k160tfbg484-1 | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.053 | 0.665 | 0.926 | 0.437 |
| xc7k160tfbg484-1 | Slow | lut6 | A3 | column | A3×7 | 0.053 | 0.560 | 0.914 | 0.595 |
| xc7k160tfbg484-1 | Slow | lut6 | A3 | free | A3×7 | 0.053 | 0.402 | 0.883 | 0.454 |
| xc7k160tfbg484-1 | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.053 | 0.448 | 0.894 | 0.504 |
| xc7k160tfbg484-1 | Slow | lut6 | A4 | column | A4×7 | 0.053 | 0.481 | 0.901 | 0.549 |
| xc7k160tfbg484-1 | Slow | lut6 | A4 | free | A4×7 | 0.053 | 0.370 | 0.875 | 0.431 |
| xc7k160tfbg484-1 | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.053 | 0.512 | 0.906 | 0.574 |
| xc7k160tfbg484-1 | Slow | lut6 | A5 | column | A5×7 | 0.053 | 0.364 | 0.873 | 0.812 |
| xc7k160tfbg484-1 | Slow | lut6 | A5 | free | A5×7 | 0.053 | 0.264 | 0.833 | 0.753 |
| xc7k160tfbg484-1 | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.053 | 0.304 | 0.852 | 0.781 |
| xc7k160tfbg484-1 | Slow | lut6 | A6 | column | A6×7 | 0.053 | 0.280 | 0.841 | 0.841 |
| xc7k160tfbg484-1 | Slow | lut6 | A6 | free | A6×7 | 0.053 | 0.193 | 0.784 | 0.784 |
| xc7k160tfbg484-1 | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.053 | 0.338 | 0.864 | 0.864 |
| xc7k160tfbg484-1 | SlowMin | dual | - | column | A1×3 A2×4 | 0.099 | 0.486 | 0.830 | 0.346 |
| xc7k160tfbg484-1 | SlowMin | dual | - | free | A1×3 A2×4 | 0.100 | 0.455 | 0.820 | 0.309 |
| xc7k160tfbg484-1 | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.099 | 0.550 | 0.848 | 0.411 |
| xc7k160tfbg484-1 | SlowMin | lut1 | - | column | A4×2 A5×2 A6×3 | 0.042 | 0.179 | 0.810 | 0.590 |
| xc7k160tfbg484-1 | SlowMin | lut1 | - | free | A5×2 A6×5 | 0.042 | 0.147 | 0.777 | 0.747 |
| xc7k160tfbg484-1 | SlowMin | lut1 | - | one_per_slice | A5×7 | 0.042 | 0.253 | 0.858 | 0.790 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A1 | column | A1×7 | 0.042 | 0.538 | 0.928 | 0.436 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A1 | free | A1×7 | 0.042 | 0.413 | 0.908 | 0.282 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.042 | 0.548 | 0.929 | 0.445 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A2 | column | A2×7 | 0.042 | 0.536 | 0.927 | 0.439 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A2 | free | A2×7 | 0.042 | 0.408 | 0.907 | 0.280 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.042 | 0.544 | 0.928 | 0.447 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A3 | column | A3×7 | 0.042 | 0.460 | 0.916 | 0.604 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A3 | free | A3×7 | 0.042 | 0.329 | 0.887 | 0.464 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.042 | 0.369 | 0.898 | 0.516 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A4 | column | A4×7 | 0.042 | 0.396 | 0.904 | 0.559 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A4 | free | A4×7 | 0.042 | 0.303 | 0.878 | 0.440 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.042 | 0.422 | 0.909 | 0.584 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A5 | column | A5×7 | 0.042 | 0.303 | 0.878 | 0.820 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A5 | free | A5×7 | 0.042 | 0.218 | 0.839 | 0.762 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.042 | 0.253 | 0.858 | 0.790 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A6 | column | A6×7 | 0.042 | 0.234 | 0.848 | 0.848 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A6 | free | A6×7 | 0.042 | 0.161 | 0.793 | 0.793 |
| xc7k160tfbg484-1 | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.042 | 0.282 | 0.870 | 0.870 |
| xc7k70tfbg484-1 | Fast | dual | - | column | A1×3 A2×4 | 0.064 | 0.303 | 0.826 | 0.327 |
| xc7k70tfbg484-1 | Fast | dual | - | free | A1×3 A2×4 | 0.065 | 0.269 | 0.806 | 0.258 |
| xc7k70tfbg484-1 | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.062 | 0.344 | 0.847 | 0.395 |
| xc7k70tfbg484-1 | Fast | lut1 | - | column | A4×2 A5×2 A6×3 | 0.035 | 0.108 | 0.756 | 0.565 |
| xc7k70tfbg484-1 | Fast | lut1 | - | free | A6×7 | 0.035 | 0.087 | 0.713 | 0.713 |
| xc7k70tfbg484-1 | Fast | lut1 | - | one_per_slice | A5×7 | 0.035 | 0.151 | 0.812 | 0.785 |
| xc7k70tfbg484-1 | Fast | lut6 | A1 | column | A1×7 | 0.035 | 0.331 | 0.904 | 0.405 |
| xc7k70tfbg484-1 | Fast | lut6 | A1 | free | A1×7 | 0.035 | 0.251 | 0.878 | 0.238 |
| xc7k70tfbg484-1 | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.035 | 0.347 | 0.908 | 0.430 |
| xc7k70tfbg484-1 | Fast | lut6 | A2 | column | A2×7 | 0.035 | 0.333 | 0.905 | 0.406 |
| xc7k70tfbg484-1 | Fast | lut6 | A2 | free | A2×7 | 0.035 | 0.256 | 0.880 | 0.249 |
| xc7k70tfbg484-1 | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.035 | 0.346 | 0.908 | 0.427 |
| xc7k70tfbg484-1 | Fast | lut6 | A3 | column | A3×7 | 0.035 | 0.276 | 0.887 | 0.587 |
| xc7k70tfbg484-1 | Fast | lut6 | A3 | free | A3×7 | 0.035 | 0.198 | 0.850 | 0.450 |
| xc7k70tfbg484-1 | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.035 | 0.223 | 0.864 | 0.503 |
| xc7k70tfbg484-1 | Fast | lut6 | A4 | column | A4×7 | 0.035 | 0.239 | 0.872 | 0.540 |
| xc7k70tfbg484-1 | Fast | lut6 | A4 | free | A4×7 | 0.035 | 0.187 | 0.842 | 0.432 |
| xc7k70tfbg484-1 | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.035 | 0.255 | 0.879 | 0.566 |
| xc7k70tfbg484-1 | Fast | lut6 | A5 | column | A5×7 | 0.035 | 0.171 | 0.830 | 0.806 |
| xc7k70tfbg484-1 | Fast | lut6 | A5 | free | A5×7 | 0.035 | 0.127 | 0.784 | 0.754 |
| xc7k70tfbg484-1 | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.035 | 0.151 | 0.812 | 0.785 |
| xc7k70tfbg484-1 | Fast | lut6 | A6 | column | A6×7 | 0.035 | 0.139 | 0.799 | 0.799 |
| xc7k70tfbg484-1 | Fast | lut6 | A6 | free | A6×7 | 0.035 | 0.087 | 0.713 | 0.713 |
| xc7k70tfbg484-1 | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.035 | 0.173 | 0.832 | 0.832 |
| xc7k70tfbg484-1 | Slow | dual | - | column | A1×3 A2×4 | 0.124 | 0.594 | 0.827 | 0.342 |
| xc7k70tfbg484-1 | Slow | dual | - | free | A1×3 A2×4 | 0.124 | 0.525 | 0.809 | 0.272 |
| xc7k70tfbg484-1 | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.124 | 0.671 | 0.844 | 0.406 |
| xc7k70tfbg484-1 | Slow | lut1 | - | column | A4×2 A5×2 A6×3 | 0.053 | 0.228 | 0.811 | 0.582 |
| xc7k70tfbg484-1 | Slow | lut1 | - | free | A6×7 | 0.053 | 0.182 | 0.774 | 0.774 |
| xc7k70tfbg484-1 | Slow | lut1 | - | one_per_slice | A5×7 | 0.053 | 0.310 | 0.854 | 0.778 |
| xc7k70tfbg484-1 | Slow | lut6 | A1 | column | A1×7 | 0.053 | 0.658 | 0.925 | 0.433 |
| xc7k70tfbg484-1 | Slow | lut6 | A1 | free | A1×7 | 0.053 | 0.502 | 0.905 | 0.274 |
| xc7k70tfbg484-1 | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.053 | 0.666 | 0.926 | 0.439 |
| xc7k70tfbg484-1 | Slow | lut6 | A2 | column | A2×7 | 0.053 | 0.655 | 0.925 | 0.434 |
| xc7k70tfbg484-1 | Slow | lut6 | A2 | free | A2×7 | 0.053 | 0.502 | 0.905 | 0.279 |
| xc7k70tfbg484-1 | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.053 | 0.664 | 0.926 | 0.442 |
| xc7k70tfbg484-1 | Slow | lut6 | A3 | column | A3×7 | 0.053 | 0.577 | 0.916 | 0.587 |
| xc7k70tfbg484-1 | Slow | lut6 | A3 | free | A3×7 | 0.053 | 0.415 | 0.887 | 0.445 |
| xc7k70tfbg484-1 | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.053 | 0.461 | 0.897 | 0.495 |
| xc7k70tfbg484-1 | Slow | lut6 | A4 | column | A4×7 | 0.053 | 0.497 | 0.904 | 0.545 |
| xc7k70tfbg484-1 | Slow | lut6 | A4 | free | A4×7 | 0.053 | 0.391 | 0.881 | 0.437 |
| xc7k70tfbg484-1 | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.053 | 0.522 | 0.908 | 0.565 |
| xc7k70tfbg484-1 | Slow | lut6 | A5 | column | A5×7 | 0.053 | 0.370 | 0.875 | 0.809 |
| xc7k70tfbg484-1 | Slow | lut6 | A5 | free | A5×7 | 0.053 | 0.265 | 0.833 | 0.746 |
| xc7k70tfbg484-1 | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.053 | 0.310 | 0.854 | 0.778 |
| xc7k70tfbg484-1 | Slow | lut6 | A6 | column | A6×7 | 0.053 | 0.283 | 0.842 | 0.842 |
| xc7k70tfbg484-1 | Slow | lut6 | A6 | free | A6×7 | 0.053 | 0.182 | 0.774 | 0.774 |
| xc7k70tfbg484-1 | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.053 | 0.341 | 0.865 | 0.865 |
| xc7k70tfbg484-1 | SlowMin | dual | - | column | A1×3 A2×4 | 0.100 | 0.488 | 0.830 | 0.350 |
| xc7k70tfbg484-1 | SlowMin | dual | - | free | A1×3 A2×4 | 0.099 | 0.431 | 0.813 | 0.280 |
| xc7k70tfbg484-1 | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.099 | 0.549 | 0.847 | 0.412 |
| xc7k70tfbg484-1 | SlowMin | lut1 | - | column | A4×2 A5×2 A6×3 | 0.042 | 0.188 | 0.817 | 0.592 |
| xc7k70tfbg484-1 | SlowMin | lut1 | - | free | A6×7 | 0.042 | 0.152 | 0.783 | 0.783 |
| xc7k70tfbg484-1 | SlowMin | lut1 | - | one_per_slice | A5×7 | 0.042 | 0.257 | 0.860 | 0.787 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A1 | column | A1×7 | 0.042 | 0.541 | 0.928 | 0.442 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A1 | free | A1×7 | 0.042 | 0.409 | 0.907 | 0.278 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.042 | 0.545 | 0.928 | 0.445 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A2 | column | A2×7 | 0.042 | 0.538 | 0.928 | 0.443 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A2 | free | A2×7 | 0.042 | 0.409 | 0.907 | 0.283 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.042 | 0.543 | 0.928 | 0.447 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A3 | column | A3×7 | 0.042 | 0.475 | 0.919 | 0.596 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A3 | free | A3×7 | 0.042 | 0.340 | 0.890 | 0.452 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.042 | 0.378 | 0.900 | 0.502 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A4 | column | A4×7 | 0.042 | 0.408 | 0.907 | 0.553 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A4 | free | A4×7 | 0.042 | 0.321 | 0.884 | 0.445 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.042 | 0.429 | 0.911 | 0.573 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A5 | column | A5×7 | 0.042 | 0.305 | 0.879 | 0.817 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A5 | free | A5×7 | 0.042 | 0.219 | 0.839 | 0.756 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.042 | 0.257 | 0.860 | 0.787 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A6 | column | A6×7 | 0.042 | 0.235 | 0.848 | 0.848 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A6 | free | A6×7 | 0.042 | 0.152 | 0.783 | 0.783 |
| xc7k70tfbg484-1 | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.042 | 0.284 | 0.871 | 0.871 |

## Designs: median of the 50 worst paths (DSP/BRAM paths excluded)
| design | part | corner | paths | with CARRY | f_path | f_path corrected | corrected, LUT-only paths | LUT input pins on these paths |
|---|---|---|---|---|---|---|---|---|
| aes | xc7k160tfbg484-1 | Fast | 50 | 0 | 0.888 | 0.724 | 0.724 | A1×52 A2×34 A3×69 A4×134 A5×72 A6×87 |
| aes | xc7k160tfbg484-1 | Slow | 50 | 0 | 0.878 | 0.685 | 0.685 | A1×28 A2×48 A3×84 A4×171 A5×44 A6×75 |
| aes | xc7k70tfbg484-1 | Fast | 50 | 0 | 0.886 | 0.729 | 0.729 | A1×61 A2×29 A3×21 A4×112 A5×83 A6×87 |
| aes | xc7k70tfbg484-1 | Slow | 50 | 0 | 0.879 | 0.660 | 0.660 | A1×96 A2×35 A3×33 A4×99 A5×104 A6×53 |
| biriscv | xc7k160tfbg484-1 | Fast | 50 | 50 | 0.831 | 0.667 | nan | A1×51 A2×106 A3×38 A4×175 A5×312 A6×243 |
| biriscv | xc7k160tfbg484-1 | Slow | 50 | 50 | 0.786 | 0.714 | nan | A1×35 A2×71 A3×37 A4×163 A5×244 A6×334 |
| biriscv | xc7k70tfbg484-1 | Fast | 50 | 50 | 0.838 | 0.758 | nan | A1×39 A2×51 A3×57 A4×56 A5×299 A6×567 |
| biriscv | xc7k70tfbg484-1 | Slow | 50 | 50 | 0.838 | 0.702 | nan | A1×1 A2×51 A3×173 A4×83 A5×284 A6×456 |
| blake2s | xc7k160tfbg484-1 | Fast | 50 | 50 | 0.689 | 0.606 | nan | A1×10 A2×84 A3×2 A4×51 A5×197 A6×247 |
| blake2s | xc7k160tfbg484-1 | Slow | 50 | 50 | 0.631 | 0.541 | nan | A1×51 A2×36 A3×34 A4×29 A5×202 A6×229 |
| blake2s | xc7k70tfbg484-1 | Fast | 50 | 50 | 0.695 | 0.656 | nan | A1×14 A2×5 A3×81 A4×10 A5×96 A6×373 |
| blake2s | xc7k70tfbg484-1 | Slow | 50 | 50 | 0.639 | 0.599 | nan | A1×17 A2×11 A3×46 A4×25 A5×101 A6×336 |
| chacha | xc7k160tfbg484-1 | Fast | 50 | 50 | 0.611 | 0.561 | nan | A1×26 A2×27 A3×2 A4×20 A5×101 A6×188 |
| chacha | xc7k160tfbg484-1 | Slow | 50 | 50 | 0.590 | 0.543 | nan | A1×30 A2×23 A3×1 A4×21 A5×96 A6×195 |
| chacha | xc7k70tfbg484-1 | Fast | 50 | 50 | 0.601 | 0.557 | nan | A1×36 A2×21 A3×4 A4×2 A5×125 A6×211 |
| chacha | xc7k70tfbg484-1 | Slow | 50 | 50 | 0.585 | 0.534 | nan | A1×6 A2×51 A3×5 A4×3 A5×125 A6×208 |
| fpu_add | xc7k160tfbg484-1 | Fast | 50 | 0 | 0.855 | 0.770 | 0.770 | A2×50 A5×100 A6×100 |
| fpu_add | xc7k160tfbg484-1 | Slow | 50 | 1 | 0.853 | 0.712 | 0.712 | A1×6 A2×49 A3×5 A4×46 A5×95 A6×46 |
| fpu_add | xc7k70tfbg484-1 | Fast | 50 | 0 | 0.853 | 0.726 | 0.726 | A1×11 A2×40 A3×1 A4×38 A5×39 A6×75 |
| fpu_add | xc7k70tfbg484-1 | Slow | 50 | 8 | 0.856 | 0.710 | 0.711 | A1×23 A2×33 A4×30 A5×52 A6×52 |
| neorv32 | xc7k160tfbg484-1 | Fast | 26 | 0 | 0.832 | 0.656 | 0.656 | A2×52 A4×26 A5×52 |
| neorv32 | xc7k160tfbg484-1 | Slow | 25 | 0 | 0.825 | 0.629 | 0.629 | A2×50 A4×25 A5×50 |
| neorv32 | xc7k70tfbg484-1 | Fast | 32 | 0 | 0.866 | 0.689 | 0.689 | A1×22 A2×22 A3×22 A5×44 |
| neorv32 | xc7k70tfbg484-1 | Slow | 32 | 0 | 0.865 | 0.669 | 0.669 | A1×27 A2×27 A3×27 A5×54 |
| picorv32 | xc7k160tfbg484-1 | Fast | 50 | 15 | 0.794 | 0.631 | 0.626 | A1×2 A2×56 A3×5 A4×20 A5×85 A6×21 |
| picorv32 | xc7k160tfbg484-1 | Slow | 50 | 9 | 0.793 | 0.572 | 0.567 | A2×59 A3×8 A4×14 A5×117 A6×25 |
| picorv32 | xc7k70tfbg484-1 | Fast | 50 | 4 | 0.830 | 0.706 | 0.751 | A1×4 A3×40 A4×75 A5×88 A6×31 |
| picorv32 | xc7k70tfbg484-1 | Slow | 50 | 1 | 0.831 | 0.663 | 0.663 | A1×1 A3×46 A4×83 A5×89 A6×28 |
| serv | xc7k160tfbg484-1 | Fast | 50 | 0 | 0.794 | 0.625 | 0.625 | A1×8 A2×37 A3×35 A4×26 A5×91 A6×33 |
| serv | xc7k160tfbg484-1 | Slow | 50 | 0 | 0.793 | 0.604 | 0.604 | A1×8 A2×37 A3×43 A4×18 A5×99 A6×25 |
| serv | xc7k70tfbg484-1 | Fast | 50 | 0 | 0.819 | 0.657 | 0.657 | A1×6 A2×8 A3×83 A4×46 A5×54 A6×31 |
| serv | xc7k70tfbg484-1 | Slow | 50 | 0 | 0.815 | 0.622 | 0.622 | A1×15 A2×8 A3×72 A4×58 A5×44 A6×32 |
| sha256 | xc7k160tfbg484-1 | Fast | 50 | 50 | 0.661 | 0.546 | nan | A1×63 A2×38 A3×6 A4×28 A5×187 A6×87 |
| sha256 | xc7k160tfbg484-1 | Slow | 50 | 50 | 0.647 | 0.528 | nan | A1×63 A2×19 A3×7 A4×53 A5×168 A6×67 |
| sha256 | xc7k70tfbg484-1 | Fast | 50 | 50 | 0.671 | 0.600 | nan | A1×40 A2×10 A3×52 A4×8 A5×173 A6×158 |
| sha256 | xc7k70tfbg484-1 | Slow | 50 | 50 | 0.638 | 0.543 | nan | A2×10 A3×105 A4×54 A5×130 A6×138 |
| sha512 | xc7k160tfbg484-1 | Fast | 50 | 50 | 0.637 | 0.554 | nan | A1×100 A3×8 A4×8 A5×175 A6×263 |
| sha512 | xc7k160tfbg484-1 | Slow | 50 | 50 | 0.641 | 0.535 | nan | A1×28 A2×36 A3×52 A4×48 A5×167 A6×179 |
| sha512 | xc7k70tfbg484-1 | Fast | 50 | 48 | 0.637 | 0.594 | 0.867 | A1×2 A2×2 A3×57 A4×50 A5×172 A6×255 |
| sha512 | xc7k70tfbg484-1 | Slow | 50 | 50 | 0.624 | 0.569 | nan | A3×60 A4×55 A5×193 A6×234 |
| xgmii_tx | xc7k160tfbg484-1 | Fast | 50 | 0 | 0.822 | 0.685 | 0.685 | A1×31 A2×24 A3×27 A4×31 A5×68 A6×52 |
| xgmii_tx | xc7k160tfbg484-1 | Slow | 50 | 0 | 0.816 | 0.646 | 0.646 | A1×32 A2×22 A3×31 A4×34 A5×65 A6×55 |
| xgmii_tx | xc7k70tfbg484-1 | Fast | 50 | 0 | 0.884 | 0.768 | 0.768 | A1×10 A2×11 A3×36 A4×33 A5×30 A6×24 |
| xgmii_tx | xc7k70tfbg484-1 | Slow | 50 | 0 | 0.843 | 0.678 | 0.678 | A1×18 A2×16 A3×36 A4×42 A5×38 A6×31 |

## Composition factor, before and after the pin correction
r ∈ [0.4737, 0.6667]; dense placements (column, one_per_slice, free); f_path over the design medians.

| part | corner | oscillator chain | f_RO | f_path | ρ | f_RO corrected | f_path corrected | ρ corrected |
|---|---|---|---|---|---|---|---|---|
| xc7k160tfbg484-1 | Slow | all styles | 0.769–0.926 | 0.590–0.878 | 0.904–1.346 | 0.271–0.864 | 0.528–0.714 | 0.728–1.325 |
| xc7k160tfbg484-1 | Slow | dual (Coutet packing) | 0.817–0.844 | 0.590–0.878 | 0.944–1.241 | 0.301–0.401 | 0.528–0.714 | 0.742–0.951 |
| xc7k160tfbg484-1 | Slow | lut1 | 0.769–0.852 | 0.590–0.878 | 0.904–1.250 | 0.578–0.781 | 0.528–0.714 | 0.898–1.226 |
| xc7k160tfbg484-1 | Fast | all styles | 0.708–0.906 | 0.611–0.888 | 0.849–1.297 | 0.266–0.831 | 0.546–0.770 | 0.691–1.267 |
| xc7k160tfbg484-1 | Fast | dual (Coutet packing) | 0.806–0.837 | 0.611–0.888 | 0.926–1.213 | 0.292–0.398 | 0.546–0.770 | 0.702–0.943 |
| xc7k160tfbg484-1 | Fast | lut1 | 0.708–0.815 | 0.611–0.888 | 0.849–1.188 | 0.550–0.760 | 0.546–0.770 | 0.837–1.188 |
| xc7k70tfbg484-1 | Slow | all styles | 0.774–0.926 | 0.585–0.879 | 0.907–1.350 | 0.272–0.865 | 0.534–0.710 | 0.731–1.321 |
| xc7k70tfbg484-1 | Slow | dual (Coutet packing) | 0.809–0.844 | 0.585–0.879 | 0.936–1.245 | 0.272–0.406 | 0.534–0.710 | 0.731–0.951 |
| xc7k70tfbg484-1 | Slow | lut1 | 0.774–0.854 | 0.585–0.879 | 0.907–1.257 | 0.582–0.778 | 0.534–0.710 | 0.903–1.217 |
| xc7k70tfbg484-1 | Fast | all styles | 0.713–0.908 | 0.601–0.886 | 0.855–1.310 | 0.238–0.832 | 0.557–0.768 | 0.681–1.257 |
| xc7k70tfbg484-1 | Fast | dual (Coutet packing) | 0.806–0.847 | 0.601–0.886 | 0.927–1.233 | 0.258–0.395 | 0.557–0.768 | 0.689–0.938 |
| xc7k70tfbg484-1 | Fast | lut1 | 0.713–0.812 | 0.601–0.886 | 0.855–1.193 | 0.565–0.785 | 0.557–0.768 | 0.848–1.204 |

## LUT arc delay by slice output (finding A5)
All LUT arcs on the reported design paths; 'slow' = booked above 2 x the smallest LUT arc of the part/corner.
If the slow class is the output mux, xMUX rows have slow share near 1 and direct rows near 0.

| part | corner | LUT output | arcs | median ns | min ns | max ns | slow share |
|---|---|---|---|---|---|---|---|
| xc7k160tfbg484-1 | Fast | direct | 5775 | 0.035 | 0.035 | 0.089 | 0.309 |
| xc7k160tfbg484-1 | Fast | intrasite | 1869 | 0.035 | 0.032 | 0.090 | 0.230 |
| xc7k160tfbg484-1 | Fast | xMUX | 557 | 0.037 | 0.032 | 0.091 | 0.145 |
| xc7k160tfbg484-1 | Slow | direct | 5732 | 0.053 | 0.053 | 0.172 | 0.340 |
| xc7k160tfbg484-1 | Slow | intrasite | 1891 | 0.053 | 0.053 | 0.184 | 0.224 |
| xc7k160tfbg484-1 | Slow | xMUX | 613 | 0.067 | 0.056 | 0.185 | 0.153 |
| xc7k70tfbg484-1 | Fast | direct | 5464 | 0.035 | 0.035 | 0.089 | 0.316 |
| xc7k70tfbg484-1 | Fast | intrasite | 2000 | 0.035 | 0.035 | 0.089 | 0.204 |
| xc7k70tfbg484-1 | Fast | xMUX | 608 | 0.037 | 0.032 | 0.091 | 0.179 |
| xc7k70tfbg484-1 | Slow | direct | 5601 | 0.053 | 0.053 | 0.172 | 0.315 |
| xc7k70tfbg484-1 | Slow | intrasite | 1961 | 0.053 | 0.053 | 0.179 | 0.231 |
| xc7k70tfbg484-1 | Slow | xMUX | 616 | 0.065 | 0.054 | 0.186 | 0.097 |

## LUT arc delay by input -> output edge (finding A5, edge dependence of the booking)
If the slow class is an edge-dependent arc, its share differs strongly between the four edge pairs.

| part | corner | input -> output edge | arcs | median ns | slow share |
|---|---|---|---|---|---|
| xc7k160tfbg484-1 | Fast | f->f | 517 | 0.035 | 0.331 |
| xc7k160tfbg484-1 | Fast | f->r | 1127 | 0.035 | 0.224 |
| xc7k160tfbg484-1 | Fast | r->f | 798 | 0.035 | 0.348 |
| xc7k160tfbg484-1 | Fast | r->r | 5759 | 0.035 | 0.277 |
| xc7k160tfbg484-1 | Slow | f->f | 642 | 0.053 | 0.263 |
| xc7k160tfbg484-1 | Slow | f->r | 1018 | 0.053 | 0.254 |
| xc7k160tfbg484-1 | Slow | r->f | 644 | 0.053 | 0.366 |
| xc7k160tfbg484-1 | Slow | r->r | 5932 | 0.053 | 0.304 |
| xc7k70tfbg484-1 | Fast | f->f | 524 | 0.035 | 0.071 |
| xc7k70tfbg484-1 | Fast | f->r | 925 | 0.035 | 0.181 |
| xc7k70tfbg484-1 | Fast | r->f | 649 | 0.035 | 0.341 |
| xc7k70tfbg484-1 | Fast | r->r | 5974 | 0.035 | 0.304 |
| xc7k70tfbg484-1 | Slow | f->f | 453 | 0.053 | 0.091 |
| xc7k70tfbg484-1 | Slow | f->r | 895 | 0.053 | 0.120 |
| xc7k70tfbg484-1 | Slow | r->f | 682 | 0.053 | 0.422 |
| xc7k70tfbg484-1 | Slow | r->r | 6148 | 0.053 | 0.300 |

## Routing-node fit of fan-out-1 nets (Sobas Eq. 3.12, non-negative least squares)

- xc7k160tfbg484-1 SlowMin: 147 nets, RMS residual 1.4 ps; pin_A1 263 ps, pin_A2 251 ps, pin_A3 168 ps, pin_A4 138 ps, BYP_ALT 120 ps, FAN_ALT 119 ps, IMUX 102 ps, SE2 98 ps, NW2 90 ps, SL1 89 ps, ER1 89 ps, NN2 88 ps, SR1 88 ps, NR1 85 ps, WL1 84 ps, NL1 83 ps
- xc7k160tfbg484-1 Slow: 147 nets, RMS residual 1.6 ps; pin_A1 327 ps, pin_A2 313 ps, pin_A3 209 ps, pin_A4 172 ps, BYP_ALT 144 ps, FAN_ALT 143 ps, IMUX 122 ps, SE2 118 ps, NW2 108 ps, NN2 107 ps, SL1 107 ps, ER1 106 ps, SR1 105 ps, NR1 102 ps, WL1 100 ps, NL1 100 ps
- xc7k70tfbg484-1 SlowMin: 147 nets, RMS residual 2.7 ps; pin_A1 262 ps, pin_A2 247 ps, pin_A3 176 ps, pin_A4 145 ps, FAN_ALT 117 ps, BYP_BOUNCE 117 ps, IMUX 99 ps, NN2 92 ps, ER1 90 ps, SE2 90 ps, SL1 87 ps, SR1 86 ps, NW2 84 ps, NL1 82 ps, NR1 82 ps, WL1 82 ps
- xc7k70tfbg484-1 Slow: 147 nets, RMS residual 2.8 ps; pin_A1 325 ps, pin_A2 308 ps, pin_A3 219 ps, pin_A4 181 ps, BYP_BOUNCE 142 ps, FAN_ALT 141 ps, IMUX 119 ps, NN2 110 ps, SE2 108 ps, NW2 107 ps, ER1 104 ps, SL1 104 ps, SR1 102 ps, WL1 101 ps, NL1 99 ps, NR1 98 ps
