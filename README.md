# Critical-path lifetime modelling for FPGAs

Estimate **when transistor ageing (BTI, HCI) consumes the timing slack of an FPGA
critical path**, by simulation only, using empirical models whose every parameter
is traced to a page, table and equation of a published source.

![Method flow](docs/figures/methodology_flow.png)

**Current state of every claim: [`docs/STATUS.md`](docs/STATUS.md).** The repository holds two models:

* **model v1** (the command-line tools below, `results/`): RO-mean drift times an edge factor K on the whole path;
* **model v2** (the paper, studies S15 onwards; tool `fpga-aging-margin`): the duty-dependent drift of each timing element of the routed design
  from Vivado's static timing and simulated activity (`scripts/s15_element_model_v2.py`, `params/element_model_v2.yaml`).

## Repository layout

```
paper/        LaTeX manuscript in IEEEtran (main.tex, references.bib, figures/, BUILD.txt), model v2
params/       Model parameters as YAML, each value with source page/table/equation
  coutet2020_artix7_28nm.yaml     Artix-7 28 nm: BTI (DC0/DC1, 2 voltage forms), HCI, statistics
  sobas2023_zynqusp_16nm.yaml     Zynq UltraScale+ 16 nm: BTI (DC0/DC1)
  naouss2016_cyclone3_65nm.yaml   Cyclone III 65 nm: per-LUT NBTI (research only)
src/fpga_aging/   Python implementation of the published equations; cli.py (the three tools below); element.py (model v2)
scripts/      estimate_lifetime.py (one path), lifetime_from_vivado.py (many paths), run_simulations.py,
              s13_*.py ... s41_*.py (one script per study), make_paper_v3_figures.py (paper figures),
              make_book_figures.py, fetch_sources.sh
vivado/       export_timing_paths.tcl — exports the worst setup paths to CSV
              local_run/ — Vivado studies, one isolated folder + MANIFEST.json each (RUNS.md)
tests/        pytest suite: numbers printed in the sources, the tools, the Vivado drivers (mocked Vivado
              under tclsh; Verilog testbenches under Icarus). Without tclsh/iverilog those tests are skipped
              (pytest -rs lists them)
results/      Simulation outputs (CSV, JSON, PNG), SUMMARY.md, PROVENANCE.json (code + hashes)
studies/      one folder per study (REPORT.md, CSV, study.json with input/output hashes); INDEX.csv
book/         the whole project explained from zero, in Persian (36 chapters, Markdown; chapter 36 lists every study): [book/](book/)
docs/         STATUS.md (current claims), VERIFICATION.md (source audit), review_*/ (reviews, in date order),
              figures/methodology_flow.{svg,png}
sources/      Download manifest and SHA-256 of the primary-source PDFs
```

## Quick start

```bash
pip install -e .[dev]          # or: make install
make test                      # needs tclsh and iverilog for the Vivado-driver and testbench tests
make sim                       # model v1 simulations -> results/ (byte-identical CSV/MD/JSON)
fpga-aging-path --device artix7 --treq 10 --d0 9.70 --tj 70 --vccint 1.0
#   (same as python scripts/estimate_lifetime.py ...)
make paper                     # needs latexmk, biber, biblatex-ieee
```

A path with zero or negative slack is reported as already failing; every answer lists the warnings
of the parameter ranges, including how far the lifetime lies beyond the longest stress time of the
data (11,650 h at 28 nm, 8,000 h at 16 nm): the lifetimes are extrapolations, not measurements.

## End-of-life margin of your own design (model v2)

In Vivado, with the routed design open:
```tcl
source vivado/export_element_report.tcl
export_element_report timing.txt lut_pins.csv 2000 10
```
Then:
```bash
fpga-aging-margin timing.txt --part xc7a35tcpg236-1 --lut-pins lut_pins.csv                                   # bound, no activity needed
fpga-aging-margin timing.txt --part xc7a35tcpg236-1 --lut-pins lut_pins.csv --saif activity.saif --strip tb/dut
```
Example (four paths of `tests/data`): bound 4.3 %, meaning that a design with a critical delay of 10 ns needs 0.43 ns of slack when new.
Conditions are fixed: 20 years, Tj 100 °C, data-sheet supply, mean device. Parts: 7 series and UltraScale+. The SAIF must come from the
simulation of the routed netlist. The export script uses commands that ran in the studies but has not itself been run in Vivado yet.

## Lifetime of single paths (model v1, Artix-7)

In Vivado, with the routed design open:
```tcl
source vivado/export_timing_paths.tcl
export_timing_paths paths.csv 100
```
Then:
```bash
fpga-aging-vivado paths.csv --device artix7 --tj 70 --vccint 1.0 --delay-factor 1.56 -o results/my_design.csv
```
Each path is aged with `d0 = DATAPATH_DELAY` and failure budget `DATAPATH_DELAY + SLACK`;
the RO-mean (K = 1) and the `--delay-factor` (default K = 2, worst edge) lifetimes are reported, sorted by the latter;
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

**Paper (model v2, S22-S32):** end-of-life margin of six designs, 20 years at 100 °C and the data-sheet supply, in % of
the fresh critical delay: 4.8 % at 28 nm and 3.0-3.9 % at 16 nm without activity information; 3.8 % and 1.2 % for
running workloads (medians over designs and implementations). 28 nm 95th percentile 6.4-8.2 %, up to 11.4 % for
90 % of devices (S31). The table below is **model v1** (the command-line tools).

Vendors state that end-of-life degradation is already inside their timing models, so the
robust output is the **required end-of-life delay margin** rather than a date. A ring
oscillator measures the *mean* of rise and fall delay, while STA uses the slower edge, so
the path delay increase is `K` times the RO-mean increase (`K = κ·ρ`, bounded from published
per-edge and per-resource data, `params/path_mapping_factors.yaml`).

| 20 years, static-stress BTI | K = 1 (RO mean) | **K measured** | K = 2 (single edge) | envelope (28 nm K bounds) |
|---|---|---|---|---|
| Artix-7, 100 °C, 1.05 V | 3.3 % | **5.2 %** (K = 1.56) | 6.7 % | 1.6–14.1 % |
| Zynq US+, 100 °C, 0.876 V | 1.2 % | **4.5 %** (K = 3.93, 20 y) | 2.3 % | 0.5–4.9 % |

K = 1.56 is read from Coutet's per-edge data (Fig. 105, 1.10 V). At 16 nm the measured edge factor (2.41–3.25
at 2,000–4,000 h, 3.07–3.93 extrapolated to 20 years; S24, S31) exceeds the 28 nm bounds, so K = 2 is not
conservative there and the 16 nm tools default to 3.93. 0.876 V is the DS925 maximum of the -1I part. Vivado static timing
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
