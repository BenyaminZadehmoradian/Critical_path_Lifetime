# S19b: Further paths to the candidate endpoints (report_timing -nworst 10)

| | |
|---|---|
| Study | S19b |
| Status | complete |
| Started (UTC) | 2026-10-27T18:44:44+00:00 |
| Finished (UTC) | 2026-10-27T18:44:48+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `b26cc46217` (uncommitted changes in src/scripts/params) |
| Command | `s19b_nworst.py 20261027T153721Z_nworst` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** Can a path that is not the worst path of its endpoint become the aged worst path (the gap left by S19)?

## Method
See the analyse() docstring. Run directory: `20261027T153721Z_nworst`. All 2984 listed paths (up to 10 to
each of the 50 worst endpoints of each implementation) are aged with one model: the S15 element model at the
activity-independent bound (v2: largest duty and frequency factor) or v1 static, without the LUT-pin split
(no pin data in this run). The aged worst slack of the worst path per endpoint (what the -nworst 1 lists of
the activity studies see) is compared with that of all listed paths. 'Not exhausted': endpoints with 10
listed paths whose 10th path still has a Lorenz bound s - a_max (R + skew_max - s) below that aged worst
slack, so further paths to them are not excluded by the bound.

## Results
| design | part | model | period | WNS | same impl. as S19 | endpoints | paths | aged worst nworst 1 | aged worst all | shift ps | shift % P | further paths worse | closest further ps | not exhausted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| aes | xc7a35tcpg236-1 | v2_bound | 9.896 | 0.347 | 1 | 50 | 500 | -0.02071 | -0.02071 | 0.0 | 0.0 | 0 | 0.0 | 45 |
| aes | xc7a35tcpg236-1 | v1_static | 9.896 | 0.347 | 1 | 50 | 500 | -0.01345 | -0.01345 | 0.0 | 0.0 | 0 | 0.0 | 42 |
| aes | xczu3eg-sbva484-1-i | v2_bound | 6.495 | 1.496 | 1 | 50 | 500 | 1.35716 | 1.35716 | 0.0 | 0.0 | 0 | 0.0 | 2 |
| aes | xczu3eg-sbva484-1-i | v1_static | 6.495 | 1.496 | 1 | 50 | 500 | 1.4158 | 1.4158 | 0.0 | 0.0 | 0 | 0.0 | 1 |
| picorv32 | xc7a35tcpg236-1 | v2_bound | 6.692 | 0.79 | 1 | 50 | 484 | 0.54545 | 0.54483 | 0.62 | 0.009 | 2 | -0.62 | 0 |
| picorv32 | xc7a35tcpg236-1 | v1_static | 6.692 | 0.79 | 1 | 50 | 484 | 0.55028 | 0.54969 | 0.59 | 0.009 | 2 | -0.59 | 0 |
| picorv32 | xczu3eg-sbva484-1-i | v2_bound | 3.099 | 0.77 | 1 | 50 | 500 | 0.70714 | 0.70714 | 0.0 | 0.0 | 0 | 0.0 | 0 |
| picorv32 | xczu3eg-sbva484-1-i | v1_static | 3.099 | 0.77 | 1 | 50 | 500 | 0.73371 | 0.73371 | 0.0 | 0.0 | 0 | 0.0 | 0 |
| sha256 | xc7a35tcpg236-1 | v2_bound | 12.127 | -0.166 | 1 | 50 | 500 | -0.73563 | -0.73563 | 0.0 | 0.0 | 0 | 0.0 | 5 |
| sha256 | xc7a35tcpg236-1 | v1_static | 12.127 | -0.166 | 1 | 50 | 500 | -0.72438 | -0.72438 | 0.0 | 0.0 | 0 | 0.0 | 5 |
| sha256 | xczu3eg-sbva484-1-i | v2_bound | 6.242 | 0.508 | 1 | 50 | 500 | 0.33467 | 0.33467 | 0.0 | 0.0 | 0 | 0.0 | 2 |
| sha256 | xczu3eg-sbva484-1-i | v1_static | 6.242 | 0.508 | 1 | 50 | 500 | 0.40888 | 0.40888 | 0.0 | 0.0 | 0 | 0.0 | 1 |

## Findings
1. Same implementation as the activity studies (period and WNS identical to S19): 12 of 12 rows.
2. Including the further paths moves the aged worst slack by at most 0.62 ps (0.009 % of the period;
   picorv32, xc7a35tcpg236-1, v2_bound); in 10 of 12 rows no further path is worse than the
   worst path per endpoint. The -nworst 1 lists therefore give the aged worst path to within that amount.
3. The Lorenz bound alone does not exclude the paths beyond the 10th of 54 endpoints (v2, summed over
   implementations): the bound is loose (a_max times the whole data-path delay). Those paths are not
   listed; the measured shifts of ranks 2-10 are the evidence for them, not a proof.

## Limitations
- NE = 50 worst endpoints, NW = 10 paths per endpoint (run_nworst.tcl).
- Activity-independent ageing; with SAIF activity the per-path ageing differs, the comparison between ranks of
  the same endpoint (which share the endpoint register and most of the logic) is expected to move less.

## Provenance

Sources:

- Lorenz, Barke, Schlichtmann, ICCAD 2010, 77-84, Sec. C 'Path-based reduction step'

Inputs (SHA-256):

- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `results/studies/20261027T153721Z_nworst/MANIFEST.json` c64043218bce5d06
- `results/studies/20261027T153721Z_nworst/nworst_paths.csv` 8706c49724540b4c
- `results/studies/20261027T153721Z_nworst/reports/nworst_aes.xc7a35tcpg236-1.txt` caba9f47781f04eb
- `results/studies/20261027T153721Z_nworst/reports/nworst_aes.xczu3eg-sbva484-1-i.txt` 90283ee4a7ba0f29
- `results/studies/20261027T153721Z_nworst/reports/nworst_picorv32.xc7a35tcpg236-1.txt` b23d37c9a0d4938b
- `results/studies/20261027T153721Z_nworst/reports/nworst_picorv32.xczu3eg-sbva484-1-i.txt` 66844fda16790b4e
- `results/studies/20261027T153721Z_nworst/reports/nworst_sha256.xc7a35tcpg236-1.txt` efca6126acba08f4
- `results/studies/20261027T153721Z_nworst/reports/nworst_sha256.xczu3eg-sbva484-1-i.txt` a9126ef819b547a6
- `results/studies/20261027T153721Z_nworst/run_info.txt` 9a1ffc8f2c80b1c7
- `scripts/s15_element_model_v2.py` 019bda55dc76a8aa
- `scripts/s19b_nworst.py` 2b3ba7dcd6e31acf
- `sources/lorenz2010_iccad_gate-macro-cell-aging.pdf` 8888126c916aaae4
- `studies/S19_path_completeness/completeness.csv` b64ea74cfdcdff18
- `vivado/local_run/run_nworst.tcl` 81fad35a215250f5

Outputs: listed with SHA-256 in `study.json`.
