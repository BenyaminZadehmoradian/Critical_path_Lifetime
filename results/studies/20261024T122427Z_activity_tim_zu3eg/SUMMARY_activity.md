# Run 6: switching activity and LUT arc classes (20261024T122427Z_activity_tim_zu3eg)

SAIF aes.func: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF aes.timing: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF picorv32.func: 2646 nets, simulated 200.0 us, path-net rows matched 506/507
SAIF picorv32.timing: 3378 nets, simulated 200.0 us, path-net rows matched 507/507
SAIF sha256.func: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120
SAIF sha256.timing: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| aes.func | 940 | True | 0.217 | 0.133 | 0.000 | 16.64 | 49.30 | 0.108 | 0.320 |
| aes.timing | 940 | True | 0.137 | 0.133 | 0.000 | 43.96 | 317.42 | 0.286 | 2.062 |
| picorv32.func | 506 | True | 0.208 | 0.617 | 0.000 | 148.62 | 229.69 | 0.461 | 0.712 |
| picorv32.timing | 507 | True | 0.207 | 0.471 | 0.000 | 133.36 | 222.29 | 0.413 | 0.689 |
| sha256.func | 1120 | True | 0.066 | 0.934 | 0.000 | 62.13 | 87.97 | 0.388 | 0.549 |
| sha256.timing | 1120 | True | 0.066 | 0.934 | 0.000 | 415.52 | 9390.67 | 2.594 | 58.617 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| aes.func | 10284 | 0.070 |
| aes.timing | 10284 | 0.070 |
| picorv32.func | 2646 | 0.482 |
| picorv32.timing | 3378 | 0.410 |
| sha256.func | 6831 | 0.167 |
| sha256.timing | 6831 | 0.167 |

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
| aes.func | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.func | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.timing | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.timing | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| picorv32.func | 6LUT | 0.182 (89) | 0.149 (13) | 0.116 (47) | 0.098 (44) | 0.063 (19) | 0.038 (104) | - |
| picorv32.func | 5LUT | 0.200 (40) | 0.176 (5) | 0.142 (5) | - | - | - | - |
| picorv32.timing | 6LUT | 0.182 (89) | 0.149 (13) | 0.116 (47) | 0.098 (44) | 0.063 (19) | 0.038 (104) | - |
| picorv32.timing | 5LUT | 0.200 (40) | 0.176 (5) | 0.142 (5) | - | - | - | - |
| sha256.func | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.func | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.timing | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.timing | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |

