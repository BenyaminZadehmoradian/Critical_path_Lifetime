# Critical-path lifetime modelling for FPGAs

Estimate **when transistor ageing (BTI, HCI) consumes the timing slack of an FPGA
critical path**, by simulation only, using empirical models whose every parameter
is traced to a page, table and equation of a published source.

![Method flow](docs/figures/methodology_flow.png)

## Repository layout

```
paper/        LaTeX technical report (main.tex, references.bib, figures/, BUILD.txt)
params/       Model parameters as YAML, each value with source page/table/equation
  coutet2020_artix7_28nm.yaml     Artix-7 28 nm: BTI (DC0/DC1, 2 voltage forms), HCI, statistics
  sobas2023_zynqusp_16nm.yaml     Zynq UltraScale+ 16 nm: BTI (DC0/DC1)
  naouss2016_cyclone3_65nm.yaml   Cyclone III 65 nm: per-LUT NBTI (research only)
src/fpga_aging/   Python implementation of the published equations
scripts/      estimate_lifetime.py (one path), lifetime_from_vivado.py (many paths),
              run_simulations.py, make_paper_figures.py, make_flow_diagram.py, fetch_sources.sh
vivado/       export_timing_paths.tcl — exports the worst setup paths to CSV
              local_run/ — Vivado studies, one isolated folder + MANIFEST.json each (RUNS.md)
tests/        91 checks: reproduce numbers printed in the sources and in the report
results/      Simulation outputs (CSV, JSON, PNG), SUMMARY.md, PROVENANCE.json (code + hashes)
docs/         VERIFICATION.md (source audit), PUBLISHABILITY.md (related work, novelty, verdict),
              figures/methodology_flow.{svg,png}
sources/      Download manifest and SHA-256 of the primary-source PDFs
```

## Quick start

```bash
pip install numpy scipy matplotlib pyyaml pytest cairosvg
make test                      # verify the models against the sources
make sim                       # run all simulations -> results/
python scripts/estimate_lifetime.py --device artix7 --treq 10 --d0 9.70 --tj 70 --vccint 1.0
make paper                     # needs latexmk + biber
```

## Using your own Vivado design (Artix-7)

In Vivado, with the routed design open:
```tcl
source vivado/export_timing_paths.tcl
export_timing_paths paths.csv 100
```
Then:
```bash
python scripts/lifetime_from_vivado.py paths.csv --device artix7 --tj 70 --vccint 1.0 -o results/my_design.csv
```
Each path is aged with `d0 = DATAPATH_DELAY` and failure budget `DATAPATH_DELAY + SLACK`;
both the RO-mean (K = 1) and worst-edge (K = 2) lifetimes are reported, sorted by the latter;
clock-network ageing is not modelled. Paths containing CARRY, DSP, BRAM or clock cells are
flagged. The Tcl uses property names from AMD UG912; it was executed here only against
mocked Vivado commands, so check one row against `report_timing` on first use.

## What you supply from your design

| Input | Where it comes from |
|---|---|
| `T_req`, `d0` | Vivado `report_timing` on the post-route critical path |
| `Tj` | Vivado `report_power` or a validated thermal model |
| `VCCINT` | the voltage actually applied (absolute volts) |
| toggle rate (optional, HCI) | SAIF from a functional simulation |

## Headline result

Vendors state that end-of-life degradation is already inside their timing models, so the
robust output is the **required end-of-life delay margin** rather than a date. A ring
oscillator measures the *mean* of rise and fall delay, while STA uses the slower edge, so
the path delay increase is `K` times the RO-mean increase (`K = κ·ρ`, bounded from published
per-edge and per-resource data, `params/path_mapping_factors.yaml`).

| 20 years, static-stress BTI | K = 1 (RO mean) | **K = 1.56 (measured edges)** | K = 2 (single edge) | envelope |
|---|---|---|---|---|
| Artix-7, 100 °C, 1.05 V | 3.3 % | **5.2 %** | 6.7 % | 1.6–14.1 % |
| Zynq US+, 100 °C, 0.90 V | 1.2 % | — (28 nm value) | 2.5 % | 0.6–5.2 % |

K = 1.56 is read from Coutet's per-edge data (Fig. 105, 1.10 V). Vivado static timing
(2025.2.1, xc7a35t; `vivado/local_run/`) gives a net share of 0.64–0.76 for a densely placed
ring-oscillator chain and 0.54–0.83 for the critical paths of picorv32 / AES / SHA-256, so the
composition factor is ρ = 0.85–1.19 (0.97 at the centre) and the 28 nm margin with the measured
edge factor is 4.4–6.2 % (run 3, one condition). The sensitivity sweep (run 4: 150 oscillator
and 84 design implementations over grades, corners, input pins, packing, directives, period and
congestion) widens this to ρ = 0.79–1.34, margin 4.1–7.0 % (0.91–1.25, 4.7–6.5 % for Coutet's
packing); the LUT input pin is the largest factor. Both are conditional on Vivado's net delay as
a routing proxy (biased upward). Illustrative path
(70 °C, 1.0 V, 3 % slack): 47.9 y at K = 1, **9.2 y at K = 1.56**, 3.6 y at K = 2.
Field data from 298 Virtex-6 devices (European XFEL) are not inconsistent with the BTI
time exponent (a weak test). See `results/SUMMARY.md` and `docs/PUBLISHABILITY.md`.

## Which FPGAs can be modelled

| Device | Source | Status |
|---|---|---|
| Xilinx 7-series 28 nm (Artix-7 measured) | Coutet 2020 | supported; fit 55–115 °C, 1.0–1.5 V |
| Zynq UltraScale+ 16 nm FinFET (ZU3EG measured) | Sobas 2023 | supported; fit 25–115 °C, 0.85–1.105 V |
| Altera Cyclone III 65 nm | Naouss 2016 | per-LUT research model only (no V/T terms) |
| Others (UltraScale 20 nm, Versal, Intel, Lattice …) | — | no published parameters |

Applying a ring-oscillator drift to a whole application path follows the source
author's own assumption (Coutet 2020, p.168). Static-stress models are worst cases.
See `docs/VERIFICATION.md` for every limitation and the errors found in the
original bibliography and in the sources.
