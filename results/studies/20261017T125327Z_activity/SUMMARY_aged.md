<!-- study: 20261017T125327Z_activity | code 5fb431e | manifest sha256 8282bfff0f1c | status complete | analysis code 3bf1882 -->
# Aged static timing of the reported paths (results_run6)

kappa 1.56, r 0.57, g 7s 0.0334 / UltraScale+ 0.0123, f_RO 7s 0.3 / UltraScale+ 0.45, dynamic weight 0.1 (Xilinx WP224).

| design | part | period ns | paths | WNS fresh | aged WNS, all static | aged WNS, activity | margin static | margin activity | ageing removed by activity | worst path changes (static / activity) | static share of path nets |
|---|---|---|---|---|---|---|---|---|---|---|---|
| aes | xc7a35tcpg236-1 | 9.896 | 100 | 0.347 | -0.063 | 0.231 | 4.15 % | 1.17 % | 72 % | no / yes | 0.22 |
| picorv32 | xc7a35tcpg236-1 | 6.692 | 100 | 0.790 | 0.513 | 0.605 | 4.14 % | 2.76 % | 33 % | no / no | 0.36 |
| sha256 | xc7a35tcpg236-1 | 12.127 | 100 | -0.166 | -0.750 | -0.224 | 4.82 % | 0.48 % | 90 % | no / no | 0.04 |

margin = (WNS - aged WNS) / period: the clock-period increase that keeps these paths timed after
20 years at 100 degC and the maximum supply; compare with the flat kappa*g (7 series 5.21 %, UltraScale+ 1.93 %).
