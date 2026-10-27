# S15: Element ageing model v2 on all activity studies

| | |
|---|---|
| Study | S15 |
| Status | complete |
| Started (UTC) | 2026-10-27T10:37:40+00:00 |
| Finished (UTC) | 2026-10-27T10:39:47+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `c29800a051` |
| Command | `s15_element_model_v2.py <runs: 22 activity studies>` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** With the duty acting on the edge factor (continuous, measured), the stress-frequency factor, the corrected 16 nm constants and a SAIF-match guard, how large is the activity-aware end-of-life margin of every design and workload, and how does it compare with model v1?

## Method
Model v2 (module docstring of `scripts/s15_element_model_v2.py`): element ageing
a_e = D(SP_e) F(f_e) g / (1 - f_RO (1 - r)) d_e for logic, times r for routing (net-booked LUT pin delay on
7 series moved to the LUT, as v1). D(SP) = worst-edge drift at duty SP / RO-mean drift of the static stress
that g describes; F = stress-frequency factor. Margin = (WNS - aged WNS) / period over the reported paths.
Cases: v1_static and v1_wp224 (model v1, reproduced); v2_bound (largest D and F for every element, no
activity); v2_activity (D and F from each net's SAIF); v2_activity_nofreq (F = 1); v2_activity_alt (28 nm:
D from the 1.50 V table; 16 nm: D scaled so that its maximum equals the measured kappa of S14).
Constants: 28 nm g 0.0334, f_RO 0.3, r 0.57; 16 nm g 0.011491 (0.876 V),
f_RO 0.625, r 0.53. Inputs: 22 activity run directories (copied read-only from the
user's machine, hashes in study.json), 160 design-conditions.

Duty factor D (duty_factor.csv):

| table | SP 0 | 0.25 | 0.5 | 0.75 | 1 |
|---|---|---|---|---|---|
| 28 nm 1.10 V | 1.534 | 1.150 | 1.064 | 1.363 | 1.235 |
| 28 nm 1.50 V | 0.961 | 0.952 | 1.261 | 1.889 | 2.337 |
| 16 nm model | 2.658 | 1.060 | 0.762 | 0.747 | 2.262 |
| 16 nm anchored | 2.900 | 1.156 | 0.831 | 0.815 | 2.468 |

28 nm frequency factor at 100 degC (freq_factor_28nm.csv): 50 MHz 1.038, 400 MHz 0.771, 800 MHz 0.553.

## Results
Aggregate over all design-conditions (aggregate.csv; margins in % of the period):

| family | case | n | min | median | max |
|---|---|---|---|---|---|
| 7s | v1_static | 79 | 4.046 | 4.146 | 5.002 |
| 7s | v1_wp224 | 79 | 0.476 | 1.169 | 5.002 |
| 7s | v2_bound | 79 | 4.128 | 4.229 | 5.102 |
| 7s | v2_activity | 79 | 3.447 | 3.526 | 4.836 |
| 7s | v2_activity_nofreq | 79 | 3.331 | 3.396 | 4.836 |
| 7s | v2_activity_alt | 79 | 2.857 | 3.458 | 4.998 |
| 7s | share_removed_by_activity_v2 | 79 | 3.6 | 17.5 | 29.6 |
| usp | v1_static | 81 | 1.166 | 1.235 | 1.588 |
| usp | v1_wp224 | 81 | 0.117 | 0.225 | 1.588 |
| usp | v2_bound | 81 | 2.01 | 2.138 | 2.777 |
| usp | v2_activity | 81 | 0.612 | 0.996 | 2.764 |
| usp | v2_activity_nofreq | 81 | 0.612 | 0.996 | 2.764 |
| usp | v2_activity_alt | 81 | 0.667 | 1.086 | 3.016 |
| usp | share_removed_by_activity_v2 | 81 | 0.0 | 58.5 | 71.8 |

Per design-condition (summary.csv):

| study | design | v1 static | v1 wp224 | v2 bound | v2 activity | v2 alt | SAIF matched | guard |
|---|---|---|---|---|---|---|---|---|
| activity | aes | 4.15 | 1.17 | 4.23 | 3.49 | 3.36 | 1.00 |  |
| activity | picorv32 | 4.14 | 2.76 | 4.23 | 3.69 | 2.86 | 1.00 |  |
| activity | sha256 | 4.82 | 0.48 | 4.91 | 3.46 | 4.01 | 1.00 |  |
| act_zu3eg | aes | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| act_zu3eg | picorv32 | 1.17 | 0.23 | 2.03 | 0.84 | 0.92 | 1.00 |  |
| act_zu3eg | sha256 | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| wl_a35t | aes.constant | 4.15 | 0.86 | 4.23 | 3.53 | 3.19 | 1.00 |  |
| wl_a35t | aes.idle | 4.15 | 4.15 | 4.23 | 4.08 | 3.56 | 1.00 |  |
| wl_a35t | aes.random | 4.15 | 1.17 | 4.23 | 3.49 | 3.36 | 1.00 |  |
| wl_a35t | picorv32.constant | 4.14 | 2.86 | 4.23 | 3.75 | 2.87 | 1.00 |  |
| wl_a35t | picorv32.idle | 4.14 | 4.14 | 4.23 | 3.87 | 3.50 | 1.00 |  |
| wl_a35t | picorv32.random | 4.14 | 2.76 | 4.23 | 3.69 | 2.86 | 1.00 |  |
| wl_a35t | sha256.constant | 4.82 | 0.48 | 4.91 | 3.98 | 5.00 | 1.00 |  |
| wl_a35t | sha256.idle | 4.82 | 4.82 | 4.91 | 4.65 | 3.35 | 1.00 |  |
| wl_a35t | sha256.random | 4.82 | 0.48 | 4.91 | 3.46 | 4.01 | 1.00 |  |
| wl_zu3eg | aes.constant | 1.23 | 0.43 | 2.14 | 1.15 | 1.25 | 1.00 |  |
| wl_zu3eg | aes.idle | 1.23 | 1.23 | 2.14 | 2.05 | 2.23 | 1.00 |  |
| wl_zu3eg | aes.random | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| wl_zu3eg | picorv32.constant | 1.17 | 0.23 | 2.03 | 0.84 | 0.92 | 1.00 |  |
| wl_zu3eg | picorv32.idle | 1.17 | 0.60 | 2.03 | 1.28 | 1.39 | 1.00 |  |
| wl_zu3eg | picorv32.random | 1.17 | 0.23 | 2.03 | 0.84 | 0.92 | 1.00 |  |
| wl_zu3eg | sha256.constant | 1.59 | 0.16 | 2.78 | 1.02 | 1.11 | 1.00 |  |
| wl_zu3eg | sha256.idle | 1.59 | 1.59 | 2.78 | 2.76 | 3.02 | 1.00 |  |
| wl_zu3eg | sha256.random | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| tim_a35t | aes.func | 4.15 | 1.17 | 4.23 | 3.49 | 3.36 | 1.00 |  |
| tim_a35t | aes.timing | 4.15 | 1.17 | 4.23 | 3.45 | 3.32 | 1.00 |  |
| tim_a35t | picorv32.func | 4.14 | 2.76 | 4.23 | 3.69 | 2.86 | 1.00 |  |
| tim_a35t | picorv32.timing | 4.14 | 2.76 | 4.23 | 3.69 | 2.86 | 1.00 |  |
| tim_zu3eg | aes.func | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| tim_zu3eg | aes.timing | 1.23 | 0.17 | 2.14 | 0.99 | 1.07 | 1.00 |  |
| tim_zu3eg | picorv32.func | 1.17 | 0.23 | 2.03 | 0.84 | 0.92 | 1.00 |  |
| tim_zu3eg | picorv32.timing | 1.17 | 0.23 | 2.03 | 0.84 | 0.92 | 1.00 |  |
| tim_zu3eg | sha256.func | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| tim_zu3eg | sha256.timing | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| simlen_a35t | aes.len100 | 4.15 | 1.17 | 4.23 | 3.49 | 3.34 | 1.00 |  |
| simlen_a35t | aes.len200 | 4.15 | 1.17 | 4.23 | 3.49 | 3.36 | 1.00 |  |
| simlen_a35t | aes.len400 | 4.15 | 1.17 | 4.23 | 3.49 | 3.36 | 1.00 |  |
| simlen_a35t | aes.len50 | 4.15 | 1.17 | 4.23 | 3.49 | 3.36 | 1.00 |  |
| simlen_a35t | aes.len800 | 4.15 | 1.17 | 4.23 | 3.49 | 3.37 | 1.00 |  |
| simlen_a35t | picorv32.len100 | 4.14 | 2.76 | 4.23 | 3.69 | 2.86 | 1.00 |  |
| simlen_a35t | picorv32.len200 | 4.14 | 2.76 | 4.23 | 3.69 | 2.86 | 1.00 |  |
| simlen_a35t | picorv32.len400 | 4.14 | 2.76 | 4.23 | 3.69 | 2.86 | 1.00 |  |
| simlen_a35t | picorv32.len50 | 4.14 | 2.76 | 4.23 | 3.69 | 2.86 | 1.00 |  |
| simlen_a35t | picorv32.len800 | 4.14 | 2.76 | 4.23 | 3.69 | 2.86 | 1.00 |  |
| simlen_a35t | sha256.len100 | 4.82 | 0.48 | 4.91 | 3.47 | 4.00 | 1.00 |  |
| simlen_a35t | sha256.len200 | 4.82 | 0.48 | 4.91 | 3.46 | 4.01 | 1.00 |  |
| simlen_a35t | sha256.len400 | 4.82 | 0.48 | 4.91 | 3.46 | 4.05 | 1.00 |  |
| simlen_a35t | sha256.len50 | 4.82 | 0.48 | 4.91 | 3.48 | 4.02 | 1.00 |  |
| simlen_a35t | sha256.len800 | 4.82 | 0.48 | 4.91 | 3.46 | 4.06 | 1.00 |  |
| simlen_zu3eg | aes.len100 | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| simlen_zu3eg | aes.len200 | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| simlen_zu3eg | aes.len400 | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| simlen_zu3eg | aes.len50 | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| simlen_zu3eg | aes.len800 | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| simlen_zu3eg | picorv32.len100 | 1.17 | 0.23 | 2.03 | 0.84 | 0.92 | 1.00 |  |
| simlen_zu3eg | picorv32.len200 | 1.17 | 0.23 | 2.03 | 0.84 | 0.92 | 1.00 |  |
| simlen_zu3eg | picorv32.len400 | 1.17 | 0.23 | 2.03 | 0.84 | 0.91 | 1.00 |  |
| simlen_zu3eg | picorv32.len50 | 1.17 | 0.23 | 2.03 | 0.84 | 0.92 | 1.00 |  |
| simlen_zu3eg | picorv32.len800 | 1.17 | 0.23 | 2.03 | 0.84 | 0.91 | 1.00 |  |
| simlen_zu3eg | sha256.len100 | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| simlen_zu3eg | sha256.len200 | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| simlen_zu3eg | sha256.len400 | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| simlen_zu3eg | sha256.len50 | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| simlen_zu3eg | sha256.len800 | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| act6_a35t | blake2s.constant | 4.76 | 0.81 | 4.86 | 4.08 | 4.05 | 1.00 |  |
| act6_a35t | blake2s.idle | 4.76 | 4.76 | 4.86 | 4.68 | 2.93 | 1.00 |  |
| act6_a35t | blake2s.random | 4.76 | 0.48 | 4.86 | 3.70 | 3.94 | 1.00 |  |
| act6_a35t | chacha.constant | 4.94 | 0.54 | 5.04 | 4.48 | 4.24 | 1.00 |  |
| act6_a35t | chacha.idle | 4.94 | 4.94 | 5.04 | 4.72 | 3.66 | 1.00 |  |
| act6_a35t | chacha.random | 4.94 | 0.49 | 5.04 | 4.34 | 3.83 | 1.00 |  |
| act6_a35t | sha512.constant | 5.00 | 0.50 | 5.10 | 4.16 | 4.93 | 1.00 |  |
| act6_a35t | sha512.idle | 5.00 | 5.00 | 5.10 | 4.84 | 3.46 | 1.00 |  |
| act6_a35t | sha512.random | 5.00 | 0.50 | 5.10 | 3.61 | 4.13 | 1.00 |  |
| act6_zu3eg | blake2s.constant | 1.52 | 0.37 | 2.66 | 1.36 | 1.49 | 1.00 |  |
| act6_zu3eg | blake2s.idle | 1.52 | 1.52 | 2.66 | 2.66 | 2.90 | 1.00 |  |
| act6_zu3eg | blake2s.random | 1.52 | 0.15 | 2.66 | 0.93 | 1.01 | 1.00 |  |
| act6_zu3eg | chacha.constant | 1.53 | 0.15 | 2.68 | 1.26 | 1.38 | 1.00 |  |
| act6_zu3eg | chacha.idle | 1.53 | 1.53 | 2.68 | 2.63 | 2.87 | 1.00 |  |
| act6_zu3eg | chacha.random | 1.53 | 0.15 | 2.68 | 1.19 | 1.30 | 1.00 |  |
| act6_zu3eg | sha512.constant | 1.55 | 0.16 | 2.72 | 1.00 | 1.09 | 1.00 |  |
| act6_zu3eg | sha512.idle | 1.55 | 1.55 | 2.72 | 2.70 | 2.95 | 1.00 |  |
| act6_zu3eg | sha512.random | 1.55 | 0.16 | 2.72 | 0.82 | 0.89 | 1.00 |  |
| mix_a35t | aes.idle | 4.15 | 4.15 | 4.23 | 4.08 | 3.56 | 1.00 |  |
| mix_a35t | aes.mix10 | 4.15 | 3.29 | 4.23 | 3.78 | 3.56 | 1.00 |  |
| mix_a35t | aes.mix50 | 4.15 | 1.58 | 4.23 | 3.67 | 3.41 | 1.00 |  |
| mix_a35t | aes.mix90 | 4.15 | 1.17 | 4.23 | 3.50 | 3.38 | 1.00 |  |
| mix_a35t | aes.random | 4.15 | 1.17 | 4.23 | 3.49 | 3.36 | 1.00 |  |
| mix_a35t | sha256.idle | 4.82 | 4.82 | 4.91 | 4.65 | 3.35 | 1.00 |  |
| mix_a35t | sha256.mix10 | 4.82 | 0.62 | 4.91 | 3.75 | 4.52 | 1.00 |  |
| mix_a35t | sha256.mix50 | 4.82 | 0.48 | 4.91 | 3.52 | 3.93 | 1.00 |  |
| mix_a35t | sha256.mix90 | 4.82 | 0.48 | 4.91 | 3.46 | 3.98 | 1.00 |  |
| mix_a35t | sha256.random | 4.82 | 0.48 | 4.91 | 3.46 | 4.01 | 1.00 |  |
| mix_zu3eg | aes.idle | 1.23 | 1.23 | 2.14 | 2.05 | 2.23 | 1.00 |  |
| mix_zu3eg | aes.mix10 | 1.23 | 1.18 | 2.14 | 1.98 | 2.16 | 1.00 |  |
| mix_zu3eg | aes.mix50 | 1.23 | 0.64 | 2.14 | 1.46 | 1.59 | 1.00 |  |
| mix_zu3eg | aes.mix90 | 1.23 | 0.53 | 2.14 | 1.31 | 1.43 | 1.00 |  |
| mix_zu3eg | aes.random | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| mix_zu3eg | sha256.idle | 1.59 | 1.59 | 2.78 | 2.76 | 3.02 | 1.00 |  |
| mix_zu3eg | sha256.mix10 | 1.59 | 0.18 | 2.78 | 0.86 | 0.93 | 1.00 |  |
| mix_zu3eg | sha256.mix50 | 1.59 | 0.16 | 2.78 | 0.80 | 0.87 | 1.00 |  |
| mix_zu3eg | sha256.mix90 | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| mix_zu3eg | sha256.random | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| mit_a35t | aes.idle | 4.15 | 4.15 | 4.23 | 4.08 | 3.56 | 1.00 |  |
| mit_a35t | aes.idle_toggle | 4.15 | 4.15 | 4.23 | 4.08 | 3.56 | 1.00 |  |
| mit_a35t | aes.keep1024 | 4.15 | 3.29 | 4.23 | 3.79 | 3.58 | 1.00 |  |
| mit_a35t | aes.keep64 | 4.15 | 1.58 | 4.23 | 3.62 | 3.41 | 1.00 |  |
| mit_a35t | aes.random | 4.15 | 1.17 | 4.23 | 3.49 | 3.36 | 1.00 |  |
| mit_a35t | sha256.idle | 4.82 | 4.82 | 4.91 | 4.65 | 3.35 | 1.00 |  |
| mit_a35t | sha256.idle_toggle | 4.82 | 4.82 | 4.91 | 4.65 | 3.35 | 1.00 |  |
| mit_a35t | sha256.keep1024 | 4.82 | 0.62 | 4.91 | 3.66 | 4.32 | 1.00 |  |
| mit_a35t | sha256.keep64 | 4.82 | 0.48 | 4.91 | 3.50 | 4.05 | 1.00 |  |
| mit_a35t | sha256.random | 4.82 | 0.48 | 4.91 | 3.46 | 4.01 | 1.00 |  |
| mit_zu3eg | aes.idle | 1.23 | 1.23 | 2.14 | 2.05 | 2.23 | 1.00 |  |
| mit_zu3eg | aes.idle_toggle | 1.23 | 1.23 | 2.14 | 2.05 | 2.23 | 1.00 |  |
| mit_zu3eg | aes.keep1024 | 1.23 | 1.18 | 2.14 | 1.98 | 2.16 | 1.00 |  |
| mit_zu3eg | aes.keep64 | 1.23 | 0.64 | 2.14 | 1.44 | 1.57 | 1.00 |  |
| mit_zu3eg | aes.random | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| mit_zu3eg | sha256.idle | 1.59 | 1.59 | 2.78 | 2.76 | 3.02 | 1.00 |  |
| mit_zu3eg | sha256.idle_toggle | 1.59 | 1.59 | 2.78 | 2.76 | 3.02 | 1.00 |  |
| mit_zu3eg | sha256.keep1024 | 1.59 | 0.18 | 2.78 | 0.83 | 0.91 | 1.00 |  |
| mit_zu3eg | sha256.keep64 | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| mit_zu3eg | sha256.random | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| seeds_a35t | aes.seed0 | 4.15 | 1.17 | 4.23 | 3.49 | 3.36 | 1.00 |  |
| seeds_a35t | aes.seed1 | 4.15 | 1.17 | 4.23 | 3.49 | 3.37 | 1.00 |  |
| seeds_a35t | aes.seed2 | 4.15 | 1.17 | 4.23 | 3.49 | 3.35 | 1.00 |  |
| seeds_a35t | aes.seed3 | 4.15 | 1.17 | 4.23 | 3.49 | 3.36 | 1.00 |  |
| seeds_a35t | aes.seed4 | 4.15 | 1.17 | 4.23 | 3.49 | 3.38 | 1.00 |  |
| seeds_a35t | sha256.seed0 | 4.82 | 0.48 | 4.91 | 3.46 | 4.01 | 1.00 |  |
| seeds_a35t | sha256.seed1 | 4.82 | 0.48 | 4.91 | 3.47 | 4.06 | 1.00 |  |
| seeds_a35t | sha256.seed2 | 4.82 | 0.48 | 4.91 | 3.49 | 4.11 | 1.00 |  |
| seeds_a35t | sha256.seed3 | 4.82 | 0.48 | 4.91 | 3.49 | 4.11 | 1.00 |  |
| seeds_a35t | sha256.seed4 | 4.82 | 0.48 | 4.91 | 3.50 | 4.14 | 1.00 |  |
| seeds_zu3eg | aes.seed0 | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| seeds_zu3eg | aes.seed1 | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| seeds_zu3eg | aes.seed2 | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| seeds_zu3eg | aes.seed3 | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| seeds_zu3eg | aes.seed4 | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| seeds_zu3eg | sha256.seed0 | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| seeds_zu3eg | sha256.seed1 | 1.59 | 0.16 | 2.78 | 0.80 | 0.88 | 1.00 |  |
| seeds_zu3eg | sha256.seed2 | 1.59 | 0.16 | 2.78 | 0.80 | 0.87 | 1.00 |  |
| seeds_zu3eg | sha256.seed3 | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| seeds_zu3eg | sha256.seed4 | 1.59 | 0.16 | 2.78 | 0.78 | 0.85 | 1.00 |  |
| kpaths_a35t | aes.random | 4.15 | 1.17 | 4.23 | 3.49 | 3.36 | 1.00 |  |
| kpaths_a35t | picorv32.random | 4.14 | 2.76 | 4.23 | 3.69 | 2.86 | 0.95 |  |
| kpaths_a35t | sha256.random | 4.82 | 0.48 | 4.91 | 3.46 | 4.01 | 1.00 |  |
| kpaths_zu3eg | aes.random | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| kpaths_zu3eg | picorv32.random | 1.17 | 0.23 | 2.03 | 0.84 | 0.92 | 0.91 |  |
| kpaths_zu3eg | sha256.random | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| power_a35t | aes.random | 4.15 | 1.17 | 4.23 | 3.49 | 3.36 | 1.00 |  |
| power_a35t | picorv32.random | 4.14 | 2.76 | 4.23 | 3.69 | 2.86 | 1.00 |  |
| power_a35t | sha256.random | 4.82 | 0.48 | 4.91 | 3.46 | 4.01 | 1.00 |  |
| power_zu3eg | aes.random | 1.23 | 0.27 | 2.14 | 1.07 | 1.17 | 1.00 |  |
| power_zu3eg | picorv32.random | 1.17 | 0.23 | 2.03 | 0.84 | 0.92 | 1.00 |  |
| power_zu3eg | sha256.random | 1.59 | 0.16 | 2.78 | 0.79 | 0.86 | 1.00 |  |
| clock_a35t | aes.random | 4.20 | 0.82 | 4.28 | 3.65 | 3.75 | 1.00 |  |
| clock_a35t | picorv32.random | 4.05 | 1.72 | 4.13 | 3.61 | 4.43 | 1.00 |  |
| clock_a35t | sha256.random | 4.84 | 0.48 | 4.94 | 3.48 | 3.99 | 1.00 |  |
| clock_zu3eg | aes.random | 1.17 | 0.12 | 2.01 | 0.61 | 0.67 | 1.00 |  |
| clock_zu3eg | picorv32.random | 1.26 | 0.54 | 2.20 | 1.33 | 1.45 | 0.98 |  |
| clock_zu3eg | sha256.random | 1.52 | 0.15 | 2.67 | 0.79 | 0.86 | 1.00 |  |

## Findings
1. Model v1 is reproduced: 129 design-conditions compared with the analyze_aged.py logs of the user's machine, largest difference 0.00 percentage points (v1_reproduction.csv; logs print two decimals).
2. 28 nm (xc7a35t), median over 79 design-conditions: v1 static 4.15 %, v1 WP224 1.17 %, v2 bound 4.23 %, v2 activity 3.53 % (range 3.45-4.84 %), alternative duty table 3.46 %. The activity removes a median 18 % of the v2 bound (range 4-30 %).
3. 16 nm (xczu3eg), median over 81 design-conditions: v1 static 1.24 %, v1 WP224 0.23 %, v2 bound 2.14 %, v2 activity 1.00 % (range 0.61-2.76 %), alternative duty table 1.09 %. The activity removes a median 58 % of the v2 bound (range 0-72 %).
4. 28 nm stress frequency: with F = 1 the median v2 activity margin is 3.40 % instead of 3.53 %.
5. SAIF guard: 0 design-conditions below 90% of path nets matched.

## Limitations
- The worst edge is applied to every element (STA does not tell which edge each element sees); this is
  the conservative choice.
- 28 nm duty table: one RO, 115 degC, 1.10 V, 12,000 h; frequency table measured at 1.5 V only.
- 16 nm duty model: Table 2 RO B parameters with the common exponents; at 4000 h / 100 degC / Vnom its
  improving edge is smaller than the MR 2023 Fig. 6 reading (S14), hence the anchored variant.
- Cells are stressed like their output net (as v1); the LUT input transistors see the input nets.

## Provenance

Sources:

- Coutet 2020 thesis Figs. 103 and 105 via study S13 (weights.csv)
- Sobas & Marc, Microelectron. Reliab. 150 (2023) 115065: Eqs. (3), (7)-(10), Table 2 (RO B, A***), B0/B1/beta0/beta1 p. 6
- Study S14 (16 nm g at 0.876 V, f_RO 0.625, r 0.53, measured kappa)
- study selection: study_registry.csv (use = yes / partial) and the plan PLAN_20261025T081610Z.md (status complete), both from the user's machine

Inputs (SHA-256):

- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/PLAN_20261025T081610Z.md` ced5c93255450d8d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/study_registry.csv` b90c6258159adb72
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261017T125327Z_activity/arcs.csv` bc3f69efd2accebc
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261017T125327Z_activity/design_paths.csv` bee34d8b9750636a
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261017T125327Z_activity/net_activity.csv` 8e08dcce6f3ed2e3
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261020T015618Z_activity_act_zu3eg.analyze_aged.py.log` 86b32528b85cb765
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261020T015618Z_activity_act_zu3eg/arcs.csv` c4bf387932d7fc39
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261020T015618Z_activity_act_zu3eg/design_paths.csv` 080f1ddf759aecee
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261020T015618Z_activity_act_zu3eg/net_activity.csv` 4e608ec97258310c
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261022T120331Z_activity_wl_a35t/arcs.csv` cac292f7e0f1b01b
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261022T120331Z_activity_wl_a35t/design_paths.csv` 6074c7cce05dcf15
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261022T120331Z_activity_wl_a35t/net_activity.csv` 76e6f157ba48a055
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261022T120331Z_activity_wl_zu3eg/arcs.csv` ba6e17d0e3e30fa3
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261022T120331Z_activity_wl_zu3eg/design_paths.csv` dddf7ea42bdb07f7
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261022T120331Z_activity_wl_zu3eg/net_activity.csv` c5c5f8a58e5a30e8
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261024T122427Z_activity_tim_a35t/arcs.csv` e1de1b7a59189bc0
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261024T122427Z_activity_tim_a35t/design_paths.csv` 412e5ff051b0f72e
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261024T122427Z_activity_tim_a35t/net_activity.csv` 4cb3af42fb7b5024
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261024T122427Z_activity_tim_zu3eg/arcs.csv` 6f6d61c840d130a8
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261024T122427Z_activity_tim_zu3eg/design_paths.csv` 6e0846fb7dcd2245
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261024T122427Z_activity_tim_zu3eg/net_activity.csv` 0152c21c7e2893e6
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T081618Z_activity_simlen_a35t.analyze_aged.py.log` 6e0a61b6a868868a
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T081618Z_activity_simlen_a35t/arcs.csv` 10a4ff3fe8726c65
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T081618Z_activity_simlen_a35t/design_paths.csv` 16cf361bd220c691
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T081618Z_activity_simlen_a35t/net_activity.csv` 14b16f2f6db92611
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T081618Z_activity_simlen_zu3eg.analyze_aged.py.log` 9031346ecd02483c
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T081618Z_activity_simlen_zu3eg/arcs.csv` 4a07f9fe3c0e4a5a
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T081618Z_activity_simlen_zu3eg/design_paths.csv` 6dee0295b09fcb4c
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T081618Z_activity_simlen_zu3eg/net_activity.csv` b3e111e2009be844
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T095925Z_activity_act6_a35t.analyze_aged.py.log` f9dcb149710648e8
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T095925Z_activity_act6_a35t/arcs.csv` 5c34ee43aa1c4e90
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T095925Z_activity_act6_a35t/design_paths.csv` d046a7b92fd190af
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T095925Z_activity_act6_a35t/net_activity.csv` fd6bf43c560e734d
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T105903Z_activity_act6_zu3eg.analyze_aged.py.log` c45fe985d4bee871
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T105903Z_activity_act6_zu3eg/arcs.csv` 83c7383ff90067e7
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T105903Z_activity_act6_zu3eg/design_paths.csv` 48f2e257bb3c7259
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T105903Z_activity_act6_zu3eg/net_activity.csv` 5bbe592f0f572d9d
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T112929Z_activity_mix_a35t.analyze_aged.py.log` 818ed117da22260e
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T112929Z_activity_mix_a35t/arcs.csv` 3ad1beb389ece0c7
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T112929Z_activity_mix_a35t/design_paths.csv` e889bf7a695b811c
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T112929Z_activity_mix_a35t/net_activity.csv` 6b40ef6511646d00
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T130833Z_activity_mix_zu3eg.analyze_aged.py.log` a9e5f3dce67418dc
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T130833Z_activity_mix_zu3eg/arcs.csv` 4d8fe72892b1eb4f
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T130833Z_activity_mix_zu3eg/design_paths.csv` 5c45af8099c0927d
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T130833Z_activity_mix_zu3eg/net_activity.csv` 38fa2962b9ca061a
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T132459Z_activity_mit_a35t.analyze_aged.py.log` 6438e8f8dcea0bd4
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T132459Z_activity_mit_a35t/arcs.csv` dd4995c281bb142e
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T132459Z_activity_mit_a35t/design_paths.csv` 5881cda8b375eadb
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T132459Z_activity_mit_a35t/net_activity.csv` a8d1a5556399c943
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T145557Z_activity_mit_zu3eg.analyze_aged.py.log` f91b9a3695fff26a
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T145557Z_activity_mit_zu3eg/arcs.csv` def8931d5d71f345
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T145557Z_activity_mit_zu3eg/design_paths.csv` 05aa89686ea80d7b
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T145557Z_activity_mit_zu3eg/net_activity.csv` 2a9cc90d81e427b8
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T152603Z_activity_seeds_a35t.analyze_aged.py.log` d5c2b981fd1fef8b
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T152603Z_activity_seeds_a35t/arcs.csv` 34c4168757928e8b
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T152603Z_activity_seeds_a35t/design_paths.csv` 83c6606eca62ea25
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T152603Z_activity_seeds_a35t/net_activity.csv` 9dca5c952a210d60
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T173038Z_activity_seeds_zu3eg.analyze_aged.py.log` 965f93c224cd0102
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T173038Z_activity_seeds_zu3eg/arcs.csv` 72904be658594229
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T173038Z_activity_seeds_zu3eg/design_paths.csv` be547efc0f62998a
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T173038Z_activity_seeds_zu3eg/net_activity.csv` 6f2c6bb37cd6a63c
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T174449Z_activity_kpaths_a35t.analyze_aged.py.log` 6e30070212d58177
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T174449Z_activity_kpaths_a35t/arcs.csv` b92be3ffa3c32e77
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T174449Z_activity_kpaths_a35t/design_paths.csv` 777f8c7f815ec0d1
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T174449Z_activity_kpaths_a35t/net_activity.csv` ac08ca7c35363c24
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T184856Z_activity_kpaths_zu3eg.analyze_aged.py.log` 2273c78dfa676f0f
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T184856Z_activity_kpaths_zu3eg/arcs.csv` 1a373cb456a27fc2
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T184856Z_activity_kpaths_zu3eg/design_paths.csv` 7dda0f47e34c4394
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T184856Z_activity_kpaths_zu3eg/net_activity.csv` 8e7415b742d2ae77
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T211312Z_activity_power_a35t.analyze_aged.py.log` 31e034f680012d99
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T211312Z_activity_power_a35t/arcs.csv` 40962f8a28d4a24e
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T211312Z_activity_power_a35t/design_paths.csv` 777f8c7f815ec0d1
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T211312Z_activity_power_a35t/net_activity.csv` c1458f632f02b9e5
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T212007Z_activity_power_zu3eg.analyze_aged.py.log` 68794656da4590ca
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T212007Z_activity_power_zu3eg/arcs.csv` ac7d9f9e3c5ae1da
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T212007Z_activity_power_zu3eg/design_paths.csv` 7dda0f47e34c4394
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T212007Z_activity_power_zu3eg/net_activity.csv` b15c59c1a8b06de9
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T225130Z_activity_clock_a35t.analyze_aged.py.log` 40a6a39e9810b6b2
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T225130Z_activity_clock_a35t/arcs.csv` 4c44f1de2f9bc99e
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T225130Z_activity_clock_a35t/design_paths.csv` 04288ed8d285eea4
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T225130Z_activity_clock_a35t/net_activity.csv` 35aad251aa976524
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T232843Z_activity_clock_zu3eg.analyze_aged.py.log` 44169484c00dc080
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T232843Z_activity_clock_zu3eg/arcs.csv` ca23fbd046448788
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T232843Z_activity_clock_zu3eg/design_paths.csv` ced360a2ecdca353
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T232843Z_activity_clock_zu3eg/net_activity.csv` 1187e05651eea123
- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `scripts/s15_element_model_v2.py` 019bda55dc76a8aa
- `studies/S13_coutet_dynamic_stress/weights.csv` 700e7317f9c476e3
- `studies/S14_usp_parameters/drift.csv` d89e318c2db3d0a5
- `vivado/local_run/analyze_activity.py` 5fd8f7231a4cdc42
- `vivado/local_run/analyze_aged.py` 456a67dfca1c1e48
- `vivado/local_run/analyze_resources.py` 24db441c0f208a20

Outputs: listed with SHA-256 in `study.json`.
