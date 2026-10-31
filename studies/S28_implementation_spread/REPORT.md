# S28: Spread of the end-of-life margin between implementations

| | |
|---|---|
| Study | S28 |
| Status | complete |
| Started (UTC) | 2026-10-31T06:40:47+00:00 |
| Finished (UTC) | 2026-10-31T06:42:40+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `2a3f5d53fc` (uncommitted changes in src/scripts/params) |
| Command | `python3 scripts/s28_implementation_spread.py <a35t spread run> <zu3eg spread run>` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** When the same design is placed and routed six times (five placer directives and a tight period), how much does the end-of-life margin of the element model v2 change, and is the reference implementation of the activity studies typical?

## Findings

1. **Bound margin (no activity): implementation-insensitive.** Per design the six implementations differ by a
   median factor max/min of 1.05 on both parts (CV about 2 %). The one exception is picorv32 on xc7a35t with
   ExtraNetDelay_high (0.80 of the design median).
2. **Activity margin at 28 nm: almost as stable.** Median max/min 1.045; the implementation factor (margin over
   the design median) has P5 0.97 and P95 1.03 over 32 distinct implementations; largest spread picorv32,
   max/min 1.44.
3. **Activity margin at 16 nm: implementation-sensitive in two of six designs.** Median max/min 1.09, but
   picorv32 2.17 (1.12 to 2.42 % of the critical delay) and aes 1.90 (0.81 to 1.53 %). The implementation factor
   over 30 distinct implementations has P5 0.59, median 1.00, P95 1.13.
4. **Mechanism.** The 16 nm duty factor is about 3 for a quasi-static net and close to 1 for a toggling net
   (S15), so the activity margin follows how much of the worst aged path the router builds from quasi-static
   nets. Within the designs where that share varies, the rank correlation of margin and share is 0.90
   (aes, picorv32 at 16 nm) and 0.94 (picorv32 at 28 nm) (correlation.csv). At 28 nm the duty factor spans only
   1.06 to 1.53, so the same mechanism moves the margin much less.
5. **No directive is systematically better or worse.** The median implementation factor of each directive and
   of 'tight' lies between 0.98 and 1.02 on both parts (per_directive.csv); a tighter period changes the
   critical delay but not the margin in % of it.
6. **The reference implementation of the activity studies is typical except picorv32 at 16 nm.** For eleven of
   twelve design-parts the S22 value lies within 0.92-1.01 of the spread median; picorv32 on xczu3eg is at the
   bottom of its spread (0.59 of the median), so S22's 16 nm random-workload activity margin of picorv32 is a low
   implementation, not a typical one. The median over designs of the design medians is 3.82 % (28 nm) and 1.22 %
   (16 nm) of the critical delay, against 3.63 % and 1.08 % for the reference implementations in S22.

## Data

Two Vivado 2025.2.1 runs on the user's machine (run_activity.tcl activity-13, tier spread): six designs (aes,
blake2s, chacha, picorv32, sha256, sha512) on xc7a35tcpg236-1 and xczu3eg-sbva484-1-i, each implemented six
times, 72 implementations in all. Five implementations differ in `place_design -directive` (Default,
Explore, ExtraTimingOpt, ExtraNetDelay_high, WLDrivenBlockPlacement) with the two-pass period of the activity
studies; 'tight' is the Default directive with the period iterated until |WNS| < 2 % of P (at most four passes;
periods.csv). Where the first or second pass already meets that, 'tight' stops early and can equal Default; on
xczu3eg the Explore directive returned the Default result for every design. Implementations with the same
period, WNS and bound margin count once in the spread (duplicates.csv: 9 of 72). Each implementation was
simulated with the random workload; the 100 worst setup paths of the timing report (des_*_Slow.txt) were aged with the element model v2
of S15 (unchanged constants). aes.tight on xc7a35t: the simulation reported 'ERROR simulated snapshot is not this
one' and its activity margin is excluded; the bound (no SAIF) is kept.

Margin m = (WNS - WNS_aged) / (P - WNS), % of the fresh critical delay (S22).

## Per implementation (implementations.csv, all 72 including duplicates)

| part | design | impl | passes | P ns | WNS ns | crit ns | paths | SAIF share | bound % | activity % | worst aged path | static share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | Default | 2 | 9.896 | 0.347 | 9.549 | 100 | 1.0 | 4.383 | 3.614 | 0 | 0.128 |
| xc7a35tcpg236-1 | aes | Explore | 2 | 9.939 | 0.262 | 9.677 | 100 | 1.0 | 4.583 | 3.995 | 0 | 0.167 |
| xc7a35tcpg236-1 | aes | ExtraTimingOpt | 2 | 9.92 | -0.006 | 9.926 | 100 | 1.0 | 4.405 | 3.949 | 2 | 0.223 |
| xc7a35tcpg236-1 | aes | ExtraNetDelay_high | 2 | 10.022 | 0.078 | 9.944 | 100 | 1.0 | 4.632 | 3.963 | 0 | 0.194 |
| xc7a35tcpg236-1 | aes | WLDrivenBlockPlacement | 2 | 9.763 | 0.192 | 9.571 | 100 | 1.0 | 4.375 | 3.924 | 0 | 0.14 |
| xc7a35tcpg236-1 | aes | tight | 1 | 10.0 | 0.104 | 9.896 | 100 | 1.0 | 4.569 |  | 0 | 0.183 |
| xc7a35tcpg236-1 | blake2s | Default | 2 | 16.282 | -0.214 | 16.496 | 100 | 1.0 | 4.794 | 3.69 | 0 | 0.0 |
| xc7a35tcpg236-1 | blake2s | Explore | 2 | 16.145 | -0.482 | 16.627 | 100 | 1.0 | 4.828 | 3.725 | 0 | 0.0 |
| xc7a35tcpg236-1 | blake2s | ExtraTimingOpt | 2 | 15.77 | -0.165 | 15.935 | 100 | 1.0 | 4.968 | 3.819 | 0 | 0.0 |
| xc7a35tcpg236-1 | blake2s | ExtraNetDelay_high | 2 | 15.515 | -0.434 | 15.949 | 100 | 1.0 | 4.776 | 3.668 | 0 | 0.0 |
| xc7a35tcpg236-1 | blake2s | WLDrivenBlockPlacement | 2 | 15.866 | -0.255 | 16.121 | 100 | 1.0 | 4.761 | 3.673 | 0 | 0.0 |
| xc7a35tcpg236-1 | blake2s | tight | 2 | 16.282 | -0.214 | 16.496 | 100 | 1.0 | 4.794 | 3.69 | 0 | 0.0 |
| xc7a35tcpg236-1 | chacha | Default | 2 | 13.605 | -0.244 | 13.849 | 100 | 1.0 | 4.951 | 4.273 | 0 | 0.0 |
| xc7a35tcpg236-1 | chacha | Explore | 2 | 13.599 | -0.563 | 14.162 | 100 | 1.0 | 5.02 | 4.338 | 0 | 0.0 |
| xc7a35tcpg236-1 | chacha | ExtraTimingOpt | 2 | 13.889 | 0.075 | 13.814 | 100 | 1.0 | 4.981 | 4.309 | 0 | 0.0 |
| xc7a35tcpg236-1 | chacha | ExtraNetDelay_high | 2 | 13.739 | -0.154 | 13.893 | 100 | 1.0 | 4.971 | 4.293 | 0 | 0.0 |
| xc7a35tcpg236-1 | chacha | WLDrivenBlockPlacement | 2 | 13.603 | 0.085 | 13.518 | 100 | 1.0 | 5.048 | 4.414 | 0 | 0.0 |
| xc7a35tcpg236-1 | chacha | tight | 2 | 13.605 | -0.244 | 13.849 | 100 | 1.0 | 4.951 | 4.273 | 0 | 0.0 |
| xc7a35tcpg236-1 | picorv32 | Default | 2 | 6.692 | 0.79 | 5.902 | 100 | 1.0 | 4.793 | 4.183 | 0 | 0.67 |
| xc7a35tcpg236-1 | picorv32 | Explore | 2 | 6.692 | 0.648 | 6.044 | 100 | 1.0 | 4.852 | 4.216 | 0 | 0.664 |
| xc7a35tcpg236-1 | picorv32 | ExtraTimingOpt | 2 | 7.374 | 1.363 | 6.011 | 100 | 1.0 | 4.512 | 4.053 | 0 | 0.485 |
| xc7a35tcpg236-1 | picorv32 | ExtraNetDelay_high | 2 | 7.738 | 1.257 | 6.481 | 100 | 0.9947 | 3.725 | 3.042 | 0 | 0.0 |
| xc7a35tcpg236-1 | picorv32 | WLDrivenBlockPlacement | 2 | 6.729 | 0.667 | 6.062 | 100 | 1.0 | 4.541 | 4.135 | 0 | 0.629 |
| xc7a35tcpg236-1 | picorv32 | tight | 4 | 5.618 | 0.166 | 5.452 | 100 | 0.9967 | 4.837 | 4.393 | 0 | 0.776 |
| xc7a35tcpg236-1 | sha256 | Default | 2 | 12.127 | -0.166 | 12.293 | 100 | 1.0 | 4.846 | 3.431 | 0 | 0.0 |
| xc7a35tcpg236-1 | sha256 | Explore | 2 | 11.921 | 0.009 | 11.912 | 100 | 1.0 | 5.009 | 3.545 | 0 | 0.0 |
| xc7a35tcpg236-1 | sha256 | ExtraTimingOpt | 2 | 12.123 | 0.489 | 11.634 | 100 | 1.0 | 4.856 | 3.45 | 0 | 0.0 |
| xc7a35tcpg236-1 | sha256 | ExtraNetDelay_high | 2 | 12.049 | 0.015 | 12.034 | 100 | 1.0 | 4.794 | 3.385 | 0 | 0.0 |
| xc7a35tcpg236-1 | sha256 | WLDrivenBlockPlacement | 2 | 11.789 | -0.041 | 11.83 | 100 | 1.0 | 5.014 | 3.544 | 0 | 0.0 |
| xc7a35tcpg236-1 | sha256 | tight | 2 | 12.127 | -0.166 | 12.293 | 100 | 1.0 | 4.846 | 3.431 | 0 | 0.0 |
| xc7a35tcpg236-1 | sha512 | Default | 2 | 13.221 | -0.477 | 13.698 | 100 | 1.0 | 4.925 | 3.566 | 0 | 0.0 |
| xc7a35tcpg236-1 | sha512 | Explore | 2 | 13.29 | -0.236 | 13.526 | 100 | 1.0 | 4.782 | 3.464 | 0 | 0.0 |
| xc7a35tcpg236-1 | sha512 | ExtraTimingOpt | 2 | 13.163 | -0.21 | 13.373 | 100 | 1.0 | 4.995 | 3.572 | 0 | 0.0 |
| xc7a35tcpg236-1 | sha512 | ExtraNetDelay_high | 2 | 13.526 | -0.084 | 13.61 | 100 | 1.0 | 4.975 | 3.589 | 0 | 0.0 |
| xc7a35tcpg236-1 | sha512 | WLDrivenBlockPlacement | 2 | 13.426 | -0.275 | 13.701 | 100 | 1.0 | 4.786 | 3.443 | 0 | 0.0 |
| xc7a35tcpg236-1 | sha512 | tight | 3 | 13.698 | -0.033 | 13.731 | 100 | 1.0 | 4.935 | 3.551 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | aes | Default | 2 | 6.495 | 1.496 | 4.999 | 100 | 1.0 | 2.777 | 1.393 | 0 | 0.132 |
| xczu3eg-sbva484-1-i | aes | Explore | 2 | 6.495 | 1.496 | 4.999 | 100 | 1.0 | 2.777 | 1.393 | 0 | 0.132 |
| xczu3eg-sbva484-1-i | aes | ExtraTimingOpt | 2 | 6.502 | 1.692 | 4.81 | 100 | 1.0 | 2.773 | 1.501 | 0 | 0.141 |
| xczu3eg-sbva484-1-i | aes | ExtraNetDelay_high | 2 | 6.618 | 1.614 | 5.004 | 100 | 1.0 | 2.63 | 0.806 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | aes | WLDrivenBlockPlacement | 2 | 6.467 | 1.341 | 5.126 | 100 | 1.0 | 2.685 | 1.476 | 0 | 0.17 |
| xczu3eg-sbva484-1-i | aes | tight | 4 | 4.191 | 0.318 | 3.873 | 100 | 1.0 | 2.749 | 1.533 | 0 | 0.184 |
| xczu3eg-sbva484-1-i | blake2s | Default | 2 | 8.04 | 0.897 | 7.143 | 100 | 1.0 | 2.99 | 1.06 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | Explore | 2 | 8.04 | 0.897 | 7.143 | 100 | 1.0 | 2.99 | 1.06 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | ExtraTimingOpt | 2 | 7.772 | 0.849 | 6.923 | 100 | 1.0 | 3.103 | 1.059 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | ExtraNetDelay_high | 2 | 7.807 | 0.761 | 7.046 | 100 | 1.0 | 2.98 | 1.034 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | WLDrivenBlockPlacement | 2 | 8.708 | 1.176 | 7.532 | 100 | 1.0 | 2.95 | 1.058 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | blake2s | tight | 4 | 6.923 | 0.191 | 6.732 | 100 | 1.0 | 3.103 | 1.058 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | Default | 2 | 6.805 | 0.801 | 6.004 | 100 | 1.0 | 3.037 | 1.339 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | Explore | 2 | 6.805 | 0.801 | 6.004 | 100 | 1.0 | 3.037 | 1.339 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | ExtraTimingOpt | 2 | 6.901 | 0.86 | 6.041 | 100 | 1.0 | 2.99 | 1.305 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | ExtraNetDelay_high | 2 | 6.91 | 0.823 | 6.087 | 100 | 1.0 | 3.101 | 1.379 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | WLDrivenBlockPlacement | 2 | 6.577 | 0.76 | 5.817 | 100 | 1.0 | 3.082 | 1.424 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | chacha | tight | 4 | 5.698 | 0.315 | 5.383 | 100 | 1.0 | 3.188 | 1.418 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | picorv32 | Default | 2 | 3.099 | 0.77 | 2.329 | 100 | 0.998 | 2.699 | 1.117 | 0 | 0.061 |
| xczu3eg-sbva484-1-i | picorv32 | Explore | 2 | 3.099 | 0.77 | 2.329 | 100 | 0.998 | 2.699 | 1.117 | 0 | 0.061 |
| xczu3eg-sbva484-1-i | picorv32 | ExtraTimingOpt | 2 | 3.073 | 0.65 | 2.423 | 100 | 0.9983 | 2.73 | 2.42 | 0 | 0.866 |
| xczu3eg-sbva484-1-i | picorv32 | ExtraNetDelay_high | 2 | 2.751 | 0.551 | 2.2 | 100 | 0.996 | 2.916 | 2.124 | 0 | 0.309 |
| xczu3eg-sbva484-1-i | picorv32 | WLDrivenBlockPlacement | 2 | 2.753 | 0.474 | 2.279 | 100 | 0.9964 | 3.078 | 1.83 | 0 | 0.239 |
| xczu3eg-sbva484-1-i | picorv32 | tight | 4 | 1.984 | 0.187 | 1.797 | 100 | 0.9798 | 3.053 | 1.882 | 0 | 0.378 |
| xczu3eg-sbva484-1-i | sha256 | Default | 2 | 6.242 | 0.508 | 5.734 | 100 | 1.0 | 3.023 | 0.858 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | Explore | 2 | 6.242 | 0.508 | 5.734 | 100 | 1.0 | 3.023 | 0.858 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | ExtraTimingOpt | 2 | 6.197 | 0.631 | 5.566 | 100 | 1.0 | 3.002 | 0.859 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | ExtraNetDelay_high | 2 | 5.869 | 0.374 | 5.495 | 100 | 1.0 | 3.103 | 0.918 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | WLDrivenBlockPlacement | 2 | 6.377 | 0.671 | 5.706 | 100 | 1.0 | 2.989 | 0.89 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | sha256 | tight | 4 | 5.405 | 0.316 | 5.089 | 100 | 1.0 | 3.053 | 0.887 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | Default | 2 | 7.343 | 0.817 | 6.526 | 100 | 1.0 | 3.064 | 0.934 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | Explore | 2 | 7.343 | 0.817 | 6.526 | 100 | 1.0 | 3.064 | 0.934 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | ExtraTimingOpt | 2 | 7.311 | 0.55 | 6.761 | 100 | 1.0 | 3.028 | 0.923 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | ExtraNetDelay_high | 2 | 6.95 | 0.385 | 6.565 | 100 | 1.0 | 2.987 | 0.878 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | WLDrivenBlockPlacement | 2 | 7.385 | 0.795 | 6.59 | 100 | 1.0 | 3.083 | 0.916 | 0 | 0.0 |
| xczu3eg-sbva484-1-i | sha512 | tight | 4 | 6.318 | 0.459 | 5.859 | 100 | 1.0 | 2.962 | 0.864 | 0 | 0.0 |

'static share': share of the net delay of the path that is worst after ageing (activity case) carried by
quasi-static nets (SP <= 0.05 or >= 0.95 in the SAIF, or no SAIF value), which take the static factor D(0) or
D(1) (16 nm: up to about 3; 28 nm: 1.36-1.53) instead of D near 1 for toggling nets (S15 duty_factor.csv).

## Correlation of the activity margin with the static share (correlation.csv)

Designs whose static share varies by more than 0.05 between implementations; in the others the worst aged
path has only toggling nets in every implementation.

| part | design | n | static share min | max | Spearman rho |
|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | 5 | 0.128 | 0.223 | 0.6 |
| xc7a35tcpg236-1 | picorv32 | 6 | 0.0 | 0.776 | 0.943 |
| xczu3eg-sbva484-1-i | aes | 5 | 0.0 | 0.184 | 0.9 |
| xczu3eg-sbva484-1-i | picorv32 | 5 | 0.061 | 0.866 | 0.9 |

## Spread per design (spread.csv)

| part | design | case | n | min | median | max | max/min | CV | Default | lowest | highest |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | bound | 6 | 4.375 | 4.487 | 4.632 | 1.059 | 0.0235 | 4.383 | WLDrivenBlockPlacement | ExtraNetDelay_high |
| xc7a35tcpg236-1 | aes | activity | 5 | 3.614 | 3.949 | 3.995 | 1.106 | 0.0359 | 3.614 | Default | Explore |
| xc7a35tcpg236-1 | blake2s | bound | 5 | 4.761 | 4.794 | 4.968 | 1.044 | 0.0155 | 4.794 | WLDrivenBlockPlacement | ExtraTimingOpt |
| xc7a35tcpg236-1 | blake2s | activity | 5 | 3.668 | 3.69 | 3.819 | 1.041 | 0.015 | 3.69 | ExtraNetDelay_high | ExtraTimingOpt |
| xc7a35tcpg236-1 | chacha | bound | 5 | 4.951 | 4.981 | 5.048 | 1.02 | 0.007 | 4.951 | Default | WLDrivenBlockPlacement |
| xc7a35tcpg236-1 | chacha | activity | 5 | 4.273 | 4.309 | 4.414 | 1.033 | 0.0113 | 4.273 | Default | WLDrivenBlockPlacement |
| xc7a35tcpg236-1 | picorv32 | bound | 6 | 3.725 | 4.667 | 4.852 | 1.302 | 0.0859 | 4.793 | ExtraNetDelay_high | Explore |
| xc7a35tcpg236-1 | picorv32 | activity | 6 | 3.042 | 4.159 | 4.393 | 1.444 | 0.1105 | 4.183 | ExtraNetDelay_high | tight |
| xc7a35tcpg236-1 | sha256 | bound | 5 | 4.794 | 4.856 | 5.014 | 1.046 | 0.0185 | 4.846 | ExtraNetDelay_high | WLDrivenBlockPlacement |
| xc7a35tcpg236-1 | sha256 | activity | 5 | 3.385 | 3.45 | 3.545 | 1.047 | 0.0183 | 3.431 | ExtraNetDelay_high | Explore |
| xc7a35tcpg236-1 | sha512 | bound | 6 | 4.782 | 4.93 | 4.995 | 1.045 | 0.0174 | 4.925 | Explore | ExtraTimingOpt |
| xc7a35tcpg236-1 | sha512 | activity | 6 | 3.443 | 3.559 | 3.589 | 1.043 | 0.0159 | 3.566 | WLDrivenBlockPlacement | ExtraNetDelay_high |
| xczu3eg-sbva484-1-i | aes | bound | 5 | 2.63 | 2.749 | 2.777 | 1.056 | 0.021 | 2.777 | ExtraNetDelay_high | Default |
| xczu3eg-sbva484-1-i | aes | activity | 5 | 0.806 | 1.476 | 1.533 | 1.903 | 0.2028 | 1.393 | ExtraNetDelay_high | tight |
| xczu3eg-sbva484-1-i | blake2s | bound | 5 | 2.95 | 2.99 | 3.103 | 1.052 | 0.0214 | 2.99 | WLDrivenBlockPlacement | tight |
| xczu3eg-sbva484-1-i | blake2s | activity | 5 | 1.034 | 1.058 | 1.06 | 1.025 | 0.0094 | 1.06 | ExtraNetDelay_high | Default |
| xczu3eg-sbva484-1-i | chacha | bound | 5 | 2.99 | 3.082 | 3.188 | 1.066 | 0.0215 | 3.037 | ExtraTimingOpt | tight |
| xczu3eg-sbva484-1-i | chacha | activity | 5 | 1.305 | 1.379 | 1.424 | 1.091 | 0.0334 | 1.339 | ExtraTimingOpt | WLDrivenBlockPlacement |
| xczu3eg-sbva484-1-i | picorv32 | bound | 5 | 2.699 | 2.916 | 3.078 | 1.14 | 0.0545 | 2.699 | Default | WLDrivenBlockPlacement |
| xczu3eg-sbva484-1-i | picorv32 | activity | 5 | 1.117 | 1.882 | 2.42 | 2.166 | 0.2307 | 1.117 | Default | ExtraTimingOpt |
| xczu3eg-sbva484-1-i | sha256 | bound | 5 | 2.989 | 3.023 | 3.103 | 1.038 | 0.0135 | 3.023 | WLDrivenBlockPlacement | ExtraNetDelay_high |
| xczu3eg-sbva484-1-i | sha256 | activity | 5 | 0.858 | 0.887 | 0.918 | 1.07 | 0.0253 | 0.858 | Default | ExtraNetDelay_high |
| xczu3eg-sbva484-1-i | sha512 | bound | 5 | 2.962 | 3.028 | 3.083 | 1.041 | 0.0151 | 3.064 | tight | WLDrivenBlockPlacement |
| xczu3eg-sbva484-1-i | sha512 | activity | 5 | 0.864 | 0.916 | 0.934 | 1.081 | 0.0301 | 0.934 | tight | Default |

## Summary (summary.csv)

| part | case | designs | median of medians | median max/min | largest max/min | median CV | largest CV |
|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | bound | 6 | 4.825 | 1.046 | 1.302 | 0.018 | 0.0859 |
| xc7a35tcpg236-1 | activity | 6 | 3.819 | 1.045 | 1.444 | 0.0171 | 0.1105 |
| xczu3eg-sbva484-1-i | bound | 6 | 3.006 | 1.054 | 1.14 | 0.0212 | 0.0545 |
| xczu3eg-sbva484-1-i | activity | 6 | 1.219 | 1.086 | 2.166 | 0.0318 | 0.2307 |

## Implementation factor m / design median (factor_distribution.csv, per_directive.csv)

| part | case | n | min | P5 | P50 | P95 | max |
|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | bound | 33 | 0.798 | 0.97 | 1.0 | 1.036 | 1.04 |
| xc7a35tcpg236-1 | activity | 32 | 0.731 | 0.967 | 1.0 | 1.028 | 1.056 |
| xczu3eg-sbva484-1-i | bound | 30 | 0.926 | 0.936 | 1.0 | 1.047 | 1.056 |
| xczu3eg-sbva484-1-i | activity | 30 | 0.546 | 0.594 | 1.0 | 1.129 | 1.286 |

| part | case | impl | designs | min | median | max |
|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | bound | Default | 6 | 0.977 | 0.998 | 1.027 |
| xc7a35tcpg236-1 | bound | Explore | 6 | 0.97 | 1.015 | 1.04 |
| xc7a35tcpg236-1 | bound | ExtraTimingOpt | 6 | 0.967 | 1.0 | 1.036 |
| xc7a35tcpg236-1 | bound | ExtraNetDelay_high | 6 | 0.798 | 0.997 | 1.032 |
| xc7a35tcpg236-1 | bound | WLDrivenBlockPlacement | 6 | 0.971 | 0.984 | 1.033 |
| xc7a35tcpg236-1 | bound | tight | 3 | 1.001 | 1.018 | 1.036 |
| xc7a35tcpg236-1 | activity | Default | 6 | 0.915 | 0.997 | 1.006 |
| xc7a35tcpg236-1 | activity | Explore | 6 | 0.974 | 1.011 | 1.028 |
| xc7a35tcpg236-1 | activity | ExtraTimingOpt | 6 | 0.974 | 1.0 | 1.035 |
| xc7a35tcpg236-1 | activity | ExtraNetDelay_high | 6 | 0.731 | 0.995 | 1.009 |
| xc7a35tcpg236-1 | activity | WLDrivenBlockPlacement | 6 | 0.967 | 0.995 | 1.027 |
| xc7a35tcpg236-1 | activity | tight | 2 | 0.998 | 1.027 | 1.056 |
| xczu3eg-sbva484-1-i | bound | Default | 6 | 0.926 | 1.0 | 1.012 |
| xczu3eg-sbva484-1-i | bound | ExtraTimingOpt | 6 | 0.936 | 0.997 | 1.038 |
| xczu3eg-sbva484-1-i | bound | ExtraNetDelay_high | 6 | 0.957 | 0.998 | 1.027 |
| xczu3eg-sbva484-1-i | bound | WLDrivenBlockPlacement | 6 | 0.977 | 0.994 | 1.056 |
| xczu3eg-sbva484-1-i | bound | tight | 6 | 0.978 | 1.022 | 1.047 |
| xczu3eg-sbva484-1-i | activity | Default | 6 | 0.594 | 0.969 | 1.02 |
| xczu3eg-sbva484-1-i | activity | ExtraTimingOpt | 6 | 0.946 | 1.004 | 1.286 |
| xczu3eg-sbva484-1-i | activity | ExtraNetDelay_high | 6 | 0.546 | 0.989 | 1.129 |
| xczu3eg-sbva484-1-i | activity | WLDrivenBlockPlacement | 6 | 0.972 | 1.0 | 1.033 |
| xczu3eg-sbva484-1-i | activity | tight | 6 | 0.943 | 1.0 | 1.039 |

## Reference implementation of S22 against the spread (reference_vs_spread.csv)

The S22 value is the activity margin of the implementation used by the activity studies (random workload).

| part | design | S22 ref | min | median | max | inside | ref / median |
|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | 3.616 | 3.614 | 3.949 | 3.995 | yes | 0.916 |
| xc7a35tcpg236-1 | blake2s | 3.651 | 3.668 | 3.69 | 3.819 | no | 0.989 |
| xc7a35tcpg236-1 | chacha | 4.262 | 4.273 | 4.309 | 4.414 | no | 0.989 |
| xc7a35tcpg236-1 | picorv32 | 4.184 | 3.042 | 4.159 | 4.393 | yes | 1.006 |
| xc7a35tcpg236-1 | sha256 | 3.413 | 3.385 | 3.45 | 3.545 | yes | 0.989 |
| xc7a35tcpg236-1 | sha512 | 3.487 | 3.443 | 3.559 | 3.589 | yes | 0.98 |
| xczu3eg-sbva484-1-i | aes | 1.395 | 0.806 | 1.476 | 1.533 | yes | 0.945 |
| xczu3eg-sbva484-1-i | blake2s | 1.047 | 1.034 | 1.058 | 1.06 | yes | 0.99 |
| xczu3eg-sbva484-1-i | chacha | 1.346 | 1.305 | 1.379 | 1.424 | yes | 0.976 |
| xczu3eg-sbva484-1-i | picorv32 | 1.116 | 1.117 | 1.882 | 2.42 | no | 0.593 |
| xczu3eg-sbva484-1-i | sha256 | 0.857 | 0.858 | 0.887 | 0.918 | no | 0.966 |
| xczu3eg-sbva484-1-i | sha512 | 0.918 | 0.864 | 0.916 | 0.934 | yes | 1.002 |

## Provenance

Sources:

- Vivado runs 20261028T073551Z_activity_spread_a35t and 20261028T203546Z_activity_spread_zu3eg (run_activity.tcl activity-13, tier spread, Vivado 2025.2.1)
- Study S15 (element model v2), S22 (normalisation to the critical delay)
- docs/review_2026-10-28/SYNTHESIS.md item R-3

Inputs (SHA-256):

- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261028T073551Z_activity_spread_a35t/arcs.csv` 6c490021bc0b683d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261028T073551Z_activity_spread_a35t/design_paths.csv` 5152ed23a7c39673
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261028T073551Z_activity_spread_a35t/net_activity.csv` 27e3cdf8e4a1cb5f
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261028T073551Z_activity_spread_a35t/periods.csv` 2a8422c0757def57
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261028T203546Z_activity_spread_zu3eg/arcs.csv` de23b71ca7a712e6
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261028T203546Z_activity_spread_zu3eg/design_paths.csv` d82207b280fab709
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261028T203546Z_activity_spread_zu3eg/net_activity.csv` 520cd2883df6e65d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261028T203546Z_activity_spread_zu3eg/periods.csv` 052e13b635e3d149
- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `scripts/s15_element_model_v2.py` 4dc776e91e5f2b69
- `scripts/s28_implementation_spread.py` 0c2c60556ee74b8a
- `studies/S22_per_design_margins/per_design.csv` 3d7655726b0d1434

Outputs: listed with SHA-256 in `study.json`.
