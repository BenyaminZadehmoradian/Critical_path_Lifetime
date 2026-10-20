<!-- study: 20261019T133746Z_resources_res_zynq7 | code 6be4327 | manifest sha256 7c048ed2334a | status complete | analysis code 6be4327 -->
# Run 5: input-pin delay separated from routing

## Pin delay relative to A6 (LUT6 chains, identical fixed placements)
dnet: extra delay booked in the net into the LUT; dlut: extra delay booked in the LUT cell.

| part | corner | pin | net ns | LUT ns | dnet ns | dlut ns | total ns | booked as net |
|---|---|---|---|---|---|---|---|---|
| xc7z010clg400-1 | Fast | A1 | 0.392 | 0.056 | +0.219 | +0.000 | +0.219 | 1.00 |
| xc7z010clg400-1 | Fast | A2 | 0.398 | 0.056 | +0.225 | +0.000 | +0.225 | 1.00 |
| xc7z010clg400-1 | Fast | A3 | 0.291 | 0.056 | +0.118 | +0.000 | +0.118 | 1.00 |
| xc7z010clg400-1 | Fast | A4 | 0.284 | 0.056 | +0.112 | +0.000 | +0.112 | 1.00 |
| xc7z010clg400-1 | Fast | A5 | 0.187 | 0.056 | +0.014 | +0.000 | +0.014 | 1.00 |
| xc7z010clg400-1 | Fast | A6 | 0.173 | 0.056 | +0.000 | +0.000 | +0.000 | – |
| xc7z010clg400-1 | Slow | A1 | 0.944 | 0.124 | +0.544 | +0.000 | +0.544 | 1.00 |
| xc7z010clg400-1 | Slow | A2 | 0.938 | 0.124 | +0.539 | +0.000 | +0.539 | 1.00 |
| xc7z010clg400-1 | Slow | A3 | 0.719 | 0.124 | +0.320 | +0.000 | +0.320 | 1.00 |
| xc7z010clg400-1 | Slow | A4 | 0.697 | 0.124 | +0.298 | +0.000 | +0.298 | 1.00 |
| xc7z010clg400-1 | Slow | A5 | 0.452 | 0.124 | +0.053 | +0.000 | +0.053 | 1.00 |
| xc7z010clg400-1 | Slow | A6 | 0.399 | 0.124 | +0.000 | +0.000 | +0.000 | – |
| xc7z010clg400-1 | SlowMin | A1 | 0.775 | 0.100 | +0.439 | +0.000 | +0.439 | 1.00 |
| xc7z010clg400-1 | SlowMin | A2 | 0.770 | 0.100 | +0.434 | +0.000 | +0.434 | 1.00 |
| xc7z010clg400-1 | SlowMin | A3 | 0.593 | 0.100 | +0.257 | +0.000 | +0.257 | 1.00 |
| xc7z010clg400-1 | SlowMin | A4 | 0.576 | 0.100 | +0.240 | +0.000 | +0.240 | 1.00 |
| xc7z010clg400-1 | SlowMin | A5 | 0.378 | 0.100 | +0.042 | +0.000 | +0.042 | 1.00 |
| xc7z010clg400-1 | SlowMin | A6 | 0.336 | 0.100 | +0.000 | +0.000 | +0.000 | – |
| xc7z020clg400-1 | Fast | A1 | 0.399 | 0.056 | +0.231 | +0.000 | +0.231 | 1.00 |
| xc7z020clg400-1 | Fast | A2 | 0.380 | 0.056 | +0.212 | +0.000 | +0.212 | 1.00 |
| xc7z020clg400-1 | Fast | A3 | 0.285 | 0.056 | +0.117 | +0.000 | +0.117 | 1.00 |
| xc7z020clg400-1 | Fast | A4 | 0.261 | 0.056 | +0.093 | +0.000 | +0.093 | 1.00 |
| xc7z020clg400-1 | Fast | A5 | 0.182 | 0.056 | +0.014 | +0.000 | +0.014 | 1.00 |
| xc7z020clg400-1 | Fast | A6 | 0.168 | 0.056 | +0.000 | +0.000 | +0.000 | – |
| xc7z020clg400-1 | Slow | A1 | 0.955 | 0.124 | +0.553 | +0.000 | +0.553 | 1.00 |
| xc7z020clg400-1 | Slow | A2 | 0.935 | 0.124 | +0.532 | +0.000 | +0.532 | 1.00 |
| xc7z020clg400-1 | Slow | A3 | 0.716 | 0.124 | +0.313 | +0.000 | +0.313 | 1.00 |
| xc7z020clg400-1 | Slow | A4 | 0.682 | 0.124 | +0.280 | +0.000 | +0.280 | 1.00 |
| xc7z020clg400-1 | Slow | A5 | 0.454 | 0.124 | +0.051 | +0.000 | +0.051 | 1.00 |
| xc7z020clg400-1 | Slow | A6 | 0.403 | 0.124 | +0.000 | +0.000 | +0.000 | – |
| xc7z020clg400-1 | SlowMin | A1 | 0.784 | 0.100 | +0.446 | +0.000 | +0.446 | 1.00 |
| xc7z020clg400-1 | SlowMin | A2 | 0.768 | 0.100 | +0.430 | +0.000 | +0.430 | 1.00 |
| xc7z020clg400-1 | SlowMin | A3 | 0.589 | 0.100 | +0.251 | +0.000 | +0.251 | 1.00 |
| xc7z020clg400-1 | SlowMin | A4 | 0.563 | 0.100 | +0.225 | +0.000 | +0.225 | 1.00 |
| xc7z020clg400-1 | SlowMin | A5 | 0.377 | 0.100 | +0.039 | +0.000 | +0.039 | 1.00 |
| xc7z020clg400-1 | SlowMin | A6 | 0.338 | 0.100 | +0.000 | +0.000 | +0.000 | – |

Sobas 2023, Table 3.3 (p.118), ZU3EG, relative to A6: A1 90 ps, A2 77 ps, A3 55 ps, A4 48 ps, A5 17 ps.

## Oscillator chains: net share before and after the pin correction
| part | corner | style | locked pin | placement | pins used | LUT ns | net ns | f_RO | f_RO corrected |
|---|---|---|---|---|---|---|---|---|---|
| xc7z010clg400-1 | Fast | dual | - | column | A1×3 A2×4 | 0.102 | 0.357 | 0.777 | 0.292 |
| xc7z010clg400-1 | Fast | dual | - | free | A1×3 A2×4 | 0.103 | 0.333 | 0.764 | 0.254 |
| xc7z010clg400-1 | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.100 | 0.403 | 0.801 | 0.358 |
| xc7z010clg400-1 | Fast | lut1 | - | column | A4×2 A5×2 A6×3 | 0.056 | 0.118 | 0.679 | 0.473 |
| xc7z010clg400-1 | Fast | lut1 | - | free | A6×7 | 0.056 | 0.087 | 0.607 | 0.607 |
| xc7z010clg400-1 | Fast | lut1 | - | one_per_slice | A5×7 | 0.056 | 0.180 | 0.763 | 0.702 |
| xc7z010clg400-1 | Fast | lut6 | A1 | column | A1×7 | 0.056 | 0.374 | 0.870 | 0.360 |
| xc7z010clg400-1 | Fast | lut6 | A1 | free | A1×7 | 0.056 | 0.295 | 0.841 | 0.216 |
| xc7z010clg400-1 | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.056 | 0.410 | 0.880 | 0.409 |
| xc7z010clg400-1 | Fast | lut6 | A2 | column | A2×7 | 0.056 | 0.391 | 0.875 | 0.371 |
| xc7z010clg400-1 | Fast | lut6 | A2 | free | A2×7 | 0.056 | 0.300 | 0.843 | 0.211 |
| xc7z010clg400-1 | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.056 | 0.405 | 0.879 | 0.391 |
| xc7z010clg400-1 | Fast | lut6 | A3 | column | A3×7 | 0.056 | 0.313 | 0.848 | 0.528 |
| xc7z010clg400-1 | Fast | lut6 | A3 | free | A3×7 | 0.056 | 0.220 | 0.797 | 0.370 |
| xc7z010clg400-1 | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.056 | 0.269 | 0.828 | 0.464 |
| xc7z010clg400-1 | Fast | lut6 | A4 | column | A4×7 | 0.056 | 0.266 | 0.826 | 0.479 |
| xc7z010clg400-1 | Fast | lut6 | A4 | free | A4×7 | 0.056 | 0.207 | 0.787 | 0.362 |
| xc7z010clg400-1 | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.056 | 0.303 | 0.844 | 0.533 |
| xc7z010clg400-1 | Fast | lut6 | A5 | column | A5×7 | 0.056 | 0.194 | 0.776 | 0.719 |
| xc7z010clg400-1 | Fast | lut6 | A5 | free | A5×7 | 0.056 | 0.135 | 0.707 | 0.632 |
| xc7z010clg400-1 | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.056 | 0.180 | 0.763 | 0.702 |
| xc7z010clg400-1 | Fast | lut6 | A6 | column | A6×7 | 0.056 | 0.151 | 0.729 | 0.729 |
| xc7z010clg400-1 | Fast | lut6 | A6 | free | A6×7 | 0.056 | 0.091 | 0.620 | 0.620 |
| xc7z010clg400-1 | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.056 | 0.195 | 0.777 | 0.777 |
| xc7z010clg400-1 | Slow | dual | - | column | A1×3 A2×4 | 0.253 | 0.853 | 0.771 | 0.282 |
| xc7z010clg400-1 | Slow | dual | - | free | A1×3 A2×4 | 0.253 | 0.795 | 0.758 | 0.242 |
| xc7z010clg400-1 | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.251 | 0.956 | 0.792 | 0.343 |
| xc7z010clg400-1 | Slow | lut1 | - | column | A4×2 A5×2 A6×3 | 0.124 | 0.292 | 0.702 | 0.461 |
| xc7z010clg400-1 | Slow | lut1 | - | free | A6×7 | 0.124 | 0.213 | 0.633 | 0.633 |
| xc7z010clg400-1 | Slow | lut1 | - | one_per_slice | A5×7 | 0.124 | 0.417 | 0.771 | 0.673 |
| xc7z010clg400-1 | Slow | lut6 | A1 | column | A1×7 | 0.124 | 0.932 | 0.883 | 0.367 |
| xc7z010clg400-1 | Slow | lut6 | A1 | free | A1×7 | 0.124 | 0.724 | 0.854 | 0.212 |
| xc7z010clg400-1 | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.124 | 0.955 | 0.885 | 0.380 |
| xc7z010clg400-1 | Slow | lut6 | A2 | column | A2×7 | 0.124 | 0.937 | 0.883 | 0.375 |
| xc7z010clg400-1 | Slow | lut6 | A2 | free | A2×7 | 0.124 | 0.723 | 0.854 | 0.217 |
| xc7z010clg400-1 | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.124 | 0.939 | 0.883 | 0.376 |
| xc7z010clg400-1 | Slow | lut6 | A3 | column | A3×7 | 0.124 | 0.791 | 0.864 | 0.515 |
| xc7z010clg400-1 | Slow | lut6 | A3 | free | A3×7 | 0.124 | 0.567 | 0.821 | 0.358 |
| xc7z010clg400-1 | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.124 | 0.647 | 0.839 | 0.424 |
| xc7z010clg400-1 | Slow | lut6 | A4 | column | A4×7 | 0.124 | 0.668 | 0.844 | 0.468 |
| xc7z010clg400-1 | Slow | lut6 | A4 | free | A4×7 | 0.124 | 0.528 | 0.810 | 0.354 |
| xc7z010clg400-1 | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.124 | 0.725 | 0.854 | 0.503 |
| xc7z010clg400-1 | Slow | lut6 | A5 | column | A5×7 | 0.124 | 0.487 | 0.797 | 0.710 |
| xc7z010clg400-1 | Slow | lut6 | A5 | free | A5×7 | 0.124 | 0.348 | 0.737 | 0.625 |
| xc7z010clg400-1 | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.124 | 0.417 | 0.771 | 0.673 |
| xc7z010clg400-1 | Slow | lut6 | A6 | column | A6×7 | 0.124 | 0.355 | 0.741 | 0.741 |
| xc7z010clg400-1 | Slow | lut6 | A6 | free | A6×7 | 0.124 | 0.231 | 0.650 | 0.650 |
| xc7z010clg400-1 | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.124 | 0.443 | 0.781 | 0.781 |
| xc7z010clg400-1 | SlowMin | dual | - | column | A1×3 A2×4 | 0.204 | 0.700 | 0.774 | 0.292 |
| xc7z010clg400-1 | SlowMin | dual | - | free | A1×3 A2×4 | 0.204 | 0.650 | 0.761 | 0.251 |
| xc7z010clg400-1 | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.203 | 0.786 | 0.795 | 0.354 |
| xc7z010clg400-1 | SlowMin | lut1 | - | column | A4×2 A5×2 A6×3 | 0.100 | 0.242 | 0.708 | 0.472 |
| xc7z010clg400-1 | SlowMin | lut1 | - | free | A6×7 | 0.100 | 0.178 | 0.640 | 0.640 |
| xc7z010clg400-1 | SlowMin | lut1 | - | one_per_slice | A5×7 | 0.100 | 0.349 | 0.777 | 0.684 |
| xc7z010clg400-1 | SlowMin | lut6 | A1 | column | A1×7 | 0.100 | 0.765 | 0.884 | 0.377 |
| xc7z010clg400-1 | SlowMin | lut6 | A1 | free | A1×7 | 0.100 | 0.591 | 0.855 | 0.220 |
| xc7z010clg400-1 | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.100 | 0.785 | 0.887 | 0.391 |
| xc7z010clg400-1 | SlowMin | lut6 | A2 | column | A2×7 | 0.100 | 0.769 | 0.885 | 0.386 |
| xc7z010clg400-1 | SlowMin | lut6 | A2 | free | A2×7 | 0.100 | 0.590 | 0.855 | 0.225 |
| xc7z010clg400-1 | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.100 | 0.771 | 0.885 | 0.387 |
| xc7z010clg400-1 | SlowMin | lut6 | A3 | column | A3×7 | 0.100 | 0.652 | 0.867 | 0.525 |
| xc7z010clg400-1 | SlowMin | lut6 | A3 | free | A3×7 | 0.100 | 0.464 | 0.823 | 0.367 |
| xc7z010clg400-1 | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.100 | 0.534 | 0.842 | 0.437 |
| xc7z010clg400-1 | SlowMin | lut6 | A4 | column | A4×7 | 0.100 | 0.552 | 0.847 | 0.479 |
| xc7z010clg400-1 | SlowMin | lut6 | A4 | free | A4×7 | 0.100 | 0.435 | 0.813 | 0.364 |
| xc7z010clg400-1 | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.100 | 0.600 | 0.857 | 0.514 |
| xc7z010clg400-1 | SlowMin | lut6 | A5 | column | A5×7 | 0.100 | 0.407 | 0.803 | 0.720 |
| xc7z010clg400-1 | SlowMin | lut6 | A5 | free | A5×7 | 0.100 | 0.288 | 0.742 | 0.634 |
| xc7z010clg400-1 | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.100 | 0.349 | 0.777 | 0.684 |
| xc7z010clg400-1 | SlowMin | lut6 | A6 | column | A6×7 | 0.100 | 0.300 | 0.750 | 0.750 |
| xc7z010clg400-1 | SlowMin | lut6 | A6 | free | A6×7 | 0.100 | 0.194 | 0.660 | 0.660 |
| xc7z010clg400-1 | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.100 | 0.372 | 0.788 | 0.788 |
| xc7z020clg400-1 | Fast | dual | - | column | A1×3 A2×4 | 0.102 | 0.365 | 0.781 | 0.310 |
| xc7z020clg400-1 | Fast | dual | - | free | A1×3 A2×4 | 0.105 | 0.333 | 0.761 | 0.256 |
| xc7z020clg400-1 | Fast | dual | - | one_per_slice | A1×3 A2×4 | 0.100 | 0.398 | 0.799 | 0.357 |
| xc7z020clg400-1 | Fast | lut1 | - | column | A4×2 A5×2 A6×3 | 0.056 | 0.124 | 0.688 | 0.518 |
| xc7z020clg400-1 | Fast | lut1 | - | free | A5×1 A6×6 | 0.057 | 0.093 | 0.621 | 0.608 |
| xc7z020clg400-1 | Fast | lut1 | - | one_per_slice | A5×7 | 0.056 | 0.175 | 0.758 | 0.698 |
| xc7z020clg400-1 | Fast | lut6 | A1 | column | A1×7 | 0.056 | 0.391 | 0.875 | 0.357 |
| xc7z020clg400-1 | Fast | lut6 | A1 | free | A1×7 | 0.056 | 0.310 | 0.847 | 0.215 |
| xc7z020clg400-1 | Fast | lut6 | A1 | one_per_slice | A1×7 | 0.056 | 0.407 | 0.879 | 0.379 |
| xc7z020clg400-1 | Fast | lut6 | A2 | column | A2×7 | 0.056 | 0.387 | 0.874 | 0.394 |
| xc7z020clg400-1 | Fast | lut6 | A2 | free | A2×7 | 0.056 | 0.297 | 0.841 | 0.240 |
| xc7z020clg400-1 | Fast | lut6 | A2 | one_per_slice | A2×7 | 0.056 | 0.373 | 0.870 | 0.375 |
| xc7z020clg400-1 | Fast | lut6 | A3 | column | A3×7 | 0.056 | 0.298 | 0.842 | 0.512 |
| xc7z020clg400-1 | Fast | lut6 | A3 | free | A3×7 | 0.056 | 0.229 | 0.803 | 0.394 |
| xc7z020clg400-1 | Fast | lut6 | A3 | one_per_slice | A3×7 | 0.056 | 0.271 | 0.829 | 0.473 |
| xc7z020clg400-1 | Fast | lut6 | A4 | column | A4×7 | 0.056 | 0.253 | 0.819 | 0.518 |
| xc7z020clg400-1 | Fast | lut6 | A4 | free | A4×7 | 0.056 | 0.199 | 0.780 | 0.415 |
| xc7z020clg400-1 | Fast | lut6 | A4 | one_per_slice | A4×7 | 0.056 | 0.268 | 0.827 | 0.541 |
| xc7z020clg400-1 | Fast | lut6 | A5 | column | A5×7 | 0.056 | 0.188 | 0.771 | 0.714 |
| xc7z020clg400-1 | Fast | lut6 | A5 | free | A5×7 | 0.056 | 0.122 | 0.686 | 0.608 |
| xc7z020clg400-1 | Fast | lut6 | A5 | one_per_slice | A5×7 | 0.056 | 0.175 | 0.758 | 0.698 |
| xc7z020clg400-1 | Fast | lut6 | A6 | column | A6×7 | 0.056 | 0.140 | 0.715 | 0.715 |
| xc7z020clg400-1 | Fast | lut6 | A6 | free | A6×7 | 0.056 | 0.087 | 0.610 | 0.610 |
| xc7z020clg400-1 | Fast | lut6 | A6 | one_per_slice | A6×7 | 0.056 | 0.195 | 0.777 | 0.777 |
| xc7z020clg400-1 | Slow | dual | - | column | A1×3 A2×4 | 0.253 | 0.892 | 0.779 | 0.307 |
| xc7z020clg400-1 | Slow | dual | - | free | A1×3 A2×4 | 0.256 | 0.799 | 0.757 | 0.245 |
| xc7z020clg400-1 | Slow | dual | - | one_per_slice | A1×3 A2×4 | 0.251 | 0.951 | 0.791 | 0.341 |
| xc7z020clg400-1 | Slow | lut1 | - | column | A4×2 A5×2 A6×3 | 0.124 | 0.311 | 0.715 | 0.498 |
| xc7z020clg400-1 | Slow | lut1 | - | free | A5×1 A6×6 | 0.123 | 0.239 | 0.660 | 0.639 |
| xc7z020clg400-1 | Slow | lut1 | - | one_per_slice | A5×7 | 0.124 | 0.423 | 0.773 | 0.680 |
| xc7z020clg400-1 | Slow | lut6 | A1 | column | A1×7 | 0.124 | 0.944 | 0.884 | 0.366 |
| xc7z020clg400-1 | Slow | lut6 | A1 | free | A1×7 | 0.124 | 0.758 | 0.859 | 0.233 |
| xc7z020clg400-1 | Slow | lut6 | A1 | one_per_slice | A1×7 | 0.124 | 0.967 | 0.886 | 0.380 |
| xc7z020clg400-1 | Slow | lut6 | A2 | column | A2×7 | 0.124 | 0.936 | 0.883 | 0.381 |
| xc7z020clg400-1 | Slow | lut6 | A2 | free | A2×7 | 0.124 | 0.724 | 0.854 | 0.226 |
| xc7z020clg400-1 | Slow | lut6 | A2 | one_per_slice | A2×7 | 0.124 | 0.933 | 0.883 | 0.379 |
| xc7z020clg400-1 | Slow | lut6 | A3 | column | A3×7 | 0.124 | 0.759 | 0.860 | 0.505 |
| xc7z020clg400-1 | Slow | lut6 | A3 | free | A3×7 | 0.124 | 0.588 | 0.826 | 0.386 |
| xc7z020clg400-1 | Slow | lut6 | A3 | one_per_slice | A3×7 | 0.124 | 0.672 | 0.844 | 0.451 |
| xc7z020clg400-1 | Slow | lut6 | A4 | column | A4×7 | 0.124 | 0.654 | 0.841 | 0.481 |
| xc7z020clg400-1 | Slow | lut6 | A4 | free | A4×7 | 0.124 | 0.510 | 0.804 | 0.363 |
| xc7z020clg400-1 | Slow | lut6 | A4 | one_per_slice | A4×7 | 0.124 | 0.710 | 0.851 | 0.516 |
| xc7z020clg400-1 | Slow | lut6 | A5 | column | A5×7 | 0.124 | 0.485 | 0.796 | 0.712 |
| xc7z020clg400-1 | Slow | lut6 | A5 | free | A5×7 | 0.124 | 0.322 | 0.722 | 0.607 |
| xc7z020clg400-1 | Slow | lut6 | A5 | one_per_slice | A5×7 | 0.124 | 0.423 | 0.773 | 0.680 |
| xc7z020clg400-1 | Slow | lut6 | A6 | column | A6×7 | 0.124 | 0.349 | 0.738 | 0.738 |
| xc7z020clg400-1 | Slow | lut6 | A6 | free | A6×7 | 0.124 | 0.220 | 0.640 | 0.640 |
| xc7z020clg400-1 | Slow | lut6 | A6 | one_per_slice | A6×7 | 0.124 | 0.456 | 0.786 | 0.786 |
| xc7z020clg400-1 | SlowMin | dual | - | column | A1×3 A2×4 | 0.204 | 0.732 | 0.782 | 0.315 |
| xc7z020clg400-1 | SlowMin | dual | - | free | A1×3 A2×4 | 0.206 | 0.654 | 0.760 | 0.252 |
| xc7z020clg400-1 | SlowMin | dual | - | one_per_slice | A1×3 A2×4 | 0.203 | 0.781 | 0.794 | 0.350 |
| xc7z020clg400-1 | SlowMin | lut1 | - | column | A4×2 A5×2 A6×3 | 0.100 | 0.258 | 0.721 | 0.510 |
| xc7z020clg400-1 | SlowMin | lut1 | - | free | A5×1 A6×6 | 0.099 | 0.198 | 0.666 | 0.647 |
| xc7z020clg400-1 | SlowMin | lut1 | - | one_per_slice | A5×7 | 0.100 | 0.351 | 0.778 | 0.692 |
| xc7z020clg400-1 | SlowMin | lut6 | A1 | column | A1×7 | 0.100 | 0.775 | 0.886 | 0.376 |
| xc7z020clg400-1 | SlowMin | lut6 | A1 | free | A1×7 | 0.100 | 0.600 | 0.857 | 0.219 |
| xc7z020clg400-1 | SlowMin | lut6 | A1 | one_per_slice | A1×7 | 0.100 | 0.793 | 0.888 | 0.389 |
| xc7z020clg400-1 | SlowMin | lut6 | A2 | column | A2×7 | 0.100 | 0.769 | 0.885 | 0.390 |
| xc7z020clg400-1 | SlowMin | lut6 | A2 | free | A2×7 | 0.100 | 0.572 | 0.851 | 0.211 |
| xc7z020clg400-1 | SlowMin | lut6 | A2 | one_per_slice | A2×7 | 0.100 | 0.767 | 0.885 | 0.389 |
| xc7z020clg400-1 | SlowMin | lut6 | A3 | column | A3×7 | 0.100 | 0.625 | 0.862 | 0.516 |
| xc7z020clg400-1 | SlowMin | lut6 | A3 | free | A3×7 | 0.100 | 0.468 | 0.824 | 0.382 |
| xc7z020clg400-1 | SlowMin | lut6 | A3 | one_per_slice | A3×7 | 0.100 | 0.553 | 0.847 | 0.463 |
| xc7z020clg400-1 | SlowMin | lut6 | A4 | column | A4×7 | 0.100 | 0.539 | 0.844 | 0.491 |
| xc7z020clg400-1 | SlowMin | lut6 | A4 | free | A4×7 | 0.100 | 0.419 | 0.807 | 0.373 |
| xc7z020clg400-1 | SlowMin | lut6 | A4 | one_per_slice | A4×7 | 0.100 | 0.587 | 0.855 | 0.527 |
| xc7z020clg400-1 | SlowMin | lut6 | A5 | column | A5×7 | 0.100 | 0.403 | 0.801 | 0.723 |
| xc7z020clg400-1 | SlowMin | lut6 | A5 | free | A5×7 | 0.100 | 0.266 | 0.727 | 0.620 |
| xc7z020clg400-1 | SlowMin | lut6 | A5 | one_per_slice | A5×7 | 0.100 | 0.351 | 0.778 | 0.692 |
| xc7z020clg400-1 | SlowMin | lut6 | A6 | column | A6×7 | 0.100 | 0.294 | 0.746 | 0.746 |
| xc7z020clg400-1 | SlowMin | lut6 | A6 | free | A6×7 | 0.100 | 0.185 | 0.649 | 0.649 |
| xc7z020clg400-1 | SlowMin | lut6 | A6 | one_per_slice | A6×7 | 0.100 | 0.382 | 0.793 | 0.793 |

## Designs: median of the 50 worst paths (DSP/BRAM paths excluded)
| design | part | corner | paths | with CARRY | f_path | f_path corrected | corrected, LUT-only paths | LUT input pins on these paths |
|---|---|---|---|---|---|---|---|---|
| aes | xc7z010clg400-1 | Fast | 50 | 0 | 0.847 | 0.671 | 0.671 | A1×53 A2×70 A3×38 A4×55 A5×99 A6×135 |
| aes | xc7z010clg400-1 | Slow | 50 | 0 | 0.831 | 0.616 | 0.616 | A1×53 A2×70 A3×49 A4×69 A5×111 A6×98 |
| aes | xc7z020clg400-1 | Fast | 50 | 0 | 0.840 | 0.690 | 0.690 | A1×15 A2×117 A3×7 A4×6 A5×206 A6×95 |
| aes | xc7z020clg400-1 | Slow | 50 | 0 | 0.821 | 0.631 | 0.631 | A1×21 A2×118 A3×12 A4×2 A5×212 A6×85 |
| biriscv | xc7z010clg400-1 | Fast | 50 | 50 | 0.811 | 0.713 | nan | A1×69 A2×26 A3×126 A4×145 A5×97 A6×336 |
| biriscv | xc7z010clg400-1 | Slow | 50 | 50 | 0.775 | 0.599 | nan | A1×83 A2×87 A3×115 A4×128 A5×196 A6×279 |
| biriscv | xc7z020clg400-1 | Fast | 50 | 50 | 0.807 | 0.706 | nan | A1×52 A2×6 A3×50 A4×180 A5×311 A6×219 |
| biriscv | xc7z020clg400-1 | Slow | 50 | 50 | 0.731 | 0.591 | nan | A1×82 A2×10 A3×133 A4×89 A5×247 A6×262 |
| blake2s | xc7z010clg400-1 | Fast | 50 | 50 | 0.631 | 0.587 | nan | A1×2 A2×14 A3×50 A4×39 A5×54 A6×339 |
| blake2s | xc7z010clg400-1 | Slow | 50 | 50 | 0.555 | 0.512 | nan | A2×15 A3×38 A4×44 A5×129 A6×275 |
| blake2s | xc7z020clg400-1 | Fast | 50 | 50 | 0.661 | 0.628 | nan | A1×1 A2×18 A3×4 A4×86 A5×106 A6×366 |
| blake2s | xc7z020clg400-1 | Slow | 50 | 50 | 0.580 | 0.496 | nan | A1×14 A2×58 A3×5 A4×35 A5×197 A6×277 |
| chacha | xc7z010clg400-1 | Fast | 50 | 50 | 0.551 | 0.513 | nan | A1×11 A2×39 A4×1 A5×55 A6×245 |
| chacha | xc7z010clg400-1 | Slow | 50 | 50 | 0.481 | 0.432 | nan | A1×18 A2×25 A3×7 A4×10 A5×76 A6×225 |
| chacha | xc7z020clg400-1 | Fast | 50 | 50 | 0.516 | 0.472 | nan | A1×19 A2×31 A4×2 A5×95 A6×214 |
| chacha | xc7z020clg400-1 | Slow | 50 | 50 | 0.450 | 0.400 | nan | A1×9 A2×41 A4×3 A5×132 A6×186 |
| fpu_add | xc7z010clg400-1 | Fast | 50 | 17 | 0.776 | 0.642 | 0.645 | A1×3 A2×50 A3×50 A5×33 A6×63 |
| fpu_add | xc7z010clg400-1 | Slow | 50 | 31 | 0.457 | 0.320 | 0.590 | A1×3 A2×50 A3×50 A5×19 A6×35 |
| fpu_add | xc7z020clg400-1 | Fast | 50 | 8 | 0.794 | 0.641 | 0.641 | A1×42 A2×14 A3×39 A4×47 A5×3 A6×81 |
| fpu_add | xc7z020clg400-1 | Slow | 50 | 23 | 0.764 | 0.514 | 0.586 | A1×27 A2×29 A3×24 A4×47 A5×3 A6×51 |
| neorv32 | xc7z010clg400-1 | Fast | 39 | 0 | 0.951 | 0.951 | 0.951 | A2×1 A5×4 |
| neorv32 | xc7z010clg400-1 | Slow | 37 | 0 | 0.936 | 0.936 | 0.936 | A2×24 A5×36 |
| neorv32 | xc7z020clg400-1 | Fast | 28 | 0 | 0.804 | 0.626 | 0.626 | A1×28 A2×28 A4×28 A5×56 |
| neorv32 | xc7z020clg400-1 | Slow | 31 | 0 | 0.789 | 0.582 | 0.582 | A1×31 A2×31 A4×31 A5×62 |
| picorv32 | xc7z010clg400-1 | Fast | 50 | 4 | 0.754 | 0.587 | 0.589 | A1×40 A2×1 A3×83 A4×15 A5×68 A6×39 |
| picorv32 | xc7z010clg400-1 | Slow | 50 | 4 | 0.729 | 0.519 | 0.519 | A1×37 A2×3 A3×84 A4×20 A5×67 A6×35 |
| picorv32 | xc7z020clg400-1 | Fast | 50 | 1 | 0.735 | 0.557 | 0.557 | A1×32 A2×1 A3×30 A4×34 A5×101 A6×43 |
| picorv32 | xc7z020clg400-1 | Slow | 50 | 4 | 0.725 | 0.497 | 0.494 | A1×39 A2×4 A3×41 A4×57 A5×75 A6×24 |
| serv | xc7z010clg400-1 | Fast | 50 | 0 | 0.780 | 0.578 | 0.578 | A1×1 A2×43 A3×52 A4×37 A5×62 A6×30 |
| serv | xc7z010clg400-1 | Slow | 50 | 0 | 0.746 | 0.496 | 0.496 | A1×3 A2×53 A3×48 A4×38 A5×57 A6×30 |
| serv | xc7z020clg400-1 | Fast | 50 | 0 | 0.743 | 0.569 | 0.569 | A1×45 A2×12 A3×40 A4×12 A5×82 A6×40 |
| serv | xc7z020clg400-1 | Slow | 50 | 0 | 0.721 | 0.512 | 0.512 | A1×49 A2×9 A3×41 A4×15 A5×81 A6×37 |
| sha256 | xc7z010clg400-1 | Fast | 50 | 50 | 0.592 | 0.573 | nan | A3×6 A4×16 A5×176 A6×303 |
| sha256 | xc7z010clg400-1 | Slow | 50 | 50 | 0.550 | 0.505 | nan | A2×14 A3×3 A4×6 A5×233 A6×238 |
| sha256 | xc7z020clg400-1 | Fast | 50 | 49 | 0.597 | 0.524 | 0.820 | A1×20 A2×2 A3×61 A4×58 A5×104 A6×185 |
| sha256 | xc7z020clg400-1 | Slow | 50 | 50 | 0.516 | 0.407 | nan | A1×50 A3×75 A4×25 A5×126 A6×208 |
| sha512 | xc7z010clg400-1 | Fast | 50 | 50 | 0.572 | 0.498 | nan | A2×14 A3×81 A4×36 A5×195 A6×191 |
| sha512 | xc7z010clg400-1 | Slow | 50 | 50 | 0.548 | 0.464 | nan | A1×48 A2×2 A3×19 A4×52 A5×153 A6×236 |
| sha512 | xc7z020clg400-1 | Fast | 50 | 50 | 0.544 | 0.512 | nan | A3×50 A4×14 A5×206 A6×254 |
| sha512 | xc7z020clg400-1 | Slow | 50 | 50 | 0.515 | 0.454 | nan | A3×50 A4×50 A5×167 A6×219 |
| xgmii_tx | xc7z010clg400-1 | Fast | 50 | 0 | 0.798 | 0.692 | 0.692 | A1×24 A2×10 A3×25 A4×37 A5×76 A6×69 |
| xgmii_tx | xc7z010clg400-1 | Slow | 50 | 0 | 0.767 | 0.591 | 0.591 | A1×32 A2×19 A3×23 A4×46 A5×59 A6×64 |
| xgmii_tx | xc7z020clg400-1 | Fast | 50 | 0 | 0.769 | 0.641 | 0.641 | A1×16 A2×22 A3×30 A4×38 A5×65 A6×69 |
| xgmii_tx | xc7z020clg400-1 | Slow | 50 | 0 | 0.746 | 0.554 | 0.554 | A1×29 A2×31 A3×28 A4×39 A5×48 A6×66 |

## Composition factor, before and after the pin correction
r ∈ [0.4737, 0.6667]; dense placements (column, one_per_slice, free); f_path over the design medians.

| part | corner | oscillator chain | f_RO | f_path | ρ | f_RO corrected | f_path corrected | ρ corrected |
|---|---|---|---|---|---|---|---|---|
| xc7z010clg400-1 | Slow | all styles | 0.633–0.885 | 0.457–0.936 | 0.761–1.422 | 0.212–0.781 | 0.320–0.936 | 0.571–1.412 |
| xc7z010clg400-1 | Slow | dual (Coutet packing) | 0.758–0.792 | 0.457–0.936 | 0.844–1.302 | 0.242–0.343 | 0.320–0.936 | 0.581–1.015 |
| xc7z010clg400-1 | Slow | lut1 | 0.633–0.771 | 0.457–0.936 | 0.761–1.278 | 0.461–0.673 | 0.320–0.936 | 0.670–1.287 |
| xc7z010clg400-1 | Fast | all styles | 0.607–0.880 | 0.551–0.951 | 0.734–1.322 | 0.211–0.777 | 0.498–0.951 | 0.562–1.248 |
| xc7z010clg400-1 | Fast | dual (Coutet packing) | 0.764–0.801 | 0.551–0.951 | 0.836–1.227 | 0.254–0.358 | 0.498–0.951 | 0.577–0.947 |
| xc7z010clg400-1 | Fast | lut1 | 0.607–0.763 | 0.551–0.951 | 0.734–1.186 | 0.473–0.702 | 0.498–0.951 | 0.665–1.170 |
| xc7z020clg400-1 | Slow | all styles | 0.640–0.886 | 0.450–0.821 | 0.856–1.431 | 0.226–0.786 | 0.400–0.631 | 0.758–1.347 |
| xc7z020clg400-1 | Slow | dual (Coutet packing) | 0.757–0.791 | 0.450–0.821 | 0.944–1.308 | 0.245–0.341 | 0.400–0.631 | 0.767–0.978 |
| xc7z020clg400-1 | Slow | lut1 | 0.660–0.773 | 0.450–0.821 | 0.869–1.287 | 0.498–0.680 | 0.400–0.631 | 0.905–1.229 |
| xc7z020clg400-1 | Fast | all styles | 0.610–0.879 | 0.516–0.840 | 0.821–1.356 | 0.215–0.777 | 0.472–0.706 | 0.709–1.272 |
| xc7z020clg400-1 | Fast | dual (Coutet packing) | 0.761–0.799 | 0.516–0.840 | 0.930–1.257 | 0.256–0.357 | 0.472–0.706 | 0.727–0.957 |
| xc7z020clg400-1 | Fast | lut1 | 0.621–0.758 | 0.516–0.840 | 0.829–1.212 | 0.518–0.698 | 0.472–0.706 | 0.864–1.188 |

## LUT arc delay by slice output (finding A5)
All LUT arcs on the reported design paths; 'slow' = booked above 2 x the smallest LUT arc of the part/corner.
If the slow class is the output mux, xMUX rows have slow share near 1 and direct rows near 0.

| part | corner | LUT output | arcs | median ns | min ns | max ns | slow share |
|---|---|---|---|---|---|---|---|
| xc7z010clg400-1 | Fast | direct | 5129 | 0.056 | 0.056 | 0.148 | 0.318 |
| xc7z010clg400-1 | Fast | intrasite | 1993 | 0.056 | 0.052 | 0.147 | 0.226 |
| xc7z010clg400-1 | Fast | xMUX | 583 | 0.060 | 0.052 | 0.146 | 0.259 |
| xc7z010clg400-1 | Slow | direct | 5440 | 0.124 | 0.124 | 0.355 | 0.328 |
| xc7z010clg400-1 | Slow | intrasite | 1951 | 0.124 | 0.118 | 0.355 | 0.219 |
| xc7z010clg400-1 | Slow | xMUX | 668 | 0.150 | 0.116 | 0.374 | 0.257 |
| xc7z020clg400-1 | Fast | direct | 5241 | 0.056 | 0.056 | 0.148 | 0.354 |
| xc7z020clg400-1 | Fast | intrasite | 2041 | 0.056 | 0.052 | 0.148 | 0.212 |
| xc7z020clg400-1 | Fast | xMUX | 683 | 0.060 | 0.052 | 0.140 | 0.179 |
| xc7z020clg400-1 | Slow | direct | 5311 | 0.124 | 0.124 | 0.355 | 0.375 |
| xc7z020clg400-1 | Slow | intrasite | 2100 | 0.124 | 0.117 | 0.355 | 0.206 |
| xc7z020clg400-1 | Slow | xMUX | 726 | 0.152 | 0.116 | 0.380 | 0.176 |

## LUT arc delay by input -> output edge (finding A5, edge dependence of the booking)
If the slow class is an edge-dependent arc, its share differs strongly between the four edge pairs.

| part | corner | input -> output edge | arcs | median ns | slow share |
|---|---|---|---|---|---|
| xc7z010clg400-1 | Fast | f->f | 659 | 0.056 | 0.212 |
| xc7z010clg400-1 | Fast | f->r | 963 | 0.056 | 0.184 |
| xc7z010clg400-1 | Fast | r->f | 634 | 0.056 | 0.347 |
| xc7z010clg400-1 | Fast | r->r | 5449 | 0.056 | 0.311 |
| xc7z010clg400-1 | Slow | f->f | 884 | 0.124 | 0.206 |
| xc7z010clg400-1 | Slow | f->r | 853 | 0.124 | 0.199 |
| xc7z010clg400-1 | Slow | r->f | 532 | 0.124 | 0.361 |
| xc7z010clg400-1 | Slow | r->r | 5790 | 0.124 | 0.318 |
| xc7z020clg400-1 | Fast | f->f | 631 | 0.056 | 0.414 |
| xc7z020clg400-1 | Fast | f->r | 887 | 0.056 | 0.108 |
| xc7z020clg400-1 | Fast | r->f | 711 | 0.124 | 0.613 |
| xc7z020clg400-1 | Fast | r->r | 5736 | 0.056 | 0.282 |
| xc7z020clg400-1 | Slow | f->f | 586 | 0.152 | 0.432 |
| xc7z020clg400-1 | Slow | f->r | 912 | 0.124 | 0.198 |
| xc7z020clg400-1 | Slow | r->f | 673 | 0.295 | 0.501 |
| xc7z020clg400-1 | Slow | r->r | 5966 | 0.124 | 0.299 |

## Routing-node fit of fan-out-1 nets (Sobas Eq. 3.12, non-negative least squares)

- xc7z010clg400-1 SlowMin: 147 nets, RMS residual 2.7 ps; pin_A1 415 ps, pin_A2 403 ps, pin_A3 279 ps, pin_A4 225 ps, BYP_ALT 158 ps, FAN_ALT 155 ps, EE2 136 ps, SL1 132 ps, SS2 121 ps, NN2 120 ps, SW2 119 ps, IMUX 118 ps, NL1 118 ps, NW2 117 ps, NR1 116 ps, WR1 116 ps
- xc7z010clg400-1 Slow: 147 nets, RMS residual 3.0 ps; pin_A1 516 ps, pin_A2 499 ps, pin_A3 346 ps, pin_A4 279 ps, BYP_ALT 188 ps, FAN_ALT 185 ps, SL1 158 ps, EE2 158 ps, SS2 149 ps, NN2 147 ps, SW2 143 ps, NL1 140 ps, NW2 140 ps, IMUX 139 ps, NE2 138 ps, WR1 138 ps
- xc7z020clg400-1 SlowMin: 147 nets, RMS residual 11.1 ps; pin_A1 411 ps, pin_A2 396 ps, pin_A3 276 ps, pin_A4 221 ps, FAN_ALT 165 ps, BYP_BOUNCE 162 ps, GFAN 149 ps, NW2 144 ps, SR1 130 ps, EE2 127 ps, WR1 123 ps, NN2 123 ps, NE2 122 ps, NR1 120 ps, NL1 119 ps, WL1 117 ps
- xc7z020clg400-1 Slow: 147 nets, RMS residual 5.0 ps; pin_A1 510 ps, pin_A2 499 ps, pin_A3 339 ps, pin_A4 275 ps, BYP_BOUNCE 190 ps, FAN_ALT 187 ps, GFAN 185 ps, NW2 165 ps, EE2 164 ps, SL1 156 ps, SS2 154 ps, SE2 150 ps, CLBLM_LOGIC_OUTS 149 ps, SR1 147 ps, NL1 142 ps, NE2 141 ps
