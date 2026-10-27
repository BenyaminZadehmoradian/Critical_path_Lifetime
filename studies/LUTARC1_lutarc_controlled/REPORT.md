# LUTARC1: LUT arc experiment lutarc-1: isolated LUTs, both parts

| | |
|---|---|
| Study | LUTARC1 |
| Status | complete |
| Started (UTC) | 2026-10-27T11:08:16+00:00 |
| Finished (UTC) | 2026-10-27T11:08:16+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `18037ee318` |
| Command | `retro_records.py` |
| Python / numpy | 3.13.16 / 2.5.3 |
| Record type | retroactive record, written 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic); nothing recomputed |
| Original runs (UTC) | 2026-10-24T12:24:27+00:00 to 2026-10-24T12:27:37+00:00 |
| Original code commit(s) | `f6c35a00c1` |
| Original implementation (git trailers of the driver/analysis commits up to the run) | Claude Opus 5.5 (1 commits) |
| Status | complete |

**Question.** Does any controlled single-LUT configuration (pin, lock, fracturing, site type) give the 7-series 0.30 ns arc class?

## Runs
| run | created (UTC) | sealed (UTC) | commit | Vivado | status | registry | manifest |
|---|---|---|---|---|---|---|---|
| 20261024T122427Z_lutarc_lutarc | 2026-10-24T12:24:27+00:00 | 2026-10-24T12:27:37+00:00 | f6c35a00c1 | 2025.2.1 | complete | yes | 20261024T122427Z_lutarc_lutarc.json |

## Question, method and results (as documented at the time)
From `vivado/local_run/RUNS.md`, section 'Timing simulation, LUT arc experiment':

**Timing-simulation result (2026-10-24, 20261024T122427Z_activity_tim_a35t / _tim_zu3eg, activity-11,
Vivado rc 0, 64 / 94 min).** compare_timesim.py: 5 of 6 timing simulations compute exactly what the
functional ones compute (testbench results identical, no net moves its static probability by more
than 0.05, max 0.006-0.038); glitches raise the toggle count by 1.3x (picorv32) to 3.4-4.4x (aes) and
9.9x (sha256 16 nm), slow-corner SDF maxima without pulse rejection. a35t sha256.timing at 12.293 ns
(= period - WNS, zero setup slack in STA) gives different digests (1201 nets |dSP| > 0.05): excluded.
Timing-check messages: picorv32 a35t 115172 (setup/hold at FFs fed by the testbench's posedge-driven
memory model; results nevertheless equal), zu3eg aes / sha256 3-8 recovery/removal at reset release,
zu3eg picorv32 5764 $width.

**LUT arc result (2026-10-24, 20261024T122427Z_lutarc_lutarc, lutarc-1, Vivado rc 0, 190 s).** 2 parts x
20 cases x 124 arcs, every cell on the requested site/BEL, timing-arc property = report_timing value in
all 248 arcs. xc7a35t: 6LUT 0.124 ns on every physical pin in every case (alone, reversed lock, LUT5
alone, fractured), 5LUT 0.116-0.157 ns: no controlled case gives the 0.30 ns class -> it depends on the
routed-design context. xczu3eg: arc set by the physical pin only (6LUT A1 0.174-0.179 ... A6
0.038-0.040 ns; L6 = L6R; 5LUT +~0.02 ns), matching the worst-path arcs of all four 16 nm activity
studies (C10). Audit after activity-11/lutarc-1: 3033 command uses, all ok (docs/command_audit.csv).

1. **tier timing (activity-11).** Question: does the zero-delay functional SAIF of run 6 / C4 / C9
   miss activity that glitches add? Each of aes, picorv32, sha256 is implemented once and simulated
   with the run-6 workload as functional netlist and as timing netlist with the slow-corner SDF,
   xelab options as in Vivado's own post-implementation timing simulation (transport interconnect
   delays, no pulse rejection: every glitch the SDF delays produce reaches the SAIF). Clock period
   = implemented period, or period - WNS when WNS < 0 (a35t sha256: 12.293 ns) so that the timing
   simulation has no setup violation; the driver logs the number of "timing violation" messages.
   Labels <design>.func / <design>.timing. Also: sibling-LUT detection now A-H (UltraScale+).
2. **run_lutarc.tcl (lutarc-1).** Controlled experiment on the 7-series 0.30 ns LUT arc class:
   one LUT per slice with hand-set kind (LUT6 alone, reversed lock, LUT5 alone, LUT5 + LUT2 on the
   same site in both directions), site type and LUT letter; arc = timing-arc property and the
   report_timing value. Parts xc7a35tcpg236-1 and xczu3eg-sbva484-1-i.
3. **Q4b (analysis only).** analyze_activity.py now groups the LUT arcs of the worst paths by
   physical input. On xczu3eg (wl_zu3eg, random): 6LUT A1 0.178, A2 0.149, A3 0.116, A4 0.098,
   A5 0.063, A6 0.039 ns in all three designs (within 0.004 ns); on run 6 (xc7a35t) the 6LUT median
   is 0.124 ns on every pin of aes, but 0.30 ns on some pins of picorv32 / sha256 - the 7-series
   class is not set by the physical pin alone.

## Result tables
The analysis tables of the runs are copied unchanged as CSV into this folder (study.json lists them with
SHA-256); where several runs share one table format they are joined with a 'source' column.

## Attribution
The implementation model is taken from the Co-Authored-By trailers of the git commits that changed
`vivado/local_run/run_lutarc.tcl`, `vivado/local_run/analyze_lutarc.py` up to the commit that ran (f6c35a00c1). The record itself was
written on 2026-10-27 by claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Provenance

Sources:

- vivado/local_run/RUNS.md: 'Timing simulation, LUT arc experiment'

Inputs (SHA-256):

- `results/manifests/20261024T122427Z_lutarc_lutarc.json` 0e4907f809cb3ccc
- `results/studies/20261024T122427Z_lutarc_lutarc/lutarc_table.csv` 062f40ddac875b12
- `vivado/local_run/RUNS.md` 6ff2438f4ad2944e
- `vivado/local_run/analyze_lutarc.py` 2eb3ab7b4765474a
- `vivado/local_run/run_lutarc.tcl` 8a18780d264aca85

Outputs: listed with SHA-256 in `study.json`.
