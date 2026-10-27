# Run 6: switching activity and LUT arc classes (20261025T095925Z_activity_act6_a35t)

SAIF blake2s.constant: 9806 nets, simulated 200.0 us, path-net rows matched 2825/2825
SAIF blake2s.idle: 9806 nets, simulated 200.0 us, path-net rows matched 2825/2825
SAIF blake2s.random: 9806 nets, simulated 200.0 us, path-net rows matched 2825/2825
SAIF chacha.constant: 11028 nets, simulated 200.0 us, path-net rows matched 3201/3201
SAIF chacha.idle: 11028 nets, simulated 200.0 us, path-net rows matched 3201/3201
SAIF chacha.random: 11028 nets, simulated 200.0 us, path-net rows matched 3201/3201
SAIF sha512.constant: 14415 nets, simulated 200.0 us, path-net rows matched 2389/2389
SAIF sha512.idle: 14415 nets, simulated 200.0 us, path-net rows matched 2389/2389
SAIF sha512.random: 14415 nets, simulated 200.0 us, path-net rows matched 2389/2389

## Q1-Q2 Nets of the K worst paths (clock nets excluded)

| design | nets | SAIF | static share (SP<=0.05 or >=0.95) | mid share (0.25-0.75) | at default 0.5 | median rate (Mt/s) | max rate (Mt/s) | median toggles/cycle | max toggles/cycle |
|---|---|---|---|---|---|---|---|---|---|
| blake2s.constant | 2825 | True | 0.080 | 0.061 | 0.000 | 15.74 | 19.25 | 0.256 | 0.313 |
| blake2s.idle | 2825 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 |
| blake2s.random | 2825 | True | 0.000 | 0.617 | 0.000 | 17.33 | 19.25 | 0.282 | 0.313 |
| chacha.constant | 3201 | True | 0.022 | 0.000 | 0.000 | 11.61 | 14.19 | 0.158 | 0.193 |
| chacha.idle | 3201 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 |
| chacha.random | 3201 | True | 0.000 | 0.023 | 0.000 | 13.78 | 16.85 | 0.187 | 0.229 |
| sha512.constant | 2389 | True | 0.000 | 0.269 | 0.000 | 25.73 | 34.03 | 0.340 | 0.450 |
| sha512.idle | 2389 | True | 1.000 | 0.000 | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 |
| sha512.random | 2389 | True | 0.000 | 0.896 | 0.000 | 25.48 | 33.72 | 0.337 | 0.446 |

## Q3 Static probability of every net of the design

| design | nets | share static (first/last 5 % bins) |
|---|---|---|
| blake2s.constant | 9806 | 0.407 |
| blake2s.idle | 9806 | 1.000 |
| blake2s.random | 9806 | 0.074 |
| chacha.constant | 11028 | 0.344 |
| chacha.idle | 11028 | 1.000 |
| chacha.random | 11028 | 0.050 |
| sha512.constant | 14415 | 0.493 |
| sha512.idle | 14415 | 1.000 |
| sha512.random | 14415 | 0.177 |

## Q4 LUT arc classes on the K worst paths

| design | arcs | ~0.30 ns share | 0.14-0.25 share | ~0.124 share | slow arcs on fractured site | fast arcs on fractured site | pins (slow) | pins (fast) | edge-dependent groups / groups |
|---|---|---|---|---|---|---|---|---|---|
| blake2s.constant | 1046 | 0.455 | 0.000 | 0.545 | 0.008 | 0.002 | I0 I1 I2 I3 I5 | I0 I1 I2 I3 I4 | 0/18 |
| blake2s.idle | 1046 | 0.455 | 0.000 | 0.545 | 0.008 | 0.002 | I0 I1 I2 I3 I5 | I0 I1 I2 I3 I4 | 0/18 |
| blake2s.random | 1046 | 0.455 | 0.000 | 0.545 | 0.008 | 0.002 | I0 I1 I2 I3 I5 | I0 I1 I2 I3 I4 | 0/18 |
| chacha.constant | 754 | 0.531 | 0.000 | 0.469 | 0.000 | 0.282 | I0 I3 I5 | I0 I1 I2 I3 I4 I5 | 1/9 |
| chacha.idle | 754 | 0.531 | 0.000 | 0.469 | 0.000 | 0.282 | I0 I3 I5 | I0 I1 I2 I3 I4 I5 | 1/9 |
| chacha.random | 754 | 0.531 | 0.000 | 0.469 | 0.000 | 0.282 | I0 I3 I5 | I0 I1 I2 I3 I4 I5 | 1/9 |
| sha512.constant | 1075 | 0.328 | 0.000 | 0.672 | 0.040 | 0.000 | I0 I3 I4 | I0 I1 I2 I3 | 0/11 |
| sha512.idle | 1075 | 0.328 | 0.000 | 0.672 | 0.040 | 0.000 | I0 I3 I4 | I0 I1 I2 I3 | 0/11 |
| sha512.random | 1075 | 0.328 | 0.000 | 0.672 | 0.040 | 0.000 | I0 I3 I4 | I0 I1 I2 I3 | 0/11 |

Reading: if 'slow arcs on fractured site' is near 1 and 'fast arcs on fractured site' near 0, the
~0.30 ns class is the fractured-LUT6 booking of Vivado, not a pin effect; 'edge-dependent groups' = 0
means the LUT arc delay does not depend on the transition edge (equal-edge assumption of kappa).

## Q4b LUT arcs by physical input (K worst paths)

Median arc delay in ns (arcs) per physical LUT input; '?' = physical pin not recorded.

| design | BEL | A1 | A2 | A3 | A4 | A5 | A6 | ? |
|---|---|---|---|---|---|---|---|---|
| blake2s.constant | 6LUT | 0.124 (27) | 0.124 (99) | 0.124 (30) | 0.124 (4) | 0.124 (431) | 0.299 (453) | - |
| blake2s.constant | 5LUT | 0.336 (1) | - | 0.328 (1) | - | - | - | - |
| blake2s.idle | 6LUT | 0.124 (27) | 0.124 (99) | 0.124 (30) | 0.124 (4) | 0.124 (431) | 0.299 (453) | - |
| blake2s.idle | 5LUT | 0.336 (1) | - | 0.328 (1) | - | - | - | - |
| blake2s.random | 6LUT | 0.124 (27) | 0.124 (99) | 0.124 (30) | 0.124 (4) | 0.124 (431) | 0.299 (453) | - |
| blake2s.random | 5LUT | 0.336 (1) | - | 0.328 (1) | - | - | - | - |
| chacha.constant | 6LUT | 0.124 (33) | 0.124 (68) | 0.124 (1) | 0.124 (6) | 0.124 (133) | 0.301 (513) | - |
| chacha.idle | 6LUT | 0.124 (33) | 0.124 (68) | 0.124 (1) | 0.124 (6) | 0.124 (133) | 0.301 (513) | - |
| chacha.random | 6LUT | 0.124 (33) | 0.124 (68) | 0.124 (1) | 0.124 (6) | 0.124 (133) | 0.301 (513) | - |
| sha512.constant | 6LUT | - | - | 0.124 (99) | 0.295 (3) | 0.124 (529) | 0.299 (434) | - |
| sha512.constant | 5LUT | - | 0.328 (2) | - | 0.328 (8) | - | - | - |
| sha512.idle | 6LUT | - | - | 0.124 (99) | 0.295 (3) | 0.124 (529) | 0.299 (434) | - |
| sha512.idle | 5LUT | - | 0.328 (2) | - | 0.328 (8) | - | - | - |
| sha512.random | 6LUT | - | - | 0.124 (99) | 0.295 (3) | 0.124 (529) | 0.299 (434) | - |
| sha512.random | 5LUT | - | 0.328 (2) | - | 0.328 (8) | - | - | - |

