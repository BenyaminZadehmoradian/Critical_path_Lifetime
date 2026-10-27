<!-- study: 20261022T120331Z_activity_wl_zu3eg | code db668ca | manifest sha256 223457fe2e72 | status complete | analysis code 56f2c25 -->
# Aged static timing of the reported paths (20261022T120331Z_activity_wl_zu3eg)

kappa 1.56, r 0.57, g 7s 0.0334 / UltraScale+ 0.0123, f_RO 7s 0.3 / UltraScale+ 0.45, dynamic weight 0.1 (Xilinx WP224).

| design | part | period ns | paths | WNS fresh | aged WNS, all static | aged WNS, activity | margin static | margin activity | ageing removed by activity | worst path changes (static / activity) | static share of path nets |
|---|---|---|---|---|---|---|---|---|---|---|---|
| aes.constant | xczu3eg-sbva484-1-i | 6.495 | 100 | 1.496 | 1.416 | 1.468 | 1.23 % | 0.43 % | 65 % | no / no | 0.19 |
| aes.idle | xczu3eg-sbva484-1-i | 6.495 | 100 | 1.496 | 1.416 | 1.416 | 1.23 % | 1.23 % | 0 % | no / no | 1.00 |
| aes.random | xczu3eg-sbva484-1-i | 6.495 | 100 | 1.496 | 1.416 | 1.478 | 1.23 % | 0.27 % | 78 % | no / no | 0.22 |
| picorv32.constant | xczu3eg-sbva484-1-i | 3.099 | 100 | 0.770 | 0.734 | 0.763 | 1.17 % | 0.23 % | 81 % | no / no | 0.26 |
| picorv32.idle | xczu3eg-sbva484-1-i | 3.099 | 100 | 0.770 | 0.734 | 0.751 | 1.17 % | 0.60 % | 49 % | no / no | 0.49 |
| picorv32.random | xczu3eg-sbva484-1-i | 3.099 | 100 | 0.770 | 0.734 | 0.763 | 1.17 % | 0.23 % | 81 % | no / no | 0.21 |
| sha256.constant | xczu3eg-sbva484-1-i | 6.242 | 100 | 0.508 | 0.409 | 0.498 | 1.59 % | 0.16 % | 90 % | no / no | 0.07 |
| sha256.idle | xczu3eg-sbva484-1-i | 6.242 | 100 | 0.508 | 0.409 | 0.409 | 1.59 % | 1.59 % | 0 % | no / no | 1.00 |
| sha256.random | xczu3eg-sbva484-1-i | 6.242 | 100 | 0.508 | 0.409 | 0.498 | 1.59 % | 0.16 % | 90 % | no / no | 0.07 |

margin = (WNS - aged WNS) / period: the clock-period increase that keeps these paths timed after
20 years at 100 degC and the maximum supply; compare with the flat kappa*g (7 series 5.21 %, UltraScale+ 1.93 %).

## Dynamic-stress weight models (study S2)

static: every element 1; wp224: 0.1 for non-static nets (Xilinx WP224, 90 nm); sobas: 1/3 (Sobas 2023 p.156, 16 nm);
naouss_worst / naouss_mean: Naouss et al. 2026 Eq. 14 (65 nm, 1.8 V, 3000 h) as a continuous function of the
net's static probability, worst edge / mean of the edges, normalised to the larger static value. Out-of-node
models are a sensitivity, not a calibration.

| design | part | static | wp224 | sobas | naouss_worst | naouss_mean |
|---|---|---|---|---|---|---|
| aes.constant | xczu3eg-sbva484-1-i | 1.23 % | 0.43 % | 0.64 % | 0.78 % | 1.09 % |
| aes.idle | xczu3eg-sbva484-1-i | 1.23 % | 1.23 % | 1.23 % | 1.15 % | 1.13 % |
| aes.random | xczu3eg-sbva484-1-i | 1.23 % | 0.27 % | 0.52 % | 0.86 % | 1.08 % |
| picorv32.constant | xczu3eg-sbva484-1-i | 1.17 % | 0.23 % | 0.47 % | 0.62 % | 1.06 % |
| picorv32.idle | xczu3eg-sbva484-1-i | 1.17 % | 0.60 % | 0.75 % | 0.81 % | 1.07 % |
| picorv32.random | xczu3eg-sbva484-1-i | 1.17 % | 0.23 % | 0.47 % | 0.61 % | 1.06 % |
| sha256.constant | xczu3eg-sbva484-1-i | 1.59 % | 0.16 % | 0.53 % | 0.87 % | 1.40 % |
| sha256.idle | xczu3eg-sbva484-1-i | 1.59 % | 1.59 % | 1.59 % | 1.58 % | 1.57 % |
| sha256.random | xczu3eg-sbva484-1-i | 1.59 % | 0.16 % | 0.53 % | 0.54 % | 1.39 % |
