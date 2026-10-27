# RUN6: Run 6: switching activity of the critical-path nets and LUT arc classes (xc7a35t)

| | |
|---|---|
| Study | RUN6 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-17T12:53:27+00:00 to 2026-10-17T13:13:15+00:00 |
| Original code commit(s) | `5fb431ef20` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (5 commits), Claude Fable 5.1 (1 commits) |
| Status | complete |

**Question.** Are the nets of the 100 worst paths quasi-static under a realistic workload (xsim SAIF), and which LUT arc classes occur?

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261017T125327Z_activity | 2026-10-17T12:53:27+00:00 | 2026-10-17T13:13:15+00:00 | 5fb431ef20 | 2025.2.1 | complete | yes | 20261017T125327Z_activity.json |

## Question, method and results (as documented at the time)
From `vivado/local_run/RUNS.md`, section 'run 6 (complete':

Driver `run_activity.tcl` (`start_run.py activity --tier full`), part xc7a35tcpg236-1, designs
picorv32/aes/sha256 with testbenches in `tb/` (post-implementation functional simulation in
xsim, SAIF, read_saif). Outputs: static probability and signal rate of every net of the 100
worst paths, whole-design static-probability histogram, LUT BEL/sibling/pin per LUT on the
paths. Analysis `analyze_activity.py`. Purpose: docs/IDEA_AUDIT_2026-10.md findings A3, A5, A7.

Run history (all on the user's machine, kept in `runs/`, not archived): 110133Z, 111415Z,
112222Z failed (secworks testbenches, missing trace info, xsim prompt); 113954Z empty SAIF
(log_saif found no object); 115625Z / 120247Z SAIF correct but read_saif failed on the xsim
top-scope name `tb_aes(CLK_HALF_PERIOD=...)`; 122231Z picorv32 TRAP at 107 ns (reset released
during glbl GSR). **125327Z (script activity-7, commit 5fb431e)**: all three designs 200 us,
every path net matched in the SAIF (986/578/1066), picorv32 active (15 094 mem_valid
transitions, 1 372 byte-0 store strobes, trap never set). Archived unchanged as
`results_run6/` (26 output hashes verified against MANIFEST.json, SHA-256 of the manifest
8282bfff...c2deb12c). Results: docs/IDEA_AUDIT_2026-10.md A3 and A5 ("Run 6 result").

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_activity.tcl`, `vivado/local_run/analyze_activity.py`, `vivado/local_run/analyze_aged.py` up to the commit that ran (5fb431ef20). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- vivado/local_run/RUNS.md: 'run 6 (complete'

Inputs (SHA-256):

- `results/manifests/20261017T125327Z_activity.json` 8282bfff0f1c3a0b
- `results/studies/20261017T125327Z_activity/activity_table.csv` 41b19070546b894a
- `results/studies/20261017T125327Z_activity/aged_table.csv` d9efe29b87bcb2ac
- `results/studies/20261017T125327Z_activity/aged_weights.csv` d0dba50380201348
- `vivado/local_run/RUNS.md` 6ff2438f4ad2944e
- `vivado/local_run/analyze_activity.py` 5fd8f7231a4cdc42
- `vivado/local_run/analyze_aged.py` 456a67dfca1c1e48
- `vivado/local_run/run_activity.tcl` 2567490fce757c77

Outputs: listed with SHA-256 in `study.json`.
