# Run 6: switching activity and LUT arc classes (20261022T120331Z_activity_wl_a35t)

SAIF aes.constant: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF aes.idle: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF aes.random: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF picorv32.constant: 2650 nets, simulated 200.0 us, path-net rows matched 578/578
SAIF picorv32.idle: 2650 nets, simulated 200.0 us, path-net rows matched 578/578
SAIF picorv32.random: 2650 nets, simulated 200.0 us, path-net rows matched 578/578
SAIF sha256.constant: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066
SAIF sha256.idle: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066
SAIF sha256.random: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| aes.constant | 986 | True | 0.069 | 0.331 | 0.000 | 18.70 | 52.34 | 0.185 | 0.518 |
| aes.idle | 986 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 |
| aes.random | 986 | True | 0.223 | 0.183 | 0.000 | 10.08 | 32.38 | 0.100 | 0.320 |
| picorv32.constant | 578 | True | 0.400 | 0.379 | 0.000 | 11.59 | 110.10 | 0.078 | 0.737 |
| picorv32.idle | 578 | True | 0.950 | 0.000 | 0.000 | 0.00 | 74.61 | 0.000 | 0.499 |
| picorv32.random | 578 | True | 0.356 | 0.436 | 0.000 | 13.72 | 102.96 | 0.092 | 0.689 |
| sha256.constant | 1066 | True | 0.038 | 0.544 | 0.000 | 31.34 | 46.02 | 0.380 | 0.558 |
| sha256.idle | 1066 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 |
| sha256.random | 1066 | True | 0.038 | 0.962 | 0.000 | 32.39 | 45.27 | 0.393 | 0.549 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| aes.constant | 10283 | 0.544 |
| aes.idle | 10283 | 1.000 |
| aes.random | 10283 | 0.070 |
| picorv32.constant | 2650 | 0.723 |
| picorv32.idle | 2650 | 0.962 |
| picorv32.random | 2650 | 0.484 |
| sha256.constant | 6840 | 0.502 |
| sha256.idle | 6840 | 1.000 |
| sha256.random | 6840 | 0.166 |

## Q4 LUT arc classes on the K worst paths

| design | arcs | ~0.30 ns share | 0.14-0.25 share | ~0.124 share | slow arcs on fractured site | fast arcs on fractured site | pins (slow) | pins (fast) | edge-dependent groups / groups |
|---|---|---|---|---|---|---|---|---|---|
| aes.constant | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.idle | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.random | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| picorv32.constant | 469 | 0.394 | 0.188 | 0.418 | 0.303 | 0.173 | I0 I1 I2 I3 I4 | I0 I1 I2 I3 I4 I5 | 1/21 |
| picorv32.idle | 469 | 0.394 | 0.188 | 0.418 | 0.303 | 0.173 | I0 I1 I2 I3 I4 | I0 I1 I2 I3 I4 I5 | 1/21 |
| picorv32.random | 469 | 0.394 | 0.188 | 0.418 | 0.303 | 0.173 | I0 I1 I2 I3 I4 | I0 I1 I2 I3 I4 I5 | 1/21 |
| sha256.constant | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.idle | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.random | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |

Reading: if 'slow arcs on fractured site' is near 1 and 'fast arcs on fractured site' near 0, the
~0.30 ns class is the fractured-LUT6 booking of Vivado, not a pin effect; 'edge-dependent groups' = 0
means the LUT arc delay does not depend on the transition edge (equal-edge assumption of kappa).

## Q4b LUT arcs by physical input (K worst paths)

Median arc delay in ns (arcs) per physical LUT input; '?' = physical pin not recorded.

| design | BEL | A1 | A2 | A3 | A4 | A5 | A6 | ? |
|---|---|---|---|---|---|---|---|---|
| aes.constant | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.constant | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.idle | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.idle | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.random | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.random | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| picorv32.constant | 6LUT | 0.124 (6) | 0.299 (8) | 0.295 (64) | 0.124 (78) | 0.330 (104) | 0.124 (93) | - |
| picorv32.constant | 5LUT | - | 0.152 (59) | - | 0.150 (29) | 0.328 (28) | - | - |
| picorv32.idle | 6LUT | 0.124 (6) | 0.299 (8) | 0.295 (64) | 0.124 (78) | 0.330 (104) | 0.124 (93) | - |
| picorv32.idle | 5LUT | - | 0.152 (59) | - | 0.150 (29) | 0.328 (28) | - | - |
| picorv32.random | 6LUT | 0.124 (6) | 0.299 (8) | 0.295 (64) | 0.124 (78) | 0.330 (104) | 0.124 (93) | - |
| picorv32.random | 5LUT | - | 0.152 (59) | - | 0.150 (29) | 0.328 (28) | - | - |
| sha256.constant | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.constant | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.idle | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.idle | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.random | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.random | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |

