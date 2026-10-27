# Run 6: switching activity and LUT arc classes (20261025T132459Z_activity_mit_a35t)

SAIF aes.idle: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF aes.idle_toggle: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF aes.keep1024: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF aes.keep64: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF aes.random: 10283 nets, simulated 200.0 us, path-net rows matched 986/986
SAIF sha256.idle: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066
SAIF sha256.idle_toggle: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066
SAIF sha256.keep1024: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066
SAIF sha256.keep64: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066
SAIF sha256.random: 6840 nets, simulated 200.0 us, path-net rows matched 1066/1066

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| aes.idle | 986 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 |
| aes.idle_toggle | 986 | True | 0.987 | 0.013 | 0.000 | 0.00 | 1.71 | 0.000 | 0.017 |
| aes.keep1024 | 986 | True | 0.817 | 0.183 | 0.000 | 1.06 | 3.41 | 0.010 | 0.034 |
| aes.keep64 | 986 | True | 0.325 | 0.183 | 0.000 | 6.58 | 21.18 | 0.065 | 0.210 |
| aes.random | 986 | True | 0.223 | 0.183 | 0.000 | 10.08 | 32.38 | 0.100 | 0.320 |
| sha256.idle | 1066 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 |
| sha256.idle_toggle | 1066 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 |
| sha256.keep1024 | 1066 | True | 0.143 | 0.735 | 0.000 | 3.49 | 4.88 | 0.042 | 0.059 |
| sha256.keep64 | 1066 | True | 0.038 | 0.857 | 0.000 | 21.23 | 29.55 | 0.257 | 0.358 |
| sha256.random | 1066 | True | 0.038 | 0.962 | 0.000 | 32.39 | 45.27 | 0.393 | 0.549 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| aes.idle | 10283 | 1.000 |
| aes.idle_toggle | 10283 | 0.835 |
| aes.keep1024 | 10283 | 0.243 |
| aes.keep64 | 10283 | 0.100 |
| aes.random | 10283 | 0.070 |
| sha256.idle | 6840 | 1.000 |
| sha256.idle_toggle | 6840 | 0.736 |
| sha256.keep1024 | 6840 | 0.325 |
| sha256.keep64 | 6840 | 0.167 |
| sha256.random | 6840 | 0.166 |

## Q4 LUT arc classes on the K worst paths

| design | arcs | ~0.30 ns share | 0.14-0.25 share | ~0.124 share | slow arcs on fractured site | fast arcs on fractured site | pins (slow) | pins (fast) | edge-dependent groups / groups |
|---|---|---|---|---|---|---|---|---|---|
| aes.idle | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.idle_toggle | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.keep1024 | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.keep64 | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| aes.random | 886 | 0.051 | 0.026 | 0.923 | 0.000 | 0.034 | I0 | I0 I1 I2 I3 I4 I5 | 0/12 |
| sha256.idle | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.idle_toggle | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.keep1024 | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.keep64 | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |
| sha256.random | 540 | 0.459 | 0.139 | 0.402 | 0.145 | 0.023 | I0 I1 I2 I3 I5 | I0 I1 I3 I4 | 0/18 |

Reading: if 'slow arcs on fractured site' is near 1 and 'fast arcs on fractured site' near 0, the
~0.30 ns class is the fractured-LUT6 booking of Vivado, not a pin effect; 'edge-dependent groups' = 0
means the LUT arc delay does not depend on the transition edge (equal-edge assumption of kappa).

## Q4b LUT arcs by physical input (K worst paths)

Median arc delay in ns (arcs) per physical LUT input; '?' = physical pin not recorded.

| design | BEL | A1 | A2 | A3 | A4 | A5 | A6 | ? |
|---|---|---|---|---|---|---|---|---|
| aes.idle | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.idle | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.idle_toggle | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.idle_toggle | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.keep1024 | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.keep1024 | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.keep64 | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.keep64 | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| aes.random | 6LUT | 0.124 (182) | 0.124 (71) | 0.124 (54) | 0.124 (52) | 0.124 (205) | 0.124 (277) | - |
| aes.random | 5LUT | 0.152 (10) | - | 0.150 (9) | 0.150 (4) | 0.117 (22) | - | - |
| sha256.idle | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.idle | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.idle_toggle | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.idle_toggle | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.keep1024 | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.keep1024 | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.keep64 | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.keep64 | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |
| sha256.random | 6LUT | 0.124 (20) | 0.124 (42) | 0.124 (41) | 0.306 (51) | 0.306 (118) | 0.124 (169) | - |
| sha256.random | 5LUT | - | 0.150 (40) | 0.152 (35) | 0.332 (10) | 0.299 (14) | - | - |

