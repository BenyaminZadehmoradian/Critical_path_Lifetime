# S34: Path completeness over the deep rise/fall/nworst endpoint lists

| | |
|---|---|
| Study | S34 (run 2) |
| Status | complete |
| Started (UTC) | 2026-12-24T15:28:47+00:00 |
| Finished (UTC) | 2026-12-24T15:28:49+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `541b66f14c` (uncommitted changes in src/scripts/params) |
| Command | `python3 scripts/s34_deep_completeness.py <20261120T111536Z_activity_deep_a35t> <20261122T100058Z_activity_deep_zu3eg>` |
| Python / numpy | 3.13.18 / 2.5.3 |

**Question.** Does any endpoint in the 2000-endpoint rise, fall or nworst lists of the deep runs, beyond the 100 reported paths, have a Lorenz bound below the aged WNS of S29?

## Result

| part | set | case | implementations | complete | open | largest candidates beyond 100 | largest new endpoints among them | largest possible margin increase (pp of critical delay) | open cases |
|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | rise | bound | 42 | 42 | 0 | 0 | 0 | 0.0 |  |
| xc7a35tcpg236-1 | rise | activity | 42 | 40 | 2 | 23 | 23 | 0.2295 | aes.Default aes.ExtraTimingOpt |
| xc7a35tcpg236-1 | fall | bound | 42 | 42 | 0 | 0 | 0 | 0.0 |  |
| xc7a35tcpg236-1 | fall | activity | 42 | 40 | 2 | 23 | 23 | 0.2295 | aes.Default aes.ExtraTimingOpt |
| xc7a35tcpg236-1 | nworst | bound | 42 | 35 | 7 | 528 | 53 | 1.3556 | aes.Default aes.Explore aes.ExtraTimingOpt aes.WLDrivenBlockPlacement blake2s.Explore blake2s.WLDrivenBlockPlacement chacha.ExtraTimingOpt |
| xc7a35tcpg236-1 | nworst | activity | 42 | 14 | 28 | 1106 | 112 | 1.8116 | aes.Default aes.Explore aes.ExtraNetDelay_high aes.ExtraTimingOpt aes.WLDrivenBlockPlacement aes.tight aes.tightb blake2s.Default blake2s.Explore blake2s.ExtraNetDelay_high blake2s.ExtraTimingOpt blake2s.WLDrivenBlockPlacement blake2s.tight blake2s.tightb chacha.Explore chacha.ExtraNetDelay_high chacha.ExtraTimingOpt chacha.WLDrivenBlockPlacement sha256.Explore sha256.ExtraNetDelay_high sha256.ExtraTimingOpt sha256.WLDrivenBlockPlacement sha512.Default sha512.Explore sha512.ExtraNetDelay_high sha512.ExtraTimingOpt sha512.WLDrivenBlockPlacement sha512.tight |
| xczu3eg-sbva484-1-i | rise | bound | 41 | 41 | 0 | 0 | 0 | 0.0 |  |
| xczu3eg-sbva484-1-i | rise | activity | 41 | 41 | 0 | 0 | 0 | 0.0 |  |
| xczu3eg-sbva484-1-i | fall | bound | 41 | 41 | 0 | 0 | 0 | 0.0 |  |
| xczu3eg-sbva484-1-i | fall | activity | 41 | 41 | 0 | 0 | 0 | 0.0 |  |
| xczu3eg-sbva484-1-i | nworst | bound | 41 | 41 | 0 | 0 | 0 | 0.0 |  |
| xczu3eg-sbva484-1-i | nworst | activity | 41 | 14 | 27 | 382 | 43 | 1.9695 | aes.Default aes.Explore aes.ExtraNetDelay_high aes.ExtraTimingOpt aes.WLDrivenBlockPlacement aes.tight aes.tightb blake2s.Default blake2s.Explore blake2s.ExtraNetDelay_high blake2s.ExtraTimingOpt blake2s.WLDrivenBlockPlacement blake2s.tight chacha.Default chacha.Explore chacha.ExtraNetDelay_high chacha.ExtraTimingOpt chacha.tight chacha.tightb sha256.ExtraTimingOpt sha512.Default sha512.Explore sha512.ExtraNetDelay_high sha512.ExtraTimingOpt sha512.WLDrivenBlockPlacement sha512.tight sha512.tightb |

a_max: 28 nm 0.06103, 16 nm 0.04325. Aged WNS from the S29 margins (random
workload) of the same implementation; the deep run must have the same period and WNS (within 2 ps), otherwise
the implementation is in unmatched.csv (28 implementations). The bound gives every element the
largest duty and frequency factor, so 'open' means 'cannot be excluded', not 'is worse'.

'New endpoints' counts candidates beyond index 100 whose endpoint is not among the endpoints of the first 100
entries of the same list. In the nworst list several paths end at one endpoint, so a candidate there can be a
second path to an endpoint already reported (a different route to the same flip-flop), which the S29 model,
ageing one path per endpoint, did not age.

## Rise and fall lists (rise_fall.csv)

Largest slack difference between the rising-edge and the falling-edge path to the same endpoint over all
implementations: 0.0 ns (111 implementations). Vivado reports the same slack for both edges, so an
edge-resolved ageing model cannot take a different fresh path per edge from these runs.

## Open cases (completeness.csv)

| part | design | impl | set | case | exported_endpoints | aged_wns_ns | candidate_endpoints | candidates_beyond_100 | new_endpoints_among_them | list_closed | largest_possible_margin_increase_pp | status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | Default | fall | activity | 2000 | 0.0019 | 106 | 6 | 6 | yes | 0.0663 | open |
| xc7a35tcpg236-1 | aes | Default | nworst | bound | 2000 | -0.0715 | 420 | 320 | 34 | yes | 0.8752 | open |
| xc7a35tcpg236-1 | aes | Default | nworst | activity | 2000 | 0.0019 | 998 | 898 | 95 | yes | 1.6442 | open |
| xc7a35tcpg236-1 | aes | Default | rise | activity | 2000 | 0.0019 | 106 | 6 | 6 | yes | 0.0663 | open |
| xczu3eg-sbva484-1-i | aes | Default | nworst | activity | 2000 | 1.4264 | 114 | 14 | 1 | yes | 0.1359 | open |
| xc7a35tcpg236-1 | aes | Explore | nworst | bound | 2000 | -0.1815 | 138 | 38 | 3 | yes | 0.1929 | open |
| xc7a35tcpg236-1 | aes | Explore | nworst | activity | 2000 | -0.1246 | 248 | 148 | 14 | yes | 0.7809 | open |
| xczu3eg-sbva484-1-i | aes | Explore | nworst | activity | 2000 | 1.4264 | 114 | 14 | 1 | yes | 0.1359 | open |
| xc7a35tcpg236-1 | aes | ExtraNetDelay_high | nworst | activity | 2000 | -0.3161 | 138 | 38 | 4 | yes | 0.1977 | open |
| xczu3eg-sbva484-1-i | aes | ExtraNetDelay_high | nworst | activity | 2000 | 1.5737 | 190 | 90 | 9 | yes | 0.9342 | open |
| xc7a35tcpg236-1 | aes | ExtraTimingOpt | fall | activity | 2000 | -0.398 | 123 | 23 | 23 | yes | 0.2295 | open |
| xc7a35tcpg236-1 | aes | ExtraTimingOpt | nworst | bound | 2000 | -0.4432 | 628 | 528 | 53 | yes | 1.3556 | open |
| xc7a35tcpg236-1 | aes | ExtraTimingOpt | nworst | activity | 2000 | -0.398 | 1206 | 1106 | 112 | yes | 1.8116 | open |
| xc7a35tcpg236-1 | aes | ExtraTimingOpt | rise | activity | 2000 | -0.398 | 123 | 23 | 23 | yes | 0.2295 | open |
| xczu3eg-sbva484-1-i | aes | ExtraTimingOpt | nworst | activity | 2000 | 1.6198 | 104 | 4 | 0 | yes | 0.0698 | open |
| xc7a35tcpg236-1 | aes | WLDrivenBlockPlacement | nworst | bound | 2000 | -0.2267 | 178 | 78 | 8 | yes | 0.4971 | open |
| xc7a35tcpg236-1 | aes | WLDrivenBlockPlacement | nworst | activity | 2000 | -0.1836 | 316 | 216 | 22 | yes | 0.9481 | open |
| xczu3eg-sbva484-1-i | aes | WLDrivenBlockPlacement | nworst | activity | 2000 | 1.2653 | 102 | 2 | 0 | yes | 0.1832 | open |
| xc7a35tcpg236-1 | aes | tight | nworst | activity | 2000 | -0.2919 | 114 | 14 | 1 | yes | 0.1181 | open |
| xczu3eg-sbva484-1-i | aes | tight | nworst | activity | 2000 | 0.2586 | 224 | 124 | 12 | yes | 1.1492 | open |
| xc7a35tcpg236-1 | aes | tightb | nworst | activity | 2000 | -0.2919 | 114 | 14 | 1 | yes | 0.1181 | open |
| xczu3eg-sbva484-1-i | aes | tightb | nworst | activity | 2000 | 0.0178 | 482 | 382 | 43 | yes | 1.3668 | open |
| xc7a35tcpg236-1 | blake2s | Default | nworst | activity | 2000 | -0.8227 | 290 | 190 | 19 | yes | 0.8625 | open |
| xczu3eg-sbva484-1-i | blake2s | Default | nworst | activity | 2000 | 0.8213 | 270 | 170 | 17 | yes | 1.4981 | open |
| xc7a35tcpg236-1 | blake2s | Explore | nworst | bound | 2000 | -1.2848 | 110 | 10 | 1 | yes | 0.0685 | open |
| xc7a35tcpg236-1 | blake2s | Explore | nworst | activity | 2000 | -1.1014 | 240 | 140 | 14 | yes | 1.1715 | open |
| xczu3eg-sbva484-1-i | blake2s | Explore | nworst | activity | 2000 | 0.8213 | 270 | 170 | 17 | yes | 1.4981 | open |
| xc7a35tcpg236-1 | blake2s | ExtraNetDelay_high | nworst | activity | 2000 | -1.019 | 380 | 280 | 28 | yes | 0.971 | open |
| xczu3eg-sbva484-1-i | blake2s | ExtraNetDelay_high | nworst | activity | 2000 | 0.6881 | 320 | 220 | 22 | yes | 1.2481 | open |
| xc7a35tcpg236-1 | blake2s | ExtraTimingOpt | nworst | activity | 2000 | -0.7736 | 160 | 60 | 6 | yes | 0.1662 | open |
| xczu3eg-sbva484-1-i | blake2s | ExtraTimingOpt | nworst | activity | 2000 | 0.7757 | 250 | 150 | 15 | yes | 0.8703 | open |
| xc7a35tcpg236-1 | blake2s | WLDrivenBlockPlacement | nworst | bound | 2000 | -1.0225 | 230 | 130 | 13 | yes | 0.6505 | open |
| xc7a35tcpg236-1 | blake2s | WLDrivenBlockPlacement | nworst | activity | 2000 | -0.8471 | 460 | 360 | 36 | yes | 1.7385 | open |
| xczu3eg-sbva484-1-i | blake2s | WLDrivenBlockPlacement | nworst | activity | 2000 | 1.0963 | 390 | 290 | 29 | yes | 1.5776 | open |
| xc7a35tcpg236-1 | blake2s | tight | nworst | activity | 2000 | -0.8227 | 290 | 190 | 19 | yes | 0.8625 | open |
| xczu3eg-sbva484-1-i | blake2s | tight | nworst | activity | 2000 | 0.1198 | 270 | 170 | 17 | yes | 0.8343 | open |
| xc7a35tcpg236-1 | blake2s | tightb | nworst | activity | 2000 | -0.5322 | 210 | 110 | 11 | yes | 0.6419 | open |
| xczu3eg-sbva484-1-i | chacha | Default | nworst | activity | 2000 | 0.7206 | 230 | 130 | 13 | yes | 1.353 | open |
| xc7a35tcpg236-1 | chacha | Explore | nworst | activity | 2000 | -1.1773 | 170 | 70 | 7 | yes | 0.2587 | open |
| xczu3eg-sbva484-1-i | chacha | Explore | nworst | activity | 2000 | 0.7206 | 230 | 130 | 13 | yes | 1.353 | open |
| xc7a35tcpg236-1 | chacha | ExtraNetDelay_high | nworst | activity | 2000 | -0.7504 | 120 | 20 | 2 | yes | 0.1065 | open |
| xczu3eg-sbva484-1-i | chacha | ExtraNetDelay_high | nworst | activity | 2000 | 0.7391 | 170 | 70 | 7 | yes | 0.9582 | open |
| xc7a35tcpg236-1 | chacha | ExtraTimingOpt | nworst | bound | 2000 | -0.6131 | 150 | 50 | 5 | yes | 0.4303 | open |
| xc7a35tcpg236-1 | chacha | ExtraTimingOpt | nworst | activity | 2000 | -0.5202 | 250 | 150 | 15 | yes | 1.1023 | open |
| xczu3eg-sbva484-1-i | chacha | ExtraTimingOpt | nworst | activity | 2000 | 0.7812 | 170 | 70 | 7 | yes | 0.5508 | open |
| xc7a35tcpg236-1 | chacha | WLDrivenBlockPlacement | nworst | activity | 2000 | -0.5117 | 120 | 20 | 2 | yes | 0.0325 | open |
| xczu3eg-sbva484-1-i | chacha | tight | nworst | activity | 2000 | 0.2387 | 320 | 220 | 22 | yes | 1.512 | open |
| xczu3eg-sbva484-1-i | chacha | tightb | nworst | activity | 2000 | -0.0025 | 230 | 130 | 13 | yes | 0.7415 | open |
| xc7a35tcpg236-1 | sha256 | Explore | nworst | activity | 2000 | -0.4133 | 110 | 10 | 1 | yes | 0.1349 | open |
| xc7a35tcpg236-1 | sha256 | ExtraNetDelay_high | nworst | activity | 2000 | -0.3924 | 140 | 40 | 4 | yes | 0.6192 | open |
| xc7a35tcpg236-1 | sha256 | ExtraTimingOpt | nworst | activity | 2000 | 0.0876 | 130 | 30 | 3 | yes | 1.1934 | open |
| xczu3eg-sbva484-1-i | sha256 | ExtraTimingOpt | nworst | activity | 2000 | 0.5832 | 110 | 10 | 1 | yes | 0.1113 | open |
| xc7a35tcpg236-1 | sha256 | WLDrivenBlockPlacement | nworst | activity | 2000 | -0.4603 | 130 | 30 | 3 | yes | 0.6482 | open |
| xc7a35tcpg236-1 | sha512 | Default | nworst | activity | 2000 | -0.9655 | 140 | 40 | 4 | yes | 0.3136 | open |
| xczu3eg-sbva484-1-i | sha512 | Default | nworst | activity | 2000 | 0.756 | 110 | 10 | 1 | yes | 0.1782 | open |
| xc7a35tcpg236-1 | sha512 | Explore | nworst | activity | 2000 | -0.7045 | 200 | 100 | 10 | yes | 1.1011 | open |
| xczu3eg-sbva484-1-i | sha512 | Explore | nworst | activity | 2000 | 0.756 | 110 | 10 | 1 | yes | 0.1782 | open |
| xc7a35tcpg236-1 | sha512 | ExtraNetDelay_high | nworst | activity | 2000 | -0.5725 | 160 | 60 | 6 | yes | 0.8999 | open |
| xczu3eg-sbva484-1-i | sha512 | ExtraNetDelay_high | nworst | activity | 2000 | 0.3274 | 230 | 130 | 13 | yes | 1.9695 | open |
| xc7a35tcpg236-1 | sha512 | ExtraTimingOpt | nworst | activity | 2000 | -0.6877 | 110 | 10 | 1 | yes | 0.3091 | open |
| xczu3eg-sbva484-1-i | sha512 | ExtraTimingOpt | nworst | activity | 2000 | 0.4876 | 210 | 110 | 11 | yes | 1.4118 | open |
| xc7a35tcpg236-1 | sha512 | WLDrivenBlockPlacement | nworst | activity | 2000 | -0.7467 | 130 | 30 | 3 | yes | 0.5455 | open |
| xczu3eg-sbva484-1-i | sha512 | WLDrivenBlockPlacement | nworst | activity | 2000 | 0.7346 | 250 | 150 | 15 | yes | 1.3197 | open |
| xc7a35tcpg236-1 | sha512 | tight | nworst | activity | 2000 | -0.5206 | 140 | 40 | 4 | yes | 0.3957 | open |
| xczu3eg-sbva484-1-i | sha512 | tight | nworst | activity | 2000 | 0.4084 | 220 | 120 | 12 | yes | 1.111 | open |
| xczu3eg-sbva484-1-i | sha512 | tightb | nworst | activity | 2000 | 0.0045 | 170 | 70 | 7 | yes | 0.7021 | open |

## Provenance

Sources:

- Lorenz et al., ICCAD 2010; studies S19, S26 (method), S29 (margins), S32 (design_paths list)

Inputs (SHA-256):

- `scripts/s26_checks_v2.py` 6dd0592d1eb50b8d
- `scripts/s34_deep_completeness.py` 9ba8e7eefd7038e8
- `studies/S29_idle_spread_tightb/implementations.csv` a6fe85a41bad7105
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/deep_paths.csv` 3c5c32fecc9cc681
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/deep_paths.csv` adb26015b96ac0ef

Outputs: listed with SHA-256 in `study.json`.
