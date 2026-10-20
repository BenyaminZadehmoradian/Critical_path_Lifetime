# Local Vivado run: routing shares f_RO and f_path

The report's ring-oscillator-to-path factor `K = κ·ρ` has the envelope 0.47–4.22, mostly
because two routing shares are unknown: that of Coutet's ring oscillators (`f_RO`) and that
of a real critical path (`f_path`). Vivado's static timing gives both. This folder runs
that analysis. It needs Vivado (the free ML Standard edition is enough for xc7a35t) and no
board.

## Isolation and traceability (read first)

Every study has its own directory and a `MANIFEST.json`; the index is `RUNS.md`. Start new
studies with `start_run.py` (never call `vivado` directly), so the study gets a fresh
directory, the code commit and the SHA-256 of every input are recorded before Vivado starts,
and the outputs are hashed when it stops:

```bash
source /mnt/data/Apps/2025.2.1/Vivado/settings64.sh
python3 vivado/local_run/start_run.py sweep --tier full --purpose "what this study is for"
python3 vivado/local_run/start_run.py local --part xc7a35tcpg236-1 --purpose "..."
python3 vivado/local_run/analyze_sweep.py vivado/local_run/runs/<run id>
```

`tests/test_provenance.py` checks every committed study against its manifest, the inputs
against the recorded git commit, and the params that adopt a study against the hash of its
manifest.

## Log, monitor and results store

Each study writes these files into its own directory. Drivers impl-6, resources-4, ulmro-2
and activity-8 or later write the event log and the timestamped log; studies started before
these versions have only `run_info.txt` and `vivado.log`.

| file | written by | content |
|---|---|---|
| `events.jsonl` | `lib_log.tcl` and `runlog.py` (via `start_run.py`) | one JSON object per line: launcher start, Vivado pid, plan (units per phase), start and end of every unit (design×condition, RO variant, batch) with status and measured values, every ERROR/WARNING line, low-memory alarms, Vivado exit code, wall time and peak memory |
| `run_log.tsv` | `lib_log.tcl` | every driver log line with its UTC time (ms) and the seconds since the start |
| `resources.csv` | `runlog.py` | every 30 s: available memory, swap, load, and the RSS and CPU time of the Vivado process tree |
| `vivado_messages.csv` | `runlog.py` | every Vivado message ID with severity, count and first occurrence |

Monitor (read-only):

```bash
python3 vivado/local_run/monitor.py                  # active studies and studies changed in the last 48 h
python3 vivado/local_run/monitor.py --watch 60       # live, every 60 s
python3 vivado/local_run/monitor.py --detail impl_zu3eg_rest
python3 vivado/local_run/monitor.py --all
```

The monitor gives each study one of these states: RUNNING, STALLED (no log write for 30
minutes), DEAD (the Vivado process is gone before "done"), DONE, DONE_ERR or CRASHED. It
also shows exact progress as finished units out of planned units, which unit is running and
for how long, the error lines, and memory use. It writes `runs/STATUS.csv` and appends to
`runs/status_history.csv`.

Results store:

```bash
python3 vivado/local_run/export_results.py --check   # results/db/studies.csv, tables_index.csv
```

`studies.csv` has one row per study. Its `use` column comes from `study_registry.csv`:
yes, no, partial with a scope, or unreviewed. `tables_index.csv` lists every CSV table of
every study, raw or analysis, with its row count and SHA-256. Each row names a single
study, and no file merges or averages two studies.

Documentation check of the flow (on the machine with Vivado):

```bash
python3 vivado/local_run/audit_commands.py           # docs/command_audit.csv; see docs/OFFICIAL_METHOD_MAP.md
```

## Results

Run 3 (Vivado 2025.2.1, xc7a35tcpg236-1) is in `results_run3/` and in the paper
(Sec. "Composition factor estimated by static timing"); the numbers are pinned in
`params/path_mapping_factors.yaml` (`vivado_sta_run3`) and checked by
`tests/test_local_vivado_run.py`. Run 1 is kept in `results_run1/` with `NOTE.md`; run 2
stopped at once (`get_sites` before any design was open) and produced no data.

## Run (script version 2.1)

From the repository root, in a shell where Vivado is on the PATH:

```bash
rm -rf vivado/local_run/out
vivado -mode batch -nojournal -log vivado/local_run/vivado_run.log -source vivado/local_run/run_vivado.tcl
python3 vivado/local_run/analyze_local.py
```

Optional: `-tclargs <part> <out_dir>` (default `xc7a35tcpg236-1`, `vivado/local_run/out`).

## What it does

| Step | Design | Measured |
|---|---|---|
| 12 runs | `ro_chain.v`: flip-flop → N LUT1 buffers → flip-flop, N = 4, 8, 16; placements `free` (timing-driven, 1 ns clock), `column` (4 LUTs per slice, consecutive slices), `one_per_slice`, `spread` (alternating between two distant slice columns); sites are chosen from the device | per-stage LUT and net delay from the full timing report → `f_RO` per placement |
| 3 × 2 runs | `designs/`: picorv32 (ISC), secworks AES and SHA-256 (BSD-2), out of context; pass 1 at 10 ns, pass 2 at the period pass 1 just met | route share of the worst path per endpoint (up to 2000) → `f_path` |

## Sensitivity sweep (run 4, script `run_sweep.tcl`)

Measures how much `f_RO`, `f_path` and hence ρ depend on the tool conditions:

| Group | Factors |
|---|---|
| Ring-oscillator chain | part / speed grade (-1, -2, -3, 100T), operating grade (commercial, industrial), timing corner (Slow, Fast), chain style (LUT1; LUT6 with the input on physical pin A1 / A3 / A6; two stages per LUT6_2 as in Coutet Fig. 111), placement (free, column, one per slice), length (8, 16) |
| Designs (picorv32, AES, SHA-256) | synthesis directive (default, AreaOptimized_high, PerformanceOptimized + retiming), full flattening, placer directive (ExtraTimingOpt + phys_opt, SpreadLogic_high, ExtraNetDelay_high), router Explore, period ×0.8 / ×1.0 / ×1.5, pblock at 85 % utilisation, industrial grade, speed grade -2 / -3; every run read at both corners |

```bash
# quick: RO chains on the first part only, design conditions on picorv32 only (~1.5 h)
vivado -mode batch -nojournal -log vivado/local_run/vivado_sweep.log -source vivado/local_run/run_sweep.tcl -tclargs quick
# full: all parts, all three designs (~4-6 h)
vivado -mode batch -nojournal -log vivado/local_run/vivado_sweep.log -source vivado/local_run/run_sweep.tcl -tclargs full
python3 vivado/local_run/analyze_sweep.py
```

Optional after the tier: `<out_dir> <part1> <part2> ...` (default `vivado/local_run/sweep`,
parts `xc7a35tcpg236-1 xc7a35tcpg236-2 xc7a35tcpg236-3 xc7a100tcsg324-1`; a part that is not
installed is logged and skipped). Output: `sweep/SUMMARY_sweep.md` (one-factor-at-a-time
tables, every combination, ρ over the whole sweep), `sweep/sweep_table.csv`, `reports/`.

## Pin versus routing (run 5, script `run_resources.tcl`)

Run 4 showed that Vivado books up to 0.57 ns per stage of LUT input-pin delay as net delay
on 7 series, so the net share overstates routing by an amount that depends on the pin.
Run 5 records the physical BEL pin (A1..A6) of every LUT input on every reported path
(`get_bel_pins`) and the routing nodes of fan-out-1 nets (`get_nodes`), as Sobas did for
his oscillators (thesis §3.5.2, pp.113-118, Table 3.3), and:

| Part | What | Why |
|---|---|---|
| xc7a35tcpg236-1 | LUT6 chains locked to each of A1..A6, LUT1 and LUT6_2 chains, 3 placements, corners Slow / Fast / SlowMin | pin-delay table; pin-corrected f_RO |
| xc7a35tcpg236-1 | 11 open-source designs (the 3 of run 3 plus SHA-512, ChaCha, BLAKE2s, a double-precision adder, SERV, a 10G Ethernet TX MAC, biRISC-V, NEORV32), 100 worst paths each with full reports | pin-corrected f_path from more than three logic cones |
| xczu3eg-sbva484-1-i | the same | the 16 nm device Sobas measured: his Table 3.3 checks the extraction, and his r applies natively |

```bash
source /mnt/data/Apps/2025.2.1/Vivado/settings64.sh
python3 vivado/local_run/start_run.py resources --tier full --purpose "pin delay vs routing, 11 designs, A7 + ZU3EG"
python3 vivado/local_run/analyze_resources.py vivado/local_run/runs/<run id>
```

## What to send back

For run 3: the whole `vivado/local_run/out/` folder, including `reports/`, and `vivado_run.log`.
For the sweep: the whole `vivado/local_run/sweep/` folder and `vivado_sweep.log`.

## Limits (stated in the output as well)

- On 7 series, Vivado books the variable part of the LUT delay as net delay (UG906 v2022.2
  p.236). The measured shares are Vivado net shares. The narrowed envelope assumes they
  approximate physical routing shares, and it is reported next to the unconditional one.
- Coutet's oscillators were packed two stages per LUT6 on mixed input pins (thesis Fig. 111,
  p.154); the chain here uses one LUT1 per LUT6 on I0, so `f_RO` is a range over placements
  and the sweep (`run_sweep.tcl`) adds the packing and pin variants.
- Static timing gives slow-corner model delays, not ageing. This step only narrows `ρ`;
  `κ` still comes from Coutet Fig. 105.
- Three open-source designs are a small sample of "real critical paths".
- Version 2 was tested under `tclsh` with mocked Vivado commands
  (`tests/test_local_vivado_run.py`); the report parser is pinned to text from the real
  run 1. Run 1 and what went wrong in it are in `results_run1/NOTE.md`.
