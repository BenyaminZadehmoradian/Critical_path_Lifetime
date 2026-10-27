# Run 6: switching activity and LUT arc classes (20261025T152603Z_activity_seeds_a35t)

SAIF aes.seed0: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF aes.seed1: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF aes.seed2: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF aes.seed3: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF aes.seed4: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF sha256.seed0: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066
SAIF sha256.seed1: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066
SAIF sha256.seed2: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066
SAIF sha256.seed3: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066
SAIF sha256.seed4: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| aes.seed0 | 986 | True | 0.223 | 0.183 | 0.000 | 10.08 | 32.38 | 0.100 | 0.320 |
| aes.seed1 | 986 | True | 0.223 | 0.183 | 0.000 | 10.08 | 32.74 | 0.100 | 0.324 |
| aes.seed2 | 986 | True | 0.223 | 0.183 | 0.000 | 10.08 | 33.02 | 0.100 | 0.327 |
| aes.seed3 | 986 | True | 0.223 | 0.183 | 0.000 | 10.08 | 33.02 | 0.100 | 0.327 |
| aes.seed4 | 986 | True | 0.223 | 0.183 | 0.000 | 10.08 | 33.02 | 0.100 | 0.327 |
| sha256.seed0 | 1066 | True | 0.038 | 0.962 | 0.000 | 32.39 | 45.27 | 0.393 | 0.549 |
| sha256.seed1 | 1066 | True | 0.038 | 0.962 | 0.000 | 32.29 | 45.28 | 0.392 | 0.549 |
| sha256.seed2 | 1066 | True | 0.038 | 0.962 | 0.000 | 32.23 | 45.27 | 0.391 | 0.549 |
| sha256.seed3 | 1066 | True | 0.038 | 0.962 | 0.000 | 32.38 | 45.29 | 0.393 | 0.549 |
| sha256.seed4 | 1066 | True | 0.038 | 0.962 | 0.000 | 32.27 | 45.27 | 0.391 | 0.549 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| aes.seed0 | 10283 | 0.070 |
| aes.seed1 | 10283 | 0.069 |
| aes.seed2 | 10283 | 0.070 |
| aes.seed3 | 10283 | 0.069 |
| aes.seed4 | 10283 | 0.069 |
| sha256.seed0 | 6840 | 0.166 |
| sha256.seed1 | 6840 | 0.166 |
| sha256.seed2 | 6840 | 0.166 |
| sha256.seed3 | 6840 | 0.166 |
| sha256.seed4 | 6840 | 0.166 |

## Q4 LUT arc classes on the K worst paths

| design | arcs | ~0.30 ns share | 0.14-0.25 share | ~0.124 share | slow arcs on fractured site | fast arcs on fractured site | pins (slow) | pins (fast) | edge-dependent groups / groups |
|---|---|---|---|---|---|---|---|---|---|
| aes.seed0 | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.seed1 | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.seed2 | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.seed3 | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.seed4 | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| sha256.seed0 | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.seed1 | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.seed2 | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.seed3 | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.seed4 | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |

Reading: if 'slow arcs on fractured site' is near 1 and 'fast arcs on fractured site' near 0, the
~0.30 ns class is the fractured-LUT6 booking of Vivado, not a pin effect; 'edge-dependent groups' = 0
means the LUT arc delay does not depend on the transition edge (equal-edge assumption of kappa).

## Q4b LUT arcs by physical input (K worst paths)

Median arc delay in ns (arcs) per physical LUT input; '?' = physical pin not recorded.

| design | BEL | A1 | A2 | A3 | A4 | A5 | A6 | ? |
|---|---|---|---|---|---|---|---|---|
| aes.seed0 | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.seed0 | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.seed1 | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.seed1 | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.seed2 | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.seed2 | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.seed3 | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.seed3 | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.seed4 | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.seed4 | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| sha256.seed0 | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.seed0 | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.seed1 | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.seed1 | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.seed2 | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.seed2 | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.seed3 | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.seed3 | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.seed4 | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.seed4 | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |

