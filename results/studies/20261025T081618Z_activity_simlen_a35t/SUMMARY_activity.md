# Run 6: switching activity and LUT arc classes (20261025T081618Z_activity_simlen_a35t)

SAIF aes.len100: 10283 nets, simulated 100.0 us, path-net rows matched 986/986
SAIF aes.len200: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF aes.len400: 10283 nets, simulated 400.0 us, path-net rows matched 986/986
SAIF aes.len50: 10283 nets, simulated 50.0 us, path-net rows matched 986/986
SAIF aes.len800: 10283 nets, simulated 800.0 us, path-net rows matched 986/986
SAIF picorv32.len100: 2650 nets, simulated 100.0 us, path-net rows matched 578/578
SAIF picorv32.len200: 2650 nets, simulated 200.0 us, path-net rows matched 578/578
SAIF picorv32.len400: 2650 nets, simulated 400.0 us, path-net rows matched 578/578
SAIF picorv32.len50: 2650 nets, simulated 50.0 us, path-net rows matched 578/578
SAIF picorv32.len800: 2650 nets, simulated 800.0 us, path-net rows matched 578/578
SAIF sha256.len100: 6840 nets, simulated 100.0 us, path-net rows matched 1066/1066
SAIF sha256.len200: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066
SAIF sha256.len400: 6840 nets, simulated 400.0 us, path-net rows matched 1066/1066
SAIF sha256.len50: 6840 nets, simulated 50.0 us, path-net rows matched 1066/1066
SAIF sha256.len800: 6840 nets, simulated 800.0 us, path-net rows matched 1066/1066

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| aes.len100 | 986 | True | 0.223 | 0.183 | 0.000 | 10.08 | 32.26 | 0.100 | 0.319 |
| aes.len200 | 986 | True | 0.223 | 0.183 | 0.000 | 10.08 | 32.38 | 0.100 | 0.320 |
| aes.len400 | 986 | True | 0.223 | 0.183 | 0.000 | 10.08 | 32.59 | 0.100 | 0.323 |
| aes.len50 | 986 | True | 0.233 | 0.183 | 0.000 | 10.00 | 32.12 | 0.099 | 0.318 |
| aes.len800 | 986 | True | 0.223 | 0.183 | 0.000 | 10.09 | 32.70 | 0.100 | 0.324 |
| picorv32.len100 | 578 | True | 0.356 | 0.424 | 0.000 | 13.70 | 102.82 | 0.092 | 0.688 |
| picorv32.len200 | 578 | True | 0.356 | 0.436 | 0.000 | 13.72 | 102.96 | 0.092 | 0.689 |
| picorv32.len400 | 578 | True | 0.356 | 0.434 | 0.000 | 13.73 | 103.01 | 0.092 | 0.689 |
| picorv32.len50 | 578 | True | 0.356 | 0.438 | 0.000 | 13.66 | 102.54 | 0.091 | 0.686 |
| picorv32.len800 | 578 | True | 0.356 | 0.438 | 0.000 | 13.73 | 103.05 | 0.092 | 0.690 |
| sha256.len100 | 1066 | True | 0.038 | 0.962 | 0.000 | 32.61 | 45.23 | 0.395 | 0.549 |
| sha256.len200 | 1066 | True | 0.038 | 0.962 | 0.000 | 32.39 | 45.27 | 0.393 | 0.549 |
| sha256.len400 | 1066 | True | 0.038 | 0.962 | 0.000 | 32.25 | 45.28 | 0.391 | 0.549 |
| sha256.len50 | 1066 | True | 0.038 | 0.962 | 0.000 | 32.36 | 45.22 | 0.392 | 0.548 |
| sha256.len800 | 1066 | True | 0.038 | 0.962 | 0.000 | 32.34 | 45.35 | 0.392 | 0.550 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| aes.len100 | 10283 | 0.071 |
| aes.len200 | 10283 | 0.070 |
| aes.len400 | 10283 | 0.069 |
| aes.len50 | 10283 | 0.073 |
| aes.len800 | 10283 | 0.070 |
| picorv32.len100 | 2650 | 0.488 |
| picorv32.len200 | 2650 | 0.484 |
| picorv32.len400 | 2650 | 0.482 |
| picorv32.len50 | 2650 | 0.490 |
| picorv32.len800 | 2650 | 0.479 |
| sha256.len100 | 6840 | 0.166 |
| sha256.len200 | 6840 | 0.166 |
| sha256.len400 | 6840 | 0.166 |
| sha256.len50 | 6840 | 0.166 |
| sha256.len800 | 6840 | 0.166 |

## Q4 LUT arc classes on the K worst paths

| design | arcs | ~0.30 ns share | 0.14-0.25 share | ~0.124 share | slow arcs on fractured site | fast arcs on fractured site | pins (slow) | pins (fast) | edge-dependent groups / groups |
|---|---|---|---|---|---|---|---|---|---|
| aes.len100 | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.len200 | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.len400 | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.len50 | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.len800 | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| picorv32.len100 | 469 | 0.394 | 0.188 | 0.418 | 0.303 | 0.173 | I0 I1 I2 I3 I4 | I0 I1 I2 I3 I4 I5 | 1/21 |
| picorv32.len200 | 469 | 0.394 | 0.188 | 0.418 | 0.303 | 0.173 | I0 I1 I2 I3 I4 | I0 I1 I2 I3 I4 I5 | 1/21 |
| picorv32.len400 | 469 | 0.394 | 0.188 | 0.418 | 0.303 | 0.173 | I0 I1 I2 I3 I4 | I0 I1 I2 I3 I4 I5 | 1/21 |
| picorv32.len50 | 469 | 0.394 | 0.188 | 0.418 | 0.303 | 0.173 | I0 I1 I2 I3 I4 | I0 I1 I2 I3 I4 I5 | 1/21 |
| picorv32.len800 | 469 | 0.394 | 0.188 | 0.418 | 0.303 | 0.173 | I0 I1 I2 I3 I4 | I0 I1 I2 I3 I4 I5 | 1/21 |
| sha256.len100 | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.len200 | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.len400 | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.len50 | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.len800 | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |

Reading: if 'slow arcs on fractured site' is near 1 and 'fast arcs on fractured site' near 0, the
~0.30 ns class is the fractured-LUT6 booking of Vivado, not a pin effect; 'edge-dependent groups' = 0
means the LUT arc delay does not depend on the transition edge (equal-edge assumption of kappa).

## Q4b LUT arcs by physical input (K worst paths)

Median arc delay in ns (arcs) per physical LUT input; '?' = physical pin not recorded.

| design | BEL | A1 | A2 | A3 | A4 | A5 | A6 | ? |
|---|---|---|---|---|---|---|---|---|
| aes.len100 | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.len100 | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.len200 | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.len200 | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.len400 | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.len400 | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.len50 | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.len50 | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.len800 | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.len800 | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| picorv32.len100 | 6LUT | 0.124 (6) | 0.299 (8) | 0.295 (64) | 0.124 (78) | 0.330 (104) | 0.124 (93) | - |
| picorv32.len100 | 5LUT | - | 0.152 (59) | - | 0.150 (29) | 0.328 (28) | - | - |
| picorv32.len200 | 6LUT | 0.124 (6) | 0.299 (8) | 0.295 (64) | 0.124 (78) | 0.330 (104) | 0.124 (93) | - |
| picorv32.len200 | 5LUT | - | 0.152 (59) | - | 0.150 (29) | 0.328 (28) | - | - |
| picorv32.len400 | 6LUT | 0.124 (6) | 0.299 (8) | 0.295 (64) | 0.124 (78) | 0.330 (104) | 0.124 (93) | - |
| picorv32.len400 | 5LUT | - | 0.152 (59) | - | 0.150 (29) | 0.328 (28) | - | - |
| picorv32.len50 | 6LUT | 0.124 (6) | 0.299 (8) | 0.295 (64) | 0.124 (78) | 0.330 (104) | 0.124 (93) | - |
| picorv32.len50 | 5LUT | - | 0.152 (59) | - | 0.150 (29) | 0.328 (28) | - | - |
| picorv32.len800 | 6LUT | 0.124 (6) | 0.299 (8) | 0.295 (64) | 0.124 (78) | 0.330 (104) | 0.124 (93) | - |
| picorv32.len800 | 5LUT | - | 0.152 (59) | - | 0.150 (29) | 0.328 (28) | - | - |
| sha256.len100 | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.len100 | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.len200 | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.len200 | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.len400 | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.len400 | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.len50 | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.len50 | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.len800 | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.len800 | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |

