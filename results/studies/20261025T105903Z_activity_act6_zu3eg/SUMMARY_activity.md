# Run 6: switching activity and LUT arc classes (20261025T105903Z_activity_act6_zu3eg)

SAIF blake2s.constant: 9820 nets, simulated 200.0 us, path-net rows matched 2345/2345
SAIF blake2s.idle: 9820 nets, simulated 200.0 us, path-net rows matched 2345/2345
SAIF blake2s.random: 9820 nets, simulated 200.0 us, path-net rows matched 2345/2345
SAIF chacha.constant: 11049 nets, simulated 200.0 us, path-net rows matched 2187/2187
SAIF chacha.idle: 11049 nets, simulated 200.0 us, path-net rows matched 2187/2187
SAIF chacha.random: 11049 nets, simulated 200.0 us, path-net rows matched 2187/2187
SAIF sha512.constant: 14400 nets, simulated 200.0 us, path-net rows matched 2015/2015
SAIF sha512.idle: 14400 nets, simulated 200.0 us, path-net rows matched 2015/2015
SAIF sha512.random: 14400 nets, simulated 200.0 us, path-net rows matched 2015/2015

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| blake2s.constant | 2345 | True | 0.148 | 0.039 | 0.000 | 31.06 | 39.05 | 0.250 | 0.314 |
| blake2s.idle | 2345 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 |
| blake2s.random | 2345 | True | 0.000 | 0.634 | 0.000 | 35.06 | 39.05 | 0.282 | 0.314 |
| chacha.constant | 2187 | True | 0.004 | 0.000 | 0.000 | 24.41 | 28.27 | 0.166 | 0.192 |
| chacha.idle | 2187 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 |
| chacha.random | 2187 | True | 0.000 | 0.046 | 0.000 | 29.11 | 33.65 | 0.198 | 0.229 |
| sha512.constant | 2015 | True | 0.000 | 0.224 | 0.000 | 42.52 | 61.20 | 0.312 | 0.449 |
| sha512.idle | 2015 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 |
| sha512.random | 2015 | True | 0.000 | 0.886 | 0.000 | 45.66 | 60.63 | 0.335 | 0.445 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| blake2s.constant | 9820 | 0.406 |
| blake2s.idle | 9820 | 1.000 |
| blake2s.random | 9820 | 0.074 |
| chacha.constant | 11049 | 0.344 |
| chacha.idle | 11049 | 1.000 |
| chacha.random | 11049 | 0.051 |
| sha512.constant | 14400 | 0.492 |
| sha512.idle | 14400 | 1.000 |
| sha512.random | 14400 | 0.176 |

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
| blake2s.constant | 6LUT | 0.176 (127) | 0.148 (85) | 0.114 (132) | 0.100 (193) | 0.064 (451) | 0.039 (184) | - |
| blake2s.constant | 5LUT | - | - | - | - | 0.082 (1) | - | - |
| blake2s.idle | 6LUT | 0.176 (127) | 0.148 (85) | 0.114 (132) | 0.100 (193) | 0.064 (451) | 0.039 (184) | - |
| blake2s.idle | 5LUT | - | - | - | - | 0.082 (1) | - | - |
| blake2s.random | 6LUT | 0.176 (127) | 0.148 (85) | 0.114 (132) | 0.100 (193) | 0.064 (451) | 0.039 (184) | - |
| blake2s.random | 5LUT | - | - | - | - | 0.082 (1) | - | - |
| chacha.constant | 6LUT | 0.178 (177) | 0.147 (13) | 0.116 (119) | 0.100 (29) | 0.064 (175) | 0.039 (264) | - |
| chacha.idle | 6LUT | 0.178 (177) | 0.147 (13) | 0.116 (119) | 0.100 (29) | 0.064 (175) | 0.039 (264) | - |
| chacha.random | 6LUT | 0.178 (177) | 0.147 (13) | 0.116 (119) | 0.100 (29) | 0.064 (175) | 0.039 (264) | - |
| sha512.constant | 6LUT | 0.177 (1) | 0.148 (285) | 0.114 (11) | 0.100 (52) | 0.063 (277) | 0.040 (327) | - |
| sha512.constant | 5LUT | 0.195 (12) | 0.166 (95) | 0.138 (35) | 0.122 (2) | - | - | - |
| sha512.idle | 6LUT | 0.177 (1) | 0.148 (285) | 0.114 (11) | 0.100 (52) | 0.063 (277) | 0.040 (327) | - |
| sha512.idle | 5LUT | 0.195 (12) | 0.166 (95) | 0.138 (35) | 0.122 (2) | - | - | - |
| sha512.random | 6LUT | 0.177 (1) | 0.148 (285) | 0.114 (11) | 0.100 (52) | 0.063 (277) | 0.040 (327) | - |
| sha512.random | 5LUT | 0.195 (12) | 0.166 (95) | 0.138 (35) | 0.122 (2) | - | - | - |

