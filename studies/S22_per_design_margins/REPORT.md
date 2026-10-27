# S22: End-of-life margins per design, normalised to the critical delay, and the spread between implementations

| | |
|---|---|
| Study | S22 |
| Status | complete |
| Started (UTC) | 2026-10-27T21:17:45+00:00 |
| Finished (UTC) | 2026-10-27T21:17:45+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `c056eb4c66` (uncommitted changes in src/scripts/params) |
| Command | `s22_per_design_margins.py` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** Counted once per design rather than per re-run, and normalised to the fresh critical delay P - WNS instead of the period P, how large are the bound and activity-aware margins of S15, and how much do they move when the same design is implemented again?

## Method
See the module docstring. 160 design-conditions of S15 fall into 18 implementations
(implementations.csv). The reference implementation of a design is the one used by the activity studies (most
conditions); the clock tier of run_activity.tcl (HD.CLK_SRC on the clock port, study S10) re-implemented
AES, picorv32 and SHA-256 on both parts, which gives the only second implementation of a design with the same
workloads. Random-workload re-runs of one netlist (simulation length 50-800 us, five LFSR seeds, functional and
timing simulation) are reduced to their median; their range is listed (per_design.csv, activity_range).

## Results
Implementations (WNS in % of the period: 28 nm -3.6 to 12.4 %, 16 nm
8.1 to 24.9 %):

| part | design | P ns | WNS ns | WNS % P | conditions | distinct activity margins | bound % P | bound % crit | runs |
|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | 9.775 | 0.429 | 4.39 | 1 | 1 | 4.281 | 4.477 | clock_a35t |
| xc7a35tcpg236-1 | aes | 9.896 | 0.347 | 3.51 | 28 | 16 | 4.229 | 4.383 | activity wl_a35t tim_a35t simlen_a35t mix_a35t mit_a35t seeds_a35t kpaths_a35t power_a35t |
| xc7a35tcpg236-1 | blake2s | 16.282 | -0.214 | -1.31 | 3 | 3 | 4.857 | 4.794 | act6_a35t |
| xc7a35tcpg236-1 | chacha | 13.605 | -0.244 | -1.79 | 3 | 3 | 5.04 | 4.951 | act6_a35t |
| xc7a35tcpg236-1 | picorv32 | 6.692 | 0.79 | 11.81 | 13 | 8 | 4.227 | 4.793 | activity wl_a35t tim_a35t simlen_a35t kpaths_a35t power_a35t |
| xc7a35tcpg236-1 | picorv32 | 6.809 | 0.842 | 12.37 | 1 | 1 | 4.128 | 4.71 | clock_a35t |
| xc7a35tcpg236-1 | sha256 | 12.067 | -0.184 | -1.52 | 1 | 1 | 4.941 | 4.867 | clock_a35t |
| xc7a35tcpg236-1 | sha256 | 12.127 | -0.166 | -1.37 | 26 | 16 | 4.912 | 4.846 | activity wl_a35t simlen_a35t mix_a35t mit_a35t seeds_a35t kpaths_a35t power_a35t |
| xc7a35tcpg236-1 | sha512 | 13.221 | -0.477 | -3.61 | 3 | 3 | 5.103 | 4.925 | act6_a35t |
| xczu3eg-sbva484-1-i | aes | 6.495 | 1.496 | 23.03 | 28 | 16 | 2.138 | 2.777 | act_zu3eg wl_zu3eg tim_zu3eg simlen_zu3eg mix_zu3eg mit_zu3eg seeds_zu3eg kpaths_zu3eg power_zu3eg |
| xczu3eg-sbva484-1-i | aes | 6.516 | 1.549 | 23.77 | 1 | 1 | 2.01 | 2.636 | clock_zu3eg |
| xczu3eg-sbva484-1-i | blake2s | 8.04 | 0.897 | 11.16 | 3 | 3 | 2.656 | 2.99 | act6_zu3eg |
| xczu3eg-sbva484-1-i | chacha | 6.805 | 0.801 | 11.77 | 3 | 3 | 2.68 | 3.037 | act6_zu3eg |
| xczu3eg-sbva484-1-i | picorv32 | 3.007 | 0.666 | 22.15 | 1 | 1 | 2.2 | 2.825 | clock_zu3eg |
| xczu3eg-sbva484-1-i | picorv32 | 3.099 | 0.77 | 24.85 | 13 | 8 | 2.028 | 2.699 | act_zu3eg wl_zu3eg tim_zu3eg simlen_zu3eg kpaths_zu3eg power_zu3eg |
| xczu3eg-sbva484-1-i | sha256 | 6.242 | 0.508 | 8.14 | 28 | 16 | 2.777 | 3.023 | act_zu3eg wl_zu3eg tim_zu3eg simlen_zu3eg mix_zu3eg mit_zu3eg seeds_zu3eg kpaths_zu3eg power_zu3eg |
| xczu3eg-sbva484-1-i | sha256 | 6.272 | 0.619 | 9.87 | 1 | 1 | 2.665 | 2.957 | clock_zu3eg |
| xczu3eg-sbva484-1-i | sha512 | 7.343 | 0.817 | 11.13 | 3 | 3 | 2.724 | 3.064 | act6_zu3eg |

Medians over designs (one value per design, reference implementation):

| part | workload | designs | bound % P | range | activity % P | range | bound % crit | range | activity % crit | range | removed % | range |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | random | 6 | 4.885 | 4.23-5.10 | 3.651 | 3.46-4.34 | 4.82 | 4.38-4.95 | 3.633 | 3.41-4.26 | 20.7 | 12.7-29.6 |
| xc7a35tcpg236-1 | constant | 6 | 4.885 | 4.23-5.10 | 4.03 | 3.53-4.48 | 4.82 | 4.38-4.95 | 4.02 | 3.65-4.41 | 16.3 | 11.0-18.9 |
| xc7a35tcpg236-1 | idle | 6 | 4.885 | 4.23-5.10 | 4.665 | 3.87-4.84 | 4.82 | 4.38-4.95 | 4.604 | 4.22-4.67 | 5.3 | 3.6-8.5 |
| xczu3eg-sbva484-1-i | random | 6 | 2.668 | 2.03-2.78 | 0.885 | 0.79-1.19 | 3.006 | 2.70-3.06 | 1.082 | 0.86-1.40 | 61.8 | 49.8-71.7 |
| xczu3eg-sbva484-1-i | constant | 6 | 2.668 | 2.03-2.78 | 1.085 | 0.84-1.36 | 3.006 | 2.70-3.06 | 1.276 | 1.11-1.54 | 55.7 | 46.3-63.4 |
| xczu3eg-sbva484-1-i | idle | 6 | 2.668 | 2.03-2.78 | 2.644 | 1.28-2.76 | 3.006 | 2.70-3.06 | 2.987 | 1.70-3.04 | 1.3 | 0.0-37.1 |

For comparison, medians over all S15 conditions (as in the paper of 2026-10-27):

| part | conditions | bound % P | activity % P | bound % crit | activity % crit |
|---|---|---|---|---|---|
| xc7a35tcpg236-1 | 79 | 4.229 | 3.526 | 4.793 | 3.621 |
| xczu3eg-sbva484-1-i | 81 | 2.138 | 0.996 | 2.777 | 1.12 |

Per design and workload (per_design.csv):

| part | design | workload | n | P | WNS | bound % P | activity % P | activity range | bound % crit | activity % crit |
|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | random | 9 | 9.896 | 0.347 | 4.229 | 3.489 | 3.489-3.489 | 4.383 | 3.616 |
| xc7a35tcpg236-1 | aes | constant | 1 | 9.896 | 0.347 | 4.229 | 3.526 | 3.526-3.526 | 4.383 | 3.654 |
| xc7a35tcpg236-1 | aes | idle | 3 | 9.896 | 0.347 | 4.229 | 4.076 | 4.076-4.076 | 4.383 | 4.224 |
| xc7a35tcpg236-1 | blake2s | random | 1 | 16.282 | -0.214 | 4.857 | 3.699 | 3.699-3.699 | 4.794 | 3.651 |
| xc7a35tcpg236-1 | blake2s | constant | 1 | 16.282 | -0.214 | 4.857 | 4.077 | 4.077-4.077 | 4.794 | 4.024 |
| xc7a35tcpg236-1 | blake2s | idle | 1 | 16.282 | -0.214 | 4.857 | 4.681 | 4.681-4.681 | 4.794 | 4.621 |
| xc7a35tcpg236-1 | chacha | random | 1 | 13.605 | -0.244 | 5.04 | 4.339 | 4.339-4.339 | 4.951 | 4.262 |
| xc7a35tcpg236-1 | chacha | constant | 1 | 13.605 | -0.244 | 5.04 | 4.484 | 4.484-4.484 | 4.951 | 4.405 |
| xc7a35tcpg236-1 | chacha | idle | 1 | 13.605 | -0.244 | 5.04 | 4.723 | 4.723-4.723 | 4.951 | 4.639 |
| xc7a35tcpg236-1 | picorv32 | random | 6 | 6.692 | 0.79 | 4.227 | 3.691 | 3.691-3.691 | 4.793 | 4.184 |
| xc7a35tcpg236-1 | picorv32 | constant | 1 | 6.692 | 0.79 | 4.227 | 3.746 | 3.746-3.746 | 4.793 | 4.247 |
| xc7a35tcpg236-1 | picorv32 | idle | 1 | 6.692 | 0.79 | 4.227 | 3.868 | 3.868-3.868 | 4.793 | 4.386 |
| xc7a35tcpg236-1 | sha256 | random | 8 | 12.127 | -0.166 | 4.912 | 3.46 | 3.460-3.460 | 4.846 | 3.413 |
| xc7a35tcpg236-1 | sha256 | constant | 1 | 12.127 | -0.166 | 4.912 | 3.982 | 3.982-3.982 | 4.846 | 3.928 |
| xc7a35tcpg236-1 | sha256 | idle | 3 | 12.127 | -0.166 | 4.912 | 4.65 | 4.650-4.650 | 4.846 | 4.587 |
| xc7a35tcpg236-1 | sha512 | random | 1 | 13.221 | -0.477 | 5.103 | 3.612 | 3.612-3.612 | 4.925 | 3.487 |
| xc7a35tcpg236-1 | sha512 | constant | 1 | 13.221 | -0.477 | 5.103 | 4.161 | 4.161-4.161 | 4.925 | 4.016 |
| xc7a35tcpg236-1 | sha512 | idle | 1 | 13.221 | -0.477 | 5.103 | 4.836 | 4.836-4.836 | 4.925 | 4.667 |
| xczu3eg-sbva484-1-i | aes | random | 9 | 6.495 | 1.496 | 2.138 | 1.074 | 1.074-1.074 | 2.777 | 1.395 |
| xczu3eg-sbva484-1-i | aes | constant | 1 | 6.495 | 1.496 | 2.138 | 1.148 | 1.148-1.148 | 2.777 | 1.491 |
| xczu3eg-sbva484-1-i | aes | idle | 3 | 6.495 | 1.496 | 2.138 | 2.046 | 2.046-2.046 | 2.777 | 2.658 |
| xczu3eg-sbva484-1-i | blake2s | random | 1 | 8.04 | 0.897 | 2.656 | 0.93 | 0.930-0.930 | 2.99 | 1.047 |
| xczu3eg-sbva484-1-i | blake2s | constant | 1 | 8.04 | 0.897 | 2.656 | 1.364 | 1.364-1.364 | 2.99 | 1.536 |
| xczu3eg-sbva484-1-i | blake2s | idle | 1 | 8.04 | 0.897 | 2.656 | 2.656 | 2.656-2.656 | 2.99 | 2.99 |
| xczu3eg-sbva484-1-i | chacha | random | 1 | 6.805 | 0.801 | 2.68 | 1.187 | 1.187-1.187 | 3.037 | 1.346 |
| xczu3eg-sbva484-1-i | chacha | constant | 1 | 6.805 | 0.801 | 2.68 | 1.263 | 1.263-1.263 | 3.037 | 1.432 |
| xczu3eg-sbva484-1-i | chacha | idle | 1 | 6.805 | 0.801 | 2.68 | 2.632 | 2.632-2.632 | 3.037 | 2.983 |
| xczu3eg-sbva484-1-i | picorv32 | random | 6 | 3.099 | 0.77 | 2.028 | 0.839 | 0.839-0.839 | 2.699 | 1.116 |
| xczu3eg-sbva484-1-i | picorv32 | constant | 1 | 3.099 | 0.77 | 2.028 | 0.841 | 0.841-0.841 | 2.699 | 1.119 |
| xczu3eg-sbva484-1-i | picorv32 | idle | 1 | 3.099 | 0.77 | 2.028 | 1.276 | 1.276-1.276 | 2.699 | 1.697 |
| xczu3eg-sbva484-1-i | sha256 | random | 9 | 6.242 | 0.508 | 2.777 | 0.787 | 0.787-0.787 | 3.023 | 0.857 |
| xczu3eg-sbva484-1-i | sha256 | constant | 1 | 6.242 | 0.508 | 2.777 | 1.022 | 1.022-1.022 | 3.023 | 1.113 |
| xczu3eg-sbva484-1-i | sha256 | idle | 3 | 6.242 | 0.508 | 2.777 | 2.764 | 2.764-2.764 | 3.023 | 3.009 |
| xczu3eg-sbva484-1-i | sha512 | random | 1 | 7.343 | 0.817 | 2.724 | 0.816 | 0.816-0.816 | 3.064 | 0.918 |
| xczu3eg-sbva484-1-i | sha512 | constant | 1 | 7.343 | 0.817 | 2.724 | 0.996 | 0.996-0.996 | 3.064 | 1.12 |
| xczu3eg-sbva484-1-i | sha512 | idle | 1 | 7.343 | 0.817 | 2.724 | 2.7 | 2.700-2.700 | 3.064 | 3.038 |

Second implementation of the same design (implementation_spread.csv; random workload):

| part | design | wl | ref P | ref WNS | other P | other WNS | runs | bound ref | bound other | change % | act ref | act other | change % | act crit ref | act crit other | change % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | random | 9.896 | 0.347 | 9.775 | 0.429 | clock_a35t | 4.229 | 4.281 | 1.2 | 3.489 | 3.65 | 4.6 | 3.616 | 3.817 | 5.6 |
| xc7a35tcpg236-1 | picorv32 | random | 6.692 | 0.79 | 6.809 | 0.842 | clock_a35t | 4.227 | 4.128 | -2.4 | 3.691 | 3.611 | -2.2 | 4.184 | 4.12 | -1.5 |
| xc7a35tcpg236-1 | sha256 | random | 12.127 | -0.166 | 12.067 | -0.184 | clock_a35t | 4.912 | 4.941 | 0.6 | 3.46 | 3.483 | 0.7 | 3.413 | 3.431 | 0.5 |
| xczu3eg-sbva484-1-i | aes | random | 6.495 | 1.496 | 6.516 | 1.549 | clock_zu3eg | 2.138 | 2.01 | -6.0 | 1.074 | 0.612 | -43.0 | 1.395 | 0.803 | -42.5 |
| xczu3eg-sbva484-1-i | picorv32 | random | 3.099 | 0.77 | 3.007 | 0.666 | clock_zu3eg | 2.028 | 2.2 | 8.4 | 0.839 | 1.331 | 58.7 | 1.116 | 1.71 | 53.2 |
| xczu3eg-sbva484-1-i | sha256 | random | 6.242 | 0.508 | 6.272 | 0.619 | clock_zu3eg | 2.777 | 2.665 | -4.0 | 0.787 | 0.79 | 0.3 | 0.857 | 0.876 | 2.2 |

## Findings
1. Per design (random workload), the medians over the six designs are: 28 nm bound 4.88 % of P,
   activity 3.65 %; 16 nm bound 2.67 %, activity 0.89 %
   (paper of 2026-10-27, medians over conditions: 4.23 / 3.53 / 2.14 / 1.00 %).
2. Normalised to the fresh critical delay P - WNS: 28 nm bound 4.82 %, activity
   3.63 %; 16 nm bound 3.01 %, activity 1.08 %. On 28 nm
   the normalisation matters little (WNS within -3.6 to 12.4 % of P); on 16 nm the fresh
   designs keep 8.1-24.9 % of P unused, so the margin relative to the critical delay is
   the one a tightly timed design needs.
3. Activity removes a median 21 % (12.7-29.6 %) of the bound on 28 nm and
   62 % (49.8-71.7 %) on 16 nm, per design, random workload.
4. A second implementation of the same design (clock tier) changes the activity-aware margin by
   0-59 % in relative terms (6 design-part pairs); on 16 nm by up to
   59 %. This is the only implementation spread the existing
   runs contain; one extra implementation per design is not enough to give it a distribution (needs new runs with
   SAIF per implementation).

## Limitations
- The clock-tier implementation differs from the reference by a constraint (HD.CLK_SRC), not by a placer seed or
  directive; it is one sample of implementation variability, not a distribution.
- Margins relative to P - WNS assume that the fresh period could be shortened to P - WNS without changing the
  implementation; a re-implementation at that period would differ (R-2 alternative: iterate the period in Vivado).

## Provenance

Sources:

- Study S15 margins.csv (model v2, 20 y, 100 degC; 28 nm 1.05 V, 16 nm 0.876 V)
- docs/review_2026-10-28/SYNTHESIS.md items R-1, R-2, R-3; R8 (period normalisation), R9 F2, R10 items 1-2

Inputs (SHA-256):

- `scripts/s22_per_design_margins.py` a07cffd3cd21eec3
- `studies/S15_element_model_v2/margins.csv` 6912018994c5233a

Outputs: listed with SHA-256 in `study.json`.
