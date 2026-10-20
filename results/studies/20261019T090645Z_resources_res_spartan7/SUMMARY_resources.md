<!-- study: 20261019T090645Z_resources_res_spartan7 | code 6be4327 | manifest sha256 e23ded15419c | status complete | analysis code 6be4327 -->
# Run 5: input-pin delay separated from routing

## Pin delay relative to A6 (LUT6 chains, identical fixed placements)
dnet: extra delay booked in the net into the LUT; dlut: extra delay booked in the LUT cell.

| part | corner | pin | net ns | LUT ns | dnet ns | dlut ns | total ns | booked as net |
|---|---|---|---|---|---|---|---|---|
| xc7s25csga225-1 | Fast | A1 | 0.384 | 0.056 | +0.221 | +0.000 | +0.221 | 1.00 |
| xc7s25csga225-1 | Fast | A2 | 0.366 | 0.056 | +0.202 | +0.000 | +0.202 | 1.00 |
| xc7s25csga225-1 | Fast | A3 | 0.271 | 0.056 | +0.107 | +0.000 | +0.107 | 1.00 |
| xc7s25csga225-1 | Fast | A4 | 0.260 | 0.056 | +0.096 | +0.000 | +0.096 | 1.00 |
| xc7s25csga225-1 | Fast | A5 | 0.176 | 0.056 | +0.013 | +0.000 | +0.013 | 1.00 |
| xc7s25csga225-1 | Fast | A6 | 0.164 | 0.056 | +0.000 | +0.000 | +0.000 | – |
| xc7s25csga225-1 | Slow | A1 | 0.924 | 0.124 | +0.538 | +0.000 | +0.538 | 1.00 |
| xc7s25csga225-1 | Slow | A2 | 0.907 | 0.124 | +0.521 | +0.000 | +0.521 | 1.00 |
| xc7s25csga225-1 | Slow | A3 | 0.679 | 0.124 | +0.293 | +0.000 | +0.293 | 1.00 |
| xc7s25csga225-1 | Slow | A4 | 0.678 | 0.124 | +0.292 | +0.000 | +0.292 | 1.00 |
| xc7s25csga225-1 | Slow | A5 | 0.443 | 0.124 | +0.057 | +0.000 | +0.057 | 1.00 |
| xc7s25csga225-1 | Slow | A6 | 0.386 | 0.124 | +0.000 | +0.000 | +0.000 | – |
| xc7s25csga225-1 | SlowMin | A1 | 0.757 | 0.100 | +0.434 | +0.000 | +0.434 | 1.00 |
| xc7s25csga225-1 | SlowMin | A2 | 0.745 | 0.100 | +0.421 | +0.000 | +0.421 | 1.00 |
| xc7s25csga225-1 | SlowMin | A3 | 0.558 | 0.100 | +0.235 | +0.000 | +0.235 | 1.00 |
| xc7s25csga225-1 | SlowMin | A4 | 0.560 | 0.100 | +0.236 | +0.000 | +0.236 | 1.00 |
| xc7s25csga225-1 | SlowMin | A5 | 0.368 | 0.100 | +0.044 | +0.000 | +0.044 | 1.00 |
| xc7s25csga225-1 | SlowMin | A6 | 0.324 | 0.100 | +0.000 | +0.000 | +0.000 | – |
| xc7s50csga324-1 | Fast | A1 | 0.375 | 0.056 | +0.218 | +0.000 | +0.218 | 1.00 |
| xc7s50csga324-1 | Fast | A2 | 0.364 | 0.056 | +0.206 | +0.000 | +0.206 | 1.00 |
| xc7s50csga324-1 | Fast | A3 | 0.269 | 0.056 | +0.112 | +0.000 | +0.112 | 1.00 |
| xc7s50csga324-1 | Fast | A4 | 0.251 | 0.056 | +0.093 | +0.000 | +0.093 | 1.00 |
| xc7s50csga324-1 | Fast | A5 | 0.173 | 0.056 | +0.016 | +0.000 | +0.016 | 1.00 |
| xc7s50csga324-1 | Fast | A6 | 0.158 | 0.056 | +0.000 | +0.000 | +0.000 | – |
| xc7s50csga324-1 | Slow | A1 | 0.898 | 0.124 | +0.528 | +0.000 | +0.528 | 1.00 |
| xc7s50csga324-1 | Slow | A2 | 0.903 | 0.124 | +0.533 | +0.000 | +0.533 | 1.00 |
| xc7s50csga324-1 | Slow | A3 | 0.673 | 0.124 | +0.303 | +0.000 | +0.303 | 1.00 |
| xc7s50csga324-1 | Slow | A4 | 0.652 | 0.124 | +0.282 | +0.000 | +0.282 | 1.00 |
| xc7s50csga324-1 | Slow | A5 | 0.431 | 0.124 | +0.061 | +0.000 | +0.061 | 1.00 |
| xc7s50csga324-1 | Slow | A6 | 0.370 | 0.124 | +0.000 | +0.000 | +0.000 | – |
| xc7s50csga324-1 | SlowMin | A1 | 0.736 | 0.100 | +0.425 | +0.000 | +0.425 | 1.00 |
| xc7s50csga324-1 | SlowMin | A2 | 0.741 | 0.100 | +0.431 | +0.000 | +0.431 | 1.00 |
| xc7s50csga324-1 | SlowMin | A3 | 0.553 | 0.100 | +0.243 | +0.000 | +0.243 | 1.00 |
| xc7s50csga324-1 | SlowMin | A4 | 0.538 | 0.100 | +0.228 | +0.000 | +0.228 | 1.00 |
| xc7s50csga324-1 | SlowMin | A5 | 0.358 | 0.100 | +0.047 | +0.000 | +0.047 | 1.00 |
| xc7s50csga324-1 | SlowMin | A6 | 0.310 | 0.100 | +0.000 | +0.000 | +0.000 | – |

Sobas 2023, Table 3.3 (p.118), ZU3EG, relative to A6: A1 90 ps, A2 77 ps, A3 55 ps, A4 48 ps, A5 17 ps.

## Oscillator chains: net share before and after the pin correction
| part | corner | style | locked pin | placement | pins used | LUT ns | net ns | f_RO | f_RO corrected |
|---|---|---|---|---|---|---|---|---|---|
| xc7s25csga225-1 | Fast | dual | - | column | A1×3 A2×4 | 0.102 | 0.365 | 0.781 | 0.332 |
| xc7s25csga225-1 | Fast | dual | - | free | A1×3 A2×4 | 0.104 | 0.337 | 0.764 | 0.287 |
| xc7s25csga225-1 | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.100 | 0.398 | 0.799 | 0.378 |
| xc7s25csga225-1 | Fast | lut1 | - | column | A4×2 A5×2 A6×3 | 0.056 | 0.123 | 0.688 | 0.514 |
| xc7s25csga225-1 | Fast | lut1 | - | free | A5×2 A6×5 | 0.056 | 0.088 | 0.612 | 0.587 |
| xc7s25csga225-1 | Fast | lut1 | - | one_per_slice | A5×7 | 0.056 | 0.165 | 0.747 | 0.689 |
| xc7s25csga225-1 | Fast | lut6 | A1 | column | A1×7 | 0.056 | 0.368 | 0.868 | 0.348 |
| xc7s25csga225-1 | Fast | lut6 | A1 | free | A1×7 | 0.056 | 0.321 | 0.851 | 0.265 |
| xc7s25csga225-1 | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.056 | 0.401 | 0.877 | 0.395 |
| xc7s25csga225-1 | Fast | lut6 | A2 | column | A2×7 | 0.056 | 0.359 | 0.865 | 0.378 |
| xc7s25csga225-1 | Fast | lut6 | A2 | free | A2×7 | 0.056 | 0.295 | 0.840 | 0.264 |
| xc7s25csga225-1 | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.056 | 0.373 | 0.869 | 0.398 |
| xc7s25csga225-1 | Fast | lut6 | A3 | column | A3×7 | 0.056 | 0.286 | 0.836 | 0.523 |
| xc7s25csga225-1 | Fast | lut6 | A3 | free | A3×7 | 0.056 | 0.226 | 0.802 | 0.422 |
| xc7s25csga225-1 | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.056 | 0.256 | 0.821 | 0.477 |
| xc7s25csga225-1 | Fast | lut6 | A4 | column | A4×7 | 0.056 | 0.252 | 0.818 | 0.506 |
| xc7s25csga225-1 | Fast | lut6 | A4 | free | A4×7 | 0.056 | 0.214 | 0.793 | 0.436 |
| xc7s25csga225-1 | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.056 | 0.268 | 0.827 | 0.530 |
| xc7s25csga225-1 | Fast | lut6 | A5 | column | A5×7 | 0.056 | 0.188 | 0.770 | 0.719 |
| xc7s25csga225-1 | Fast | lut6 | A5 | free | A5×7 | 0.056 | 0.149 | 0.726 | 0.664 |
| xc7s25csga225-1 | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.056 | 0.165 | 0.747 | 0.689 |
| xc7s25csga225-1 | Fast | lut6 | A6 | column | A6×7 | 0.056 | 0.139 | 0.712 | 0.712 |
| xc7s25csga225-1 | Fast | lut6 | A6 | free | A6×7 | 0.056 | 0.093 | 0.623 | 0.623 |
| xc7s25csga225-1 | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.056 | 0.189 | 0.771 | 0.771 |
| xc7s25csga225-1 | Slow | dual | - | column | A1×3 A2×4 | 0.253 | 0.892 | 0.779 | 0.318 |
| xc7s25csga225-1 | Slow | dual | - | free | A1×3 A2×4 | 0.256 | 0.806 | 0.759 | 0.262 |
| xc7s25csga225-1 | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.251 | 0.951 | 0.791 | 0.352 |
| xc7s25csga225-1 | Slow | lut1 | - | column | A4×2 A5×2 A6×3 | 0.124 | 0.311 | 0.715 | 0.485 |
| xc7s25csga225-1 | Slow | lut1 | - | free | A5×2 A6×5 | 0.124 | 0.223 | 0.643 | 0.596 |
| xc7s25csga225-1 | Slow | lut1 | - | one_per_slice | A5×7 | 0.124 | 0.402 | 0.764 | 0.655 |
| xc7s25csga225-1 | Slow | lut6 | A1 | column | A1×7 | 0.124 | 0.901 | 0.879 | 0.355 |
| xc7s25csga225-1 | Slow | lut6 | A1 | free | A1×7 | 0.124 | 0.783 | 0.863 | 0.270 |
| xc7s25csga225-1 | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.124 | 0.946 | 0.884 | 0.382 |
| xc7s25csga225-1 | Slow | lut6 | A2 | column | A2×7 | 0.124 | 0.882 | 0.877 | 0.358 |
| xc7s25csga225-1 | Slow | lut6 | A2 | free | A2×7 | 0.124 | 0.714 | 0.852 | 0.230 |
| xc7s25csga225-1 | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.124 | 0.933 | 0.883 | 0.390 |
| xc7s25csga225-1 | Slow | lut6 | A3 | column | A3×7 | 0.124 | 0.724 | 0.854 | 0.508 |
| xc7s25csga225-1 | Slow | lut6 | A3 | free | A3×7 | 0.124 | 0.575 | 0.823 | 0.404 |
| xc7s25csga225-1 | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.124 | 0.634 | 0.836 | 0.450 |
| xc7s25csga225-1 | Slow | lut6 | A4 | column | A4×7 | 0.124 | 0.647 | 0.839 | 0.460 |
| xc7s25csga225-1 | Slow | lut6 | A4 | free | A4×7 | 0.124 | 0.550 | 0.816 | 0.382 |
| xc7s25csga225-1 | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.124 | 0.710 | 0.851 | 0.501 |
| xc7s25csga225-1 | Slow | lut6 | A5 | column | A5×7 | 0.124 | 0.484 | 0.796 | 0.702 |
| xc7s25csga225-1 | Slow | lut6 | A5 | free | A5×7 | 0.124 | 0.379 | 0.753 | 0.640 |
| xc7s25csga225-1 | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.124 | 0.402 | 0.764 | 0.655 |
| xc7s25csga225-1 | Slow | lut6 | A6 | column | A6×7 | 0.124 | 0.336 | 0.730 | 0.730 |
| xc7s25csga225-1 | Slow | lut6 | A6 | free | A6×7 | 0.124 | 0.229 | 0.649 | 0.649 |
| xc7s25csga225-1 | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.124 | 0.436 | 0.779 | 0.779 |
| xc7s25csga225-1 | SlowMin | dual | - | column | A1×3 A2×4 | 0.204 | 0.732 | 0.782 | 0.326 |
| xc7s25csga225-1 | SlowMin | dual | - | free | A1×3 A2×4 | 0.206 | 0.660 | 0.762 | 0.270 |
| xc7s25csga225-1 | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.203 | 0.781 | 0.794 | 0.361 |
| xc7s25csga225-1 | SlowMin | lut1 | - | column | A4×2 A5×2 A6×3 | 0.100 | 0.258 | 0.721 | 0.497 |
| xc7s25csga225-1 | SlowMin | lut1 | - | free | A5×2 A6×5 | 0.100 | 0.186 | 0.651 | 0.606 |
| xc7s25csga225-1 | SlowMin | lut1 | - | one_per_slice | A5×7 | 0.100 | 0.334 | 0.770 | 0.668 |
| xc7s25csga225-1 | SlowMin | lut6 | A1 | column | A1×7 | 0.100 | 0.739 | 0.881 | 0.364 |
| xc7s25csga225-1 | SlowMin | lut6 | A1 | free | A1×7 | 0.100 | 0.640 | 0.865 | 0.279 |
| xc7s25csga225-1 | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.100 | 0.776 | 0.886 | 0.391 |
| xc7s25csga225-1 | SlowMin | lut6 | A2 | column | A2×7 | 0.100 | 0.723 | 0.878 | 0.367 |
| xc7s25csga225-1 | SlowMin | lut6 | A2 | free | A2×7 | 0.100 | 0.582 | 0.853 | 0.236 |
| xc7s25csga225-1 | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.100 | 0.767 | 0.885 | 0.399 |
| xc7s25csga225-1 | SlowMin | lut6 | A3 | column | A3×7 | 0.100 | 0.596 | 0.856 | 0.519 |
| xc7s25csga225-1 | SlowMin | lut6 | A3 | free | A3×7 | 0.100 | 0.472 | 0.825 | 0.415 |
| xc7s25csga225-1 | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.100 | 0.521 | 0.839 | 0.461 |
| xc7s25csga225-1 | SlowMin | lut6 | A4 | column | A4×7 | 0.100 | 0.533 | 0.842 | 0.469 |
| xc7s25csga225-1 | SlowMin | lut6 | A4 | free | A4×7 | 0.100 | 0.453 | 0.819 | 0.393 |
| xc7s25csga225-1 | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.100 | 0.587 | 0.854 | 0.511 |
| xc7s25csga225-1 | SlowMin | lut6 | A5 | column | A5×7 | 0.100 | 0.402 | 0.801 | 0.713 |
| xc7s25csga225-1 | SlowMin | lut6 | A5 | free | A5×7 | 0.100 | 0.315 | 0.759 | 0.652 |
| xc7s25csga225-1 | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.100 | 0.334 | 0.770 | 0.668 |
| xc7s25csga225-1 | SlowMin | lut6 | A6 | column | A6×7 | 0.100 | 0.283 | 0.739 | 0.739 |
| xc7s25csga225-1 | SlowMin | lut6 | A6 | free | A6×7 | 0.100 | 0.192 | 0.658 | 0.658 |
| xc7s25csga225-1 | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.100 | 0.365 | 0.785 | 0.785 |
| xc7s50csga324-1 | Fast | dual | - | column | A1×3 A2×4 | 0.102 | 0.355 | 0.776 | 0.315 |
| xc7s50csga324-1 | Fast | dual | - | free | A1×3 A2×4 | 0.105 | 0.340 | 0.765 | 0.289 |
| xc7s50csga324-1 | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.100 | 0.398 | 0.799 | 0.376 |
| xc7s50csga324-1 | Fast | lut1 | - | column | A4×1 A5×2 A6×4 | 0.056 | 0.115 | 0.672 | 0.567 |
| xc7s50csga324-1 | Fast | lut1 | - | free | A6×7 | 0.056 | 0.080 | 0.589 | 0.589 |
| xc7s50csga324-1 | Fast | lut1 | - | one_per_slice | A5×7 | 0.056 | 0.165 | 0.747 | 0.675 |
| xc7s50csga324-1 | Fast | lut6 | A1 | column | A1×7 | 0.056 | 0.349 | 0.862 | 0.325 |
| xc7s50csga324-1 | Fast | lut6 | A1 | free | A1×7 | 0.056 | 0.297 | 0.841 | 0.225 |
| xc7s50csga324-1 | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.056 | 0.401 | 0.877 | 0.401 |
| xc7s50csga324-1 | Fast | lut6 | A2 | column | A2×7 | 0.056 | 0.355 | 0.864 | 0.361 |
| xc7s50csga324-1 | Fast | lut6 | A2 | free | A2×7 | 0.056 | 0.305 | 0.845 | 0.274 |
| xc7s50csga324-1 | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.056 | 0.373 | 0.869 | 0.389 |
| xc7s50csga324-1 | Fast | lut6 | A3 | column | A3×7 | 0.056 | 0.283 | 0.835 | 0.505 |
| xc7s50csga324-1 | Fast | lut6 | A3 | free | A3×7 | 0.056 | 0.234 | 0.807 | 0.421 |
| xc7s50csga324-1 | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.056 | 0.256 | 0.821 | 0.462 |
| xc7s50csga324-1 | Fast | lut6 | A4 | column | A4×7 | 0.056 | 0.234 | 0.807 | 0.485 |
| xc7s50csga324-1 | Fast | lut6 | A4 | free | A4×7 | 0.056 | 0.214 | 0.793 | 0.448 |
| xc7s50csga324-1 | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.056 | 0.268 | 0.827 | 0.539 |
| xc7s50csga324-1 | Fast | lut6 | A5 | column | A5×7 | 0.056 | 0.182 | 0.764 | 0.698 |
| xc7s50csga324-1 | Fast | lut6 | A5 | free | A5×7 | 0.056 | 0.155 | 0.734 | 0.660 |
| xc7s50csga324-1 | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.056 | 0.165 | 0.747 | 0.675 |
| xc7s50csga324-1 | Fast | lut6 | A6 | column | A6×7 | 0.056 | 0.126 | 0.693 | 0.693 |
| xc7s50csga324-1 | Fast | lut6 | A6 | free | A6×7 | 0.056 | 0.080 | 0.589 | 0.589 |
| xc7s50csga324-1 | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.056 | 0.189 | 0.771 | 0.771 |
| xc7s50csga324-1 | Slow | dual | - | column | A1×3 A2×4 | 0.253 | 0.865 | 0.774 | 0.299 |
| xc7s50csga324-1 | Slow | dual | - | free | A1×3 A2×4 | 0.258 | 0.808 | 0.758 | 0.260 |
| xc7s50csga324-1 | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.251 | 0.951 | 0.791 | 0.350 |
| xc7s50csga324-1 | Slow | lut1 | - | column | A4×1 A5×2 A6×4 | 0.124 | 0.288 | 0.699 | 0.560 |
| xc7s50csga324-1 | Slow | lut1 | - | free | A6×7 | 0.124 | 0.201 | 0.619 | 0.619 |
| xc7s50csga324-1 | Slow | lut1 | - | one_per_slice | A5×7 | 0.124 | 0.402 | 0.764 | 0.649 |
| xc7s50csga324-1 | Slow | lut6 | A1 | column | A1×7 | 0.124 | 0.850 | 0.873 | 0.330 |
| xc7s50csga324-1 | Slow | lut6 | A1 | free | A1×7 | 0.124 | 0.726 | 0.854 | 0.233 |
| xc7s50csga324-1 | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.124 | 0.946 | 0.884 | 0.391 |
| xc7s50csga324-1 | Slow | lut6 | A2 | column | A2×7 | 0.124 | 0.873 | 0.876 | 0.341 |
| xc7s50csga324-1 | Slow | lut6 | A2 | free | A2×7 | 0.124 | 0.734 | 0.855 | 0.234 |
| xc7s50csga324-1 | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.124 | 0.933 | 0.883 | 0.378 |
| xc7s50csga324-1 | Slow | lut6 | A3 | column | A3×7 | 0.124 | 0.712 | 0.852 | 0.489 |
| xc7s50csga324-1 | Slow | lut6 | A3 | free | A3×7 | 0.124 | 0.598 | 0.828 | 0.409 |
| xc7s50csga324-1 | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.124 | 0.634 | 0.836 | 0.437 |
| xc7s50csga324-1 | Slow | lut6 | A4 | column | A4×7 | 0.124 | 0.594 | 0.827 | 0.434 |
| xc7s50csga324-1 | Slow | lut6 | A4 | free | A4×7 | 0.124 | 0.548 | 0.816 | 0.396 |
| xc7s50csga324-1 | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.124 | 0.710 | 0.851 | 0.513 |
| xc7s50csga324-1 | Slow | lut6 | A5 | column | A5×7 | 0.124 | 0.459 | 0.787 | 0.683 |
| xc7s50csga324-1 | Slow | lut6 | A5 | free | A5×7 | 0.124 | 0.385 | 0.757 | 0.638 |
| xc7s50csga324-1 | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.124 | 0.402 | 0.764 | 0.649 |
| xc7s50csga324-1 | Slow | lut6 | A6 | column | A6×7 | 0.124 | 0.304 | 0.710 | 0.710 |
| xc7s50csga324-1 | Slow | lut6 | A6 | free | A6×7 | 0.124 | 0.201 | 0.619 | 0.619 |
| xc7s50csga324-1 | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.124 | 0.436 | 0.779 | 0.779 |
| xc7s50csga324-1 | SlowMin | dual | - | column | A1×3 A2×4 | 0.204 | 0.709 | 0.777 | 0.307 |
| xc7s50csga324-1 | SlowMin | dual | - | free | A1×3 A2×4 | 0.208 | 0.644 | 0.756 | 0.253 |
| xc7s50csga324-1 | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.203 | 0.781 | 0.794 | 0.358 |
| xc7s50csga324-1 | SlowMin | lut1 | - | column | A4×1 A5×2 A6×4 | 0.100 | 0.240 | 0.706 | 0.570 |
| xc7s50csga324-1 | SlowMin | lut1 | - | free | A6×7 | 0.100 | 0.169 | 0.629 | 0.629 |
| xc7s50csga324-1 | SlowMin | lut1 | - | one_per_slice | A5×7 | 0.100 | 0.334 | 0.770 | 0.661 |
| xc7s50csga324-1 | SlowMin | lut6 | A1 | column | A1×7 | 0.100 | 0.695 | 0.874 | 0.339 |
| xc7s50csga324-1 | SlowMin | lut6 | A1 | free | A1×7 | 0.100 | 0.592 | 0.855 | 0.241 |
| xc7s50csga324-1 | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.100 | 0.776 | 0.886 | 0.400 |
| xc7s50csga324-1 | SlowMin | lut6 | A2 | column | A2×7 | 0.100 | 0.716 | 0.877 | 0.349 |
| xc7s50csga324-1 | SlowMin | lut6 | A2 | free | A2×7 | 0.100 | 0.599 | 0.857 | 0.241 |
| xc7s50csga324-1 | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.100 | 0.767 | 0.885 | 0.387 |
| xc7s50csga324-1 | SlowMin | lut6 | A3 | column | A3×7 | 0.100 | 0.585 | 0.854 | 0.500 |
| xc7s50csga324-1 | SlowMin | lut6 | A3 | free | A3×7 | 0.100 | 0.491 | 0.831 | 0.420 |
| xc7s50csga324-1 | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.100 | 0.521 | 0.839 | 0.448 |
| xc7s50csga324-1 | SlowMin | lut6 | A4 | column | A4×7 | 0.100 | 0.489 | 0.830 | 0.443 |
| xc7s50csga324-1 | SlowMin | lut6 | A4 | free | A4×7 | 0.100 | 0.451 | 0.819 | 0.406 |
| xc7s50csga324-1 | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.100 | 0.587 | 0.854 | 0.523 |
| xc7s50csga324-1 | SlowMin | lut6 | A5 | column | A5×7 | 0.100 | 0.381 | 0.792 | 0.694 |
| xc7s50csga324-1 | SlowMin | lut6 | A5 | free | A5×7 | 0.100 | 0.320 | 0.762 | 0.650 |
| xc7s50csga324-1 | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.100 | 0.334 | 0.770 | 0.661 |
| xc7s50csga324-1 | SlowMin | lut6 | A6 | column | A6×7 | 0.100 | 0.255 | 0.719 | 0.719 |
| xc7s50csga324-1 | SlowMin | lut6 | A6 | free | A6×7 | 0.100 | 0.169 | 0.629 | 0.629 |
| xc7s50csga324-1 | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.100 | 0.365 | 0.785 | 0.785 |

## Designs: median of the 50 worst paths (DSP/BRAM paths excluded)
| design | part | corner | paths | with CARRY | f_path | f_path corrected | corrected, LUT-only paths | LUT input pins on these paths |
|---|---|---|---|---|---|---|---|---|
| aes | xc7s25csga225-1 | Fast | 50 | 0 | 0.844 | 0.676 | 0.676 | A1×107 A2×18 A3×12 A4×73 A5×119 A6×117 |
| aes | xc7s25csga225-1 | Slow | 50 | 0 | 0.815 | 0.614 | 0.614 | A1×41 A2×33 A3×74 A4×98 A5×88 A6×116 |
| aes | xc7s50csga324-1 | Fast | 50 | 0 | 0.846 | 0.680 | 0.680 | A1×93 A2×26 A3×40 A4×25 A5×132 A6×130 |
| aes | xc7s50csga324-1 | Slow | 50 | 0 | 0.829 | 0.611 | 0.611 | A1×93 A2×39 A3×38 A4×30 A5×107 A6×134 |
| biriscv | xc7s25csga225-1 | Fast | 50 | 50 | 0.794 | 0.700 | nan | A1×41 A2×13 A3×176 A4×94 A5×307 A6×367 |
| biriscv | xc7s25csga225-1 | Slow | 50 | 50 | 0.772 | 0.643 | nan | A1×1 A2×14 A3×138 A4×215 A5×432 A6×259 |
| biriscv | xc7s50csga324-1 | Fast | 50 | 50 | 0.799 | 0.692 | nan | A1×53 A2×36 A3×110 A4×111 A5×198 A6×335 |
| biriscv | xc7s50csga324-1 | Slow | 50 | 50 | 0.761 | 0.581 | nan | A1×49 A2×47 A3×179 A4×184 A5×198 A6×160 |
| blake2s | xc7s25csga225-1 | Fast | 50 | 50 | 0.655 | 0.622 | nan | A3×69 A4×28 A5×174 A6×325 |
| blake2s | xc7s25csga225-1 | Slow | 50 | 50 | 0.613 | 0.533 | nan | A1×17 A2×5 A3×57 A4×67 A5×190 A6×239 |
| blake2s | xc7s50csga324-1 | Fast | 50 | 50 | 0.605 | 0.555 | nan | A1×4 A2×46 A3×20 A4×2 A5×205 A6×269 |
| blake2s | xc7s50csga324-1 | Slow | 50 | 50 | 0.568 | 0.500 | nan | A1×11 A2×50 A3×17 A4×2 A5×218 A6×233 |
| chacha | xc7s25csga225-1 | Fast | 50 | 50 | 0.537 | 0.498 | nan | A1×41 A3×9 A4×2 A5×85 A6×262 |
| chacha | xc7s25csga225-1 | Slow | 50 | 50 | 0.470 | 0.424 | nan | A1×21 A2×20 A3×24 A4×5 A5×99 A6×231 |
| chacha | xc7s50csga324-1 | Fast | 50 | 50 | 0.572 | 0.530 | nan | A1×36 A2×14 A3×1 A4×4 A5×65 A6×280 |
| chacha | xc7s50csga324-1 | Slow | 50 | 50 | 0.461 | 0.414 | nan | A1×14 A2×36 A4×4 A5×62 A6×262 |
| fpu_add | xc7s25csga225-1 | Fast | 50 | 14 | 0.819 | 0.631 | 0.634 | A1×62 A2×14 A3×36 A4×14 A5×42 A6×40 |
| fpu_add | xc7s25csga225-1 | Slow | 50 | 21 | 0.788 | 0.572 | 0.627 | A1×40 A2×24 A3×14 A4×39 A5×41 A6×29 |
| fpu_add | xc7s50csga324-1 | Fast | 50 | 0 | 0.803 | 0.650 | 0.650 | A1×49 A2×51 A4×1 A5×98 A6×51 |
| fpu_add | xc7s50csga324-1 | Slow | 50 | 3 | 0.791 | 0.603 | 0.604 | A1×90 A2×3 A3×4 A4×9 A5×91 A6×44 |
| neorv32 | xc7s25csga225-1 | Fast | 45 | 0 | 0.811 | 0.714 | 0.714 | A1×1 A3×27 A4×55 A5×54 A6×3 |
| neorv32 | xc7s25csga225-1 | Slow | 38 | 0 | 0.782 | 0.641 | 0.641 | A3×38 A4×76 A5×76 |
| neorv32 | xc7s50csga324-1 | Fast | 32 | 0 | 0.851 | 0.707 | 0.707 | A1×27 A2×32 A3×1 A4×6 A5×55 A6×39 |
| neorv32 | xc7s50csga324-1 | Slow | 30 | 0 | 0.804 | 0.581 | 0.581 | A2×60 A3×30 A5×60 |
| picorv32 | xc7s25csga225-1 | Fast | 50 | 5 | 0.765 | 0.671 | 0.670 | A1×1 A2×6 A3×65 A4×26 A5×101 A6×19 |
| picorv32 | xc7s25csga225-1 | Slow | 50 | 6 | 0.721 | 0.586 | 0.586 | A1×3 A2×6 A3×56 A4×40 A5×120 A6×6 |
| picorv32 | xc7s50csga324-1 | Fast | 50 | 0 | 0.782 | 0.770 | 0.770 | A1×24 A2×23 A3×2 A4×28 A5×53 A6×28 |
| picorv32 | xc7s50csga324-1 | Slow | 50 | 2 | 0.736 | 0.493 | 0.491 | A1×4 A2×34 A3×34 A4×59 A5×69 A6×40 |
| serv | xc7s25csga225-1 | Fast | 50 | 0 | 0.770 | 0.627 | 0.627 | A1×11 A2×36 A3×8 A4×50 A5×80 A6×45 |
| serv | xc7s25csga225-1 | Slow | 50 | 0 | 0.750 | 0.559 | 0.559 | A1×14 A2×39 A3×12 A4×46 A5×78 A6×42 |
| serv | xc7s50csga324-1 | Fast | 50 | 0 | 0.754 | 0.552 | 0.552 | A1×5 A2×46 A3×6 A4×74 A5×53 A6×41 |
| serv | xc7s50csga324-1 | Slow | 50 | 0 | 0.729 | 0.473 | 0.473 | A1×13 A2×45 A3×8 A4×67 A5×60 A6×34 |
| sha256 | xc7s25csga225-1 | Fast | 50 | 50 | 0.628 | 0.568 | nan | A2×30 A3×20 A4×72 A5×113 A6×269 |
| sha256 | xc7s25csga225-1 | Slow | 50 | 50 | 0.581 | 0.489 | nan | A2×50 A4×78 A5×115 A6×249 |
| sha256 | xc7s50csga324-1 | Fast | 50 | 42 | 0.578 | 0.523 | 0.893 | A1×34 A2×16 A3×16 A4×19 A5×78 A6×218 |
| sha256 | xc7s50csga324-1 | Slow | 50 | 50 | 0.544 | 0.424 | nan | A1×20 A2×30 A3×60 A4×45 A5×111 A6×153 |
| sha512 | xc7s25csga225-1 | Fast | 50 | 49 | 0.664 | 0.639 | 0.919 | A2×1 A3×58 A5×192 A6×284 |
| sha512 | xc7s25csga225-1 | Slow | 50 | 50 | 0.561 | 0.485 | nan | A1×50 A3×8 A4×51 A5×193 A6×246 |
| sha512 | xc7s50csga324-1 | Fast | 50 | 50 | 0.561 | 0.549 | nan | A1×8 A3×10 A5×156 A6×377 |
| sha512 | xc7s50csga324-1 | Slow | 50 | 50 | 0.512 | 0.463 | nan | A3×50 A5×282 A6×224 |
| xgmii_tx | xc7s25csga225-1 | Fast | 50 | 0 | 0.888 | 0.841 | 0.841 | A1×5 A2×4 A3×22 A4×21 A5×50 A6×42 |
| xgmii_tx | xc7s25csga225-1 | Slow | 50 | 0 | 0.798 | 0.707 | 0.707 | A1×11 A2×15 A3×15 A4×36 A5×55 A6×40 |
| xgmii_tx | xc7s50csga324-1 | Fast | 50 | 0 | 0.783 | 0.675 | 0.675 | A1×21 A2×22 A3×16 A4×38 A5×65 A6×73 |
| xgmii_tx | xc7s50csga324-1 | Slow | 50 | 0 | 0.758 | 0.593 | 0.593 | A1×22 A2×23 A3×21 A4×43 A5×64 A6×65 |

## Composition factor, before and after the pin correction
r ∈ [0.4737, 0.6667]; dense placements (column, one_per_slice, free); f_path over the design medians.

| part | corner | oscillator chain | f_RO | f_path | ρ | f_RO corrected | f_path corrected | ρ corrected |
|---|---|---|---|---|---|---|---|---|
| xc7s25csga225-1 | Slow | all styles | 0.643–0.884 | 0.470–0.815 | 0.863–1.408 | 0.230–0.779 | 0.424–0.707 | 0.714–1.316 |
| xc7s25csga225-1 | Slow | dual (Coutet packing) | 0.759–0.791 | 0.470–0.815 | 0.951–1.290 | 0.262–0.352 | 0.424–0.707 | 0.728–0.973 |
| xc7s25csga225-1 | Slow | lut1 | 0.643–0.764 | 0.470–0.815 | 0.863–1.259 | 0.485–0.655 | 0.424–0.707 | 0.843–1.186 |
| xc7s25csga225-1 | Fast | all styles | 0.612–0.877 | 0.537–0.888 | 0.786–1.333 | 0.264–0.771 | 0.498–0.841 | 0.647–1.242 |
| xc7s25csga225-1 | Fast | dual (Coutet packing) | 0.764–0.799 | 0.537–0.888 | 0.891–1.238 | 0.287–0.378 | 0.498–0.841 | 0.657–0.954 |
| xc7s25csga225-1 | Fast | lut1 | 0.612–0.747 | 0.537–0.888 | 0.786–1.181 | 0.514–0.689 | 0.498–0.841 | 0.764–1.158 |
| xc7s50csga324-1 | Slow | all styles | 0.619–0.884 | 0.461–0.829 | 0.836–1.416 | 0.233–0.779 | 0.414–0.611 | 0.773–1.325 |
| xc7s50csga324-1 | Slow | dual (Coutet packing) | 0.758–0.791 | 0.461–0.829 | 0.938–1.297 | 0.260–0.350 | 0.414–0.611 | 0.786–0.976 |
| xc7s50csga324-1 | Slow | lut1 | 0.619–0.764 | 0.461–0.829 | 0.836–1.267 | 0.560–0.649 | 0.414–0.611 | 0.962–1.188 |
| xc7s50csga324-1 | Fast | all styles | 0.589–0.877 | 0.561–0.851 | 0.800–1.310 | 0.225–0.771 | 0.523–0.770 | 0.675–1.220 |
| xc7s50csga324-1 | Fast | dual (Coutet packing) | 0.765–0.799 | 0.561–0.851 | 0.924–1.217 | 0.289–0.376 | 0.523–0.770 | 0.701–0.944 |
| xc7s50csga324-1 | Fast | lut1 | 0.589–0.747 | 0.561–0.851 | 0.800–1.161 | 0.567–0.675 | 0.523–0.770 | 0.848–1.124 |

## LUT arc delay by slice output (finding A5)
All LUT arcs on the reported design paths; 'slow' = booked above 2 x the smallest LUT arc of the part/corner.
If the slow class is the output mux, xMUX rows have slow share near 1 and direct rows near 0.

| part | corner | LUT output | arcs | median ns | min ns | max ns | slow share |
|---|---|---|---|---|---|---|---|
| xc7s25csga225-1 | Fast | direct | 5221 | 0.056 | 0.056 | 0.148 | 0.315 |
| xc7s25csga225-1 | Fast | intrasite | 2107 | 0.056 | 0.053 | 0.141 | 0.226 |
| xc7s25csga225-1 | Fast | xMUX | 544 | 0.057 | 0.052 | 0.142 | 0.123 |
| xc7s25csga225-1 | Slow | direct | 5508 | 0.124 | 0.124 | 0.355 | 0.346 |
| xc7s25csga225-1 | Slow | intrasite | 2189 | 0.124 | 0.116 | 0.332 | 0.226 |
| xc7s25csga225-1 | Slow | xMUX | 711 | 0.150 | 0.117 | 0.374 | 0.159 |
| xc7s50csga324-1 | Fast | direct | 5392 | 0.056 | 0.056 | 0.147 | 0.317 |
| xc7s50csga324-1 | Fast | intrasite | 1948 | 0.056 | 0.052 | 0.141 | 0.205 |
| xc7s50csga324-1 | Fast | xMUX | 656 | 0.061 | 0.052 | 0.151 | 0.407 |
| xc7s50csga324-1 | Slow | direct | 5408 | 0.124 | 0.124 | 0.348 | 0.347 |
| xc7s50csga324-1 | Slow | intrasite | 2003 | 0.124 | 0.118 | 0.336 | 0.221 |
| xc7s50csga324-1 | Slow | xMUX | 655 | 0.152 | 0.116 | 0.360 | 0.183 |

## LUT arc delay by input -> output edge (finding A5, edge dependence of the booking)
If the slow class is an edge-dependent arc, its share differs strongly between the four edge pairs.

| part | corner | input -> output edge | arcs | median ns | slow share |
|---|---|---|---|---|---|
| xc7s25csga225-1 | Fast | f->f | 572 | 0.056 | 0.248 |
| xc7s25csga225-1 | Fast | f->r | 963 | 0.056 | 0.147 |
| xc7s25csga225-1 | Fast | r->f | 615 | 0.056 | 0.320 |
| xc7s25csga225-1 | Fast | r->r | 5722 | 0.056 | 0.299 |
| xc7s25csga225-1 | Slow | f->f | 778 | 0.124 | 0.320 |
| xc7s25csga225-1 | Slow | f->r | 876 | 0.124 | 0.189 |
| xc7s25csga225-1 | Slow | r->f | 628 | 0.124 | 0.443 |
| xc7s25csga225-1 | Slow | r->r | 6126 | 0.124 | 0.298 |
| xc7s50csga324-1 | Fast | f->f | 627 | 0.056 | 0.324 |
| xc7s50csga324-1 | Fast | f->r | 916 | 0.056 | 0.187 |
| xc7s50csga324-1 | Fast | r->f | 760 | 0.056 | 0.341 |
| xc7s50csga324-1 | Fast | r->r | 5693 | 0.056 | 0.306 |
| xc7s50csga324-1 | Slow | f->f | 587 | 0.124 | 0.239 |
| xc7s50csga324-1 | Slow | f->r | 889 | 0.124 | 0.192 |
| xc7s50csga324-1 | Slow | r->f | 739 | 0.124 | 0.337 |
| xc7s50csga324-1 | Slow | r->r | 5851 | 0.124 | 0.321 |

## Routing-node fit of fan-out-1 nets (Sobas Eq. 3.12, non-negative least squares)

- xc7s25csga225-1 SlowMin: 147 nets, RMS residual 1.4 ps; pin_A1 414 ps, pin_A2 406 ps, pin_A3 276 ps, pin_A4 225 ps, NW2 173 ps, FAN_ALT 159 ps, BYP_ALT 158 ps, GFAN 156 ps, SR1 127 ps, IMUX 126 ps, SE2 121 ps, NE2 120 ps, SL1 118 ps, NL1 118 ps, NR1 118 ps, WR1 114 ps
- xc7s25csga225-1 Slow: 147 nets, RMS residual 1.7 ps; pin_A1 514 ps, pin_A2 503 ps, pin_A3 342 ps, pin_A4 279 ps, NW2 198 ps, BYP_ALT 189 ps, FAN_ALT 189 ps, GFAN 186 ps, SR1 152 ps, IMUX 150 ps, SE2 145 ps, NE2 143 ps, NL1 141 ps, SL1 140 ps, NR1 140 ps, WR1 135 ps
- xc7s50csga324-1 SlowMin: 147 nets, RMS residual 2.1 ps; pin_A1 413 ps, pin_A2 404 ps, pin_A3 276 ps, pin_A4 225 ps, FAN_ALT 160 ps, BYP_ALT 159 ps, GFAN 154 ps, NW2 144 ps, SR1 126 ps, SE2 125 ps, SS2 122 ps, NE2 122 ps, IMUX 118 ps, EL1 118 ps, SL1 118 ps, NL1 118 ps
- xc7s50csga324-1 Slow: 147 nets, RMS residual 2.5 ps; pin_A1 513 ps, pin_A2 501 ps, pin_A3 343 ps, pin_A4 279 ps, FAN_ALT 191 ps, BYP_ALT 190 ps, GFAN 184 ps, NW2 168 ps, SR1 150 ps, SE2 150 ps, SS2 145 ps, NE2 145 ps, IMUX 142 ps, NL1 141 ps, SL1 140 ps, EL1 139 ps
