# Run 6: switching activity and LUT arc classes (20261025T232843Z_activity_clock_zu3eg)

SAIF aes.random: 10284 nets, simulated 200.0 us, path-net rows matched 848/848
SAIF picorv32.random: 2646 nets, simulated 200.0 us, path-net rows matched 564/575
SAIF sha256.random: 6831 nets, simulated 200.0 us, path-net rows matched 1107/1107

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| aes.random | 848 | True | 0.117 | 0.400 | 0.000 | 17.84 | 49.67 | 0.116 | 0.324 |
| picorv32.random | 564 | True | 0.362 | 0.300 | 0.000 | 15.26 | 236.71 | 0.046 | 0.712 |
| sha256.random | 1107 | True | 0.043 | 0.957 | 0.000 | 62.10 | 87.65 | 0.390 | 0.550 |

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
| aes.random | 6LUT | 0.179 (73) | 0.148 (98) | 0.115 (127) | 0.100 (136) | 0.064 (66) | 0.038 (93) | - |
| aes.random | 5LUT | 0.205 (60) | 0.164 (68) | 0.136 (16) | 0.120 (3) | 0.086 (8) | - | - |
| picorv32.random | 6LUT | 0.179 (44) | 0.147 (65) | 0.115 (32) | 0.100 (45) | 0.062 (53) | 0.039 (43) | - |
| picorv32.random | 5LUT | 0.195 (17) | 0.169 (37) | 0.135 (3) | 0.126 (15) | 0.084 (2) | - | - |
| sha256.random | 6LUT | 0.179 (13) | 0.147 (121) | 0.114 (48) | 0.100 (98) | 0.063 (163) | 0.039 (113) | - |
| sha256.random | 5LUT | 0.196 (17) | 0.173 (1) | - | 0.123 (26) | 0.084 (70) | - | - |

