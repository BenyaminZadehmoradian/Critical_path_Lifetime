# Verification of the external review of 2026-12-12 ("گزارش بررسی کامل پروژه Critical_path_Lifetime")

Date: 2026-12-13. Model: claude-opus-5-5 (configured session model; Claude Code, Anthropic).

Every item of the review was checked against the repository at commit 9e69b99 before anything was changed.

Verdicts:
- **correct**: the finding reproduces;
- **partly**: part reproduces, part does not;
- **not correct**: the finding does not reproduce;
- **decision**: the finding is correct, but the fix is the owner's choice.

The "Fix" column names the commit or says what remains.

## Code (C)

| ID | Verdict | Evidence here | Fix |
|---|---|---|---|
| C1 | correct | `--treq 10 --d0 10.5` gave 21.75 years: `time_to_drift_h` takes the absolute value of a positive criterion | solve_lifetime returns "already failing" at t = 0; tests (4212d62) |
| C2 | correct | same root cause in the HCI branch | same early return (4212d62) |
| C3 | correct | d0 = 0 raised ZeroDivisionError; NaN propagated; Tj = -300 °C and V = 0 gave a number with a warning | TimingPath and solve_lifetime validate; CLI errors without traceback (4212d62) |
| C4 | correct | lifetime_from_vivado had K = 1 and 2 fixed | `--delay-factor` (4212d62); default per device (M4) |
| C5 | correct | "0.0" was flagged as CARRY; inf/NaN/text not caught; empty input gave a headerless CSV | numeric flag test, line-numbered errors, header kept (4212d62) |
| C6 | correct | studyrec attributed every run to claude-fable-5-2 | CPL_MODEL or "not stated" |
| C7 | correct | 168 `open` and 56 `Path.read_text/write_text` calls without encoding | encoding="utf-8" everywhere; AST check that only the keyword changed |
| C8 | correct | model v2 lives in scripts/s15_element_model_v2.py and analyze_*.py | **not done**: moving it into the library is a refactor of every study script; planned after the current analyses |
| C9 | partly | two year lengths exist, but on purpose: 365 d reproduces Coutet Table 30, field data are calendar time | named constant DAYS_PER_CALENDAR_YEAR, no numeric change |
| C10 | correct | tolerance only on V; 273.15 literal | one tolerance, ZERO_CELSIUS_K (4212d62) |
| C11 | correct | pdf/sf in the far tail | log space |
| C12 | correct | k_central = 2 while the measured value is 1.56 | documented as the single-edge limit; name kept for compatibility |
| C13 | correct | 8 mypy errors | 0 (narrowing, typed dict, lambda keys) |
| C14 | correct | unused variables/imports; `fo` in analyze_resources.py is safe (set with `net`) | tests cleaned; study and Vivado-analysis scripts left as recorded (their hashes are in the study records) |
| C15 | correct | duplicated helpers across scripts | **not done** (refactor, with C8) |
| C16 | correct | `pytest.raises(Exception)` | ArgumentTypeError |
| C17 | correct | `os.system("clear")` in the run monitor | left: monitor.py is an interactive console tool on the user's Linux machine |

## Model and parameters (M)

| ID | Verdict | Evidence here | Fix |
|---|---|---|---|
| M1 | correct | no warning for time extrapolation | t_max_h in params (11,650 h / 8,000 h) and a warning with the factor (4212d62) |
| M2 | correct | lifetimes printed with 4 digits | 2 significant digits and an extrapolation tag in the CLI |
| M3 | correct | only the governing model printed | DC0 and DC1 printed separately |
| M4 | correct | K = 2 default at 16 nm, where the edge factor is 2.41-3.93 | default K per device (16 nm 3.93, params kappa_at_horizon) |
| M5 | correct | run_simulations.py used 0.90 V (-3E), the studies 0.876 V (-1I max) | 0.876 V from params; results/ regenerated |
| M6 | partly | HCI is already off unless `--toggle-hz` is given and carries three warnings | no change |
| M7 | correct | kappa read from a figure with ±1 ps | documented in docs/STATUS.md; S31 already samples kappa |
| M8 | correct | Coutet measured XC7A15T, Vivado runs use XC7A35T (same die family) | stated in docs/STATUS.md; to state in the paper |
| M9 | correct | Vivado books part of the LUT delay as net delay (UG906) | already documented in the tools; run 5 measured the pin booking |
| M10 | correct | the CLI does not age the clock tree or check hold | documented; model v2 studies S20, S21, S26, S30 cover it |
| M11 | correct | population factor only in run_simulations | documented; the CLI reports the mean device |
| M12 | correct | 16 nm dynamic/static ratio not applied in v1 | v1 is a static-stress bound by construction; v2 applies activity |

## Reproducibility, results and data (R)

| ID | Verdict | Evidence here | Fix |
|---|---|---|---|
| R1 | correct | 15 studies recorded with dirty=true (S13, S19b, S21-S32, S7b) | **to do**: re-run on a clean tree when the Vivado data are reachable (they are on the user's machine) |
| R2 | correct | 15 studies record absolute /mnt/user-data paths; raw Vivado data not in the repository | future records use vivado/local_run/runs/...; **decision**: archive of the raw runs (Zenodo/LFS) |
| R3 | correct | PROVENANCE.json from 44f1dae, stale hashes, other producers' files missing | records only the files the run wrote plus library versions; regenerated from clean commits; test |
| R4 | correct | MISSING inputs with status complete | status becomes "incomplete (missing inputs ...)" |
| R5 | correct | re-run overwrote the record | previous record kept in history/, run number |
| R6 | correct | git-dependent tests failed without history | skip with reason when the commit is not present |
| R7 | correct | 178 MB, largest files in vivado/ and results/ | **decision**: Git LFS or an external archive changes how the repository is cloned |
| R8 | partly | PNG bytes differ between matplotlib versions, not between runs (checked: identical run to run) | versions recorded in PROVENANCE.json; CSV/MD/JSON are compared, PNG not |
| R9 | correct | no lock file | lower bounds in pyproject; exact versions are in every record |
| R10 | correct | timing simulations had setup/hold violations | activity-16 (9e69b99); runs `timingfix` pending; paper claim marked pending |

## Paper, documents, Vivado script (P, D, V)

| ID | Verdict | Evidence here | Fix |
|---|---|---|---|
| P1 | correct | abstract had S27's 28 % for placement and routing | S31 total indices (6f75316) |
| P2 | correct | 16 nm 3.0 % with kappa 2.66 only | 3.0-3.9 % with the kappa range (6f75316) |
| P3 | correct | timing-simulation claim rests on the faulty runs | withdrawn, marked pending (6f75316) |
| P4 | correct | B5 and B9 text errors | corrected (6f75316) |
| P5 | correct | running medians of the Default implementations | design medians 3.8 / 1.2 % (6f75316) |
| P6 | decision | author placeholder, no AI-use statement | **owner**: author names, AI-use statement per the target venue |
| D1 | correct | README reported model v1 only | README states v1/v2, paper numbers, pointer to STATUS |
| D2 | correct | "91 checks", tools not listed, layout outdated | updated |
| D3 | correct | BUILD.txt listed v2 figures and line 18 | updated |
| D4 | partly | 4 of 19 PNGs unused; the others are used by the book | the 4 removed |
| D5 | correct | no single current-status document | docs/STATUS.md |
| D6 | decision | no LICENSE | **owner**: licence choice (e.g. MIT/BSD-3 for code, CC-BY-4.0 for text and data) |
| D7 | partly | the book is Persian and not linked from README; an old commit message names a later review | README links book/; history is not rewritten |
| V1 | correct | header said "NOT TESTED" | states the Vivado 2025.2.1 use |
| V2 | correct | MUXF7/8, distributed RAM, SRL, URAM fell into OTHER | documented; URAM as BRAM; CLI note names them |
| V3 | correct | setup only, nworst 1 | scope documented; hold and nworst come from the study drivers |

## Infrastructure (I)

| ID | Verdict | Evidence here | Fix |
|---|---|---|---|
| I1 | correct | `pip install .` then load_device: FileNotFoundError | parameter files installed as data files; console scripts fpga-aging-path / fpga-aging-vivado; test with a fresh venv |
| I2 | correct | `make figures` did not run make_paper_v3_figures.py | fixed; book-figures, lint, install targets |
| I3 | correct | `make clean` deleted the committed main.pdf | latexmk -c |
| I4 | correct | no CI | .github/workflows/tests.yml (3.10-3.13, tcl, iverilog, results reproduction) |
| I5 | partly | pyproject lacked readme, bounds, tool settings | added; licence and authors wait for D6/P6 |
| I6 | correct | coverage/ruff/mypy/venv not ignored | added |
| I7 | correct | no lint configuration | ruff (E9, F, B) and mypy settings; 148 ruff findings remain in study scripts (B023/B905 mostly), left with the recorded code |
| I8 | decision | no CITATION.cff / CHANGELOG | **owner**: needs author names and licence |
| I9 | not correct | the import/rename scripts in sources/ are the documented way to place the PDFs (sources/README.md, INDEX.md) | kept |
