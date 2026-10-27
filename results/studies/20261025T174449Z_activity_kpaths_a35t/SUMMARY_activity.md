# Run 6: switching activity and LUT arc classes (20261025T174449Z_activity_kpaths_a35t)

SAIF aes.random: 10283 nets, simulated 200.0 us, path-net rows matched 9752/9752
SAIF picorv32.random: 2650 nets, simulated 200.0 us, path-net rows matched 3899/4101
SAIF sha256.random: 6840 nets, simulated 200.0 us, path-net rows matched 3839/3839

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| aes.random | 9752 | True | 0.212 | 0.204 | 0.000 | 12.38 | 32.66 | 0.123 | 0.323 |
| picorv32.random | 3899 | True | 0.455 | 0.267 | 0.000 | 9.58 | 183.54 | 0.064 | 1.228 |
| sha256.random | 3839 | True | 0.371 | 0.589 | 0.000 | 1.40 | 45.27 | 0.017 | 0.549 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| aes.random | 10283 | 0.070 |
| picorv32.random | 2650 | 0.484 |
| sha256.random | 6840 | 0.166 |

## Q4 LUT arc classes on the K worst paths

| design | arcs | ~0.30 ns share | 0.14-0.25 share | ~0.124 share | slow arcs on fractured site | fast arcs on fractured site | pins (slow) | pins (fast) | edge-dependent groups / groups |
|---|---|---|---|---|---|---|---|---|---|
| aes.random | 8752 | 0.048 | 0.019 | 0.933 | 0.083 | 0.033 | I0 I1 I2 I3 I4 | I0 I1 I2 I3 I4 I5 | 1/26 |
| picorv32.random | 1814 | 0.317 | 0.160 | 0.523 | 0.202 | 0.316 | I0 I1 I2 I3 I4 I5 | I0 I1 I2 I3 I4 I5 | 12/32 |
| sha256.random | 1952 | 0.264 | 0.205 | 0.531 | 0.280 | 0.488 | I0 I1 I2 I3 I4 I5 | I0 I1 I2 I3 I4 | 0/28 |

Reading: if 'slow arcs on fractured site' is near 1 and 'fast arcs on fractured site' near 0, the
~0.30 ns class is the fractured-LUT6 booking of Vivado, not a pin effect; 'edge-dependent groups' = 0
means the LUT arc delay does not depend on the transition edge (equal-edge assumption of kappa).

## Q4b LUT arcs by physical input (K worst paths)

Median arc delay in ns (arcs) per physical LUT input; '?' = physical pin not recorded.

| design | BEL | A1 | A2 | A3 | A4 | A5 | A6 | ? |
|---|---|---|---|---|---|---|---|---|
| aes.random | 6LUT | 0.124 (1826) | 0.124 (466) | 0.124 (705) | 0.124 (660) | 0.124 (2125) | 0.124 (2546) | - |
| aes.random | 5LUT | 0.152 (51) | 0.153 (4) | 0.150 (109) | 0.150 (33) | 0.118 (227) | - | - |
| picorv32.random | 6LUT | 0.124 (95) | 0.124 (204) | 0.295 (136) | 0.124 (427) | 0.326 (302) | 0.124 (235) | - |
| picorv32.random | 5LUT | 0.150 (26) | 0.152 (98) | 0.148 (39) | 0.150 (146) | 0.118 (106) | - | - |
| sha256.random | 6LUT | 0.124 (120) | 0.124 (441) | 0.124 (248) | 0.124 (269) | 0.303 (180) | 0.295 (214) | - |
| sha256.random | 5LUT | 0.333 (30) | 0.150 (301) | 0.148 (120) | 0.332 (13) | 0.299 (16) | - | - |

