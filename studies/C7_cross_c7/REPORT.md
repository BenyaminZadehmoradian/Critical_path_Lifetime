# C7: Cross-study comparison C7 Guard-band strategies

| | |
|---|---|
| Study | C7 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-20T13:07:58+00:00 to 2026-10-21T12:06:04+00:00 |
| Original code commit(s) | `a0ac4f803a` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (8 commits) |
| Status | complete |

**Question.** Named cross-study comparison C7 of the 2026-10 campaign (scripts/cross_study_2026_10.py).

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261020T130758Z_impl_spread_a35t | 2026-10-20T13:07:58+00:00 | 2026-10-21T10:22:30+00:00 | a0ac4f803a | 2025.2.1 | complete | yes | 20261020T130758Z_impl_spread_a35t.json |
| 20261020T130758Z_impl_spread_zu3eg | 2026-10-20T13:07:58+00:00 | 2026-10-21T12:06:04+00:00 | a0ac4f803a | 2025.2.1 | complete | yes | 20261020T130758Z_impl_spread_zu3eg.json |

## Question, method and results (as documented at the time)
From `results/cross/2026-10/CROSS_2026-10.md`, section 'C7 Guard-band strategies':

Paired change = aged period of the strategy / aged period of base with the same directive - 1. Base spread = (max - min) / median of the base aged period over the five directives, per design.

| study | part | designs | base spread, median (max) | flat: pairs better than base | flat paired change, median (min..max) | aware: pairs better | aware paired change, median (min..max) |
|---|---|---|---|---|---|---|---|
| 20261020T130758Z_impl_spread_a35t | xc7a35tcpg236-1 | 11 | 3.52 % (10.28 %) | 44 of 55 | -2.10 % (-7.51..+9.89) | 9 of 55 | +2.85 % (-3.16..+12.28) |
| 20261020T130758Z_impl_spread_zu3eg | xczu3eg-sbva484-1-i | 11 | 5.01 % (13.24 %) | 24 of 55 | +0.65 % (-7.52..+11.24) | 24 of 55 | +1.12 % (-11.21..+11.14) |

Per design (median of the five paired changes); the designs are the independent units, so the sign test is taken over designs (the five pairs of one design share its netlist):

| study | strategy | designs with a shorter aged period than base | sign test p (two-sided) | median of the design medians | per-design medians |
|---|---|---|---|---|---|
| 20261020T130758Z_impl_spread_a35t | guard_flat | 11 of 11 | 0.001 | -1.97 % | picorv32 -1.86, aes -0.74, sha256 -1.92, sha512 -3.28, chacha -0.11, blake2s -2.86, fpu_add -1.97, serv -2.32, xgmii_tx -3.20, biriscv -1.85, neorv32 -3.15 |
| 20261020T130758Z_impl_spread_a35t | guard_aware | 1 of 11 | 0.012 | +3.32 % | picorv32 +1.90, aes +1.91, sha256 +3.66, sha512 -1.69, chacha +8.45, blake2s +2.58, fpu_add +4.92, serv +7.37, xgmii_tx +0.54, biriscv +3.32, neorv32 +3.52 |
| 20261020T130758Z_impl_spread_zu3eg | guard_flat | 5 of 11 | 1.000 | +0.73 % | picorv32 +0.73, aes +0.78, sha256 -1.86, sha512 +2.11, chacha -1.68, blake2s +1.51, fpu_add +1.79, serv -1.96, xgmii_tx -0.85, biriscv -4.39, neorv32 +11.24 |
| 20261020T130758Z_impl_spread_zu3eg | guard_aware | 4 of 11 | 0.549 | +1.12 % | picorv32 -1.08, aes +1.12, sha256 -1.91, sha512 +4.70, chacha +0.27, blake2s +4.27, fpu_add -2.62, serv +2.61, xgmii_tx +7.18, biriscv -0.77, neorv32 +8.99 |

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_impl.tcl`, `vivado/local_run/analyze_impl.py`, `scripts/cross_study_2026_10.py` up to the commit that ran (a0ac4f803a). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- results/cross/2026-10/CROSS_2026-10.md: 'C7 Guard-band strategies'

Inputs (SHA-256):

- `results/cross/2026-10/C7_guard_spread.csv` a4ef999a262eae37
- `results/cross/2026-10/C7_guard_spread_per_design.csv` 9018c75829c2b0eb
- `results/cross/2026-10/CROSS_2026-10.md` 971b1f269e0d6fd0
- `results/manifests/20261020T130758Z_impl_spread_a35t.json` 193cc1918c9da3bc
- `results/manifests/20261020T130758Z_impl_spread_zu3eg.json` 30c2bab128ecc4e9
- `scripts/cross_study_2026_10.py` 8262dc8a22820a73
- `vivado/local_run/analyze_impl.py` 2e856d0f62957498
- `vivado/local_run/run_impl.tcl` 4b69ce02e2c242ab

Outputs: listed with SHA-256 in `study.json`.
