# Run 6: switching activity and LUT arc classes (20261022T120331Z_activity_wl_zu3eg)

SAIF aes.constant: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF aes.idle: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF aes.random: 10284 nets, simulated 200.0 us, path-net rows matched 940/940
SAIF picorv32.constant: 2646 nets, simulated 200.0 us, path-net rows matched 506/507
SAIF picorv32.idle: 2646 nets, simulated 200.0 us, path-net rows matched 506/507
SAIF picorv32.random: 2646 nets, simulated 200.0 us, path-net rows matched 506/507
SAIF sha256.constant: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120
SAIF sha256.idle: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120
SAIF sha256.random: 6831 nets, simulated 200.0 us, path-net rows matched 1120/1120

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| aes.constant | 940 | True | 0.189 | 0.346 | 0.000 | 31.30 | 78.28 | 0.203 | 0.508 |
| aes.idle | 940 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.01 | 0.000 | 0.000 |
| aes.random | 940 | True | 0.217 | 0.133 | 0.000 | 16.64 | 49.30 | 0.108 | 0.320 |
| picorv32.constant | 506 | True | 0.257 | 0.591 | 0.000 | 150.16 | 244.01 | 0.465 | 0.756 |
| picorv32.idle | 506 | True | 0.484 | 0.144 | 0.000 | 161.10 | 161.10 | 0.499 | 0.499 |
| picorv32.random | 506 | True | 0.208 | 0.617 | 0.000 | 148.62 | 229.69 | 0.461 | 0.712 |
| sha256.constant | 1120 | True | 0.066 | 0.582 | 0.000 | 60.98 | 89.43 | 0.381 | 0.558 |
| sha256.idle | 1120 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 |
| sha256.random | 1120 | True | 0.066 | 0.934 | 0.000 | 62.13 | 87.97 | 0.388 | 0.549 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| aes.constant | 10284 | 0.545 |
| aes.idle | 10284 | 1.000 |
| aes.random | 10284 | 0.070 |
| picorv32.constant | 2646 | 0.721 |
| picorv32.idle | 2646 | 0.961 |
| picorv32.random | 2646 | 0.482 |
| sha256.constant | 6831 | 0.503 |
| sha256.idle | 6831 | 1.000 |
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
| aes.constant | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.constant | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.idle | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.idle | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| aes.random | 6LUT | 0.178 (187) | 0.149 (163) | 0.116 (65) | 0.098 (139) | 0.063 (219) | 0.039 (30) | - |
| aes.random | 5LUT | 0.194 (4) | 0.164 (17) | 0.142 (2) | 0.122 (4) | 0.080 (10) | - | - |
| picorv32.constant | 6LUT | 0.182 (89) | 0.149 (13) | 0.116 (47) | 0.098 (44) | 0.063 (19) | 0.038 (104) | - |
| picorv32.constant | 5LUT | 0.200 (40) | 0.176 (5) | 0.142 (5) | - | - | - | - |
| picorv32.idle | 6LUT | 0.182 (89) | 0.149 (13) | 0.116 (47) | 0.098 (44) | 0.063 (19) | 0.038 (104) | - |
| picorv32.idle | 5LUT | 0.200 (40) | 0.176 (5) | 0.142 (5) | - | - | - | - |
| picorv32.random | 6LUT | 0.182 (89) | 0.149 (13) | 0.116 (47) | 0.098 (44) | 0.063 (19) | 0.038 (104) | - |
| picorv32.random | 5LUT | 0.200 (40) | 0.176 (5) | 0.142 (5) | - | - | - | - |
| sha256.constant | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.constant | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.idle | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.idle | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |
| sha256.random | 6LUT | 0.177 (42) | 0.148 (82) | 0.114 (42) | 0.100 (125) | 0.064 (119) | 0.039 (112) | - |
| sha256.random | 5LUT | 0.197 (98) | 0.176 (25) | 0.136 (16) | 0.126 (9) | 0.085 (5) | - | - |

