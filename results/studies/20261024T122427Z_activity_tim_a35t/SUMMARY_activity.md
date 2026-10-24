# Run 6: switching activity and LUT arc classes (20261024T122427Z_activity_tim_a35t)

SAIF aes.func: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF aes.timing: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF picorv32.func: 2650 nets, simulated 200.0 us, path-net rows matched 578/578
SAIF picorv32.timing: 3450 nets, simulated 200.0 us, path-net rows matched 578/578
SAIF sha256.func: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066
SAIF sha256.timing: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| aes.func | 986 | True | 0.223 | 0.183 | 0.000 | 10.08 | 32.38 | 0.100 | 0.320 |
| aes.timing | 986 | True | 0.223 | 0.183 | 0.000 | 30.04 | 174.58 | 0.297 | 1.728 |
| picorv32.func | 578 | True | 0.356 | 0.436 | 0.000 | 13.72 | 102.96 | 0.092 | 0.689 |
| picorv32.timing | 578 | True | 0.356 | 0.419 | 0.000 | 20.61 | 102.96 | 0.138 | 0.689 |
| sha256.func | 1066 | True | 0.038 | 0.962 | 0.000 | 31.99 | 44.70 | 0.393 | 0.549 |
| sha256.timing | 1066 | True | 0.038 | 0.962 | 0.000 | 370.28 | 7042.51 | 4.552 | 86.574 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| aes.func | 10283 | 0.070 |
| aes.timing | 10283 | 0.069 |
| picorv32.func | 2650 | 0.484 |
| picorv32.timing | 3450 | 0.417 |
| sha256.func | 6840 | 0.166 |
| sha256.timing | 6840 | 0.166 |

## Q4 LUT arc classes on the K worst paths

| design | arcs | ~0.30 ns share | 0.14-0.25 share | ~0.124 share | slow arcs on fractured site | fast arcs on fractured site | pins (slow) | pins (fast) | edge-dependent groups / groups |
|---|---|---|---|---|---|---|---|---|---|
| aes.func | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.timing | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| picorv32.func | 469 | 0.394 | 0.188 | 0.418 | 0.303 | 0.173 | I0 I1 I2 I3 I4 | I0 I1 I2 I3 I4 I5 | 1/21 |
| picorv32.timing | 469 | 0.394 | 0.188 | 0.418 | 0.303 | 0.173 | I0 I1 I2 I3 I4 | I0 I1 I2 I3 I4 I5 | 1/21 |
| sha256.func | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.timing | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |

Reading: if 'slow arcs on fractured site' is near 1 and 'fast arcs on fractured site' near 0, the
~0.30 ns class is the fractured-LUT6 booking of Vivado, not a pin effect; 'edge-dependent groups' = 0
means the LUT arc delay does not depend on the transition edge (equal-edge assumption of kappa).

## Q4b LUT arcs by physical input (K worst paths)

Median arc delay in ns (arcs) per physical LUT input; '?' = physical pin not recorded.

| design | BEL | A1 | A2 | A3 | A4 | A5 | A6 | ? |
|---|---|---|---|---|---|---|---|---|
| aes.func | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.func | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.timing | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.timing | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| picorv32.func | 6LUT | 0.124 (6) | 0.299 (8) | 0.295 (64) | 0.124 (78) | 0.330 (104) | 0.124 (93) | - |
| picorv32.func | 5LUT | - | 0.152 (59) | - | 0.150 (29) | 0.328 (28) | - | - |
| picorv32.timing | 6LUT | 0.124 (6) | 0.299 (8) | 0.295 (64) | 0.124 (78) | 0.330 (104) | 0.124 (93) | - |
| picorv32.timing | 5LUT | - | 0.152 (59) | - | 0.150 (29) | 0.328 (28) | - | - |
| sha256.func | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.func | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.timing | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.timing | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |

