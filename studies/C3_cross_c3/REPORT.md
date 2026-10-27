# C3: Cross-study comparison C3 FPGA families

| | |
|---|---|
| Study | C3 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-17T13:49:26+00:00 to 2026-10-20T01:56:18+00:00 |
| Original code commit(s) | `2436ade9f6`, `6be4327592`, `dfa4fe8528`, `f91750d579` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (4 commits) |
| Status | complete |

**Question.** Named cross-study comparison C3 of the 2026-10 campaign (scripts/cross_study_2026_10.py).

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261017T134926Z_resources | 2026-10-17T13:49:26+00:00 | 2026-10-17T19:30:22+00:00 | 2436ade9f6 | 2025.2.1 | complete_with_errors | yes | 20261017T134926Z_resources.json |
| 20261018T091231Z_resources_res_artix7_big | 2026-10-18T09:12:31+00:00 | 2026-10-18T15:35:28+00:00 | f91750d579 | 2025.2.1 | complete | yes | 20261018T091231Z_resources_res_artix7_big.json |
| 20261018T153535Z_resources_res_kintex7 | 2026-10-18T15:35:35+00:00 | 2026-10-18T21:29:18+00:00 | dfa4fe8528 | 2025.2.1 | complete | yes | 20261018T153535Z_resources_res_kintex7.json |
| 20261018T212926Z_resources_res_kintexusp | 2026-10-18T21:29:26+00:00 | 2026-10-19T05:35:58+00:00 | dfa4fe8528 | 2025.2.1 | complete | yes | 20261018T212926Z_resources_res_kintexusp.json |
| 20261019T090645Z_resources_res_spartan7 | 2026-10-19T09:06:45+00:00 | 2026-10-19T13:37:45+00:00 | 6be4327592 | 2025.2.1 | complete | yes | 20261019T090645Z_resources_res_spartan7.json |
| 20261019T090645Z_resources_res_zynqusp | 2026-10-19T09:06:45+00:00 | 2026-10-19T17:07:06+00:00 | 6be4327592 | 2025.2.1 | complete | yes | 20261019T090645Z_resources_res_zynqusp.json |
| 20261019T133746Z_resources_res_zynq7 | 2026-10-19T13:37:46+00:00 | 2026-10-19T22:30:48+00:00 | 6be4327592 | 2025.2.1 | complete | yes | 20261019T133746Z_resources_res_zynq7.json |
| 20261019T170706Z_resources_res_artixusp | 2026-10-19T17:07:06+00:00 | 2026-10-20T01:56:18+00:00 | 6be4327592 | 2025.2.1 | complete | yes | 20261019T170706Z_resources_res_artixusp.json |

## Question, method and results (as documented at the time)
From `results/cross/2026-10/CROSS_2026-10.md`, section 'C3 FPGA families':

| part | study | f_RO corr. | f_path corr. | ρ corr. |
|---|---|---|---|---|
| xc7a35tcpg236-1 | 20261017T134926Z_resources | 0.26–0.35 | 0.273–0.612 | 0.785–1.05 |
| xczu3eg-sbva484-1-i | 20261017T134926Z_resources | 0.399–0.492 | 0.599–0.769 | 0.753–0.957 |
| xc7a100tcsg324-1 | 20261018T091231Z_resources_res_artix7_big | 0.252–0.353 | 0.255–0.6 | 0.789–1.063 |
| xc7a200tsbg484-1 | 20261018T091231Z_resources_res_artix7_big | 0.279–0.344 | 0.291–0.936 | 0.595–1.034 |
| xc7s25csga225-1 | 20261019T090645Z_resources_res_spartan7 | 0.262–0.352 | 0.424–0.707 | 0.728–0.973 |
| xc7s50csga324-1 | 20261019T090645Z_resources_res_spartan7 | 0.26–0.35 | 0.414–0.611 | 0.786–0.976 |
| xc7k160tfbg484-1 | 20261018T153535Z_resources_res_kintex7 | 0.301–0.401 | 0.528–0.714 | 0.742–0.951 |
| xc7k70tfbg484-1 | 20261018T153535Z_resources_res_kintex7 | 0.272–0.406 | 0.534–0.71 | 0.731–0.951 |
| xc7z010clg400-1 | 20261019T133746Z_resources_res_zynq7 | 0.242–0.343 | 0.32–0.936 | 0.581–1.015 |
| xc7z020clg400-1 | 20261019T133746Z_resources_res_zynq7 | 0.245–0.341 | 0.4–0.631 | 0.767–0.978 |
| xcau10p-sbvb484-1-e | 20261019T170706Z_resources_res_artixusp | 0.463–0.546 | 0.6–0.813 | 0.757–0.978 |
| xcau15p-sbvb484-1-e | 20261019T170706Z_resources_res_artixusp | 0.463–0.546 | 0.6–0.813 | 0.757–0.978 |
| xcku3p-ffva676-1-e | 20261018T212926Z_resources_res_kintexusp | 0.397–0.49 | 0.588–0.787 | 0.74–0.961 |
| xcku5p-ffvb676-1-e | 20261018T212926Z_resources_res_kintexusp | 0.404–0.495 | 0.59–0.789 | 0.742–0.962 |
| xczu2cg-sbva484-1-e | 20261019T090645Z_resources_res_zynqusp | 0.399–0.492 | 0.599–0.769 | 0.753–0.957 |
| xczu7ev-ffvc1156-2-e | 20261019T090645Z_resources_res_zynqusp | 0.401–0.501 | 0.643–0.884 | 0.678–0.943 |

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_resources.tcl`, `vivado/local_run/analyze_resources.py`, `scripts/cross_study_2026_10.py` up to the commit that ran (6be4327592). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- results/cross/2026-10/CROSS_2026-10.md: 'C3 FPGA families'

Inputs (SHA-256):

- `results/cross/2026-10/C3_families.csv` 7513b66227492104
- `results/cross/2026-10/CROSS_2026-10.md` 971b1f269e0d6fd0
- `results/manifests/20261017T134926Z_resources.json` fe9e2ce599d53efc
- `results/manifests/20261018T091231Z_resources_res_artix7_big.json` fe9a739b2a796312
- `results/manifests/20261018T153535Z_resources_res_kintex7.json` 98e1a0e26301cd4d
- `results/manifests/20261018T212926Z_resources_res_kintexusp.json` 9c6c73b49cf61c75
- `results/manifests/20261019T090645Z_resources_res_spartan7.json` e23ded15419c7a19
- `results/manifests/20261019T090645Z_resources_res_zynqusp.json` a799683f94a5eb96
- `results/manifests/20261019T133746Z_resources_res_zynq7.json` 7c048ed2334a7bd7
- `results/manifests/20261019T170706Z_resources_res_artixusp.json` 8a361a9a3b3565cb
- `scripts/cross_study_2026_10.py` 8262dc8a22820a73
- `vivado/local_run/analyze_resources.py` 24db441c0f208a20
- `vivado/local_run/run_resources.tcl` a0ca8badbbda5a03

Outputs: listed with SHA-256 in `study.json`.
