# Run 6: switching activity and LUT arc classes (20261025T184856Z_activity_kpaths_zu3eg)

SAIF aes.random: 10284 nets, simulated 200.0 us, path-net rows matched 9540/9540
SAIF picorv32.random: 2646 nets, simulated 200.0 us, path-net rows matched 2889/3167
SAIF sha256.random: 6831 nets, simulated 200.0 us, path-net rows matched 3879/3879

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| aes.random | 9540 | True | 0.193 | 0.163 | 0.000 | 23.04 | 49.97 | 0.150 | 0.325 |
| picorv32.random | 2889 | True | 0.394 | 0.312 | 0.000 | 25.65 | 396.27 | 0.079 | 1.228 |
| sha256.random | 3879 | True | 0.535 | 0.461 | 0.000 | 2.71 | 87.97 | 0.017 | 0.549 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| aes.random | 10284 | 0.070 |
| picorv32.random | 2646 | 0.482 |
| sha256.random | 6831 | 0.167 |

## Q4 LUT arc classes on the K worst paths

| design | arcs | ~0.30 ns share | 0.14-0.25 share | ~0.124 share | slow arcs on fractured site | fast arcs on fractured site | pins (slow) | pins (fast) | edge-dependent groups / groups |
|---|---|---|---|---|---|---|---|---|---|

Reading: if 'slow arcs on fractured site' is near 1 and 'fast arcs on fractured site' near 0, the
~0.30 ns class is the fractured-LUT6 booking of Vivado, not a pin effect; 'edge-dependent groups' = 0
means the LUT arc delay does not depend on the transition edge (equal-edge assumption of kappa).

## Q4b LUT arcs by physical input (K worst paths)

Median arc delay in ns (arcs) per physical LUT input; '?' = physical pin not recorded.

| design | BEL | A1 | A2 | A3 | A4 | A5 | A6 | ? |
|---|---|---|---|---|---|---|---|---|
| aes.random | 6LUT | 0.178 (1768) | 0.149 (1128) | 0.116 (1099) | 0.098 (1394) | 0.063 (2265) | 0.039 (499) | - |
| aes.random | 5LUT | 0.193 (87) | 0.164 (78) | 0.136 (74) | 0.120 (60) | 0.082 (88) | - | - |
| picorv32.random | 6LUT | 0.178 (335) | 0.148 (254) | 0.116 (194) | 0.100 (226) | 0.063 (169) | 0.038 (199) | - |
| picorv32.random | 5LUT | 0.200 (55) | 0.176 (143) | 0.142 (24) | 0.126 (48) | 0.083 (5) | - | - |
| sha256.random | 6LUT | 0.177 (1002) | 0.148 (573) | 0.114 (69) | 0.100 (129) | 0.064 (142) | 0.039 (118) | - |
| sha256.random | 5LUT | 0.200 (145) | 0.176 (25) | 0.139 (100) | 0.126 (9) | 0.091 (17) | - | - |

