# Run 6: switching activity and LUT arc classes (20261025T081618Z_activity_simlen_zu3eg)

SAIF aes.len100: 10284 nets, simulated 100.0 us, path-net rows matched 940/940
SAIF aes.len200: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF aes.len400: 10284 nets, simulated 400.0 us, path-net rows matched 940/940
SAIF aes.len50: 10284 nets, simulated 50.0 us, path-net rows matched 940/940
SAIF aes.len800: 10284 nets, simulated 800.0 us, path-net rows matched 940/940
SAIF picorv32.len100: 2646 nets, simulated 100.0 us, path-net rows matched 506/507
SAIF picorv32.len200: 2646 nets, simulated 200.0 us, path-net rows matched 506/507
SAIF picorv32.len400: 2646 nets, simulated 400.0 us, path-net rows matched 506/507
SAIF picorv32.len50: 2646 nets, simulated 50.0 us, path-net rows matched 506/507
SAIF picorv32.len800: 2646 nets, simulated 800.0 us, path-net rows matched 506/507
SAIF sha256.len100: 6831 nets, simulated 100.0 us, path-net rows matched 1120/1120
SAIF sha256.len200: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120
SAIF sha256.len400: 6831 nets, simulated 400.0 us, path-net rows matched 1120/1120
SAIF sha256.len50: 6831 nets, simulated 50.0 us, path-net rows matched 1120/1120
SAIF sha256.len800: 6831 nets, simulated 800.0 us, path-net rows matched 1120/1120

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| aes.len100 | 940 | True | 0.217 | 0.133 | 0.000 | 16.64 | 49.27 | 0.108 | 0.320 |
| aes.len200 | 940 | True | 0.217 | 0.133 | 0.000 | 16.64 | 49.30 | 0.108 | 0.320 |
| aes.len400 | 940 | True | 0.217 | 0.133 | 0.000 | 16.64 | 49.08 | 0.108 | 0.319 |
| aes.len50 | 940 | True | 0.217 | 0.133 | 0.000 | 16.52 | 49.20 | 0.107 | 0.320 |
| aes.len800 | 940 | True | 0.217 | 0.133 | 0.000 | 16.67 | 49.07 | 0.108 | 0.319 |
| picorv32.len100 | 506 | True | 0.208 | 0.621 | 0.000 | 148.46 | 229.42 | 0.460 | 0.711 |
| picorv32.len200 | 506 | True | 0.208 | 0.617 | 0.000 | 148.62 | 229.69 | 0.461 | 0.712 |
| picorv32.len400 | 506 | True | 0.208 | 0.619 | 0.000 | 148.71 | 229.81 | 0.461 | 0.712 |
| picorv32.len50 | 506 | True | 0.208 | 0.621 | 0.000 | 148.08 | 228.92 | 0.459 | 0.709 |
| picorv32.len800 | 506 | True | 0.208 | 0.621 | 0.000 | 148.75 | 229.87 | 0.461 | 0.712 |
| sha256.len100 | 1120 | True | 0.066 | 0.934 | 0.000 | 62.06 | 87.80 | 0.387 | 0.548 |
| sha256.len200 | 1120 | True | 0.066 | 0.934 | 0.000 | 62.13 | 87.97 | 0.388 | 0.549 |
| sha256.len400 | 1120 | True | 0.066 | 0.934 | 0.000 | 62.13 | 88.10 | 0.388 | 0.550 |
| sha256.len50 | 1120 | True | 0.066 | 0.934 | 0.000 | 61.60 | 87.58 | 0.385 | 0.547 |
| sha256.len800 | 1120 | True | 0.066 | 0.934 | 0.000 | 62.17 | 88.10 | 0.388 | 0.550 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| aes.len100 | 10284 | 0.071 |
| aes.len200 | 10284 | 0.070 |
| aes.len400 | 10284 | 0.069 |
| aes.len50 | 10284 | 0.072 |
| aes.len800 | 10284 | 0.070 |
| picorv32.len100 | 2646 | 0.486 |
| picorv32.len200 | 2646 | 0.482 |
| picorv32.len400 | 2646 | 0.480 |
| picorv32.len50 | 2646 | 0.480 |
| picorv32.len800 | 2646 | 0.479 |
| sha256.len100 | 6831 | 0.167 |
| sha256.len200 | 6831 | 0.167 |
| sha256.len400 | 6831 | 0.167 |
| sha256.len50 | 6831 | 0.167 |
| sha256.len800 | 6831 | 0.167 |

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
| aes.len100 | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.len100 | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.len200 | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.len200 | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.len400 | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.len400 | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.len50 | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.len50 | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.len800 | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.len800 | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| picorv32.len100 | 6LUT | 0.182 (89) | 0.149 (13) | 0.116 (47) | 0.098 (44) | 0.063 (19) | 0.038 (104) | - |
| picorv32.len100 | 5LUT | 0.200 (40) | 0.176 (5) | 0.142 (5) | - | - | - | - |
| picorv32.len200 | 6LUT | 0.182 (89) | 0.149 (13) | 0.116 (47) | 0.098 (44) | 0.063 (19) | 0.038 (104) | - |
| picorv32.len200 | 5LUT | 0.200 (40) | 0.176 (5) | 0.142 (5) | - | - | - | - |
| picorv32.len400 | 6LUT | 0.182 (89) | 0.149 (13) | 0.116 (47) | 0.098 (44) | 0.063 (19) | 0.038 (104) | - |
| picorv32.len400 | 5LUT | 0.200 (40) | 0.176 (5) | 0.142 (5) | - | - | - | - |
| picorv32.len50 | 6LUT | 0.182 (89) | 0.149 (13) | 0.116 (47) | 0.098 (44) | 0.063 (19) | 0.038 (104) | - |
| picorv32.len50 | 5LUT | 0.200 (40) | 0.176 (5) | 0.142 (5) | - | - | - | - |
| picorv32.len800 | 6LUT | 0.182 (89) | 0.149 (13) | 0.116 (47) | 0.098 (44) | 0.063 (19) | 0.038 (104) | - |
| picorv32.len800 | 5LUT | 0.200 (40) | 0.176 (5) | 0.142 (5) | - | - | - | - |
| sha256.len100 | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.len100 | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.len200 | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.len200 | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.len400 | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.len400 | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.len50 | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.len50 | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.len800 | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.len800 | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |

