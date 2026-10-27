<!-- study: 20261025T132459Z_activity_mit_a35t | code 56f2c25 | manifest sha256 87d8dda1b947 | status complete | analysis code 56f2c25 -->
# Aged static timing of the reported paths (20261025T132459Z_activity_mit_a35t)

kappa 1.56, r 0.57, g 7s 0.0334 / UltraScale+ 0.0123, f_RO 7s 0.3 / UltraScale+ 0.45, dynamic weight 0.1 (Xilinx WP224).

| design | part | period ns | paths | WNS fresh | aged WNS, all static | aged WNS, activity | margin static | margin activity | ageing removed by activity | worst path changes (static / activity) | static share of path nets |
|---|---|---|---|---|---|---|---|---|---|---|---|
| aes.idle | xc7a35tcpg236-1 | 9.896 | 100 | 0.347 | -0.063 | -0.063 | 4.15 % | 4.15 % | 0 % | no / no | 1.00 |
| aes.idle_toggle | xc7a35tcpg236-1 | 9.896 | 100 | 0.347 | -0.063 | -0.063 | 4.15 % | 4.15 % | 0 % | no / no | 0.99 |
| aes.keep1024 | xc7a35tcpg236-1 | 9.896 | 100 | 0.347 | -0.063 | 0.022 | 4.15 % | 3.29 % | 21 % | no / yes | 0.82 |
| aes.keep64 | xc7a35tcpg236-1 | 9.896 | 100 | 0.347 | -0.063 | 0.191 | 4.15 % | 1.58 % | 62 % | no / yes | 0.32 |
| aes.random | xc7a35tcpg236-1 | 9.896 | 100 | 0.347 | -0.063 | 0.231 | 4.15 % | 1.17 % | 72 % | no / yes | 0.22 |
| sha256.idle | xc7a35tcpg236-1 | 12.127 | 100 | -0.166 | -0.750 | -0.750 | 4.82 % | 4.82 % | 0 % | no / no | 1.00 |
| sha256.idle_toggle | xc7a35tcpg236-1 | 12.127 | 100 | -0.166 | -0.750 | -0.750 | 4.82 % | 4.82 % | 0 % | no / no | 1.00 |
| sha256.keep1024 | xc7a35tcpg236-1 | 12.127 | 100 | -0.166 | -0.750 | -0.241 | 4.82 % | 0.62 % | 87 % | no / no | 0.14 |
| sha256.keep64 | xc7a35tcpg236-1 | 12.127 | 100 | -0.166 | -0.750 | -0.224 | 4.82 % | 0.48 % | 90 % | no / no | 0.04 |
| sha256.random | xc7a35tcpg236-1 | 12.127 | 100 | -0.166 | -0.750 | -0.224 | 4.82 % | 0.48 % | 90 % | no / no | 0.04 |

margin = (WNS - aged WNS) / period: the clock-period increase that keeps these paths timed after
20 years at 100 degC and the maximum supply; compare with the flat kappa*g (7 series 5.21 %, UltraScale+ 1.93 %).

## Dynamic-stress weight models (study S2)

static: every element 1; wp224: 0.1 for non-static nets (Xilinx WP224, 90 nm); sobas: 1/3 (Sobas 2023 p.156, 16 nm);
naouss_worst / naouss_mean: Naouss et al. 2026 Eq. 14 (65 nm, 1.8 V, 3000 h) as a continuous function of the
net's static probability, worst edge / mean of the edges, normalised to the larger static value. Out-of-node
models are a sensitivity, not a calibration.

| design | part | static | wp224 | sobas | naouss_worst | naouss_mean |
|---|---|---|---|---|---|---|
| aes.idle | xc7a35tcpg236-1 | 4.15 % | 4.15 % | 4.15 % | 4.15 % | 4.15 % |
| aes.idle_toggle | xc7a35tcpg236-1 | 4.15 % | 4.15 % | 4.15 % | 4.15 % | 4.15 % |
| aes.keep1024 | xc7a35tcpg236-1 | 4.15 % | 3.29 % | 3.48 % | 3.25 % | 3.79 % |
| aes.keep64 | xc7a35tcpg236-1 | 4.15 % | 1.58 % | 2.16 % | 2.86 % | 3.78 % |
| aes.random | xc7a35tcpg236-1 | 4.15 % | 1.17 % | 1.86 % | 2.69 % | 3.79 % |
| sha256.idle | xc7a35tcpg236-1 | 4.82 % | 4.82 % | 4.82 % | 4.71 % | 4.68 % |
| sha256.idle_toggle | xc7a35tcpg236-1 | 4.82 % | 4.82 % | 4.82 % | 4.71 % | 4.68 % |
| sha256.keep1024 | xc7a35tcpg236-1 | 4.82 % | 0.62 % | 1.70 % | 1.64 % | 4.19 % |
| sha256.keep64 | xc7a35tcpg236-1 | 4.82 % | 0.48 % | 1.61 % | 1.72 % | 4.24 % |
| sha256.random | xc7a35tcpg236-1 | 4.82 % | 0.48 % | 1.61 % | 1.73 % | 4.25 % |
