<!-- study: 20261020T010918Z_ulmro_ulm_z7010 | code 6be4327 | manifest sha256 a46ce53734c4 | status complete | analysis code 6be4327 -->
# Ulm ring oscillator: Vivado delay per slice (20261020T010918Z_ulmro_ulm_z7010)

## xc7z010clg400-1: 4400 sites, 4400 with every loop net on its most common (shortest) route (route nodes per net: n0 4, n3 4, n2 4, n1 6)

| tile | slice | column parity | sites | f Slow max | f Slow min | f Fast max | f Fast min (MHz) |
|---|---|---|---|---|---|---|---|
| CLBLL_L | SLICEL | even X | 400 | 243.1 | 296.4 | 578.0 | 701.3 |
| CLBLL_L | SLICEL | odd X | 400 | 247.3 | 302.7 | 602.4 | 737.5 |
| CLBLL_R | SLICEL | even X | 300 | 243.1 | 296.4 | 578.0 | 701.3 |
| CLBLL_R | SLICEL | odd X | 300 | 247.3 | 302.7 | 602.4 | 737.5 |
| CLBLM_L | SLICEL | odd X | 600 | 247.3 | 302.7 | 602.4 | 737.5 |
| CLBLM_L | SLICEM | even X | 600 | 239.2 | 317.3 | 581.4 | 750.8 |
| CLBLM_R | SLICEL | odd X | 900 | 247.3 | 302.7 | 602.4 | 737.5 |
| CLBLM_R | SLICEM | even X | 900 | 239.2 | 317.3 | 581.4 | 750.8 |
| all |  |  | 4400 | 245.2 | 302.7 | 591.9 | 737.5 |

Net delay into each loop pin (Slow max, ps, median):

- A1 (D): 670 ps (interconnect only 670 ps)
- A5 (C): 270 ps (interconnect only 270 ps)
- A6 (B): 154 ps (interconnect only 154 ps)
- A4 (A): 448 ps (interconnect only 448 ps)
- A6 (D, feedback): 168 ps (interconnect only 168 ps)

### Comparison with the 19 measured Zybo boards (3800 common sites)

- slow_max: measured / Vivado frequency median 1.953 (5-95 % 1.919–1.985); per-site correlation of the relative patterns 0.964; odd/even column ratio measured 1.0511, Vivado 1.0284; Vivado relative SD 1.49 % vs measured 2.56 %
- slow_min: measured / Vivado frequency median 1.596 (5-95 % 1.452–1.622); per-site correlation of the relative patterns -0.615; odd/even column ratio measured 1.0511, Vivado 0.9742; Vivado relative SD 2.59 % vs measured 2.56 %
- fast_max: measured / Vivado frequency median 0.807 (5-95 % 0.792–0.815); per-site correlation of the relative patterns 0.955; odd/even column ratio measured 1.0511, Vivado 1.0380; Vivado relative SD 1.88 % vs measured 2.56 %
- fast_min: measured / Vivado frequency median 0.660 (5-95 % 0.614–0.669); per-site correlation of the relative patterns -0.073; odd/even column ratio measured 1.0511, Vivado 1.0032; Vivado relative SD 2.21 % vs measured 2.56 %
