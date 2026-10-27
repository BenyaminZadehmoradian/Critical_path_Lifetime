# S2: dynamic-stress weight models (WP224, Sobas, Naouss) on the activity studies

| | |
|---|---|
| Study | S2 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-17T12:53:27+00:00 to 2026-10-24T13:58:11+00:00 |
| Original code commit(s) | `5fb431ef20`, `6be4327592`, `db668cab45`, `f6c35a00c1` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (1 commits) |
| Status | complete |

**Question.** How much of the activity-aware margin depends on the dynamic-stress weight model?

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261017T125327Z_activity | 2026-10-17T12:53:27+00:00 | 2026-10-17T13:13:15+00:00 | 5fb431ef20 | 2025.2.1 | complete | yes | 20261017T125327Z_activity.json |
| 20261020T015618Z_activity_act_zu3eg | 2026-10-20T01:56:18+00:00 | 2026-10-20T02:23:20+00:00 | 6be4327592 | 2025.2.1 | complete | yes | 20261020T015618Z_activity_act_zu3eg.json |
| 20261022T120331Z_activity_wl_a35t | 2026-10-22T12:03:31+00:00 | 2026-10-22T13:20:46+00:00 | db668cab45 | 2025.2.1 | complete | yes | 20261022T120331Z_activity_wl_a35t.json |
| 20261022T120331Z_activity_wl_zu3eg | 2026-10-22T12:03:31+00:00 | 2026-10-22T13:44:35+00:00 | db668cab45 | 2025.2.1 | complete | yes | 20261022T120331Z_activity_wl_zu3eg.json |
| 20261024T122427Z_activity_tim_a35t | 2026-10-24T12:24:27+00:00 | 2026-10-24T13:28:12+00:00 | f6c35a00c1 | 2025.2.1 | complete | partial | 20261024T122427Z_activity_tim_a35t.json |
| 20261024T122427Z_activity_tim_zu3eg | 2026-10-24T12:24:27+00:00 | 2026-10-24T13:58:11+00:00 | f6c35a00c1 | 2025.2.1 | complete | yes | 20261024T122427Z_activity_tim_zu3eg.json |

## Question, method and results (as documented at the time)
From `docs/STUDY_PLAN_2026-10-24.md`, section 'S2 Dynamic-stress weight':

* Question: every activity-aware margin (run 6, C4, C9, C11) uses the WP224 statement that static
  stress shifts the threshold ~10x more than dynamic stress (weight 0.1; Xilinx WP224, 90 nm).
  Two measured FPGA sources give a different weight:
  - Sobas 2023 thesis p.156 (16 nm UltraScale+): dynamic stress ages about 3x less (weight ~1/3);
  - Naouss et al. 2026 (MR 186, 116314; 65 nm Cyclone III, 1.8 V, 316 K, 25 Hz, duty 0-100 %):
    Eq. 14 with Table 3 gives, at 3000 h, worst-edge shift 6.12 ps (duty 0), 2.10 ps (duty 0.5),
    4.62 ps (duty 1), i.e. weight 0.34-0.45 at duty 0.5 for the worst edge; the rise+fall sum is
    3.48 / 3.06 / 2.43 ps, i.e. nearly duty-independent (computed here from their Table 3). Their
    text says the fall-edge shift is worst near duty 0.5 (Fig. 20); their fitted model puts the
    maximum at duty 0. This disagreement is reported, not resolved.
* Method: `analyze_aged.py` with a weight model per node instead of the binary rule: (a) WP224 0.1,
  (b) Sobas 1/3 on both nodes (stated as 16 nm), (c) Naouss Eq. 14 as a continuous function of the
  net's static probability, worst edge, normalised to its DC value, (d) the same with the mean of
  the two edges. Inputs: the SAIF-matched path nets of run 6, act_zu3eg, wl_*, tim_*.
* Outputs: margin per design / part / workload for (a)-(d); does "static = upper bound, activity
  removes 33-90 %" survive (b)-(d)? Paper: replaces the single-weight statement by a band.
* Validity: (c), (d) are 65 nm / 1.8 V shapes, used only as sensitivity, as the authors require
  (their Sec. 6.3).

### S2 first result (run 6, xc7a35t, margin % of the period)
| model | aes | picorv32 | sha256 |
|---|---|---|---|
| static (upper bound) | 4.15 | 4.14 | 4.82 |
| wp224 (0.1) | 1.17 | 2.76 | 0.48 |
| sobas (1/3) | 1.86 | 3.12 | 1.61 |
| naouss_worst | 2.69 | 3.03 | 1.73 |
| naouss_mean | 3.79 | 3.84 | 4.25 |

The activity reduction depends strongly on the weight: with WP224 it is 33-90 %, with the
two measured FPGA sources 25-67 % (sobas, naouss_worst) and 7-12 % (naouss_mean). The paper must
give this band, not the single WP224 value. S12 on run 6: sha256 has 15.7 % CARRY share; its
margin drops from 4.81 % to 3.33 % if carry elements did not age at all.
From `docs/STUDY_PLAN_2026-10-24.md`, section 'S2 first result':

| model | aes | picorv32 | sha256 |
|---|---|---|---|
| static (upper bound) | 4.15 | 4.14 | 4.82 |
| wp224 (0.1) | 1.17 | 2.76 | 0.48 |
| sobas (1/3) | 1.86 | 3.12 | 1.61 |
| naouss_worst | 2.69 | 3.03 | 1.73 |
| naouss_mean | 3.79 | 3.84 | 4.25 |

The activity reduction depends strongly on the weight: with WP224 it is 33-90 %, with the
two measured FPGA sources 25-67 % (sobas, naouss_worst) and 7-12 % (naouss_mean). The paper must
give this band, not the single WP224 value. S12 on run 6: sha256 has 15.7 % CARRY share; its
margin drops from 4.81 % to 3.33 % if carry elements did not age at all.

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/analyze_aged.py` up to the commit that ran (f6c35a00c1). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- docs/STUDY_PLAN_2026-10-24.md: 'S2 Dynamic-stress weight'
- docs/STUDY_PLAN_2026-10-24.md: 'S2 first result'

Inputs (SHA-256):

- `docs/STUDY_PLAN_2026-10-24.md` 371fa33433758af3
- `results/manifests/20261017T125327Z_activity.json` 8282bfff0f1c3a0b
- `results/manifests/20261020T015618Z_activity_act_zu3eg.json` 227dc39126a7c94b
- `results/manifests/20261022T120331Z_activity_wl_a35t.json` e5006f6de58fb9fc
- `results/manifests/20261022T120331Z_activity_wl_zu3eg.json` 223457fe2e724880
- `results/manifests/20261024T122427Z_activity_tim_a35t.json` a42f9884a539530f
- `results/manifests/20261024T122427Z_activity_tim_zu3eg.json` 8caa5359214df327
- `results/studies/20261017T125327Z_activity/aged_weights.csv` d0dba50380201348
- `results/studies/20261020T015618Z_activity_act_zu3eg/aged_weights.csv` 0059e4106f72152d
- `results/studies/20261022T120331Z_activity_wl_a35t/aged_weights.csv` f74db7fbc2c3eb77
- `results/studies/20261022T120331Z_activity_wl_zu3eg/aged_weights.csv` 624f74af8dd02a5f
- `results/studies/20261024T122427Z_activity_tim_a35t/aged_weights.csv` 88bb6038912edd7c
- `results/studies/20261024T122427Z_activity_tim_zu3eg/aged_weights.csv` 030c6e4265b4547e
- `vivado/local_run/analyze_aged.py` 456a67dfca1c1e48

Outputs: listed with SHA-256 in `study.json`.
