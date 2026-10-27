<!-- study: 20261025T105903Z_activity_act6_zu3eg | code 56f2c25 | manifest sha256 3201e2e9fc00 | status complete | analysis code 56f2c25 -->
# Aged static timing of the reported paths (20261025T105903Z_activity_act6_zu3eg)

kappa 1.56, r 0.57, g 7s 0.0334 / UltraScale+ 0.0123, f_RO 7s 0.3 / UltraScale+ 0.45, dynamic weight 0.1 (Xilinx WP224).

| design | part | period ns | paths | WNS fresh | aged WNS, all static | aged WNS, activity | margin static | margin activity | ageing removed by activity | worst path changes (static / activity) | static share of path nets |
|---|---|---|---|---|---|---|---|---|---|---|---|
| blake2s.constant | xczu3eg-sbva484-1-i | 8.040 | 100 | 0.897 | 0.775 | 0.867 | 1.52 % | 0.37 % | 75 % | no / no | 0.15 |
| blake2s.idle | xczu3eg-sbva484-1-i | 8.040 | 100 | 0.897 | 0.775 | 0.775 | 1.52 % | 1.52 % | 0 % | no / no | 1.00 |
| blake2s.random | xczu3eg-sbva484-1-i | 8.040 | 100 | 0.897 | 0.775 | 0.885 | 1.52 % | 0.15 % | 90 % | no / no | 0.00 |
| chacha.constant | xczu3eg-sbva484-1-i | 6.805 | 100 | 0.801 | 0.697 | 0.791 | 1.53 % | 0.15 % | 90 % | no / no | 0.00 |
| chacha.idle | xczu3eg-sbva484-1-i | 6.805 | 100 | 0.801 | 0.697 | 0.697 | 1.53 % | 1.53 % | 0 % | no / no | 1.00 |
| chacha.random | xczu3eg-sbva484-1-i | 6.805 | 100 | 0.801 | 0.697 | 0.791 | 1.53 % | 0.15 % | 90 % | no / no | 0.00 |
| sha512.constant | xczu3eg-sbva484-1-i | 7.343 | 100 | 0.817 | 0.703 | 0.806 | 1.55 % | 0.16 % | 90 % | no / no | 0.00 |
| sha512.idle | xczu3eg-sbva484-1-i | 7.343 | 100 | 0.817 | 0.703 | 0.703 | 1.55 % | 1.55 % | 0 % | no / no | 1.00 |
| sha512.random | xczu3eg-sbva484-1-i | 7.343 | 100 | 0.817 | 0.703 | 0.806 | 1.55 % | 0.16 % | 90 % | no / no | 0.00 |

margin = (WNS - aged WNS) / period: the clock-period increase that keeps these paths timed after
20 years at 100 degC and the maximum supply; compare with the flat kappa*g (7 series 5.21 %, UltraScale+ 1.93 %).

## Dynamic-stress weight models (study S2)

static: every element 1; wp224: 0.1 for non-static nets (Xilinx WP224, 90 nm); sobas: 1/3 (Sobas 2023 p.156, 16 nm);
naouss_worst / naouss_mean: Naouss et al. 2026 Eq. 14 (65 nm, 1.8 V, 3000 h) as a continuous function of the
net's static probability, worst edge / mean of the edges, normalised to the larger static value. Out-of-node
models are a sensitivity, not a calibration.

| design | part | static | wp224 | sobas | naouss_worst | naouss_mean |
|---|---|---|---|---|---|---|
| blake2s.constant | xczu3eg-sbva484-1-i | 1.52 % | 0.37 % | 0.67 % | 1.09 % | 1.35 % |
| blake2s.idle | xczu3eg-sbva484-1-i | 1.52 % | 1.52 % | 1.52 % | 1.52 % | 1.52 % |
| blake2s.random | xczu3eg-sbva484-1-i | 1.52 % | 0.15 % | 0.51 % | 0.74 % | 1.36 % |
| chacha.constant | xczu3eg-sbva484-1-i | 1.53 % | 0.15 % | 0.51 % | 1.16 % | 1.37 % |
| chacha.idle | xczu3eg-sbva484-1-i | 1.53 % | 1.53 % | 1.53 % | 1.49 % | 1.47 % |
| chacha.random | xczu3eg-sbva484-1-i | 1.53 % | 0.15 % | 0.51 % | 1.07 % | 1.37 % |
| sha512.constant | xczu3eg-sbva484-1-i | 1.55 % | 0.16 % | 0.52 % | 0.85 % | 1.35 % |
| sha512.idle | xczu3eg-sbva484-1-i | 1.55 % | 1.55 % | 1.55 % | 1.53 % | 1.53 % |
| sha512.random | xczu3eg-sbva484-1-i | 1.55 % | 0.16 % | 0.52 % | 0.58 % | 1.38 % |
