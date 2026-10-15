# Local Vivado run: routing shares f_RO and f_path

The report's ring-oscillator-to-path factor `K = κ·ρ` has the envelope 0.47–4.22, mostly
because two routing shares are unknown: that of Coutet's ring oscillators (`f_RO`) and that
of a real critical path (`f_path`). Vivado's static timing gives both. This folder runs
that analysis. It needs Vivado (the free ML Standard edition is enough for xc7a35t) and no
board.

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

## What to send back

The whole `vivado/local_run/out/` folder, including `reports/`, and `vivado_run.log`.

## Limits (stated in the output as well)

- On 7 series, Vivado books the variable part of the LUT delay as net delay (UG906 v2022.2
  p.236). The measured shares are Vivado net shares. The narrowed envelope assumes they
  approximate physical routing shares, and it is reported next to the unconditional one.
- Coutet's exact oscillator placement is not published, so `f_RO` is a range over placements.
- Static timing gives slow-corner model delays, not ageing. This step only narrows `ρ`;
  `κ` still comes from Coutet Fig. 105.
- Three open-source designs are a small sample of "real critical paths".
- Version 2 was tested under `tclsh` with mocked Vivado commands
  (`tests/test_local_vivado_run.py`); the report parser is pinned to text from the real
  run 1. Run 1 and what went wrong in it are in `results_run1/NOTE.md`.
