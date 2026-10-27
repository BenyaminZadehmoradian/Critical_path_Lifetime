<!-- study: 20261025T095925Z_activity_act6_a35t | code 56f2c25 | manifest sha256 1e14e18d3a3d | status complete | analysis code 56f2c25 -->
# Aged static timing of the reported paths (20261025T095925Z_activity_act6_a35t)

kappa 1.56, r 0.57, g 7s 0.0334 / UltraScale+ 0.0123, f_RO 7s 0.3 / UltraScale+ 0.45, dynamic weight 0.1 (Xilinx WP224).

| design | part | period ns | paths | WNS fresh | aged WNS, all static | aged WNS, activity | margin static | margin activity | ageing removed by activity | worst path changes (static / activity) | static share of path nets |
|---|---|---|---|---|---|---|---|---|---|---|---|
| blake2s.constant | xc7a35tcpg236-1 | 16.282 | 100 | -0.214 | -0.989 | -0.346 | 4.76 % | 0.81 % | 83 % | no / no | 0.08 |
| blake2s.idle | xc7a35tcpg236-1 | 16.282 | 100 | -0.214 | -0.989 | -0.989 | 4.76 % | 4.76 % | 0 % | no / no | 1.00 |
| blake2s.random | xc7a35tcpg236-1 | 16.282 | 100 | -0.214 | -0.989 | -0.292 | 4.76 % | 0.48 % | 90 % | no / no | 0.00 |
| chacha.constant | xc7a35tcpg236-1 | 13.605 | 100 | -0.244 | -0.916 | -0.317 | 4.94 % | 0.54 % | 89 % | no / no | 0.02 |
| chacha.idle | xc7a35tcpg236-1 | 13.605 | 100 | -0.244 | -0.916 | -0.916 | 4.94 % | 4.94 % | 0 % | no / no | 1.00 |
| chacha.random | xc7a35tcpg236-1 | 13.605 | 100 | -0.244 | -0.916 | -0.311 | 4.94 % | 0.49 % | 90 % | no / no | 0.00 |
| sha512.constant | xc7a35tcpg236-1 | 13.221 | 100 | -0.477 | -1.138 | -0.543 | 5.00 % | 0.50 % | 90 % | no / no | 0.00 |
| sha512.idle | xc7a35tcpg236-1 | 13.221 | 100 | -0.477 | -1.138 | -1.138 | 5.00 % | 5.00 % | 0 % | no / no | 1.00 |
| sha512.random | xc7a35tcpg236-1 | 13.221 | 100 | -0.477 | -1.138 | -0.543 | 5.00 % | 0.50 % | 90 % | no / no | 0.00 |

margin = (WNS - aged WNS) / period: the clock-period increase that keeps these paths timed after
20 years at 100 degC and the maximum supply; compare with the flat kappa*g (7 series 5.21 %, UltraScale+ 1.93 %).

## Dynamic-stress weight models (study S2)

static: every element 1; wp224: 0.1 for non-static nets (Xilinx WP224, 90 nm); sobas: 1/3 (Sobas 2023 p.156, 16 nm);
naouss_worst / naouss_mean: Naouss et al. 2026 Eq. 14 (65 nm, 1.8 V, 3000 h) as a continuous function of the
net's static probability, worst edge / mean of the edges, normalised to the larger static value. Out-of-node
models are a sensitivity, not a calibration.

| design | part | static | wp224 | sobas | naouss_worst | naouss_mean |
|---|---|---|---|---|---|---|
| blake2s.constant | xc7a35tcpg236-1 | 4.76 % | 0.81 % | 1.83 % | 2.92 % | 4.17 % |
| blake2s.idle | xc7a35tcpg236-1 | 4.76 % | 4.76 % | 4.76 % | 4.76 % | 4.76 % |
| blake2s.random | xc7a35tcpg236-1 | 4.76 % | 0.48 % | 1.59 % | 2.22 % | 4.19 % |
| chacha.constant | xc7a35tcpg236-1 | 4.94 % | 0.54 % | 1.68 % | 3.61 % | 4.24 % |
| chacha.idle | xc7a35tcpg236-1 | 4.94 % | 4.94 % | 4.94 % | 4.77 % | 4.73 % |
| chacha.random | xc7a35tcpg236-1 | 4.94 % | 0.49 % | 1.65 % | 3.37 % | 4.38 % |
| sha512.constant | xc7a35tcpg236-1 | 5.00 % | 0.50 % | 1.67 % | 2.58 % | 4.25 % |
| sha512.idle | xc7a35tcpg236-1 | 5.00 % | 5.00 % | 5.00 % | 4.90 % | 4.87 % |
| sha512.random | xc7a35tcpg236-1 | 5.00 % | 0.50 % | 1.67 % | 1.85 % | 4.42 % |
