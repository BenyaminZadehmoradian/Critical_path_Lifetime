# Run 6: switching activity and LUT arc classes (20261025T173038Z_activity_seeds_zu3eg)

SAIF aes.seed0: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF aes.seed1: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF aes.seed2: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF aes.seed3: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF aes.seed4: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF sha256.seed0: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120
SAIF sha256.seed1: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120
SAIF sha256.seed2: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120
SAIF sha256.seed3: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120
SAIF sha256.seed4: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| aes.seed0 | 940 | True | 0.217 | 0.133 | 0.000 | 16.64 | 49.30 | 0.108 | 0.320 |
| aes.seed1 | 940 | True | 0.217 | 0.133 | 0.000 | 16.64 | 49.30 | 0.108 | 0.320 |
| aes.seed2 | 940 | True | 0.217 | 0.133 | 0.000 | 16.64 | 49.40 | 0.108 | 0.321 |
| aes.seed3 | 940 | True | 0.217 | 0.133 | 0.000 | 16.64 | 49.06 | 0.108 | 0.319 |
| aes.seed4 | 940 | True | 0.217 | 0.133 | 0.000 | 16.64 | 48.99 | 0.108 | 0.318 |
| sha256.seed0 | 1120 | True | 0.066 | 0.934 | 0.000 | 62.13 | 87.97 | 0.388 | 0.549 |
| sha256.seed1 | 1120 | True | 0.066 | 0.934 | 0.000 | 62.11 | 87.97 | 0.388 | 0.549 |
| sha256.seed2 | 1120 | True | 0.066 | 0.934 | 0.000 | 62.16 | 87.96 | 0.388 | 0.549 |
| sha256.seed3 | 1120 | True | 0.066 | 0.934 | 0.000 | 62.01 | 87.96 | 0.387 | 0.549 |
| sha256.seed4 | 1120 | True | 0.066 | 0.934 | 0.000 | 62.24 | 87.97 | 0.389 | 0.549 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| aes.seed0 | 10284 | 0.070 |
| aes.seed1 | 10284 | 0.070 |
| aes.seed2 | 10284 | 0.070 |
| aes.seed3 | 10284 | 0.070 |
| aes.seed4 | 10284 | 0.070 |
| sha256.seed0 | 6831 | 0.167 |
| sha256.seed1 | 6831 | 0.167 |
| sha256.seed2 | 6831 | 0.167 |
| sha256.seed3 | 6831 | 0.167 |
| sha256.seed4 | 6831 | 0.167 |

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
| aes.seed0 | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.seed0 | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.seed1 | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.seed1 | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.seed2 | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.seed2 | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.seed3 | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.seed3 | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.seed4 | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.seed4 | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| sha256.seed0 | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.seed0 | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.seed1 | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.seed1 | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.seed2 | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.seed2 | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.seed3 | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.seed3 | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.seed4 | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.seed4 | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |

