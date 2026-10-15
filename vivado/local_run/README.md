# Local Vivado run: routing shares f_RO and f_path

The report's ring-oscillator-to-path factor `K = κ·ρ` has the envelope 0.47–4.22, mostly
because two routing shares are unknown: that of Coutet's ring oscillators (`f_RO`) and that
of a real critical path (`f_path`). Vivado's static timing gives both. This folder runs
that analysis. It needs Vivado (the free ML Standard edition is enough for xc7a35t) and no
board.

## Run

From the repository root:

```bash
python vivado/local_run/gen_logic_mesh.py                       # writes logic_mesh.v
vivado -mode batch -source vivado/local_run/run_vivado.tcl       # 15–40 min
python vivado/local_run/analyze_local.py                         # writes out/SUMMARY_local.md
```

Optional arguments: `-tclargs <part> <out_dir>` (default `xc7a35tcpg236-1`,
`vivado/local_run/out`). On Windows, use the "Vivado 20xx Tcl Shell" and the same commands.

## What it does

| Step | Design | Measured |
|---|---|---|
| 12 runs | `ro_chain.v`: flip-flop → N LUT1 buffers → flip-flop, N = 4, 8, 16; placements `free`, `column` (4 LUTs per slice), `one_per_slice`, `spread` (every hop ~30 columns / 60 rows) | logic and net delay per stage by differencing the lengths → `f_RO` per placement |
| 1 run | `logic_mesh.v`: 64-bit LFSR → 10 layers of random 5-input logic → registers (no carry, DSP, BRAM) | route share of up to 1000 worst LUT-only paths → `f_path` quantiles |

## What to send back

The whole `vivado/local_run/out/` folder (it is small): `ro_chain_paths.csv`,
`mesh_paths.csv`, `report_example.txt`, `run_info.txt`, `mesh_utilization.txt`,
`SUMMARY_local.md`. Please also say the Vivado version.

`report_example.txt` lets me check that the parser read the "Data Path Delay" line
correctly. `run_info.txt` lists the placed sites, so I can confirm the fixed placements
were applied.

## Limits (stated in the output as well)

- On 7 series, Vivado books the variable part of the LUT delay as net delay (UG906 v2022.2
  p.236). The measured shares are "Vivado net shares". The narrowed envelope assumes they
  approximate physical routing shares, and it is reported next to the unconditional one.
- Coutet's exact oscillator placement is not published, so `f_RO` is reported as a range
  over placements, not as one value.
- Static timing gives slow-corner model delays, not ageing. This step only narrows the
  composition factor `ρ`. The edge factor `κ` still comes from Coutet Fig. 105.
- This was tested only under `tclsh` with mocked Vivado commands
  (`tests/test_local_vivado_run.py`). If a step fails, `run_info.txt` records the error
  and the remaining runs continue.
