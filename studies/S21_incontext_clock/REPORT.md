# S21: Aged setup, hold and skew with an in-context clock tree (BUFG, gated BUFGCE)

| | |
|---|---|
| Study | S21 |
| Status | complete |
| Started (UTC) | 2026-10-27T15:04:49+00:00 |
| Finished (UTC) | 2026-10-27T15:04:50+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `9ec5b042d4` (uncommitted changes in src/scripts/params) |
| Command | `s21_incontext_clock.py 20261027T133615Z_incontext 20261027T113555Z_incontext` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** With a routed global clock tree (in context) and with a gated clock, how much do the clock paths age, does the skew change shift setup or hold, and can ageing cause a hold violation?

## Method
See the module docstring. Run directories: `20261027T133615Z_incontext`, `20261027T113555Z_incontext` (runs.csv). Clock elements
at duty 0.5 and stress frequency 1 / period; data elements at the v2 bound (largest duty and frequency factor).
When a unit appears in several runs, the first run with a usable report is analysed.

## Results
| design | variant | part | period | buffers | check | paths | fresh | aged v2 | skew change v2 | aged v1 | skew change v1 | common | aged clock el. | buffer cells | run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| aes | bufg | xc7a35tcpg236-1 | 9.886 | BUFG:1 | setup | 100 | 0.045 | -0.3363 | -0.00251 | -0.3302 | -0.00389 | 3 | 2 | 4 | 20261027T133615Z |
| aes | bufg | xc7a35tcpg236-1 | 9.886 | BUFG:1 | hold | 100 | 0.058 | 0.0713 | 0.00595 | 0.0677 | 0.00921 | 3 | 2 | 4 | 20261027T133615Z |
| aes | bufgce | xc7a35tcpg236-1 | 9.832 | BUFGCTRL:1 | setup | 100 | 0.144 | -0.2354 | -0.0015 | -0.2287 | -0.00232 | 3 | 2 | 4 | 20261027T133615Z |
| aes | bufgce | xc7a35tcpg236-1 | 9.832 | BUFGCTRL:1 | hold | 100 | 0.048 | 0.0621 | 0.00594 | 0.0585 | 0.00921 | 3 | 2 | 4 | 20261027T133615Z |
| sha256 | bufg | xc7a35tcpg236-1 | 11.999 | BUFG:1 | setup | 100 | -0.385 | -0.9542 | -0.00269 | -0.9444 | -0.00406 | 3 | 2 | 4 | 20261027T133615Z |
| sha256 | bufg | xc7a35tcpg236-1 | 11.999 | BUFG:1 | hold | 100 | 0.035 | 0.0474 | 0.00604 | 0.0439 | 0.0091 | 4 | 0 | 4 | 20261027T133615Z |
| sha256 | bufgce | xc7a35tcpg236-1 | 13.059 | BUFGCTRL:1 | setup | 100 | 0.423 | -0.171 | -0.00117 | -0.1599 | -0.00174 | 3 | 2 | 4 | 20261027T133615Z |
| sha256 | bufgce | xc7a35tcpg236-1 | 13.059 | BUFGCTRL:1 | hold | 100 | 0.048 | 0.0619 | 0.00617 | 0.0584 | 0.00921 | 3 | 2 | 4 | 20261027T133615Z |
| aes | bufg | xczu3eg-sbva484-1-i | 6.518 | BUFGCTRL:1 | setup | 100 | 1.461 | 1.3181 | -0.00057 | 1.3776 | -0.00118 | 5 | 2 | 4 | 20261027T113555Z |
| aes | bufg | xczu3eg-sbva484-1-i | 6.518 | BUFGCTRL:1 | hold | 100 | 0.025 | 0.0318 | 0.0 | 0.0288 | 0.0 | 6 | 0 | 4 | 20261027T113555Z |
| aes | bufgce | xczu3eg-sbva484-1-i | 6.085 | BUFGCTRL:1 | setup | 100 | 1.301 | 1.1729 | -0.00133 | 1.2246 | -0.00275 | 5 | 2 | 4 | 20261027T113555Z |
| aes | bufgce | xczu3eg-sbva484-1-i | 6.085 | BUFGCTRL:1 | hold | 100 | 0.041 | 0.0454 | 0.0 | 0.0435 | 0.0 | 5 | 2 | 4 | 20261027T113555Z |
| sha256 | bufg | xczu3eg-sbva484-1-i | 6.182 | BUFGCTRL:1 | setup | 100 | 0.653 | 0.4829 | -0.00101 | 0.5546 | -0.0021 | 5 | 2 | 4 | 20261027T113555Z |
| sha256 | bufg | xczu3eg-sbva484-1-i | 6.182 | BUFGCTRL:1 | hold | 100 | 0.033 | 0.0373 | 0.0 | 0.0354 | 0.0 | 6 | 0 | 4 | 20261027T113555Z |
| sha256 | bufgce | xczu3eg-sbva484-1-i | 6.687 | BUFGCTRL:1 | setup | 100 | 0.904 | 0.7315 | -0.00125 | 0.8036 | -0.00259 | 5 | 2 | 4 | 20261027T113555Z |
| sha256 | bufgce | xczu3eg-sbva484-1-i | 6.687 | BUFGCTRL:1 | hold | 100 | 0.031 | 0.0369 | 0.0 | 0.0347 | 0.0 | 6 | 0 | 4 | 20261027T113555Z |

Runs (runs.csv):

| run | driver | passes without clock-capable pin | clock pins |
|---|---|---|---|
| 20261027T133615Z_incontext | incontext-2 | 0 | A16 |
| 20261027T113555Z_incontext | incontext-1 | 8 | A16 |

## Findings
1. Clock buffers appear in the reported clock paths of 16 of 16 report sets (the clock tree is
   routed in context, unlike S10).
2. Hold: 0 of 8 hold report sets have a negative aged hold slack (v2 or v1). The aged worst hold
   slack changes by 0.0043 to 0.0141 ns (v2).
3. Setup: the largest skew change |dC - dA| (v2) is 0.7% (7s), 1.0% (usp) of the
   loss of worst setup slack (fresh worst minus aged worst; loss 0.379-0.594 ns (7s), 0.128-0.172 ns (usp)).
   Clock elements shared by launch and capture paths (column common) are removed by clock pessimism removal;
   0 to 2 clock elements (median) per path remain and age differentially.
4. Repeatability: 4 of 4 units implemented in two runs gave identical period, WNS and WHS
   (repeatability.csv).
5. Summary rows without a usable report in any run: none.

## Limitations
- Data paths at the activity-independent bound (no SAIF of the in-context netlist).
- Hold paths are reported at the fast corner; the slow-corner coefficients are applied to them unchanged.
- One clock domain; I/O paths are not constrained (register-to-register paths only).
- Passes without a clock-capable pin (runs.csv) used CLOCK_DEDICATED_ROUTE FALSE; this affects the zu3eg units of
  run 20261027T113555Z (driver incontext-1). The IBUF-BUFGCTRL route is then general routing, so its delay is not
  that of the dedicated path; it lies in the common clock path and is removed by pessimism removal.

## Provenance

Sources:



Inputs (SHA-256):

- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `results/studies/20261027T113555Z_incontext/MANIFEST.json` c5cd6e7c3ddd5c3c
- `results/studies/20261027T113555Z_incontext/reports/clk_hold_aes.bufg.txt` af9f8ecc4ad3243f
- `results/studies/20261027T113555Z_incontext/reports/clk_hold_aes.bufgce.txt` 3e18e266d5e34c77
- `results/studies/20261027T113555Z_incontext/reports/clk_hold_sha256.bufg.txt` 0eb8d8b95c996446
- `results/studies/20261027T113555Z_incontext/reports/clk_hold_sha256.bufgce.txt` 83c24b00709953ee
- `results/studies/20261027T113555Z_incontext/reports/clk_setup_aes.bufg.txt` 6d831f2ddb40d29b
- `results/studies/20261027T113555Z_incontext/reports/clk_setup_aes.bufgce.txt` d9e944c5c62d44b5
- `results/studies/20261027T113555Z_incontext/reports/clk_setup_sha256.bufg.txt` 0a0117fa3e0ecc18
- `results/studies/20261027T113555Z_incontext/reports/clk_setup_sha256.bufgce.txt` 33997356ff547fda
- `results/studies/20261027T113555Z_incontext/run_info.txt` ef8a3f73a3191f7f
- `results/studies/20261027T113555Z_incontext/timing_summary.csv` d7cae7ff92171a5f
- `results/studies/20261027T133615Z_incontext/MANIFEST.json` 9a3ab86d772a6ad3
- `results/studies/20261027T133615Z_incontext/reports/clk_hold_aes.bufg.xc7a35tcpg236-1.txt` 5d2588889b862ff3
- `results/studies/20261027T133615Z_incontext/reports/clk_hold_aes.bufgce.xc7a35tcpg236-1.txt` 10d2c9615a731e95
- `results/studies/20261027T133615Z_incontext/reports/clk_hold_sha256.bufg.xc7a35tcpg236-1.txt` cc1d40815358772e
- `results/studies/20261027T133615Z_incontext/reports/clk_hold_sha256.bufgce.xc7a35tcpg236-1.txt` 353b2fb2d3a1cfbc
- `results/studies/20261027T133615Z_incontext/reports/clk_setup_aes.bufg.xc7a35tcpg236-1.txt` ecab868fbd423358
- `results/studies/20261027T133615Z_incontext/reports/clk_setup_aes.bufgce.xc7a35tcpg236-1.txt` 6e186f229c3acd83
- `results/studies/20261027T133615Z_incontext/reports/clk_setup_sha256.bufg.xc7a35tcpg236-1.txt` 630e81f68ae60eaf
- `results/studies/20261027T133615Z_incontext/reports/clk_setup_sha256.bufgce.xc7a35tcpg236-1.txt` 4b64c208c2d04fca
- `results/studies/20261027T133615Z_incontext/run_info.txt` d78d69205664a614
- `results/studies/20261027T133615Z_incontext/timing_summary.csv` 101bcf050007b5a6
- `scripts/s15_element_model_v2.py` 019bda55dc76a8aa
- `scripts/s21_incontext_clock.py` 3a1b75503cb6b29e
- `vivado/local_run/analyze_clock.py` a59cfd2db351fee5
- `vivado/local_run/run_incontext.tcl` f784a1bac3960597

Outputs: listed with SHA-256 in `study.json`.
