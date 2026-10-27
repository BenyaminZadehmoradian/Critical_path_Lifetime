# Run 6: switching activity and LUT arc classes (20261025T225130Z_activity_clock_a35t)

SAIF aes.random: 10283 nets, simulated 200.0 us, path-net rows matched 992/992
SAIF picorv32.random: 2650 nets, simulated 200.0 us, path-net rows matched 627/627
SAIF sha256.random: 6840 nets, simulated 200.0 us, path-net rows matched 1165/1165

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| aes.random | 992 | True | 0.100 | 0.119 | 0.000 | 15.27 | 33.14 | 0.149 | 0.324 |
| picorv32.random | 627 | True | 0.370 | 0.316 | 0.000 | 8.43 | 104.56 | 0.057 | 0.712 |
| sha256.random | 1165 | True | 0.026 | 0.965 | 0.000 | 33.64 | 45.45 | 0.406 | 0.548 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| aes.random | 10283 | 0.070 |
| picorv32.random | 2650 | 0.484 |
| sha256.random | 6840 | 0.166 |

## Q4 LUT arc classes on the K worst paths

| design | arcs | ~0.30 ns share | 0.14-0.25 share | ~0.124 share | slow arcs on fractured site | fast arcs on fractured site | pins (slow) | pins (fast) | edge-dependent groups / groups |
|---|---|---|---|---|---|---|---|---|---|
| aes.random | 892 | 0.165 | 0.038 | 0.797 | 0.020 | 0.024 | I0 I1 I2 I3 I4 | I0 I1 I2 I3 I4 I5 | 0/16 |
| picorv32.random | 477 | 0.367 | 0.122 | 0.512 | 0.343 | 0.439 | I0 I1 I2 I3 I5 | I0 I1 I2 I3 I4 I5 | 4/23 |
| sha256.random | 613 | 0.440 | 0.075 | 0.485 | 0.059 | 0.118 | I0 I1 I2 I3 I4 I5 | I0 I1 I2 I3 I4 | 0/20 |

Reading: if 'slow arcs on fractured site' is near 1 and 'fast arcs on fractured site' near 0, the
~0.30 ns class is the fractured-LUT6 booking of Vivado, not a pin effect; 'edge-dependent groups' = 0
means the LUT arc delay does not depend on the transition edge (equal-edge assumption of kappa).

## Q4b LUT arcs by physical input (K worst paths)

Median arc delay in ns (arcs) per physical LUT input; '?' = physical pin not recorded.

| design | BEL | A1 | A2 | A3 | A4 | A5 | A6 | ? |
|---|---|---|---|---|---|---|---|---|
| aes.random | 6LUT | 0.299 (150) | 0.124 (67) | 0.124 (99) | 0.124 (43) | 0.124 (143) | 0.124 (339) | - |
| aes.random | 5LUT | 0.152 (15) | - | 0.150 (17) | 0.150 (2) | 0.117 (17) | - | - |
| picorv32.random | 6LUT | 0.355 (63) | - | 0.301 (60) | 0.124 (19) | 0.124 (150) | 0.124 (73) | - |
| picorv32.random | 5LUT | 0.330 (1) | - | 0.334 (1) | 0.149 (58) | 0.117 (52) | - | - |
| sha256.random | 6LUT | 0.124 (12) | 0.124 (32) | 0.124 (16) | 0.124 (131) | 0.124 (159) | 0.295 (204) | - |
| sha256.random | 5LUT | - | - | 0.153 (2) | 0.150 (46) | 0.116 (11) | - | - |

