# S29: Implementation spread with the idle workload, reproduction of S28, and shortest-period implementations

| | |
|---|---|
| Study | S29 |
| Status | complete |
| Started (UTC) | 2026-11-18T18:28:58+00:00 |
| Finished (UTC) | 2026-11-18T18:32:03+00:00 |
| Implemented by | claude-fable-5-2 (configured session model; Claude Code, Anthropic) |
| Code commit | `9f0a123002` (uncommitted changes in src/scripts/params) |
| Command | `python3 scripts/s29_idle_spread_tightb.py <spreadwl a35t> <spreadwl zu3eg> <tightb a35t> <tightb zu3eg>` |
| Python / numpy | 3.13.18 / 2.5.3 |

**Question.** Do the S28 implementations reproduce when rebuilt; how much does the margin of an idle design change between implementations (S27 assumed a factor 1); and does the margin relative to the critical delay change when the period is pushed to the shortest one that meets timing?

## Findings

1. **The implementations of S28 are reproduced exactly.** All 72 rebuilt implementations have the same final
   period and WNS; the bound margin is identical and the random-workload activity margin agrees within 0.0005
   percentage points. (The two additional spread runs of 2026-10-31 with activity-13 also repeat every pass of the
   runs of 2026-10-28.) Vivado 2025.2.1 is deterministic on this machine, so an implementation can be rebuilt
   for a further workload instead of being stored.
2. **Idle workload: the margin of most designs does not depend on the implementation.** Per design the largest
   over the smallest margin is 1.05 (28 nm) and 1.07 (16 nm) in the median; the ratio to the design median has
   P5-P95 0.97-1.02 (28 nm) and 0.96-1.10 (16 nm). The worst aged path of an idle bus design is fully
   quasi-static (share 1.0) in every implementation, so the margin equals the bound and inherits its stability.
3. **picorv32 is the exception, also when idle.** Its idle firmware loop keeps part of the processor toggling:
   16 nm 1.70-2.92 % of the critical delay over five implementations (max/min 1.72), 28 nm 3.59-4.49 %
   (1.25). At 16 nm the reference (Default) implementation is the lowest: 0.65 of the design median for idle and
   0.59 for random. S27's assumption of a factor 1 for idle workloads was therefore wrong for this design.
4. **'tightb' reaches the shortest period within |WNS| <= 2.1 % of P on every design** (the old 'tight' ended at
   2.8-9.4 % on xczu3eg). On xczu3eg the shortest met period is much shorter than the two-pass P - WNS:
   critical delay 0.65-0.94 of the two-pass value, median 0.83 (aes 3.24 ns instead of 5.00 ns, picorv32
   1.64 ns instead of 2.33 ns). On xc7a35t it is 0.85-1.04, median 1.02. P - WNS of a two-pass
   implementation is therefore the critical delay of that implementation, not the shortest period the design
   can meet.
5. **The margin in % of the critical delay survives tight closure.** Bound: tightb / Default 1.01 (28 nm) and 1.04
   (16 nm) in the median, at most 1.10. Activity, random workload: median 1.01 and 1.05; idle 0.99 and 1.04.
   Exceptions follow the quasi-static share of the worst aged path, as in S28: picorv32 at 16 nm 2.32 % against
   1.12 % (random; share 0.67 against 0.06) and 2.82 % against 1.70 % (idle), aes at 16 nm 1.64 % against 1.39 %.
   In picoseconds the margin shrinks with the critical delay.
6. **Medians over designs.** Random workload: design medians 3.82 % (28 nm) and 1.22 % (16 nm); Default
   implementations 3.65 % and 1.09 %; tightb 3.82 % and 1.17 %. Idle: 4.60 % and 2.99 %; Default 4.60 % and 2.99 %;
   tightb 4.57 % and 3.06 %.
7. **SAIF coverage.** The share of path nets with a SAIF value is 1.0 except picorv32 (0.98-1.0; tightb on
   xczu3eg 0.934). The unmatched nets are the write-data and write-enable nets inside the distributed-RAM
   register file (cpuregs_reg_r1_*/DI*, /WE: 12 of 161 path nets of the tightb implementation), which the
   functional simulation netlist does not expose. They take the largest duty factor (conservative). If they
   toggled (D(0.5)) instead, the picorv32 tightb margins on xczu3eg would be 1.91 % instead of 2.32 % (random)
   and 2.42 % instead of 2.82 % (idle); the 'tight' implementation of S28 does not change (1.88 %, 2.63 %). The
   picorv32 16 nm values of the shortest-period implementation therefore carry a bracket of -18 %.

## Part 1: the S28 implementations reproduce (reproduction.csv)

All 72 rebuilt implementations: 72 have the same final period and WNS as in S28; the bound margin
differs by at most 0.0000 percentage points and the random-workload activity margin by at most 0.0005
(aes 'tight' on xc7a35t had no valid SAIF in S28 and is simulated here for the first time: the snapshot check
of activity-13 rejected simulations at P = 10 ns).

## Part 2: spread between implementations, random and idle workload (spread.csv, summary.csv)

Margin in % of the fresh critical delay; 18 identical implementations counted once.

| part | design | workload | n | min | median | max | max/min | CV | Default | Default/median | lowest | highest | static share min | max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | idle | 6 | 4.094 | 4.19 | 4.283 | 1.046 | 0.014 | 4.224 | 1.008 | WLDrivenBlockPlacement | Explore | 1.0 | 1.0 |
| xc7a35tcpg236-1 | aes | random | 6 | 3.614 | 3.956 | 4.001 | 1.107 | 0.0343 | 3.614 | 0.913 | Default | tight | 0.128 | 0.223 |
| xc7a35tcpg236-1 | blake2s | idle | 5 | 4.53 | 4.621 | 4.715 | 1.041 | 0.0132 | 4.621 | 1.0 | WLDrivenBlockPlacement | ExtraTimingOpt | 1.0 | 1.0 |
| xc7a35tcpg236-1 | blake2s | random | 5 | 3.668 | 3.69 | 3.819 | 1.041 | 0.015 | 3.69 | 1.0 | ExtraNetDelay_high | ExtraTimingOpt | 0.0 | 0.0 |
| xc7a35tcpg236-1 | chacha | idle | 5 | 4.639 | 4.674 | 4.745 | 1.023 | 0.0078 | 4.639 | 0.993 | Default | WLDrivenBlockPlacement | 1.0 | 1.0 |
| xc7a35tcpg236-1 | chacha | random | 5 | 4.273 | 4.309 | 4.414 | 1.033 | 0.0113 | 4.273 | 0.992 | Default | WLDrivenBlockPlacement | 0.0 | 0.0 |
| xc7a35tcpg236-1 | picorv32 | idle | 6 | 3.59 | 4.367 | 4.494 | 1.252 | 0.0722 | 4.386 | 1.004 | ExtraNetDelay_high | Explore | 1.0 | 1.0 |
| xc7a35tcpg236-1 | picorv32 | random | 6 | 3.042 | 4.159 | 4.393 | 1.444 | 0.1105 | 4.183 | 1.006 | ExtraNetDelay_high | tight | 0.0 | 0.776 |
| xc7a35tcpg236-1 | sha256 | idle | 5 | 4.465 | 4.587 | 4.772 | 1.069 | 0.0226 | 4.587 | 1.0 | ExtraNetDelay_high | Explore | 1.0 | 1.0 |
| xc7a35tcpg236-1 | sha256 | random | 5 | 3.385 | 3.45 | 3.545 | 1.047 | 0.0183 | 3.431 | 0.994 | ExtraNetDelay_high | Explore | 0.0 | 0.0 |
| xc7a35tcpg236-1 | sha512 | idle | 6 | 4.49 | 4.671 | 4.727 | 1.053 | 0.018 | 4.667 | 0.999 | Explore | ExtraNetDelay_high | 1.0 | 1.0 |
| xc7a35tcpg236-1 | sha512 | random | 6 | 3.443 | 3.559 | 3.589 | 1.043 | 0.0159 | 3.566 | 1.002 | WLDrivenBlockPlacement | ExtraNetDelay_high | 0.0 | 0.0 |
| xczu3eg-sbva484-1-i | aes | idle | 5 | 2.547 | 2.658 | 2.749 | 1.079 | 0.0309 | 2.658 | 1.0 | ExtraNetDelay_high | tight | 1.0 | 1.0 |
| xczu3eg-sbva484-1-i | aes | random | 5 | 0.806 | 1.476 | 1.533 | 1.903 | 0.2028 | 1.393 | 0.944 | ExtraNetDelay_high | tight | 0.0 | 0.184 |
| xczu3eg-sbva484-1-i | blake2s | idle | 5 | 2.942 | 2.99 | 3.103 | 1.055 | 0.0217 | 2.99 | 1.0 | ExtraNetDelay_high | ExtraTimingOpt | 1.0 | 1.0 |
| xczu3eg-sbva484-1-i | blake2s | random | 5 | 1.034 | 1.058 | 1.06 | 1.025 | 0.0094 | 1.06 | 1.002 | ExtraNetDelay_high | Default | 0.0 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | idle | 5 | 2.919 | 3.033 | 3.147 | 1.078 | 0.0251 | 2.983 | 0.983 | ExtraTimingOpt | tight | 1.0 | 1.0 |
| xczu3eg-sbva484-1-i | chacha | random | 5 | 1.305 | 1.379 | 1.424 | 1.091 | 0.0334 | 1.339 | 0.971 | ExtraTimingOpt | WLDrivenBlockPlacement | 0.0 | 0.0 |
| xczu3eg-sbva484-1-i | picorv32 | idle | 5 | 1.698 | 2.625 | 2.916 | 1.717 | 0.1743 | 1.698 | 0.647 | Default | ExtraNetDelay_high | 0.461 | 1.0 |
| xczu3eg-sbva484-1-i | picorv32 | random | 5 | 1.117 | 1.882 | 2.42 | 2.166 | 0.2307 | 1.117 | 0.594 | Default | ExtraTimingOpt | 0.061 | 0.866 |
| xczu3eg-sbva484-1-i | sha256 | idle | 5 | 2.935 | 2.989 | 3.038 | 1.035 | 0.0114 | 3.009 | 1.007 | WLDrivenBlockPlacement | tight | 1.0 | 1.0 |
| xczu3eg-sbva484-1-i | sha256 | random | 5 | 0.858 | 0.887 | 0.918 | 1.07 | 0.0253 | 0.858 | 0.967 | Default | ExtraNetDelay_high | 0.0 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | idle | 5 | 2.956 | 3.006 | 3.038 | 1.028 | 0.0103 | 3.038 | 1.011 | tight | Default | 1.0 | 1.0 |
| xczu3eg-sbva484-1-i | sha512 | random | 5 | 0.864 | 0.916 | 0.934 | 1.081 | 0.0301 | 0.934 | 1.019 | tight | Default | 0.0 | 0.0 |

| part | workload | designs | implementations | median of design medians | median of Default | median max/min | largest max/min | factor min | P5 | P95 | max |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | random | 6 | 33 | 3.823 | 3.652 | 1.045 | 1.444 | 0.731 | 0.967 | 1.028 | 1.056 |
| xc7a35tcpg236-1 | idle | 6 | 33 | 4.604 | 4.604 | 1.05 | 1.252 | 0.822 | 0.974 | 1.023 | 1.04 |
| xczu3eg-sbva484-1-i | random | 6 | 30 | 1.219 | 1.089 | 1.086 | 2.166 | 0.546 | 0.594 | 1.129 | 1.286 |
| xczu3eg-sbva484-1-i | idle | 6 | 30 | 2.99 | 2.987 | 1.067 | 1.717 | 0.647 | 0.958 | 1.101 | 1.111 |

The factor is the margin of an implementation over the median of its design and workload.

## Part 3: shortest-period implementations (tightb.csv, tightb_summary.csv)

| part | design | workload | P ns | WNS ns | WNS % of P | old tight WNS % | crit ns | Default crit ns | crit / Default | bound % | Default bound % | bound / Default | activity % | Default activity % | activity / Default | activity / spread median | inside spread | static share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | idle | 10.0 | 0.104 | 1.04 | 1.04 | 9.896 | 9.549 | 1.036 | 4.569 | 4.383 | 1.042 | 4.148 | 4.224 | 0.982 | 0.99 | yes | 1.0 |
| xc7a35tcpg236-1 | aes | random | 10.0 | 0.104 | 1.04 | 1.04 | 9.896 | 9.549 | 1.036 | 4.569 | 4.383 | 1.042 | 4.001 | 3.614 | 1.107 | 1.011 | yes | 0.183 |
| xc7a35tcpg236-1 | blake2s | idle | 17.023 | 0.084 | 0.49 | -1.31 | 16.939 | 16.496 | 1.027 | 4.771 | 4.794 | 0.995 | 4.532 | 4.621 | 0.981 | 0.981 | yes | 1.0 |
| xc7a35tcpg236-1 | blake2s | random | 17.023 | 0.084 | 0.49 | -1.31 | 16.939 | 16.496 | 1.027 | 4.771 | 4.794 | 0.995 | 3.638 | 3.69 | 0.986 | 0.986 | no | 0.0 |
| xc7a35tcpg236-1 | chacha | idle | 14.051 | 0.057 | 0.41 | -1.79 | 13.994 | 13.849 | 1.01 | 4.887 | 4.951 | 0.987 | 4.593 | 4.639 | 0.99 | 0.983 | no | 1.0 |
| xc7a35tcpg236-1 | chacha | random | 14.051 | 0.057 | 0.41 | -1.79 | 13.994 | 13.849 | 1.01 | 4.887 | 4.951 | 0.987 | 4.293 | 4.273 | 1.005 | 0.996 | yes | 0.0 |
| xc7a35tcpg236-1 | picorv32 | idle | 5.127 | 0.092 | 1.79 | 2.95 | 5.035 | 5.902 | 0.853 | 4.903 | 4.793 | 1.023 | 4.725 | 4.386 | 1.077 | 1.082 | no | 1.0 |
| xc7a35tcpg236-1 | picorv32 | random | 5.127 | 0.092 | 1.79 | 2.95 | 5.035 | 5.902 | 0.853 | 4.903 | 4.793 | 1.023 | 4.386 | 4.183 | 1.049 | 1.055 | yes | 0.357 |
| xc7a35tcpg236-1 | sha256 | idle | 12.411 | 0.107 | 0.86 | -1.37 | 12.304 | 12.293 | 1.001 | 4.913 | 4.846 | 1.014 | 4.55 | 4.587 | 0.992 | 0.992 | yes | 1.0 |
| xc7a35tcpg236-1 | sha256 | random | 12.411 | 0.107 | 0.86 | -1.37 | 12.304 | 12.293 | 1.001 | 4.913 | 4.846 | 1.014 | 3.498 | 3.431 | 1.02 | 1.014 | yes | 0.0 |
| xc7a35tcpg236-1 | sha512 | idle | 14.31 | 0.163 | 1.14 | -0.24 | 14.147 | 13.698 | 1.033 | 4.917 | 4.925 | 0.998 | 4.675 | 4.667 | 1.002 | 1.001 | yes | 1.0 |
| xc7a35tcpg236-1 | sha512 | random | 14.31 | 0.163 | 1.14 | -0.24 | 14.147 | 13.698 | 1.033 | 4.917 | 4.925 | 0.998 | 3.558 | 3.566 | 0.998 | 1.0 | yes | 0.0 |
| xczu3eg-sbva484-1-i | aes | idle | 3.315 | 0.071 | 2.14 | 7.59 | 3.244 | 4.999 | 0.649 | 3.062 | 2.777 | 1.103 | 3.062 | 2.658 | 1.152 | 1.152 | no | 1.0 |
| xczu3eg-sbva484-1-i | aes | random | 3.315 | 0.071 | 2.14 | 7.59 | 3.244 | 4.999 | 0.649 | 3.062 | 2.777 | 1.103 | 1.64 | 1.393 | 1.177 | 1.111 | no | 0.17 |
| xczu3eg-sbva484-1-i | blake2s | idle | 6.732 | 0.033 | 0.49 | 2.76 | 6.699 | 7.143 | 0.938 | 2.98 | 2.99 | 0.997 | 2.942 | 2.99 | 0.984 | 0.984 | yes | 1.0 |
| xczu3eg-sbva484-1-i | blake2s | random | 6.732 | 0.033 | 0.49 | 2.76 | 6.699 | 7.143 | 0.938 | 2.98 | 2.99 | 0.997 | 0.968 | 1.06 | 0.913 | 0.915 | no | 0.0 |
| xczu3eg-sbva484-1-i | chacha | idle | 5.383 | 0.07 | 1.3 | 5.53 | 5.313 | 6.004 | 0.885 | 3.133 | 3.037 | 1.031 | 3.062 | 2.983 | 1.027 | 1.01 | yes | 1.0 |
| xczu3eg-sbva484-1-i | chacha | random | 5.383 | 0.07 | 1.3 | 5.53 | 5.313 | 6.004 | 0.885 | 3.133 | 3.037 | 1.031 | 1.365 | 1.339 | 1.019 | 0.99 | yes | 0.0 |
| xczu3eg-sbva484-1-i | picorv32 | idle | 1.651 | 0.009 | 0.55 | 9.43 | 1.642 | 2.329 | 0.705 | 2.823 | 2.699 | 1.046 | 2.823 | 1.698 | 1.662 | 1.075 | yes | 1.0 |
| xczu3eg-sbva484-1-i | picorv32 | random | 1.651 | 0.009 | 0.55 | 9.43 | 1.642 | 2.329 | 0.705 | 2.823 | 2.699 | 1.046 | 2.32 | 1.117 | 2.077 | 1.233 | yes | 0.674 |
| xczu3eg-sbva484-1-i | sha256 | idle | 4.776 | 0.039 | 0.82 | 5.85 | 4.737 | 5.734 | 0.826 | 3.132 | 3.023 | 1.036 | 3.132 | 3.009 | 1.041 | 1.048 | no | 1.0 |
| xczu3eg-sbva484-1-i | sha256 | random | 4.776 | 0.039 | 0.82 | 5.85 | 4.737 | 5.734 | 0.826 | 3.132 | 3.023 | 1.036 | 0.916 | 0.858 | 1.068 | 1.033 | yes | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | idle | 5.508 | 0.057 | 1.03 | 7.26 | 5.451 | 6.526 | 0.835 | 3.18 | 3.064 | 1.038 | 3.138 | 3.038 | 1.033 | 1.044 | no | 1.0 |
| xczu3eg-sbva484-1-i | sha512 | random | 5.508 | 0.057 | 1.03 | 7.26 | 5.451 | 6.526 | 0.835 | 3.18 | 3.064 | 1.038 | 0.963 | 0.934 | 1.031 | 1.051 | no | 0.0 |

| part | workload | designs | largest WNS % of P | median crit / Default | smallest crit / Default | median bound / Default | min | max | median activity / Default | min | max | median tightb activity % | median Default activity % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | random | 6 | 1.79 | 1.018 | 0.853 | 1.006 | 0.987 | 1.042 | 1.012 | 0.986 | 1.107 | 3.82 | 3.652 |
| xc7a35tcpg236-1 | idle | 6 | 1.79 | 1.018 | 0.853 | 1.006 | 0.987 | 1.042 | 0.991 | 0.981 | 1.077 | 4.572 | 4.604 |
| xczu3eg-sbva484-1-i | random | 6 | 2.14 | 0.831 | 0.649 | 1.037 | 0.997 | 1.103 | 1.05 | 0.913 | 2.077 | 1.167 | 1.089 |
| xczu3eg-sbva484-1-i | idle | 6 | 2.14 | 0.831 | 0.649 | 1.037 | 0.997 | 1.103 | 1.037 | 0.984 | 1.662 | 3.062 | 2.987 |

## Per implementation (implementations.csv)

| part | design | impl | workload | P ns | WNS ns | WNS % of P | crit ns | SAIF share | bound % | activity % | static share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | Default | idle | 9.896 | 0.347 | 3.51 | 9.549 | 1.0 | 4.383 | 4.224 | 1.0 |
| xc7a35tcpg236-1 | aes | Default | random | 9.896 | 0.347 | 3.51 | 9.549 | 1.0 | 4.383 | 3.614 | 0.128 |
| xc7a35tcpg236-1 | aes | Explore | idle | 9.939 | 0.262 | 2.64 | 9.677 | 1.0 | 4.583 | 4.283 | 1.0 |
| xc7a35tcpg236-1 | aes | Explore | random | 9.939 | 0.262 | 2.64 | 9.677 | 1.0 | 4.583 | 3.995 | 0.167 |
| xc7a35tcpg236-1 | aes | ExtraTimingOpt | idle | 9.92 | -0.006 | -0.06 | 9.926 | 1.0 | 4.405 | 4.186 | 1.0 |
| xc7a35tcpg236-1 | aes | ExtraTimingOpt | random | 9.92 | -0.006 | -0.06 | 9.926 | 1.0 | 4.405 | 3.949 | 0.223 |
| xc7a35tcpg236-1 | aes | ExtraNetDelay_high | idle | 10.022 | 0.078 | 0.78 | 9.944 | 1.0 | 4.632 | 4.193 | 1.0 |
| xc7a35tcpg236-1 | aes | ExtraNetDelay_high | random | 10.022 | 0.078 | 0.78 | 9.944 | 1.0 | 4.632 | 3.963 | 0.194 |
| xc7a35tcpg236-1 | aes | WLDrivenBlockPlacement | idle | 9.763 | 0.192 | 1.97 | 9.571 | 1.0 | 4.375 | 4.094 | 1.0 |
| xc7a35tcpg236-1 | aes | WLDrivenBlockPlacement | random | 9.763 | 0.192 | 1.97 | 9.571 | 1.0 | 4.375 | 3.924 | 0.14 |
| xc7a35tcpg236-1 | aes | tight | idle | 10.0 | 0.104 | 1.04 | 9.896 | 1.0 | 4.569 | 4.148 | 1.0 |
| xc7a35tcpg236-1 | aes | tight | random | 10.0 | 0.104 | 1.04 | 9.896 | 1.0 | 4.569 | 4.001 | 0.183 |
| xc7a35tcpg236-1 | aes | tightb | idle | 10.0 | 0.104 | 1.04 | 9.896 | 1.0 | 4.569 | 4.148 | 1.0 |
| xc7a35tcpg236-1 | aes | tightb | random | 10.0 | 0.104 | 1.04 | 9.896 | 1.0 | 4.569 | 4.001 | 0.183 |
| xc7a35tcpg236-1 | blake2s | Default | idle | 16.282 | -0.214 | -1.31 | 16.496 | 1.0 | 4.794 | 4.621 | 1.0 |
| xc7a35tcpg236-1 | blake2s | Default | random | 16.282 | -0.214 | -1.31 | 16.496 | 1.0 | 4.794 | 3.69 | 0.0 |
| xc7a35tcpg236-1 | blake2s | Explore | idle | 16.145 | -0.482 | -2.99 | 16.627 | 1.0 | 4.828 | 4.653 | 1.0 |
| xc7a35tcpg236-1 | blake2s | Explore | random | 16.145 | -0.482 | -2.99 | 16.627 | 1.0 | 4.828 | 3.725 | 0.0 |
| xc7a35tcpg236-1 | blake2s | ExtraTimingOpt | idle | 15.77 | -0.165 | -1.05 | 15.935 | 1.0 | 4.968 | 4.715 | 1.0 |
| xc7a35tcpg236-1 | blake2s | ExtraTimingOpt | random | 15.77 | -0.165 | -1.05 | 15.935 | 1.0 | 4.968 | 3.819 | 0.0 |
| xc7a35tcpg236-1 | blake2s | ExtraNetDelay_high | idle | 15.515 | -0.434 | -2.8 | 15.949 | 1.0 | 4.776 | 4.603 | 1.0 |
| xc7a35tcpg236-1 | blake2s | ExtraNetDelay_high | random | 15.515 | -0.434 | -2.8 | 15.949 | 1.0 | 4.776 | 3.668 | 0.0 |
| xc7a35tcpg236-1 | blake2s | WLDrivenBlockPlacement | idle | 15.866 | -0.255 | -1.61 | 16.121 | 1.0 | 4.761 | 4.53 | 1.0 |
| xc7a35tcpg236-1 | blake2s | WLDrivenBlockPlacement | random | 15.866 | -0.255 | -1.61 | 16.121 | 1.0 | 4.761 | 3.673 | 0.0 |
| xc7a35tcpg236-1 | blake2s | tight | idle | 16.282 | -0.214 | -1.31 | 16.496 | 1.0 | 4.794 | 4.621 | 1.0 |
| xc7a35tcpg236-1 | blake2s | tight | random | 16.282 | -0.214 | -1.31 | 16.496 | 1.0 | 4.794 | 3.69 | 0.0 |
| xc7a35tcpg236-1 | blake2s | tightb | idle | 17.023 | 0.084 | 0.49 | 16.939 | 1.0 | 4.771 | 4.532 | 1.0 |
| xc7a35tcpg236-1 | blake2s | tightb | random | 17.023 | 0.084 | 0.49 | 16.939 | 1.0 | 4.771 | 3.638 | 0.0 |
| xc7a35tcpg236-1 | chacha | Default | idle | 13.605 | -0.244 | -1.79 | 13.849 | 1.0 | 4.951 | 4.639 | 1.0 |
| xc7a35tcpg236-1 | chacha | Default | random | 13.605 | -0.244 | -1.79 | 13.849 | 1.0 | 4.951 | 4.273 | 0.0 |
| xc7a35tcpg236-1 | chacha | Explore | idle | 13.599 | -0.563 | -4.14 | 14.162 | 1.0 | 5.02 | 4.704 | 1.0 |
| xc7a35tcpg236-1 | chacha | Explore | random | 13.599 | -0.563 | -4.14 | 14.162 | 1.0 | 5.02 | 4.338 | 0.0 |
| xc7a35tcpg236-1 | chacha | ExtraTimingOpt | idle | 13.889 | 0.075 | 0.54 | 13.814 | 1.0 | 4.981 | 4.674 | 1.0 |
| xc7a35tcpg236-1 | chacha | ExtraTimingOpt | random | 13.889 | 0.075 | 0.54 | 13.814 | 1.0 | 4.981 | 4.309 | 0.0 |
| xc7a35tcpg236-1 | chacha | ExtraNetDelay_high | idle | 13.739 | -0.154 | -1.12 | 13.893 | 1.0 | 4.971 | 4.665 | 1.0 |
| xc7a35tcpg236-1 | chacha | ExtraNetDelay_high | random | 13.739 | -0.154 | -1.12 | 13.893 | 1.0 | 4.971 | 4.293 | 0.0 |
| xc7a35tcpg236-1 | chacha | WLDrivenBlockPlacement | idle | 13.603 | 0.085 | 0.62 | 13.518 | 1.0 | 5.048 | 4.745 | 1.0 |
| xc7a35tcpg236-1 | chacha | WLDrivenBlockPlacement | random | 13.603 | 0.085 | 0.62 | 13.518 | 1.0 | 5.048 | 4.414 | 0.0 |
| xc7a35tcpg236-1 | chacha | tight | idle | 13.605 | -0.244 | -1.79 | 13.849 | 1.0 | 4.951 | 4.639 | 1.0 |
| xc7a35tcpg236-1 | chacha | tight | random | 13.605 | -0.244 | -1.79 | 13.849 | 1.0 | 4.951 | 4.273 | 0.0 |
| xc7a35tcpg236-1 | chacha | tightb | idle | 14.051 | 0.057 | 0.41 | 13.994 | 1.0 | 4.887 | 4.593 | 1.0 |
| xc7a35tcpg236-1 | chacha | tightb | random | 14.051 | 0.057 | 0.41 | 13.994 | 1.0 | 4.887 | 4.293 | 0.0 |
| xc7a35tcpg236-1 | picorv32 | Default | idle | 6.692 | 0.79 | 11.81 | 5.902 | 1.0 | 4.793 | 4.386 | 1.0 |
| xc7a35tcpg236-1 | picorv32 | Default | random | 6.692 | 0.79 | 11.81 | 5.902 | 1.0 | 4.793 | 4.183 | 0.67 |
| xc7a35tcpg236-1 | picorv32 | Explore | idle | 6.692 | 0.648 | 9.68 | 6.044 | 1.0 | 4.852 | 4.494 | 1.0 |
| xc7a35tcpg236-1 | picorv32 | Explore | random | 6.692 | 0.648 | 9.68 | 6.044 | 1.0 | 4.852 | 4.216 | 0.664 |
| xc7a35tcpg236-1 | picorv32 | ExtraTimingOpt | idle | 7.374 | 1.363 | 18.48 | 6.011 | 1.0 | 4.512 | 4.348 | 1.0 |
| xc7a35tcpg236-1 | picorv32 | ExtraTimingOpt | random | 7.374 | 1.363 | 18.48 | 6.011 | 1.0 | 4.512 | 4.053 | 0.485 |
| xc7a35tcpg236-1 | picorv32 | ExtraNetDelay_high | idle | 7.738 | 1.257 | 16.24 | 6.481 | 0.9947 | 3.725 | 3.59 | 1.0 |
| xc7a35tcpg236-1 | picorv32 | ExtraNetDelay_high | random | 7.738 | 1.257 | 16.24 | 6.481 | 0.9947 | 3.725 | 3.042 | 0.0 |
| xc7a35tcpg236-1 | picorv32 | WLDrivenBlockPlacement | idle | 6.729 | 0.667 | 9.91 | 6.062 | 1.0 | 4.541 | 4.256 | 1.0 |
| xc7a35tcpg236-1 | picorv32 | WLDrivenBlockPlacement | random | 6.729 | 0.667 | 9.91 | 6.062 | 1.0 | 4.541 | 4.135 | 0.629 |
| xc7a35tcpg236-1 | picorv32 | tight | idle | 5.618 | 0.166 | 2.95 | 5.452 | 0.9967 | 4.837 | 4.461 | 1.0 |
| xc7a35tcpg236-1 | picorv32 | tight | random | 5.618 | 0.166 | 2.95 | 5.452 | 0.9967 | 4.837 | 4.393 | 0.776 |
| xc7a35tcpg236-1 | picorv32 | tightb | idle | 5.127 | 0.092 | 1.79 | 5.035 | 0.9921 | 4.903 | 4.725 | 1.0 |
| xc7a35tcpg236-1 | picorv32 | tightb | random | 5.127 | 0.092 | 1.79 | 5.035 | 0.9921 | 4.903 | 4.386 | 0.357 |
| xc7a35tcpg236-1 | sha256 | Default | idle | 12.127 | -0.166 | -1.37 | 12.293 | 1.0 | 4.846 | 4.587 | 1.0 |
| xc7a35tcpg236-1 | sha256 | Default | random | 12.127 | -0.166 | -1.37 | 12.293 | 1.0 | 4.846 | 3.431 | 0.0 |
| xc7a35tcpg236-1 | sha256 | Explore | idle | 11.921 | 0.009 | 0.08 | 11.912 | 1.0 | 5.009 | 4.772 | 1.0 |
| xc7a35tcpg236-1 | sha256 | Explore | random | 11.921 | 0.009 | 0.08 | 11.912 | 1.0 | 5.009 | 3.545 | 0.0 |
| xc7a35tcpg236-1 | sha256 | ExtraTimingOpt | idle | 12.123 | 0.489 | 4.03 | 11.634 | 1.0 | 4.856 | 4.582 | 1.0 |
| xc7a35tcpg236-1 | sha256 | ExtraTimingOpt | random | 12.123 | 0.489 | 4.03 | 11.634 | 1.0 | 4.856 | 3.45 | 0.0 |
| xc7a35tcpg236-1 | sha256 | ExtraNetDelay_high | idle | 12.049 | 0.015 | 0.12 | 12.034 | 1.0 | 4.794 | 4.465 | 1.0 |
| xc7a35tcpg236-1 | sha256 | ExtraNetDelay_high | random | 12.049 | 0.015 | 0.12 | 12.034 | 1.0 | 4.794 | 3.385 | 0.0 |
| xc7a35tcpg236-1 | sha256 | WLDrivenBlockPlacement | idle | 11.789 | -0.041 | -0.35 | 11.83 | 1.0 | 5.014 | 4.692 | 1.0 |
| xc7a35tcpg236-1 | sha256 | WLDrivenBlockPlacement | random | 11.789 | -0.041 | -0.35 | 11.83 | 1.0 | 5.014 | 3.544 | 0.0 |
| xc7a35tcpg236-1 | sha256 | tight | idle | 12.127 | -0.166 | -1.37 | 12.293 | 1.0 | 4.846 | 4.587 | 1.0 |
| xc7a35tcpg236-1 | sha256 | tight | random | 12.127 | -0.166 | -1.37 | 12.293 | 1.0 | 4.846 | 3.431 | 0.0 |
| xc7a35tcpg236-1 | sha256 | tightb | idle | 12.411 | 0.107 | 0.86 | 12.304 | 1.0 | 4.913 | 4.55 | 1.0 |
| xc7a35tcpg236-1 | sha256 | tightb | random | 12.411 | 0.107 | 0.86 | 12.304 | 1.0 | 4.913 | 3.498 | 0.0 |
| xc7a35tcpg236-1 | sha512 | Default | idle | 13.221 | -0.477 | -3.61 | 13.698 | 1.0 | 4.925 | 4.667 | 1.0 |
| xc7a35tcpg236-1 | sha512 | Default | random | 13.221 | -0.477 | -3.61 | 13.698 | 1.0 | 4.925 | 3.566 | 0.0 |
| xc7a35tcpg236-1 | sha512 | Explore | idle | 13.29 | -0.236 | -1.78 | 13.526 | 1.0 | 4.782 | 4.49 | 1.0 |
| xc7a35tcpg236-1 | sha512 | Explore | random | 13.29 | -0.236 | -1.78 | 13.526 | 1.0 | 4.782 | 3.464 | 0.0 |
| xc7a35tcpg236-1 | sha512 | ExtraTimingOpt | idle | 13.163 | -0.21 | -1.6 | 13.373 | 1.0 | 4.995 | 4.696 | 1.0 |
| xc7a35tcpg236-1 | sha512 | ExtraTimingOpt | random | 13.163 | -0.21 | -1.6 | 13.373 | 1.0 | 4.995 | 3.572 | 0.0 |
| xc7a35tcpg236-1 | sha512 | ExtraNetDelay_high | idle | 13.526 | -0.084 | -0.62 | 13.61 | 1.0 | 4.975 | 4.727 | 1.0 |
| xc7a35tcpg236-1 | sha512 | ExtraNetDelay_high | random | 13.526 | -0.084 | -0.62 | 13.61 | 1.0 | 4.975 | 3.589 | 0.0 |
| xc7a35tcpg236-1 | sha512 | WLDrivenBlockPlacement | idle | 13.426 | -0.275 | -2.05 | 13.701 | 1.0 | 4.786 | 4.558 | 1.0 |
| xc7a35tcpg236-1 | sha512 | WLDrivenBlockPlacement | random | 13.426 | -0.275 | -2.05 | 13.701 | 1.0 | 4.786 | 3.443 | 0.0 |
| xc7a35tcpg236-1 | sha512 | tight | idle | 13.698 | -0.033 | -0.24 | 13.731 | 1.0 | 4.935 | 4.674 | 1.0 |
| xc7a35tcpg236-1 | sha512 | tight | random | 13.698 | -0.033 | -0.24 | 13.731 | 1.0 | 4.935 | 3.551 | 0.0 |
| xc7a35tcpg236-1 | sha512 | tightb | idle | 14.31 | 0.163 | 1.14 | 14.147 | 1.0 | 4.917 | 4.675 | 1.0 |
| xc7a35tcpg236-1 | sha512 | tightb | random | 14.31 | 0.163 | 1.14 | 14.147 | 1.0 | 4.917 | 3.558 | 0.0 |
| xczu3eg-sbva484-1-i | aes | Default | idle | 6.495 | 1.496 | 23.03 | 4.999 | 1.0 | 2.777 | 2.658 | 1.0 |
| xczu3eg-sbva484-1-i | aes | Default | random | 6.495 | 1.496 | 23.03 | 4.999 | 1.0 | 2.777 | 1.393 | 0.132 |
| xczu3eg-sbva484-1-i | aes | Explore | idle | 6.495 | 1.496 | 23.03 | 4.999 | 1.0 | 2.777 | 2.658 | 1.0 |
| xczu3eg-sbva484-1-i | aes | Explore | random | 6.495 | 1.496 | 23.03 | 4.999 | 1.0 | 2.777 | 1.393 | 0.132 |
| xczu3eg-sbva484-1-i | aes | ExtraTimingOpt | idle | 6.502 | 1.692 | 26.02 | 4.81 | 1.0 | 2.773 | 2.745 | 1.0 |
| xczu3eg-sbva484-1-i | aes | ExtraTimingOpt | random | 6.502 | 1.692 | 26.02 | 4.81 | 1.0 | 2.773 | 1.501 | 0.141 |
| xczu3eg-sbva484-1-i | aes | ExtraNetDelay_high | idle | 6.618 | 1.614 | 24.39 | 5.004 | 1.0 | 2.63 | 2.547 | 1.0 |
| xczu3eg-sbva484-1-i | aes | ExtraNetDelay_high | random | 6.618 | 1.614 | 24.39 | 5.004 | 1.0 | 2.63 | 0.806 | 0.0 |
| xczu3eg-sbva484-1-i | aes | WLDrivenBlockPlacement | idle | 6.467 | 1.341 | 20.74 | 5.126 | 1.0 | 2.685 | 2.583 | 1.0 |
| xczu3eg-sbva484-1-i | aes | WLDrivenBlockPlacement | random | 6.467 | 1.341 | 20.74 | 5.126 | 1.0 | 2.685 | 1.476 | 0.17 |
| xczu3eg-sbva484-1-i | aes | tight | idle | 4.191 | 0.318 | 7.59 | 3.873 | 1.0 | 2.749 | 2.749 | 1.0 |
| xczu3eg-sbva484-1-i | aes | tight | random | 4.191 | 0.318 | 7.59 | 3.873 | 1.0 | 2.749 | 1.533 | 0.184 |
| xczu3eg-sbva484-1-i | aes | tightb | idle | 3.315 | 0.071 | 2.14 | 3.244 | 1.0 | 3.062 | 3.062 | 1.0 |
| xczu3eg-sbva484-1-i | aes | tightb | random | 3.315 | 0.071 | 2.14 | 3.244 | 1.0 | 3.062 | 1.64 | 0.17 |
| xczu3eg-sbva484-1-i | blake2s | Default | idle | 8.04 | 0.897 | 11.16 | 7.143 | 1.0 | 2.99 | 2.99 | 1.0 |
| xczu3eg-sbva484-1-i | blake2s | Default | random | 8.04 | 0.897 | 11.16 | 7.143 | 1.0 | 2.99 | 1.06 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | Explore | idle | 8.04 | 0.897 | 11.16 | 7.143 | 1.0 | 2.99 | 2.99 | 1.0 |
| xczu3eg-sbva484-1-i | blake2s | Explore | random | 8.04 | 0.897 | 11.16 | 7.143 | 1.0 | 2.99 | 1.06 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | ExtraTimingOpt | idle | 7.772 | 0.849 | 10.92 | 6.923 | 1.0 | 3.103 | 3.103 | 1.0 |
| xczu3eg-sbva484-1-i | blake2s | ExtraTimingOpt | random | 7.772 | 0.849 | 10.92 | 6.923 | 1.0 | 3.103 | 1.059 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | ExtraNetDelay_high | idle | 7.807 | 0.761 | 9.75 | 7.046 | 1.0 | 2.98 | 2.942 | 1.0 |
| xczu3eg-sbva484-1-i | blake2s | ExtraNetDelay_high | random | 7.807 | 0.761 | 9.75 | 7.046 | 1.0 | 2.98 | 1.034 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | WLDrivenBlockPlacement | idle | 8.708 | 1.176 | 13.5 | 7.532 | 1.0 | 2.95 | 2.95 | 1.0 |
| xczu3eg-sbva484-1-i | blake2s | WLDrivenBlockPlacement | random | 8.708 | 1.176 | 13.5 | 7.532 | 1.0 | 2.95 | 1.058 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | tight | idle | 6.923 | 0.191 | 2.76 | 6.732 | 1.0 | 3.103 | 3.074 | 1.0 |
| xczu3eg-sbva484-1-i | blake2s | tight | random | 6.923 | 0.191 | 2.76 | 6.732 | 1.0 | 3.103 | 1.058 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | tightb | idle | 6.732 | 0.033 | 0.49 | 6.699 | 1.0 | 2.98 | 2.942 | 1.0 |
| xczu3eg-sbva484-1-i | blake2s | tightb | random | 6.732 | 0.033 | 0.49 | 6.699 | 1.0 | 2.98 | 0.968 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | Default | idle | 6.805 | 0.801 | 11.77 | 6.004 | 1.0 | 3.037 | 2.983 | 1.0 |
| xczu3eg-sbva484-1-i | chacha | Default | random | 6.805 | 0.801 | 11.77 | 6.004 | 1.0 | 3.037 | 1.339 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | Explore | idle | 6.805 | 0.801 | 11.77 | 6.004 | 1.0 | 3.037 | 2.983 | 1.0 |
| xczu3eg-sbva484-1-i | chacha | Explore | random | 6.805 | 0.801 | 11.77 | 6.004 | 1.0 | 3.037 | 1.339 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | ExtraTimingOpt | idle | 6.901 | 0.86 | 12.46 | 6.041 | 1.0 | 2.99 | 2.919 | 1.0 |
| xczu3eg-sbva484-1-i | chacha | ExtraTimingOpt | random | 6.901 | 0.86 | 12.46 | 6.041 | 1.0 | 2.99 | 1.305 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | ExtraNetDelay_high | idle | 6.91 | 0.823 | 11.91 | 6.087 | 1.0 | 3.101 | 3.05 | 1.0 |
| xczu3eg-sbva484-1-i | chacha | ExtraNetDelay_high | random | 6.91 | 0.823 | 11.91 | 6.087 | 1.0 | 3.101 | 1.379 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | WLDrivenBlockPlacement | idle | 6.577 | 0.76 | 11.56 | 5.817 | 1.0 | 3.082 | 3.033 | 1.0 |
| xczu3eg-sbva484-1-i | chacha | WLDrivenBlockPlacement | random | 6.577 | 0.76 | 11.56 | 5.817 | 1.0 | 3.082 | 1.424 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | tight | idle | 5.698 | 0.315 | 5.53 | 5.383 | 1.0 | 3.188 | 3.147 | 1.0 |
| xczu3eg-sbva484-1-i | chacha | tight | random | 5.698 | 0.315 | 5.53 | 5.383 | 1.0 | 3.188 | 1.418 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | tightb | idle | 5.383 | 0.07 | 1.3 | 5.313 | 1.0 | 3.133 | 3.062 | 1.0 |
| xczu3eg-sbva484-1-i | chacha | tightb | random | 5.383 | 0.07 | 1.3 | 5.313 | 1.0 | 3.133 | 1.365 | 0.0 |
| xczu3eg-sbva484-1-i | picorv32 | Default | idle | 3.099 | 0.77 | 24.85 | 2.329 | 0.998 | 2.699 | 1.698 | 0.461 |
| xczu3eg-sbva484-1-i | picorv32 | Default | random | 3.099 | 0.77 | 24.85 | 2.329 | 0.998 | 2.699 | 1.117 | 0.061 |
| xczu3eg-sbva484-1-i | picorv32 | Explore | idle | 3.099 | 0.77 | 24.85 | 2.329 | 0.998 | 2.699 | 1.698 | 0.461 |
| xczu3eg-sbva484-1-i | picorv32 | Explore | random | 3.099 | 0.77 | 24.85 | 2.329 | 0.998 | 2.699 | 1.117 | 0.061 |
| xczu3eg-sbva484-1-i | picorv32 | ExtraTimingOpt | idle | 3.073 | 0.65 | 21.15 | 2.423 | 0.9983 | 2.73 | 2.59 | 1.0 |
| xczu3eg-sbva484-1-i | picorv32 | ExtraTimingOpt | random | 3.073 | 0.65 | 21.15 | 2.423 | 0.9983 | 2.73 | 2.42 | 0.866 |
| xczu3eg-sbva484-1-i | picorv32 | ExtraNetDelay_high | idle | 2.751 | 0.551 | 20.03 | 2.2 | 0.996 | 2.916 | 2.916 | 1.0 |
| xczu3eg-sbva484-1-i | picorv32 | ExtraNetDelay_high | random | 2.751 | 0.551 | 20.03 | 2.2 | 0.996 | 2.916 | 2.124 | 0.309 |
| xczu3eg-sbva484-1-i | picorv32 | WLDrivenBlockPlacement | idle | 2.753 | 0.474 | 17.22 | 2.279 | 0.9964 | 3.078 | 2.891 | 1.0 |
| xczu3eg-sbva484-1-i | picorv32 | WLDrivenBlockPlacement | random | 2.753 | 0.474 | 17.22 | 2.279 | 0.9964 | 3.078 | 1.83 | 0.239 |
| xczu3eg-sbva484-1-i | picorv32 | tight | idle | 1.984 | 0.187 | 9.43 | 1.797 | 0.9798 | 3.053 | 2.625 | 0.946 |
| xczu3eg-sbva484-1-i | picorv32 | tight | random | 1.984 | 0.187 | 9.43 | 1.797 | 0.9798 | 3.053 | 1.882 | 0.378 |
| xczu3eg-sbva484-1-i | picorv32 | tightb | idle | 1.651 | 0.009 | 0.55 | 1.642 | 0.9336 | 2.823 | 2.823 | 1.0 |
| xczu3eg-sbva484-1-i | picorv32 | tightb | random | 1.651 | 0.009 | 0.55 | 1.642 | 0.9336 | 2.823 | 2.32 | 0.674 |
| xczu3eg-sbva484-1-i | sha256 | Default | idle | 6.242 | 0.508 | 8.14 | 5.734 | 1.0 | 3.023 | 3.009 | 1.0 |
| xczu3eg-sbva484-1-i | sha256 | Default | random | 6.242 | 0.508 | 8.14 | 5.734 | 1.0 | 3.023 | 0.858 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | Explore | idle | 6.242 | 0.508 | 8.14 | 5.734 | 1.0 | 3.023 | 3.009 | 1.0 |
| xczu3eg-sbva484-1-i | sha256 | Explore | random | 6.242 | 0.508 | 8.14 | 5.734 | 1.0 | 3.023 | 0.858 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | ExtraTimingOpt | idle | 6.197 | 0.631 | 10.18 | 5.566 | 1.0 | 3.002 | 2.989 | 1.0 |
| xczu3eg-sbva484-1-i | sha256 | ExtraTimingOpt | random | 6.197 | 0.631 | 10.18 | 5.566 | 1.0 | 3.002 | 0.859 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | ExtraNetDelay_high | idle | 5.869 | 0.374 | 6.37 | 5.495 | 1.0 | 3.103 | 2.978 | 1.0 |
| xczu3eg-sbva484-1-i | sha256 | ExtraNetDelay_high | random | 5.869 | 0.374 | 6.37 | 5.495 | 1.0 | 3.103 | 0.918 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | WLDrivenBlockPlacement | idle | 6.377 | 0.671 | 10.52 | 5.706 | 1.0 | 2.989 | 2.935 | 1.0 |
| xczu3eg-sbva484-1-i | sha256 | WLDrivenBlockPlacement | random | 6.377 | 0.671 | 10.52 | 5.706 | 1.0 | 2.989 | 0.89 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | tight | idle | 5.405 | 0.316 | 5.85 | 5.089 | 1.0 | 3.053 | 3.038 | 1.0 |
| xczu3eg-sbva484-1-i | sha256 | tight | random | 5.405 | 0.316 | 5.85 | 5.089 | 1.0 | 3.053 | 0.887 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | tightb | idle | 4.776 | 0.039 | 0.82 | 4.737 | 1.0 | 3.132 | 3.132 | 1.0 |
| xczu3eg-sbva484-1-i | sha256 | tightb | random | 4.776 | 0.039 | 0.82 | 4.737 | 1.0 | 3.132 | 0.916 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | Default | idle | 7.343 | 0.817 | 11.13 | 6.526 | 1.0 | 3.064 | 3.038 | 1.0 |
| xczu3eg-sbva484-1-i | sha512 | Default | random | 7.343 | 0.817 | 11.13 | 6.526 | 1.0 | 3.064 | 0.934 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | Explore | idle | 7.343 | 0.817 | 11.13 | 6.526 | 1.0 | 3.064 | 3.038 | 1.0 |
| xczu3eg-sbva484-1-i | sha512 | Explore | random | 7.343 | 0.817 | 11.13 | 6.526 | 1.0 | 3.064 | 0.934 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | ExtraTimingOpt | idle | 7.311 | 0.55 | 7.52 | 6.761 | 1.0 | 3.028 | 3.006 | 1.0 |
| xczu3eg-sbva484-1-i | sha512 | ExtraTimingOpt | random | 7.311 | 0.55 | 7.52 | 6.761 | 1.0 | 3.028 | 0.923 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | ExtraNetDelay_high | idle | 6.95 | 0.385 | 5.54 | 6.565 | 1.0 | 2.987 | 2.98 | 1.0 |
| xczu3eg-sbva484-1-i | sha512 | ExtraNetDelay_high | random | 6.95 | 0.385 | 5.54 | 6.565 | 1.0 | 2.987 | 0.878 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | WLDrivenBlockPlacement | idle | 7.385 | 0.795 | 10.77 | 6.59 | 1.0 | 3.083 | 3.031 | 1.0 |
| xczu3eg-sbva484-1-i | sha512 | WLDrivenBlockPlacement | random | 7.385 | 0.795 | 10.77 | 6.59 | 1.0 | 3.083 | 0.916 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | tight | idle | 6.318 | 0.459 | 7.26 | 5.859 | 1.0 | 2.962 | 2.956 | 1.0 |
| xczu3eg-sbva484-1-i | sha512 | tight | random | 6.318 | 0.459 | 7.26 | 5.859 | 1.0 | 2.962 | 0.864 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | tightb | idle | 5.508 | 0.057 | 1.03 | 5.451 | 1.0 | 3.18 | 3.138 | 1.0 |
| xczu3eg-sbva484-1-i | sha512 | tightb | random | 5.508 | 0.057 | 1.03 | 5.451 | 1.0 | 3.18 | 0.963 | 0.0 |

## Provenance

Sources:

- Vivado runs 20261102T093407Z_activity_spreadwl_a35t, 20261103T165536Z_activity_spreadwl_zu3eg, 20261104T115256Z_activity_tightb_a35t, 20261104T133544Z_activity_tightb_zu3eg (run_activity.tcl activity-14)
- Studies S15, S22, S28; docs/review_2026-10-31/REVIEW.md items B3, B7 and V2, V3

Inputs (SHA-256):

- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T093407Z_activity_spreadwl_a35t/arcs.csv` b5bf4499f9146c9a
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T093407Z_activity_spreadwl_a35t/design_paths.csv` 2a32804f2440d6cc
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T093407Z_activity_spreadwl_a35t/net_activity.csv` 5e8543253e23f1d4
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T093407Z_activity_spreadwl_a35t/periods.csv` 2a8422c0757def57
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261103T165536Z_activity_spreadwl_zu3eg/arcs.csv` 5b63a68c4785d851
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261103T165536Z_activity_spreadwl_zu3eg/design_paths.csv` 90f0e8d4816db1f6
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261103T165536Z_activity_spreadwl_zu3eg/net_activity.csv` cd6f4525ac99a764
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261103T165536Z_activity_spreadwl_zu3eg/periods.csv` 052e13b635e3d149
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T115256Z_activity_tightb_a35t/arcs.csv` ea3586c086bea602
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T115256Z_activity_tightb_a35t/design_paths.csv` d77f8aa0ec44a6b3
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T115256Z_activity_tightb_a35t/net_activity.csv` 2b30a711f9853240
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T115256Z_activity_tightb_a35t/periods.csv` 42c218b5c80d33ef
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T133544Z_activity_tightb_zu3eg/arcs.csv` 7ea5ae0912c9eaa1
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T133544Z_activity_tightb_zu3eg/design_paths.csv` c06ddda2e0df0326
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T133544Z_activity_tightb_zu3eg/net_activity.csv` 8580967c71c3a679
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T133544Z_activity_tightb_zu3eg/periods.csv` f47098e36090f526
- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `scripts/s15_element_model_v2.py` 4dc776e91e5f2b69
- `scripts/s28_implementation_spread.py` 0c2c60556ee74b8a
- `scripts/s29_idle_spread_tightb.py` a3e4f2be75679ca6
- `studies/S28_implementation_spread/implementations.csv` 116e17cfff9bbf45

Outputs: listed with SHA-256 in `study.json`.
