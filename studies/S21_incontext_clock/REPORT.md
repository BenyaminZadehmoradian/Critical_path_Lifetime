# S21: Aged setup, hold and skew with an in-context clock tree (BUFG, gated BUFGCE)

| | |
|---|---|
| Study | S21 |
| Status | complete |
| Started (UTC) | 2026-10-27T13:34:42+00:00 |
| Finished (UTC) | 2026-10-27T13:34:43+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `aeac5b28c2` (uncommitted changes in src/scripts/params) |
| Command | `s21_incontext_clock.py 20261027T113555Z_incontext` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** With a routed global clock tree (in context) and with a gated clock, how much do the clock paths age, does the skew change shift setup or hold, and can ageing cause a hold violation?

## Method
See the module docstring. Run directory: `20261027T113555Z_incontext`. Clock elements at duty 0.5 and stress frequency
1 / period; data elements at the v2 bound (largest duty and frequency factor).

## Results
| design | variant | part | period | buffers | check | paths | fresh | aged v2 | skew change v2 | aged v1 | skew change v1 | common | aged clock el. | buffer cells |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| aes | bufg | xczu3eg-sbva484-1-i | 6.518 | BUFGCTRL:1 | setup | 100 | 1.461 | 1.3181 | -0.00057 | 1.3776 | -0.00118 | 5 | 2 | 4 |
| aes | bufg | xczu3eg-sbva484-1-i | 6.518 | BUFGCTRL:1 | hold | 100 | 0.025 | 0.0318 | 0.0 | 0.0288 | 0.0 | 6 | 0 | 4 |
| aes | bufgce | xczu3eg-sbva484-1-i | 6.085 | BUFGCTRL:1 | setup | 100 | 1.301 | 1.1729 | -0.00133 | 1.2246 | -0.00275 | 5 | 2 | 4 |
| aes | bufgce | xczu3eg-sbva484-1-i | 6.085 | BUFGCTRL:1 | hold | 100 | 0.041 | 0.0454 | 0.0 | 0.0435 | 0.0 | 5 | 2 | 4 |
| sha256 | bufg | xczu3eg-sbva484-1-i | 6.182 | BUFGCTRL:1 | setup | 100 | 0.653 | 0.4829 | -0.00101 | 0.5546 | -0.0021 | 5 | 2 | 4 |
| sha256 | bufg | xczu3eg-sbva484-1-i | 6.182 | BUFGCTRL:1 | hold | 100 | 0.033 | 0.0373 | 0.0 | 0.0354 | 0.0 | 6 | 0 | 4 |
| sha256 | bufgce | xczu3eg-sbva484-1-i | 6.687 | BUFGCTRL:1 | setup | 100 | 0.904 | 0.7315 | -0.00125 | 0.8036 | -0.00259 | 5 | 2 | 4 |
| sha256 | bufgce | xczu3eg-sbva484-1-i | 6.687 | BUFGCTRL:1 | hold | 100 | 0.031 | 0.0369 | 0.0 | 0.0347 | 0.0 | 6 | 0 | 4 |

## Findings
1. Clock buffers appear in the reported clock paths of 8 of 8 report sets (the clock tree is
   routed in context, unlike S10).
2. Hold: 0 of 4 hold report sets have a negative aged hold slack (v2 or v1).
3. Setup: the largest skew change |dC - dA| (v2) is 1.0% of the loss of worst setup slack (fresh worst minus aged worst).
   The clock elements shared by launch and capture paths (column common) are removed by clock pessimism
   removal, so only the last 0 to 2 clock elements per side age differentially.
4. Summary rows without a usable report: aes.bufg (xc7a35tcpg236-1), aes.bufgce (xc7a35tcpg236-1), sha256.bufg (xc7a35tcpg236-1), sha256.bufgce (xc7a35tcpg236-1).

## Limitations
- Data paths at the activity-independent bound (no SAIF of the in-context netlist).
- Hold paths are reported at the fast corner; the slow-corner coefficients are applied to them unchanged.
- One clock domain; I/O paths are not constrained (register-to-register paths only).
- 8 implementation passes of this run found no clock-capable pin with the filter of the driver and
  used CLOCK_DEDICATED_ROUTE FALSE (log). Driver incontext-2 tries further pin filters and logs the one used.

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
- `scripts/s15_element_model_v2.py` 019bda55dc76a8aa
- `scripts/s21_incontext_clock.py` d37c42e7cceab65c
- `vivado/local_run/analyze_clock.py` a59cfd2db351fee5
- `vivado/local_run/run_incontext.tcl` f784a1bac3960597

Outputs: listed with SHA-256 in `study.json`.
