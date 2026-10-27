# Aged setup and hold with the clock tree (20261025T225130Z_activity_clock_a35t)

Weight models as in analyze_aged.py (S2); clock elements at static probability 0.5; common clock path removed.

| design | check | paths | fresh worst slack | aged, static | aged, wp224 | aged, sobas | aged, naouss_worst | aged, naouss_mean | skew change on the aged worst path, wp224 |
|---|---|---|---|---|---|---|---|---|---|
| aes.random | setup | 100 | 0.429 | 0.429 | 0.429 | 0.429 | 0.429 | 0.429 | +0.0000 |
| aes.random | hold | 100 | 0.058 | 0.058 | 0.058 | 0.058 | 0.058 | 0.058 | +0.0000 |
| picorv32.random | setup | 100 | 0.842 | 0.842 | 0.842 | 0.842 | 0.842 | 0.842 | +0.0000 |
| picorv32.random | hold | 100 | 0.088 | 0.088 | 0.088 | 0.088 | 0.088 | 0.088 | +0.0000 |
| sha256.random | setup | 100 | -0.184 | -0.184 | -0.184 | -0.184 | -0.184 | -0.184 | +0.0000 |
| sha256.random | hold | 100 | 0.049 | 0.049 | 0.049 | 0.049 | 0.049 | 0.049 | +0.0000 |

A negative aged hold slack would be an ageing-induced hold violation; setup values include the
ageing of the clock paths, unlike analyze_aged.py (data path only).
