<!-- study: 20261020T014023Z_ulmro_ulm_a35t | code 6be4327 | manifest sha256 4c66a23ad64b | status complete | analysis code 6be4327 -->
# Ulm ring oscillator: Vivado delay per slice (20261020T014023Z_ulmro_ulm_a35t)

## xc7a35tcpg236-1: 8150 sites, 8150 with every loop net on its most common (shortest) route (route nodes per net: n0 4, n3 4, n2 4, n1 6)

| tile | slice | column parity | sites | f Slow max | f Slow min | f Fast max | f Fast min (MHz) |
|---|---|---|---|---|---|---|---|
| CLBLL_L | SLICEL | even X | 1075 | 243.1 | 296.4 | 578.0 | 701.3 |
| CLBLL_L | SLICEL | odd X | 1075 | 247.3 | 302.7 | 602.4 | 737.5 |
| CLBLL_R | SLICEL | even X | 600 | 243.1 | 296.4 | 578.0 | 701.3 |
| CLBLL_R | SLICEL | odd X | 600 | 247.3 | 302.7 | 602.4 | 737.5 |
| CLBLM_L | SLICEL | odd X | 900 | 247.3 | 302.7 | 602.4 | 737.5 |
| CLBLM_L | SLICEM | even X | 900 | 239.2 | 317.3 | 581.4 | 750.8 |
| CLBLM_R | SLICEL | odd X | 1500 | 247.3 | 302.7 | 602.4 | 737.5 |
| CLBLM_R | SLICEM | even X | 1500 | 239.2 | 317.3 | 581.4 | 750.8 |
| all |  |  | 8150 | 245.2 | 302.7 | 591.9 | 737.5 |

Net delay into each loop pin (Slow max, ps, median):

- A1 (D): 670 ps (interconnect only 670 ps)
- A5 (C): 270 ps (interconnect only 270 ps)
- A6 (B): 154 ps (interconnect only 154 ps)
- A4 (A): 448 ps (interconnect only 448 ps)
- A6 (D, feedback): 168 ps (interconnect only 168 ps)
