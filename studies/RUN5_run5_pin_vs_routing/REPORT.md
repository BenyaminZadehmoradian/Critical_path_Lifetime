# RUN5: Run 5: LUT input pin vs routing (get_bel_pins, get_nodes), 10 designs, two parts

| | |
|---|---|
| Study | RUN5 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-17T13:49:26+00:00 to 2026-10-17T19:30:22+00:00 |
| Original code commit(s) | `2436ade9f6` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (3 commits) |
| Status | complete |

**Question.** How much of Vivado's net delay is LUT input-pin delay, and what is the pin-corrected routing share of RO chains and designs on xc7a35t and xczu3eg?

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261017T134926Z_resources | 2026-10-17T13:49:26+00:00 | 2026-10-17T19:30:22+00:00 | 2436ade9f6 | 2025.2.1 | complete_with_errors | yes | 20261017T134926Z_resources.json |

## Question, method and results (as documented at the time)
From `vivado/local_run/RUNS.md`, section 'run 5 (complete_with_errors':

Driver `run_resources.tcl` script resources-2 (commit 2436ade), tier full, xc7a35tcpg236-1 and
xczu3eg-sbva484-1-i, 48 oscillator-chain implementations per part (3 corners each), designs
picorv32 aes sha256 sha512 chacha blake2s fpu_add serv xgmii_tx biriscv (Slow and Fast corner,
2000 paths, 100 reports). 189 output hashes verified against MANIFEST.json (SHA-256 of the
manifest fe9e2ce5...266df366). Errors: neorv32 on both parts synthesised to 1 slice (default
generics disable every interface, so the core has no observable output; Synth 8-3917 "port
... driven by constant 0"), excluded. Fixed for later runs in resources-3 (XBUS_EN=true,
IO_GPIO_NUM=8; an empty WNS now raises a clear error). The analysis needed one fix after the
run: UltraScale+ reports, and CARRY4 arcs on 7 series, put the delays on the line after the
cell name (`unwrap` in analyze_resources.py, test_unwrap_ultrascale_report); before the fix
the CARRY4 arcs of the 7-series design paths were silently dropped, which is why the first
commit message (6be0871) quotes rho 0.75-0.96 instead of the correct 0.79-1.05. Results: docs/IDEA_AUDIT_2026-10.md,
A2 and A5 ("Run 5 result").

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_resources.tcl`, `vivado/local_run/analyze_resources.py` up to the commit that ran (2436ade9f6). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- vivado/local_run/RUNS.md: 'run 5 (complete_with_errors'

Inputs (SHA-256):

- `results/manifests/20261017T134926Z_resources.json` fe9e2ce599d53efc
- `results/studies/20261017T134926Z_resources/resources_table.csv` 7258d2b560e0c464
- `vivado/local_run/RUNS.md` 6ff2438f4ad2944e
- `vivado/local_run/analyze_resources.py` 24db441c0f208a20
- `vivado/local_run/run_resources.tcl` a0ca8badbbda5a03

Outputs: listed with SHA-256 in `study.json`.
