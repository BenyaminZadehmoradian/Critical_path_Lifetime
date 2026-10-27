# Run 6: switching activity and LUT arc classes (20261025T145557Z_activity_mit_zu3eg)

SAIF aes.idle: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF aes.idle_toggle: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF aes.keep1024: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF aes.keep64: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF aes.random: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF sha256.idle: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120
SAIF sha256.idle_toggle: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120
SAIF sha256.keep1024: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120
SAIF sha256.keep64: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120
SAIF sha256.random: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| aes.idle | 940 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.01 | 0.000 | 0.000 |
| aes.idle_toggle | 940 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.01 | 0.000 | 0.000 |
| aes.keep1024 | 940 | True | 0.867 | 0.113 | 0.000 | 1.67 | 5.01 | 0.011 | 0.033 |
| aes.keep64 | 940 | True | 0.398 | 0.133 | 0.000 | 10.92 | 32.30 | 0.071 | 0.210 |
| aes.random | 940 | True | 0.217 | 0.133 | 0.000 | 16.64 | 49.30 | 0.108 | 0.320 |
| sha256.idle | 1120 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 |
| sha256.idle_toggle | 1120 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 |
| sha256.keep1024 | 1120 | True | 0.193 | 0.799 | 0.000 | 6.47 | 9.19 | 0.040 | 0.057 |
| sha256.keep64 | 1120 | True | 0.066 | 0.840 | 0.000 | 40.55 | 57.46 | 0.253 | 0.359 |
| sha256.random | 1120 | True | 0.066 | 0.934 | 0.000 | 62.13 | 87.97 | 0.388 | 0.549 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| aes.idle | 10284 | 1.000 |
| aes.idle_toggle | 10284 | 0.835 |
| aes.keep1024 | 10284 | 0.244 |
| aes.keep64 | 10284 | 0.100 |
| aes.random | 10284 | 0.070 |
| sha256.idle | 6831 | 1.000 |
| sha256.idle_toggle | 6831 | 0.735 |
| sha256.keep1024 | 6831 | 0.325 |
| sha256.keep64 | 6831 | 0.167 |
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
| aes.idle | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.idle | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.idle_toggle | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.idle_toggle | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.keep1024 | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.keep1024 | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.keep64 | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.keep64 | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.random | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.random | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| sha256.idle | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.idle | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.idle_toggle | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.idle_toggle | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.keep1024 | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.keep1024 | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.keep64 | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.keep64 | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.random | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.random | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |

