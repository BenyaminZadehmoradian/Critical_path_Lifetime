<!-- study: run4 | code 2169838 | manifest sha256 303801cca2cc | status complete | analysis code 0789444 -->
# Sensitivity of the Vivado routing shares to synthesis/implementation conditions

All shares are Vivado net shares (UG906 v2022.2 p.236): this measures the stability of the
proxy across tool conditions, not its accuracy.

## Ring-oscillator chain: one factor at a time
| factor | level | f_RO | Δ vs baseline |
|---|---|---|---|
| baseline | xc7a35tcpg236-1 / commercial / Slow / lut1 / - / column | 0.709 | +0.000 |
| part | xc7a100tcsg324-1 | 0.714 | +0.005 |
| part | xc7a35tcpg236-2 | 0.693 | -0.017 |
| part | xc7a35tcpg236-3 | 0.676 | -0.034 |
| grade | industrial | 0.709 | +0.000 |
| corner | Fast | 0.682 | -0.027 |
| mode | free | 0.643 | -0.067 |
| mode | one_per_slice | 0.764 | +0.055 |
| style | dual (pin -) | 0.785 | +0.076 |
| style | lut6 (pin A1) | 0.874 | +0.164 |
| pin (LUT6, vs A1) | A3 | 0.852 | -0.022 |
| pin (LUT6, vs A1) | A6 | 0.721 | -0.153 |

## Input-pin delay at identical placement (LUT6 on A1 / A3 / A6)
Same part, grade, corner and placement; Vivado gives every pin the same LUT cell delay and books
the pin-dependent part as net delay, so the differences below are input-pin delay, not routing.

| part | grade | corner | placement | LUT ns (spread over pins) | net A6 ns | net LUT1 ns | A1 − A6 ns | A3 − A6 ns |
|---|---|---|---|---|---|---|---|---|
| xc7a100tcsg324-1 | commercial | Fast | column | 0.056 (0.000) | 0.134 | 0.119 | 0.235 | 0.151 |
| xc7a100tcsg324-1 | commercial | Fast | free | 0.056 (0.000) | 0.087 | 0.087 | 0.217 | 0.139 |
| xc7a100tcsg324-1 | commercial | Fast | one_per_slice | 0.056 (0.000) | 0.190 | 0.166 | 0.212 | 0.067 |
| xc7a100tcsg324-1 | commercial | Slow | column | 0.124 (0.000) | 0.339 | 0.310 | 0.566 | 0.384 |
| xc7a100tcsg324-1 | commercial | Slow | free | 0.124 (0.000) | 0.213 | 0.221 | 0.529 | 0.360 |
| xc7a100tcsg324-1 | commercial | Slow | one_per_slice | 0.124 (0.000) | 0.437 | 0.403 | 0.510 | 0.198 |
| xc7a35tcpg236-1 | commercial | Fast | column | 0.056 (0.000) | 0.132 | 0.120 | 0.222 | 0.150 |
| xc7a35tcpg236-1 | commercial | Fast | free | 0.056 (0.000) | 0.083 | 0.087 | 0.225 | 0.152 |
| xc7a35tcpg236-1 | commercial | Fast | one_per_slice | 0.056 (0.000) | 0.189 | 0.165 | 0.212 | 0.067 |
| xc7a35tcpg236-1 | commercial | Slow | column | 0.124 (0.000) | 0.321 | 0.303 | 0.538 | 0.394 |
| xc7a35tcpg236-1 | commercial | Slow | free | 0.124 (0.000) | 0.211 | 0.223 | 0.539 | 0.386 |
| xc7a35tcpg236-1 | commercial | Slow | one_per_slice | 0.124 (0.000) | 0.436 | 0.402 | 0.510 | 0.198 |
| xc7a35tcpg236-1 | industrial | Fast | column | 0.056 (0.000) | 0.132 | 0.120 | 0.222 | 0.150 |
| xc7a35tcpg236-1 | industrial | Fast | free | 0.056 (0.000) | 0.083 | 0.087 | 0.225 | 0.152 |
| xc7a35tcpg236-1 | industrial | Fast | one_per_slice | 0.056 (0.000) | 0.189 | 0.165 | 0.212 | 0.067 |
| xc7a35tcpg236-1 | industrial | Slow | column | 0.124 (0.000) | 0.321 | 0.303 | 0.538 | 0.394 |
| xc7a35tcpg236-1 | industrial | Slow | free | 0.124 (0.000) | 0.211 | 0.223 | 0.539 | 0.386 |
| xc7a35tcpg236-1 | industrial | Slow | one_per_slice | 0.124 (0.000) | 0.436 | 0.402 | 0.510 | 0.198 |
| xc7a35tcpg236-2 | commercial | Fast | column | 0.056 (0.000) | 0.130 | 0.118 | 0.222 | 0.150 |
| xc7a35tcpg236-2 | commercial | Fast | free | 0.056 (0.000) | 0.090 | 0.097 | 0.232 | 0.140 |
| xc7a35tcpg236-2 | commercial | Fast | one_per_slice | 0.056 (0.000) | 0.186 | 0.163 | 0.212 | 0.068 |
| xc7a35tcpg236-2 | commercial | Slow | column | 0.105 (0.000) | 0.247 | 0.237 | 0.454 | 0.316 |
| xc7a35tcpg236-2 | commercial | Slow | free | 0.105 (0.000) | 0.175 | 0.190 | 0.466 | 0.293 |
| xc7a35tcpg236-2 | commercial | Slow | one_per_slice | 0.105 (0.000) | 0.337 | 0.313 | 0.430 | 0.169 |
| xc7a35tcpg236-3 | commercial | Fast | column | 0.056 (0.000) | 0.128 | 0.117 | 0.222 | 0.150 |
| xc7a35tcpg236-3 | commercial | Fast | free | 0.056 (0.000) | 0.088 | 0.094 | 0.216 | 0.136 |
| xc7a35tcpg236-3 | commercial | Fast | one_per_slice | 0.056 (0.000) | 0.184 | 0.161 | 0.212 | 0.068 |
| xc7a35tcpg236-3 | commercial | Slow | column | 0.097 (0.000) | 0.210 | 0.202 | 0.413 | 0.280 |
| xc7a35tcpg236-3 | commercial | Slow | free | 0.097 (0.000) | 0.148 | 0.157 | 0.400 | 0.259 |
| xc7a35tcpg236-3 | commercial | Slow | one_per_slice | 0.097 (0.000) | 0.293 | 0.272 | 0.393 | 0.151 |

## Ring-oscillator chain: every combination
| part | grade | corner | style | pin | placement | LUT ns | net ns | f_RO |
|---|---|---|---|---|---|---|---|---|
| xc7a100tcsg324-1 | commercial | Fast | dual | - | column | 0.097 | 0.371 | 0.794 |
| xc7a100tcsg324-1 | commercial | Fast | dual | - | free | 0.096 | 0.326 | 0.772 |
| xc7a100tcsg324-1 | commercial | Fast | dual | - | one_per_slice | 0.095 | 0.404 | 0.811 |
| xc7a100tcsg324-1 | commercial | Fast | lut1 | - | column | 0.056 | 0.119 | 0.680 |
| xc7a100tcsg324-1 | commercial | Fast | lut1 | - | free | 0.056 | 0.087 | 0.608 |
| xc7a100tcsg324-1 | commercial | Fast | lut1 | - | one_per_slice | 0.056 | 0.166 | 0.748 |
| xc7a100tcsg324-1 | commercial | Fast | lut6 | A1 | column | 0.056 | 0.369 | 0.868 |
| xc7a100tcsg324-1 | commercial | Fast | lut6 | A1 | free | 0.056 | 0.304 | 0.844 |
| xc7a100tcsg324-1 | commercial | Fast | lut6 | A1 | one_per_slice | 0.056 | 0.402 | 0.878 |
| xc7a100tcsg324-1 | commercial | Fast | lut6 | A3 | column | 0.056 | 0.285 | 0.836 |
| xc7a100tcsg324-1 | commercial | Fast | lut6 | A3 | free | 0.056 | 0.226 | 0.802 |
| xc7a100tcsg324-1 | commercial | Fast | lut6 | A3 | one_per_slice | 0.056 | 0.257 | 0.821 |
| xc7a100tcsg324-1 | commercial | Fast | lut6 | A6 | column | 0.056 | 0.134 | 0.706 |
| xc7a100tcsg324-1 | commercial | Fast | lut6 | A6 | free | 0.056 | 0.087 | 0.608 |
| xc7a100tcsg324-1 | commercial | Fast | lut6 | A6 | one_per_slice | 0.056 | 0.190 | 0.773 |
| xc7a100tcsg324-1 | commercial | Slow | dual | - | column | 0.241 | 0.898 | 0.789 |
| xc7a100tcsg324-1 | commercial | Slow | dual | - | free | 0.240 | 0.795 | 0.768 |
| xc7a100tcsg324-1 | commercial | Slow | dual | - | one_per_slice | 0.239 | 0.960 | 0.801 |
| xc7a100tcsg324-1 | commercial | Slow | lut1 | - | column | 0.124 | 0.310 | 0.714 |
| xc7a100tcsg324-1 | commercial | Slow | lut1 | - | free | 0.124 | 0.221 | 0.640 |
| xc7a100tcsg324-1 | commercial | Slow | lut1 | - | one_per_slice | 0.124 | 0.403 | 0.765 |
| xc7a100tcsg324-1 | commercial | Slow | lut6 | A1 | column | 0.124 | 0.905 | 0.879 |
| xc7a100tcsg324-1 | commercial | Slow | lut6 | A1 | free | 0.124 | 0.743 | 0.857 |
| xc7a100tcsg324-1 | commercial | Slow | lut6 | A1 | one_per_slice | 0.124 | 0.947 | 0.884 |
| xc7a100tcsg324-1 | commercial | Slow | lut6 | A3 | column | 0.124 | 0.722 | 0.853 |
| xc7a100tcsg324-1 | commercial | Slow | lut6 | A3 | free | 0.124 | 0.574 | 0.822 |
| xc7a100tcsg324-1 | commercial | Slow | lut6 | A3 | one_per_slice | 0.124 | 0.635 | 0.837 |
| xc7a100tcsg324-1 | commercial | Slow | lut6 | A6 | column | 0.124 | 0.339 | 0.732 |
| xc7a100tcsg324-1 | commercial | Slow | lut6 | A6 | free | 0.124 | 0.213 | 0.632 |
| xc7a100tcsg324-1 | commercial | Slow | lut6 | A6 | one_per_slice | 0.124 | 0.437 | 0.779 |
| xc7a35tcpg236-1 | commercial | Fast | dual | - | column | 0.097 | 0.361 | 0.789 |
| xc7a35tcpg236-1 | commercial | Fast | dual | - | free | 0.097 | 0.334 | 0.774 |
| xc7a35tcpg236-1 | commercial | Fast | dual | - | one_per_slice | 0.095 | 0.402 | 0.810 |
| xc7a35tcpg236-1 | commercial | Fast | lut1 | - | column | 0.056 | 0.120 | 0.682 |
| xc7a35tcpg236-1 | commercial | Fast | lut1 | - | free | 0.056 | 0.087 | 0.610 |
| xc7a35tcpg236-1 | commercial | Fast | lut1 | - | one_per_slice | 0.056 | 0.165 | 0.747 |
| xc7a35tcpg236-1 | commercial | Fast | lut6 | A1 | column | 0.056 | 0.354 | 0.863 |
| xc7a35tcpg236-1 | commercial | Fast | lut6 | A1 | free | 0.056 | 0.308 | 0.846 |
| xc7a35tcpg236-1 | commercial | Fast | lut6 | A1 | one_per_slice | 0.056 | 0.401 | 0.877 |
| xc7a35tcpg236-1 | commercial | Fast | lut6 | A3 | column | 0.056 | 0.283 | 0.835 |
| xc7a35tcpg236-1 | commercial | Fast | lut6 | A3 | free | 0.056 | 0.236 | 0.808 |
| xc7a35tcpg236-1 | commercial | Fast | lut6 | A3 | one_per_slice | 0.056 | 0.256 | 0.821 |
| xc7a35tcpg236-1 | commercial | Fast | lut6 | A6 | column | 0.056 | 0.132 | 0.703 |
| xc7a35tcpg236-1 | commercial | Fast | lut6 | A6 | free | 0.056 | 0.083 | 0.598 |
| xc7a35tcpg236-1 | commercial | Fast | lut6 | A6 | one_per_slice | 0.056 | 0.189 | 0.771 |
| xc7a35tcpg236-1 | commercial | Slow | dual | - | column | 0.241 | 0.880 | 0.785 |
| xc7a35tcpg236-1 | commercial | Slow | dual | - | free | 0.242 | 0.804 | 0.769 |
| xc7a35tcpg236-1 | commercial | Slow | dual | - | one_per_slice | 0.239 | 0.958 | 0.800 |
| xc7a35tcpg236-1 | commercial | Slow | lut1 | - | column | 0.124 | 0.303 | 0.709 |
| xc7a35tcpg236-1 | commercial | Slow | lut1 | - | free | 0.124 | 0.223 | 0.643 |
| xc7a35tcpg236-1 | commercial | Slow | lut1 | - | one_per_slice | 0.124 | 0.402 | 0.764 |
| xc7a35tcpg236-1 | commercial | Slow | lut6 | A1 | column | 0.124 | 0.858 | 0.874 |
| xc7a35tcpg236-1 | commercial | Slow | lut6 | A1 | free | 0.124 | 0.750 | 0.858 |
| xc7a35tcpg236-1 | commercial | Slow | lut6 | A1 | one_per_slice | 0.124 | 0.946 | 0.884 |
| xc7a35tcpg236-1 | commercial | Slow | lut6 | A3 | column | 0.124 | 0.714 | 0.852 |
| xc7a35tcpg236-1 | commercial | Slow | lut6 | A3 | free | 0.124 | 0.596 | 0.828 |
| xc7a35tcpg236-1 | commercial | Slow | lut6 | A3 | one_per_slice | 0.124 | 0.634 | 0.836 |
| xc7a35tcpg236-1 | commercial | Slow | lut6 | A6 | column | 0.124 | 0.321 | 0.721 |
| xc7a35tcpg236-1 | commercial | Slow | lut6 | A6 | free | 0.124 | 0.211 | 0.629 |
| xc7a35tcpg236-1 | commercial | Slow | lut6 | A6 | one_per_slice | 0.124 | 0.436 | 0.779 |
| xc7a35tcpg236-1 | industrial | Fast | dual | - | column | 0.097 | 0.361 | 0.789 |
| xc7a35tcpg236-1 | industrial | Fast | dual | - | free | 0.097 | 0.334 | 0.774 |
| xc7a35tcpg236-1 | industrial | Fast | dual | - | one_per_slice | 0.095 | 0.402 | 0.810 |
| xc7a35tcpg236-1 | industrial | Fast | lut1 | - | column | 0.056 | 0.120 | 0.682 |
| xc7a35tcpg236-1 | industrial | Fast | lut1 | - | free | 0.056 | 0.087 | 0.610 |
| xc7a35tcpg236-1 | industrial | Fast | lut1 | - | one_per_slice | 0.056 | 0.165 | 0.747 |
| xc7a35tcpg236-1 | industrial | Fast | lut6 | A1 | column | 0.056 | 0.354 | 0.863 |
| xc7a35tcpg236-1 | industrial | Fast | lut6 | A1 | free | 0.056 | 0.308 | 0.846 |
| xc7a35tcpg236-1 | industrial | Fast | lut6 | A1 | one_per_slice | 0.056 | 0.401 | 0.877 |
| xc7a35tcpg236-1 | industrial | Fast | lut6 | A3 | column | 0.056 | 0.283 | 0.835 |
| xc7a35tcpg236-1 | industrial | Fast | lut6 | A3 | free | 0.056 | 0.236 | 0.808 |
| xc7a35tcpg236-1 | industrial | Fast | lut6 | A3 | one_per_slice | 0.056 | 0.256 | 0.821 |
| xc7a35tcpg236-1 | industrial | Fast | lut6 | A6 | column | 0.056 | 0.132 | 0.703 |
| xc7a35tcpg236-1 | industrial | Fast | lut6 | A6 | free | 0.056 | 0.083 | 0.598 |
| xc7a35tcpg236-1 | industrial | Fast | lut6 | A6 | one_per_slice | 0.056 | 0.189 | 0.771 |
| xc7a35tcpg236-1 | industrial | Slow | dual | - | column | 0.241 | 0.880 | 0.785 |
| xc7a35tcpg236-1 | industrial | Slow | dual | - | free | 0.242 | 0.804 | 0.769 |
| xc7a35tcpg236-1 | industrial | Slow | dual | - | one_per_slice | 0.239 | 0.958 | 0.800 |
| xc7a35tcpg236-1 | industrial | Slow | lut1 | - | column | 0.124 | 0.303 | 0.709 |
| xc7a35tcpg236-1 | industrial | Slow | lut1 | - | free | 0.124 | 0.223 | 0.643 |
| xc7a35tcpg236-1 | industrial | Slow | lut1 | - | one_per_slice | 0.124 | 0.402 | 0.764 |
| xc7a35tcpg236-1 | industrial | Slow | lut6 | A1 | column | 0.124 | 0.858 | 0.874 |
| xc7a35tcpg236-1 | industrial | Slow | lut6 | A1 | free | 0.124 | 0.750 | 0.858 |
| xc7a35tcpg236-1 | industrial | Slow | lut6 | A1 | one_per_slice | 0.124 | 0.946 | 0.884 |
| xc7a35tcpg236-1 | industrial | Slow | lut6 | A3 | column | 0.124 | 0.714 | 0.852 |
| xc7a35tcpg236-1 | industrial | Slow | lut6 | A3 | free | 0.124 | 0.596 | 0.828 |
| xc7a35tcpg236-1 | industrial | Slow | lut6 | A3 | one_per_slice | 0.124 | 0.634 | 0.836 |
| xc7a35tcpg236-1 | industrial | Slow | lut6 | A6 | column | 0.124 | 0.321 | 0.721 |
| xc7a35tcpg236-1 | industrial | Slow | lut6 | A6 | free | 0.124 | 0.211 | 0.629 |
| xc7a35tcpg236-1 | industrial | Slow | lut6 | A6 | one_per_slice | 0.124 | 0.436 | 0.779 |
| xc7a35tcpg236-2 | commercial | Fast | dual | - | column | 0.097 | 0.358 | 0.787 |
| xc7a35tcpg236-2 | commercial | Fast | dual | - | free | 0.097 | 0.330 | 0.773 |
| xc7a35tcpg236-2 | commercial | Fast | dual | - | one_per_slice | 0.095 | 0.398 | 0.808 |
| xc7a35tcpg236-2 | commercial | Fast | lut1 | - | column | 0.056 | 0.118 | 0.679 |
| xc7a35tcpg236-2 | commercial | Fast | lut1 | - | free | 0.056 | 0.097 | 0.634 |
| xc7a35tcpg236-2 | commercial | Fast | lut1 | - | one_per_slice | 0.056 | 0.163 | 0.744 |
| xc7a35tcpg236-2 | commercial | Fast | lut6 | A1 | column | 0.056 | 0.352 | 0.863 |
| xc7a35tcpg236-2 | commercial | Fast | lut6 | A1 | free | 0.056 | 0.322 | 0.852 |
| xc7a35tcpg236-2 | commercial | Fast | lut6 | A1 | one_per_slice | 0.056 | 0.398 | 0.877 |
| xc7a35tcpg236-2 | commercial | Fast | lut6 | A3 | column | 0.056 | 0.280 | 0.833 |
| xc7a35tcpg236-2 | commercial | Fast | lut6 | A3 | free | 0.056 | 0.230 | 0.804 |
| xc7a35tcpg236-2 | commercial | Fast | lut6 | A3 | one_per_slice | 0.056 | 0.254 | 0.819 |
| xc7a35tcpg236-2 | commercial | Fast | lut6 | A6 | column | 0.056 | 0.130 | 0.699 |
| xc7a35tcpg236-2 | commercial | Fast | lut6 | A6 | free | 0.056 | 0.090 | 0.616 |
| xc7a35tcpg236-2 | commercial | Fast | lut6 | A6 | one_per_slice | 0.056 | 0.186 | 0.769 |
| xc7a35tcpg236-2 | commercial | Slow | dual | - | column | 0.195 | 0.714 | 0.785 |
| xc7a35tcpg236-2 | commercial | Slow | dual | - | free | 0.195 | 0.652 | 0.769 |
| xc7a35tcpg236-2 | commercial | Slow | dual | - | one_per_slice | 0.193 | 0.777 | 0.801 |
| xc7a35tcpg236-2 | commercial | Slow | lut1 | - | column | 0.105 | 0.237 | 0.693 |
| xc7a35tcpg236-2 | commercial | Slow | lut1 | - | free | 0.105 | 0.190 | 0.644 |
| xc7a35tcpg236-2 | commercial | Slow | lut1 | - | one_per_slice | 0.105 | 0.313 | 0.749 |
| xc7a35tcpg236-2 | commercial | Slow | lut6 | A1 | column | 0.105 | 0.702 | 0.870 |
| xc7a35tcpg236-2 | commercial | Slow | lut6 | A1 | free | 0.105 | 0.642 | 0.859 |
| xc7a35tcpg236-2 | commercial | Slow | lut6 | A1 | one_per_slice | 0.105 | 0.767 | 0.880 |
| xc7a35tcpg236-2 | commercial | Slow | lut6 | A3 | column | 0.105 | 0.564 | 0.843 |
| xc7a35tcpg236-2 | commercial | Slow | lut6 | A3 | free | 0.105 | 0.469 | 0.817 |
| xc7a35tcpg236-2 | commercial | Slow | lut6 | A3 | one_per_slice | 0.105 | 0.506 | 0.828 |
| xc7a35tcpg236-2 | commercial | Slow | lut6 | A6 | column | 0.105 | 0.247 | 0.702 |
| xc7a35tcpg236-2 | commercial | Slow | lut6 | A6 | free | 0.105 | 0.175 | 0.625 |
| xc7a35tcpg236-2 | commercial | Slow | lut6 | A6 | one_per_slice | 0.105 | 0.337 | 0.762 |
| xc7a35tcpg236-3 | commercial | Fast | dual | - | column | 0.097 | 0.355 | 0.786 |
| xc7a35tcpg236-3 | commercial | Fast | dual | - | free | 0.098 | 0.322 | 0.767 |
| xc7a35tcpg236-3 | commercial | Fast | dual | - | one_per_slice | 0.095 | 0.395 | 0.807 |
| xc7a35tcpg236-3 | commercial | Fast | lut1 | - | column | 0.056 | 0.117 | 0.676 |
| xc7a35tcpg236-3 | commercial | Fast | lut1 | - | free | 0.056 | 0.094 | 0.624 |
| xc7a35tcpg236-3 | commercial | Fast | lut1 | - | one_per_slice | 0.056 | 0.161 | 0.742 |
| xc7a35tcpg236-3 | commercial | Fast | lut6 | A1 | column | 0.056 | 0.350 | 0.862 |
| xc7a35tcpg236-3 | commercial | Fast | lut6 | A1 | free | 0.056 | 0.305 | 0.845 |
| xc7a35tcpg236-3 | commercial | Fast | lut6 | A1 | one_per_slice | 0.056 | 0.396 | 0.876 |
| xc7a35tcpg236-3 | commercial | Fast | lut6 | A3 | column | 0.056 | 0.277 | 0.832 |
| xc7a35tcpg236-3 | commercial | Fast | lut6 | A3 | free | 0.056 | 0.225 | 0.801 |
| xc7a35tcpg236-3 | commercial | Fast | lut6 | A3 | one_per_slice | 0.056 | 0.252 | 0.818 |
| xc7a35tcpg236-3 | commercial | Fast | lut6 | A6 | column | 0.056 | 0.128 | 0.695 |
| xc7a35tcpg236-3 | commercial | Fast | lut6 | A6 | free | 0.056 | 0.088 | 0.612 |
| xc7a35tcpg236-3 | commercial | Fast | lut6 | A6 | one_per_slice | 0.056 | 0.184 | 0.767 |
| xc7a35tcpg236-3 | commercial | Slow | dual | - | column | 0.172 | 0.633 | 0.786 |
| xc7a35tcpg236-3 | commercial | Slow | dual | - | free | 0.172 | 0.572 | 0.769 |
| xc7a35tcpg236-3 | commercial | Slow | dual | - | one_per_slice | 0.170 | 0.691 | 0.803 |
| xc7a35tcpg236-3 | commercial | Slow | lut1 | - | column | 0.097 | 0.202 | 0.676 |
| xc7a35tcpg236-3 | commercial | Slow | lut1 | - | free | 0.097 | 0.157 | 0.617 |
| xc7a35tcpg236-3 | commercial | Slow | lut1 | - | one_per_slice | 0.097 | 0.272 | 0.737 |
| xc7a35tcpg236-3 | commercial | Slow | lut6 | A1 | column | 0.097 | 0.623 | 0.865 |
| xc7a35tcpg236-3 | commercial | Slow | lut6 | A1 | free | 0.097 | 0.549 | 0.850 |
| xc7a35tcpg236-3 | commercial | Slow | lut6 | A1 | one_per_slice | 0.097 | 0.686 | 0.876 |
| xc7a35tcpg236-3 | commercial | Slow | lut6 | A3 | column | 0.097 | 0.490 | 0.835 |
| xc7a35tcpg236-3 | commercial | Slow | lut6 | A3 | free | 0.097 | 0.407 | 0.807 |
| xc7a35tcpg236-3 | commercial | Slow | lut6 | A3 | one_per_slice | 0.097 | 0.444 | 0.821 |
| xc7a35tcpg236-3 | commercial | Slow | lut6 | A6 | column | 0.097 | 0.210 | 0.684 |
| xc7a35tcpg236-3 | commercial | Slow | lut6 | A6 | free | 0.097 | 0.148 | 0.605 |
| xc7a35tcpg236-3 | commercial | Slow | lut6 | A6 | one_per_slice | 0.097 | 0.293 | 0.751 |

## Designs: f_path (median of the 50 most critical paths) per condition
| design | condition | corner | part | period ns | WNS ns | paths | f_path | Δ vs base |
|---|---|---|---|---|---|---|---|---|
| aes | base | Slow | xc7a35tcpg236-1 | 9.896 | +0.347 | 2000 | 0.829 | +0.000 |
| aes | base | Fast | xc7a35tcpg236-1 | 9.896 | +0.347 | 2000 | 0.846 | +0.016 |
| aes | density_85 | Fast | xc7a35tcpg236-1 | 9.896 | +0.063 | 2000 | 0.849 | +0.020 |
| aes | density_85 | Slow | xc7a35tcpg236-1 | 9.896 | +0.063 | 2000 | 0.835 | +0.005 |
| aes | flatten_full | Fast | xc7a35tcpg236-1 | 10.081 | +0.052 | 2000 | 0.820 | -0.010 |
| aes | flatten_full | Slow | xc7a35tcpg236-1 | 10.081 | +0.052 | 2000 | 0.799 | -0.031 |
| aes | grade_ind | Fast | xc7a35tcpg236-1 | 9.896 | +0.347 | 2000 | 0.846 | +0.016 |
| aes | grade_ind | Slow | xc7a35tcpg236-1 | 9.896 | +0.347 | 2000 | 0.829 | +0.000 |
| aes | period_relaxed | Fast | xc7a35tcpg236-1 | 14.844 | +2.950 | 2000 | 0.868 | +0.038 |
| aes | period_relaxed | Slow | xc7a35tcpg236-1 | 14.844 | +2.950 | 2000 | 0.843 | +0.014 |
| aes | period_tight | Fast | xc7a35tcpg236-1 | 7.917 | -1.475 | 2000 | 0.839 | +0.010 |
| aes | period_tight | Slow | xc7a35tcpg236-1 | 7.917 | -1.475 | 2000 | 0.813 | -0.017 |
| aes | place_netdelay | Fast | xc7a35tcpg236-1 | 10.022 | +0.078 | 2000 | 0.842 | +0.013 |
| aes | place_netdelay | Slow | xc7a35tcpg236-1 | 10.022 | +0.078 | 2000 | 0.828 | -0.001 |
| aes | place_spread | Fast | xc7a35tcpg236-1 | 9.939 | +0.262 | 2000 | 0.859 | +0.030 |
| aes | place_spread | Slow | xc7a35tcpg236-1 | 9.939 | +0.262 | 2000 | 0.817 | -0.013 |
| aes | place_timing | Fast | xc7a35tcpg236-1 | 9.920 | -0.006 | 2000 | 0.852 | +0.023 |
| aes | place_timing | Slow | xc7a35tcpg236-1 | 9.920 | -0.006 | 2000 | 0.838 | +0.009 |
| aes | route_explore | Fast | xc7a35tcpg236-1 | 9.896 | +0.083 | 2000 | 0.845 | +0.015 |
| aes | route_explore | Slow | xc7a35tcpg236-1 | 9.896 | +0.083 | 2000 | 0.831 | +0.001 |
| aes | speed_2 | Fast | xc7a35tcpg236-2 | 9.349 | +0.669 | 2000 | 0.846 | +0.016 |
| aes | speed_2 | Slow | xc7a35tcpg236-2 | 9.349 | +0.669 | 2000 | 0.821 | -0.009 |
| aes | speed_3 | Fast | xc7a35tcpg236-3 | 8.502 | +0.683 | 2000 | 0.841 | +0.012 |
| aes | speed_3 | Slow | xc7a35tcpg236-3 | 8.502 | +0.683 | 2000 | 0.824 | -0.005 |
| aes | synth_area | Fast | xc7a35tcpg236-1 | 9.688 | +0.104 | 2000 | 0.805 | -0.024 |
| aes | synth_area | Slow | xc7a35tcpg236-1 | 9.688 | +0.104 | 2000 | 0.769 | -0.060 |
| aes | synth_perf | Fast | xc7a35tcpg236-1 | 9.859 | +0.100 | 2000 | 0.845 | +0.015 |
| aes | synth_perf | Slow | xc7a35tcpg236-1 | 9.859 | +0.100 | 2000 | 0.832 | +0.002 |
| picorv32 | base | Slow | xc7a35tcpg236-1 | 6.692 | +0.790 | 1587 | 0.736 | +0.000 |
| picorv32 | base | Fast | xc7a35tcpg236-1 | 6.692 | +0.790 | 1587 | 0.782 | +0.047 |
| picorv32 | density_85 | Fast | xc7a35tcpg236-1 | 6.692 | +0.826 | 1587 | 0.752 | +0.016 |
| picorv32 | density_85 | Slow | xc7a35tcpg236-1 | 6.692 | +0.826 | 1587 | 0.735 | -0.000 |
| picorv32 | flatten_full | Fast | xc7a35tcpg236-1 | 6.692 | +0.790 | 1587 | 0.782 | +0.047 |
| picorv32 | flatten_full | Slow | xc7a35tcpg236-1 | 6.692 | +0.790 | 1587 | 0.736 | +0.000 |
| picorv32 | grade_ind | Fast | xc7a35tcpg236-1 | 6.692 | +0.790 | 1587 | 0.782 | +0.047 |
| picorv32 | grade_ind | Slow | xc7a35tcpg236-1 | 6.692 | +0.790 | 1587 | 0.736 | +0.000 |
| picorv32 | period_relaxed | Fast | xc7a35tcpg236-1 | 10.038 | +3.070 | 1587 | 0.818 | +0.082 |
| picorv32 | period_relaxed | Slow | xc7a35tcpg236-1 | 10.038 | +3.070 | 1587 | 0.775 | +0.039 |
| picorv32 | period_tight | Fast | xc7a35tcpg236-1 | 5.354 | +0.088 | 1587 | 0.765 | +0.030 |
| picorv32 | period_tight | Slow | xc7a35tcpg236-1 | 5.354 | +0.088 | 1587 | 0.727 | -0.008 |
| picorv32 | place_netdelay | Fast | xc7a35tcpg236-1 | 7.738 | +1.257 | 1587 | 0.789 | +0.054 |
| picorv32 | place_netdelay | Slow | xc7a35tcpg236-1 | 7.738 | +1.257 | 1587 | 0.758 | +0.022 |
| picorv32 | place_spread | Fast | xc7a35tcpg236-1 | 6.692 | +0.648 | 1587 | 0.771 | +0.035 |
| picorv32 | place_spread | Slow | xc7a35tcpg236-1 | 6.692 | +0.648 | 1587 | 0.738 | +0.003 |
| picorv32 | place_timing | Fast | xc7a35tcpg236-1 | 7.374 | +1.363 | 1587 | 0.796 | +0.060 |
| picorv32 | place_timing | Slow | xc7a35tcpg236-1 | 7.374 | +1.363 | 1587 | 0.762 | +0.026 |
| picorv32 | route_explore | Fast | xc7a35tcpg236-1 | 6.692 | +0.790 | 1587 | 0.782 | +0.047 |
| picorv32 | route_explore | Slow | xc7a35tcpg236-1 | 6.692 | +0.790 | 1587 | 0.736 | +0.000 |
| picorv32 | speed_2 | Fast | xc7a35tcpg236-2 | 5.708 | +0.720 | 1587 | 0.774 | +0.039 |
| picorv32 | speed_2 | Slow | xc7a35tcpg236-2 | 5.708 | +0.720 | 1587 | 0.754 | +0.018 |
| picorv32 | speed_3 | Fast | xc7a35tcpg236-3 | 5.942 | +1.216 | 1587 | 0.796 | +0.060 |
| picorv32 | speed_3 | Slow | xc7a35tcpg236-3 | 5.942 | +1.216 | 1587 | 0.767 | +0.031 |
| picorv32 | synth_area | Fast | xc7a35tcpg236-1 | 6.799 | +0.811 | 1595 | 0.793 | +0.057 |
| picorv32 | synth_area | Slow | xc7a35tcpg236-1 | 6.799 | +0.811 | 1595 | 0.744 | +0.008 |
| picorv32 | synth_perf | Fast | xc7a35tcpg236-1 | 6.692 | +0.790 | 1587 | 0.782 | +0.047 |
| picorv32 | synth_perf | Slow | xc7a35tcpg236-1 | 6.692 | +0.790 | 1587 | 0.736 | +0.000 |
| sha256 | base | Slow | xc7a35tcpg236-1 | 12.127 | -0.166 | 2000 | 0.544 | +0.000 |
| sha256 | base | Fast | xc7a35tcpg236-1 | 12.127 | -0.166 | 2000 | 0.578 | +0.034 |
| sha256 | density_85 | Fast | xc7a35tcpg236-1 | 12.127 | -0.622 | 2000 | 0.619 | +0.076 |
| sha256 | density_85 | Slow | xc7a35tcpg236-1 | 12.127 | -0.622 | 2000 | 0.574 | +0.030 |
| sha256 | flatten_full | Fast | xc7a35tcpg236-1 | 12.221 | -0.367 | 2000 | 0.618 | +0.074 |
| sha256 | flatten_full | Slow | xc7a35tcpg236-1 | 12.221 | -0.367 | 2000 | 0.566 | +0.022 |
| sha256 | grade_ind | Fast | xc7a35tcpg236-1 | 12.127 | -0.166 | 2000 | 0.578 | +0.034 |
| sha256 | grade_ind | Slow | xc7a35tcpg236-1 | 12.127 | -0.166 | 2000 | 0.544 | +0.000 |
| sha256 | period_relaxed | Fast | xc7a35tcpg236-1 | 18.191 | +4.123 | 2000 | 0.628 | +0.084 |
| sha256 | period_relaxed | Slow | xc7a35tcpg236-1 | 18.191 | +4.123 | 2000 | 0.590 | +0.046 |
| sha256 | period_tight | Fast | xc7a35tcpg236-1 | 9.702 | -2.505 | 2000 | 0.594 | +0.050 |
| sha256 | period_tight | Slow | xc7a35tcpg236-1 | 9.702 | -2.505 | 2000 | 0.559 | +0.016 |
| sha256 | place_netdelay | Fast | xc7a35tcpg236-1 | 12.049 | +0.015 | 2000 | 0.590 | +0.047 |
| sha256 | place_netdelay | Slow | xc7a35tcpg236-1 | 12.049 | +0.015 | 2000 | 0.564 | +0.020 |
| sha256 | place_spread | Fast | xc7a35tcpg236-1 | 11.899 | -0.168 | 2000 | 0.634 | +0.090 |
| sha256 | place_spread | Slow | xc7a35tcpg236-1 | 11.899 | -0.168 | 2000 | 0.569 | +0.025 |
| sha256 | place_timing | Fast | xc7a35tcpg236-1 | 11.463 | -0.174 | 2000 | 0.589 | +0.045 |
| sha256 | place_timing | Slow | xc7a35tcpg236-1 | 11.463 | -0.174 | 2000 | 0.538 | -0.006 |
| sha256 | route_explore | Fast | xc7a35tcpg236-1 | 12.127 | -0.008 | 2000 | 0.586 | +0.042 |
| sha256 | route_explore | Slow | xc7a35tcpg236-1 | 12.127 | -0.008 | 2000 | 0.548 | +0.004 |
| sha256 | speed_2 | Fast | xc7a35tcpg236-2 | 9.936 | +0.124 | 2000 | 0.584 | +0.041 |
| sha256 | speed_2 | Slow | xc7a35tcpg236-2 | 9.936 | +0.124 | 2000 | 0.542 | -0.002 |
| sha256 | speed_3 | Fast | xc7a35tcpg236-3 | 9.717 | +0.643 | 2000 | 0.582 | +0.038 |
| sha256 | speed_3 | Slow | xc7a35tcpg236-3 | 9.717 | +0.643 | 2000 | 0.548 | +0.004 |
| sha256 | synth_area | Fast | xc7a35tcpg236-1 | 11.995 | +0.017 | 2000 | 0.595 | +0.051 |
| sha256 | synth_area | Slow | xc7a35tcpg236-1 | 11.995 | +0.017 | 2000 | 0.560 | +0.016 |
| sha256 | synth_perf | Fast | xc7a35tcpg236-1 | 12.127 | -0.166 | 2000 | 0.578 | +0.034 |
| sha256 | synth_perf | Slow | xc7a35tcpg236-1 | 12.127 | -0.166 | 2000 | 0.544 | +0.000 |

## Composition factor over the whole sweep (dense placements, r in sourced range)
- f_RO over 150 dense combinations: 0.598–0.884
- f_path over 84 design/condition/corner combinations: 0.538–0.868
- ρ = 0.793–1.341; K = 1.56·ρ = 1.24–2.09; 20-year margin 4.1–7.0 % (κ = 1.56), 2.6–9.0 % (κ ∈ [1, 2])
- run 3 (one condition): ρ = 0.850–1.194; unconditional envelope: K 0.474–4.222, 1.6–14.1 %
- Slow corner only: f_RO 0.605–0.884, f_path 0.538–0.843, ρ 0.816–1.341
- Fast corner only: f_RO 0.598–0.878, f_path 0.578–0.868, ρ 0.793–1.293

### ρ by oscillator chain style (all corners, dense placements)
| chain style | f_RO | ρ, all design runs | ρ, design runs that met timing | K = 1.56·ρ (all) | 20-year margin, κ = 1.56 (all) |
|---|---|---|---|---|---|
| all chain styles | 0.598–0.884 | 0.793–1.341 | 0.793–1.337 | 1.24–2.09 | 4.1–7.0 % |
| two stages per LUT6_2 (Coutet Fig. 111 packing) | 0.767–0.811 | 0.911–1.251 | 0.911–1.246 | 1.42–1.95 | 4.7–6.5 % |
| LUT1 (router picks the pin) | 0.608–0.765 | 0.799–1.200 | 0.799–1.196 | 1.25–1.87 | 4.2–6.2 % |
| LUT6 on A6 | 0.598–0.779 | 0.793–1.215 | 0.793–1.211 | 1.24–1.90 | 4.1–6.3 % |
| LUT6 on A1 | 0.844–0.884 | 0.978–1.341 | 0.978–1.337 | 1.53–2.09 | 5.1–7.0 % |

Design runs with negative WNS after pass 2 (11 design/condition pairs; their paths are still valid static timing, but of a design that did not close): aes period_tight, aes place_timing, sha256 base, sha256 density_85, sha256 flatten_full, sha256 grade_ind, sha256 period_tight, sha256 place_spread, sha256 place_timing, sha256 route_explore, sha256 synth_perf.
f_path over the 62 runs that met timing: 0.542–0.868.

Conditions that reproduce the base run exactly (same period, WNS and f_path), i.e. the setting did not change the implementation of that design: aes grade_ind, picorv32 flatten_full, picorv32 grade_ind, picorv32 route_explore, picorv32 synth_perf, sha256 grade_ind, sha256 synth_perf.

Per design (all conditions, both corners): aes 0.769–0.868 (median 0.836); picorv32 0.727–0.818 (median 0.766); sha256 0.538–0.634 (median 0.578).
