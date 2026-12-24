# S34: Path completeness over the deep rise/fall/nworst endpoint lists

| | |
|---|---|
| Study | S34 (run 1) |
| Status | complete |
| Started (UTC) | 2026-12-24T15:28:27+00:00 |
| Finished (UTC) | 2026-12-24T15:28:29+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `541b66f14c` (uncommitted changes in src/scripts/params) |
| Command | `python3 scripts/s34_deep_completeness.py <20261120T111536Z_activity_deep_a35t> <20261122T100058Z_activity_deep_zu3eg>` |
| Python / numpy | 3.13.18 / 2.5.3 |

**Question.** Does any endpoint in the 2000-endpoint rise, fall or nworst lists of the deep runs, beyond the 100 reported paths, have a Lorenz bound below the aged WNS of S29?

## Result

| part | set | case | implementations | complete | open | largest candidates beyond 100 | largest possible margin increase (pp of critical delay) | open cases |
|---|---|---|---|---|---|---|---|---|
| xczu3eg-sbva484-1-i | rise | bound | 41 | 41 | 0 | 0 | 0.0 |  |
| xczu3eg-sbva484-1-i | rise | activity | 41 | 41 | 0 | 0 | 0.0 |  |
| xczu3eg-sbva484-1-i | fall | bound | 41 | 41 | 0 | 0 | 0.0 |  |
| xczu3eg-sbva484-1-i | fall | activity | 41 | 41 | 0 | 0 | 0.0 |  |
| xczu3eg-sbva484-1-i | nworst | bound | 41 | 41 | 0 | 0 | 0.0 |  |
| xczu3eg-sbva484-1-i | nworst | activity | 41 | 14 | 27 | 382 | 1.9695 | aes.Default aes.Explore aes.ExtraNetDelay_high aes.ExtraTimingOpt aes.WLDrivenBlockPlacement aes.tight aes.tightb blake2s.Default blake2s.Explore blake2s.ExtraNetDelay_high blake2s.ExtraTimingOpt blake2s.WLDrivenBlockPlacement blake2s.tight chacha.Default chacha.Explore chacha.ExtraNetDelay_high chacha.ExtraTimingOpt chacha.tight chacha.tightb sha256.ExtraTimingOpt sha512.Default sha512.Explore sha512.ExtraNetDelay_high sha512.ExtraTimingOpt sha512.WLDrivenBlockPlacement sha512.tight sha512.tightb |

a_max: 28 nm 0.06103, 16 nm 0.04325. Aged WNS from the S29 margins (random
workload) of the same implementation; the deep run must have the same period and WNS (within 2 ps), otherwise
the implementation is in unmatched.csv (14 implementations). The bound gives every element the
largest duty and frequency factor, so 'open' means 'cannot be excluded', not 'is worse'.

## Rise and fall lists (rise_fall.csv)

Largest slack difference between the rising-edge and the falling-edge path to the same endpoint over all
implementations: 0.0 ns (55 implementations). Vivado reports the same slack for both edges, so an
edge-resolved ageing model cannot take a different fresh path per edge from these runs.

## Open cases (completeness.csv)

| part | design | impl | set | case | exported_endpoints | aged_wns_ns | candidate_endpoints | candidates_beyond_100 | list_closed | largest_possible_margin_increase_pp | status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xczu3eg-sbva484-1-i | aes | Default | nworst | activity | 2000 | 1.4264 | 114 | 14 | yes | 0.1359 | open |
| xczu3eg-sbva484-1-i | aes | Explore | nworst | activity | 2000 | 1.4264 | 114 | 14 | yes | 0.1359 | open |
| xczu3eg-sbva484-1-i | aes | ExtraNetDelay_high | nworst | activity | 2000 | 1.5737 | 190 | 90 | yes | 0.9342 | open |
| xczu3eg-sbva484-1-i | aes | ExtraTimingOpt | nworst | activity | 2000 | 1.6198 | 104 | 4 | yes | 0.0698 | open |
| xczu3eg-sbva484-1-i | aes | WLDrivenBlockPlacement | nworst | activity | 2000 | 1.2653 | 102 | 2 | yes | 0.1832 | open |
| xczu3eg-sbva484-1-i | aes | tight | nworst | activity | 2000 | 0.2586 | 224 | 124 | yes | 1.1492 | open |
| xczu3eg-sbva484-1-i | aes | tightb | nworst | activity | 2000 | 0.0178 | 482 | 382 | yes | 1.3668 | open |
| xczu3eg-sbva484-1-i | blake2s | Default | nworst | activity | 2000 | 0.8213 | 270 | 170 | yes | 1.4981 | open |
| xczu3eg-sbva484-1-i | blake2s | Explore | nworst | activity | 2000 | 0.8213 | 270 | 170 | yes | 1.4981 | open |
| xczu3eg-sbva484-1-i | blake2s | ExtraNetDelay_high | nworst | activity | 2000 | 0.6881 | 320 | 220 | yes | 1.2481 | open |
| xczu3eg-sbva484-1-i | blake2s | ExtraTimingOpt | nworst | activity | 2000 | 0.7757 | 250 | 150 | yes | 0.8703 | open |
| xczu3eg-sbva484-1-i | blake2s | WLDrivenBlockPlacement | nworst | activity | 2000 | 1.0963 | 390 | 290 | yes | 1.5776 | open |
| xczu3eg-sbva484-1-i | blake2s | tight | nworst | activity | 2000 | 0.1198 | 270 | 170 | yes | 0.8343 | open |
| xczu3eg-sbva484-1-i | chacha | Default | nworst | activity | 2000 | 0.7206 | 230 | 130 | yes | 1.353 | open |
| xczu3eg-sbva484-1-i | chacha | Explore | nworst | activity | 2000 | 0.7206 | 230 | 130 | yes | 1.353 | open |
| xczu3eg-sbva484-1-i | chacha | ExtraNetDelay_high | nworst | activity | 2000 | 0.7391 | 170 | 70 | yes | 0.9582 | open |
| xczu3eg-sbva484-1-i | chacha | ExtraTimingOpt | nworst | activity | 2000 | 0.7812 | 170 | 70 | yes | 0.5508 | open |
| xczu3eg-sbva484-1-i | chacha | tight | nworst | activity | 2000 | 0.2387 | 320 | 220 | yes | 1.512 | open |
| xczu3eg-sbva484-1-i | chacha | tightb | nworst | activity | 2000 | -0.0025 | 230 | 130 | yes | 0.7415 | open |
| xczu3eg-sbva484-1-i | sha256 | ExtraTimingOpt | nworst | activity | 2000 | 0.5832 | 110 | 10 | yes | 0.1113 | open |
| xczu3eg-sbva484-1-i | sha512 | Default | nworst | activity | 2000 | 0.756 | 110 | 10 | yes | 0.1782 | open |
| xczu3eg-sbva484-1-i | sha512 | Explore | nworst | activity | 2000 | 0.756 | 110 | 10 | yes | 0.1782 | open |
| xczu3eg-sbva484-1-i | sha512 | ExtraNetDelay_high | nworst | activity | 2000 | 0.3274 | 230 | 130 | yes | 1.9695 | open |
| xczu3eg-sbva484-1-i | sha512 | ExtraTimingOpt | nworst | activity | 2000 | 0.4876 | 210 | 110 | yes | 1.4118 | open |
| xczu3eg-sbva484-1-i | sha512 | WLDrivenBlockPlacement | nworst | activity | 2000 | 0.7346 | 250 | 150 | yes | 1.3197 | open |
| xczu3eg-sbva484-1-i | sha512 | tight | nworst | activity | 2000 | 0.4084 | 220 | 120 | yes | 1.111 | open |
| xczu3eg-sbva484-1-i | sha512 | tightb | nworst | activity | 2000 | 0.0045 | 170 | 70 | yes | 0.7021 | open |

## Provenance

Sources:

- Lorenz et al., ICCAD 2010; studies S19, S26 (method), S29 (margins), S32 (design_paths list)

Inputs (SHA-256):

- `scripts/s26_checks_v2.py` 6dd0592d1eb50b8d
- `scripts/s34_deep_completeness.py` eee6ab598c23589e
- `studies/S29_idle_spread_tightb/implementations.csv` a6fe85a41bad7105
- `vivado/local_run/runs/20261120T111536Z_activity_deep_a35t/deep_paths.csv` 3c5c32fecc9cc681
- `vivado/local_run/runs/20261122T100058Z_activity_deep_zu3eg/deep_paths.csv` adb26015b96ac0ef

Outputs: listed with SHA-256 in `study.json`.
