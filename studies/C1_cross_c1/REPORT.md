# C1: Cross-study comparison C1 Implementation settings

| | |
|---|---|
| Study | C1 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-18T09:12:31+00:00 to 2026-10-20T12:03:56+00:00 |
| Original code commit(s) | `6be4327592`, `f91750d579` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (5 commits) |
| Status | complete |

**Question.** Named cross-study comparison C1 of the 2026-10 campaign (scripts/cross_study_2026_10.py).

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261018T091231Z_impl_impl_a35t | 2026-10-18T09:12:31+00:00 | 2026-10-19T02:26:33+00:00 | f91750d579 | 2025.2.1 | in_progress | partial | 20261018T091231Z_impl_impl_a35t.json |
| 20261019T223902Z_impl_impl_a35t_rest | 2026-10-19T22:39:02+00:00 | 2026-10-20T07:09:49+00:00 | 6be4327592 | 2025.2.1 | complete | yes | 20261019T223902Z_impl_impl_a35t_rest.json |
| 20261018T091231Z_impl_impl_zu3eg | 2026-10-18T09:12:31+00:00 | 2026-10-20T12:03:56+00:00 | f91750d579 | 2025.2.1 | crashed_system_freeze | partial | 20261018T091231Z_impl_impl_zu3eg.json |
| 20261019T090641Z_impl_impl_zu3eg_rest | 2026-10-19T09:06:41+00:00 | 2026-10-19T22:39:02+00:00 | 6be4327592 | 2025.2.1 | complete | yes | 20261019T090641Z_impl_impl_zu3eg_rest.json |

## Question, method and results (as documented at the time)
From `results/cross/2026-10/CROSS_2026-10.md`, section 'C1 Implementation settings':

Aged margin = (WNS - aged WNS) / period, static stress (every node DC), per design; "(base level)" is the margin itself. Median / min / max over designs; each design from one study.


### 28nm xc7a35t

| condition | designs | Δ margin median | min | max | Δ WNS median (ns) | Δ slices median |
|---|---|---|---|---|---|---|
| dens_60 | 11 | 0.157 | -0.093 | 1.512 | -0.396 | -1.59 |
| dens_85 | 11 | 0.19 | -0.009 | 1.445 | -0.378 | -4.41 |
| grade_hot | 11 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| guard_aware | 4 | -0.078 | -0.158 | 0.022 | -0.133 | 4.18 |
| guard_flat | 11 | 0.011 | -0.291 | 1.441 | 0.173 | -0.08 |
| opt_explore | 11 | 0.0 | 0.0 | 0.133 | 0.0 | 0.0 |
| part_1 | 11 | -0.413 | -0.706 | -0.02 | 0.652 | 2.52 |
| part_2 | 11 | -0.938 | -1.12 | 0.12 | 1.653 | 2.77 |
| part_3 | 11 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| per_090 | 11 | 0.527 | 0.05 | 0.965 | -0.683 | -0.93 |
| per_125 | 11 | -0.57 | -0.892 | 0.643 | 1.194 | 4.19 |
| per_200 | 11 | -2.145 | -2.554 | -1.244 | 7.776 | 4.15 |
| phys_aggr | 11 | 0.0 | -0.021 | 0.0 | 0.0 | 0.0 |
| pl_altspread | 11 | -0.029 | -1.13 | 0.153 | 0.117 | 8.5 |
| pl_explore | 11 | -0.029 | -0.301 | 0.25 | 0.014 | 0.15 |
| pl_netdelay | 11 | 0.052 | -0.201 | 1.308 | -0.067 | 0.34 |
| pl_spread | 11 | -0.029 | -0.301 | 0.25 | 0.0 | 0.15 |
| pl_timing | 11 | -0.037 | -1.13 | 0.087 | 0.117 | 8.5 |
| rt_aggr | 11 | 0.0 | -0.096 | 0.214 | 0.0 | 0.0 |
| rt_delaycost | 11 | -0.008 | -0.105 | 0.095 | -0.028 | 0.0 |
| rt_explore | 11 | 0.0 | -0.087 | 0.214 | 0.0 | 0.0 |
| syn_area | 11 | 0.029 | -0.208 | 1.431 | 0.069 | 1.93 |
| syn_flat_full | 11 | 0.0 | -0.136 | 0.303 | 0.039 | 0.0 |
| syn_flat_none | 11 | 0.063 | -0.045 | 0.605 | -0.082 | 0.0 |
| syn_perf | 11 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| syn_retime | 11 | 0.0 | 0.0 | 0.134 | 0.0 | 0.0 |
| (base level) | 11 | 5.471 | 4.175 | 6.359 |  |  |

### 16nm xczu3eg

| condition | designs | Δ margin median | min | max | Δ WNS median (ns) | Δ slices median |
|---|---|---|---|---|---|---|
| dens_60 | 11 | 0.039 | -0.186 | 0.261 | -0.172 | -2.51 |
| dens_85 | 11 | -0.009 | -0.148 | 0.146 | -0.012 | -5.59 |
| grade_hot | 11 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| guard_aware | 4 | 0.036 | 0.004 | 0.121 | -0.13 | -0.09 |
| guard_flat | 11 | -0.016 | -0.141 | 0.072 | -0.015 | -0.19 |
| opt_explore | 11 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| part_1 | 11 | -0.122 | -0.228 | -0.072 | 0.393 | -1.14 |
| part_2 | 11 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| part_3 | 11 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| per_090 | 11 | 0.112 | -0.07 | 0.225 | -0.175 | -1.06 |
| per_125 | 11 | -0.234 | -0.333 | -0.069 | 0.976 | 0.94 |
| per_200 | 11 | -0.558 | -0.72 | -0.415 | 4.62 | 2.15 |
| phys_aggr | 11 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| pl_altspread | 11 | -0.004 | -0.05 | 0.148 | -0.085 | 5.82 |
| pl_explore | 11 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| pl_netdelay | 11 | -0.033 | -0.181 | 0.158 | 0.03 | 0.27 |
| pl_spread | 11 | 0.0 | -0.073 | 0.0 | 0.0 | 0.0 |
| pl_timing | 11 | -0.004 | -0.072 | 0.148 | -0.085 | 5.85 |
| rt_aggr | 11 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| rt_delaycost | 11 | 0.0 | -0.11 | 0.173 | -0.081 | 0.0 |
| rt_explore | 11 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| syn_area | 11 | 0.005 | -0.093 | 0.179 | -0.079 | 0.0 |
| syn_flat_full | 11 | 0.0 | -0.139 | 0.095 | 0.001 | 0.0 |
| syn_flat_none | 11 | 0.001 | -0.059 | 0.15 | 0.0 | 0.56 |
| syn_perf | 11 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| syn_retime | 11 | 0.0 | -0.006 | 0.081 | 0.0 | 0.0 |
| (base level) | 11 | 1.433 | 1.161 | 1.676 |  |  |

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_impl.tcl`, `vivado/local_run/analyze_impl.py`, `scripts/cross_study_2026_10.py` up to the commit that ran (6be4327592). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- results/cross/2026-10/CROSS_2026-10.md: 'C1 Implementation settings'

Inputs (SHA-256):

- `results/cross/2026-10/C1_impl_settings.csv` 2e1830cd16ad7690
- `results/cross/2026-10/CROSS_2026-10.md` 971b1f269e0d6fd0
- `results/manifests/20261018T091231Z_impl_impl_a35t.json` c3ebe4bbd53795d5
- `results/manifests/20261018T091231Z_impl_impl_zu3eg.json` eb080941be297a89
- `results/manifests/20261019T090641Z_impl_impl_zu3eg_rest.json` e888aafed2d06b62
- `results/manifests/20261019T223902Z_impl_impl_a35t_rest.json` 921b41fd5d045c1b
- `scripts/cross_study_2026_10.py` 8262dc8a22820a73
- `vivado/local_run/analyze_impl.py` 2e856d0f62957498
- `vivado/local_run/run_impl.tcl` 4b69ce02e2c242ab

Outputs: listed with SHA-256 in `study.json`.
