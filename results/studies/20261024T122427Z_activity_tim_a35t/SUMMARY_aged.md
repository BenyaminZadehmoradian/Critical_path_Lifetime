<!-- study: 20261024T122427Z_activity_tim_a35t | code f6c35a0 | manifest sha256 a42f9884a539 | status complete | analysis code e6d2833 -->
# Aged static timing of the reported paths (20261024T122427Z_activity_tim_a35t)

kappa 1.56, r 0.57, g 7s 0.0334 / UltraScale+ 0.0123, f_RO 7s 0.3 / UltraScale+ 0.45, dynamic weight 0.1 (Xilinx WP224).

| design | part | period ns | paths | WNS fresh | aged WNS, all static | aged WNS, activity | margin static | margin activity | ageing removed by activity | worst path changes (static / activity) | static share of path nets |
|---|---|---|---|---|---|---|---|---|---|---|---|
| aes.func | xc7a35tcpg236-1 | 9.896 | 100 | 0.347 | -0.063 | 0.231 | 4.15 % | 1.17 % | 72 % | no / yes | 0.22 |
| aes.timing | xc7a35tcpg236-1 | 9.896 | 100 | 0.347 | -0.063 | 0.231 | 4.15 % | 1.17 % | 72 % | no / yes | 0.22 |
| picorv32.func | xc7a35tcpg236-1 | 6.692 | 100 | 0.790 | 0.513 | 0.605 | 4.14 % | 2.76 % | 33 % | no / no | 0.36 |
| picorv32.timing | xc7a35tcpg236-1 | 6.692 | 100 | 0.790 | 0.513 | 0.605 | 4.14 % | 2.76 % | 33 % | no / no | 0.36 |
| sha256.func | xc7a35tcpg236-1 | 12.127 | 100 | -0.166 | -0.750 | -0.224 | 4.82 % | 0.48 % | 90 % | no / no | 0.04 |
| sha256.timing | xc7a35tcpg236-1 | 12.127 | 100 | -0.166 | -0.750 | -0.224 | 4.82 % | 0.48 % | 90 % | no / no | 0.04 |

margin = (WNS - aged WNS) / period: the clock-period increase that keeps these paths timed after
20 years at 100 degC and the maximum supply; compare with the flat kappa*g (7 series 5.21 %, UltraScale+ 1.93 %).
