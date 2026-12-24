# Status of the project (single source of truth for current claims)

Updated 2026-12-24. Older documents in docs/ and docs/review_*/ are records of their date; where they differ
from this page, this page holds.

## Current numbers (model v2, paper)

| Quantity | 28 nm (xc7a35t) | 16 nm (xczu3eg) | Source |
|---|---|---|---|
| Activity-independent margin (bound), 20 y, 100 °C, data-sheet supply | 4.8 % (4.4-5.0) | 3.0 % with kappa 2.66; 3.1-3.9 % with kappa at 10-20 y | S22, S24 |
| Running workload, median over designs and implementations | 3.8 % | 1.2 % | S29 |
| Idle | 4.6 % | 3.0 % | S29 |
| 95th percentile, mean device, running | 6.4-8.2 % (5 amplitude distributions) | 2.2 % (design median), 3.9 % largest | S31 |
| x population factor (90 % of devices), largest design | 9.0-11.4 % (idle 12.5 %) | 5.1 % (idle 7.0 %) | S31 |
| Without Coutet's 1.0 V points | P95 10.7 % | - | S31 |
| Other parts and grades (S33): same node, margin / reference part | 0.97-1.01 (bound and running, medians) | 0.98-1.01 | S33 |
| Largest total Sobol index | amplitude 0.94-0.97 | amplitude 0.59; implementation 0.50-0.57 in AES and picorv32 only | S31 |

Margins are in % of the fresh critical delay P - WNS of one implementation, not of the shortest period the design
meets (S29: at 16 nm that period is 6-35 % shorter than the two-pass one).

## Superseded statements

- S27 is superseded by S31 (16 nm band, implementation share "28 %").
- S21 and S26 clock and hold numbers: superseded by S37. They dropped clock elements by net name, which also drops unshared branches of
  one clock net (up to 6.3 ps of hold loss). The conclusion (no hold violation) holds.
- S30 (gated clocks): superseded by S38 (same name rule, one implementation per part). Same-domain hold loss is up to 9.4 ps, not 0.
- Timing-simulation agreement (C11, "0.08 pp"): withdrawn; the runs had testbench stimulus inside the setup/hold
  window (docs/review_2026-11-18/TIMING_SIM_STIMULUS.md). The re-run (2026-12-14) has no timing
  message in 9 of 19 simulations ("10 of 19" was a miscount), and in three of these the design does not run (S39). Replaced by S39.
- HCI at 175 Mt/s, 0.15 % of the BTI drift (C11): replaced by S39 (4,062 Mt/s, 0.78 %).
- README before 2026-12-13 reported model v1 only.

## Model v1 (command-line tools, results/)

RO-mean drift x K on the whole data path. Default K: 2 at 28 nm (single-edge limit; measured 1.56), 3.93 at
16 nm (edge factor at 20 years). Lifetimes are extrapolations beyond 11,650 h (28 nm) and 8,000 h (16 nm) of
stress; the tools say so.

Known limits:
- Coutet measured XC7A15T; the Vivado runs use XC7A35T (same 7-series 28 nm family).
- kappa is read from a figure (±1 ps on 2-10 ps).
- Vivado books part of the LUT delay as net delay (UG906).
- The clock tree is not aged in v1. Studies S20, S21, S26 and S30 cover it for v2.
- HCI is an author-flagged trend model, off by default.

## Open work

| Item | State |
|---|---|
| Vivado runs V4-V14 (deep, clktree, tightx, dhry, xdomain spread, 8 further parts) | finished 2026-12-10; V14 analysed (S33), V4/V5 deep paths analysed (S34, S35), V6 LUT inputs analysed (S36), V8 clock tree analysed (S37); V9 gated clocks analysed (S38); V7, V10, V12, V13 workloads (S39), V11 power (S40), V5 edges (S41). All analysed |
| Timing simulations with the stimulus fix (`timingfix`) | run 2026-12-14; usable ones analysed (S39). Open, each needs a new Vivado run: input window per design, internal hold case (sha256 a_reg), sha256 / sha512 simulations that do not run (TIMING_SIM_STIMULUS.md). No margin of the paper depends on them |
| 15 studies recorded with uncommitted code (R1) | checked 2026-12-24: every code file they declare is in the git history with the recorded hash (scripts/check_study_code.py, studies/CODE_CHECK.csv). Not covered: modules a script imports without declaring them. No re-run |
| Model v2 into the library with its own CLI (C8, C15) | done 2026-12-24: `fpga-aging-margin`, src/fpga_aging/element.py; equals S35 in 224 of 224 margins (rounding, 0.0005 pp). The export script vivado/export_element_report.tcl has not been run in Vivado yet |
| Literature analyses (recovery, Cohen comparison, population form, HCI) | waiting for PDFs: Igarashi 2021 and 2015, Parihar 2026, Kishita 2026, Mukhopadhyay 2023, Sun 2023 |
| Licence, authors, AI-use statement, CITATION.cff (D6, P6, I8) | owner's decision |
| Raw Vivado data archive, Git LFS (R2, R7) | owner's decision |
| Paper PDF | not rebuilt until the owner asks |
| Persian book (book/) | brought up to S41 on 2026-12-24: new chapters 23-31 (model v2 and all checks) and 36 (every study in one line); chapters 14-22 carry a note where a number is superseded; tests/test_book.py checks its tables against the study CSV files |


## S34 deep completeness (2026-12-24)

Rise and fall slacks identical in all deep lists. One-path-per-endpoint lists complete except the two aes cases of S32 (≤ +0.23 pp). nworst lists close, but the Lorenz bound cannot exclude second paths to reported endpoints: up to +1.81 pp (28 nm) and +1.97 pp (16 nm) of the critical delay, activity case. Resolved by S35. "Close" refers to endpoints outside the list, not to an 11th path to a listed endpoint.

## S35 ageing of all nworst paths (2026-12-24)

All listed paths (up to 2000 per implementation, 10 per endpoint) of 112 implementations aged with model v2. S29 is reproduced in 84 of 84. Two implementations change, both 28 nm, activity: picorv32 Default 4.18 -> 4.38 %, serv ExtraNetDelay_high 3.71 -> 3.81 %. Bound case and 16 nm unchanged; medians unchanged. Recombining the reported arcs adds at most 0.005 pp. Not excluded: a path through an arc absent from all 2000 listed paths. See scripts/s35_findings.md.

## S36 LUT input stress (2026-12-24)

LUT duty taken from the path input instead of the output net: no systematic change (medians -0.01 pp, both nodes). Worst
signal at any LUT pin: +0.07 pp median, +0.17 pp at most (28 nm); +0.10 pp median, +0.48 pp at most (16 nm). The bound
is not affected. This choice is not part of the S31 uncertainty budget. See scripts/s36_findings.md.

## S37 clock tree and hold (2026-12-24)

Eight designs per part at the shortest period with a routed clock tree and SAIF. Clock-tree ageing changes the setup margin by at most
0.06 pp (28 nm) and 0.07 pp (16 nm). Hold is met in all 16 pairs and five data-path cases; smallest aged slack 20.8 ps (28 nm) and 12.7 ps
(16 nm), both sha512. S30 (gated clocks) used the same name rule and is replaced by S38. See
scripts/s37_findings.md.

## S38 gated clock domains (2026-12-24)

Twelve implementations of ic_xdomain. No hold violation. Hold loss of free -> gated crossings with the gate held disabled: 20-31 ps (28 nm),
11-26 ps (16 nm). Critical paths from a disabled gated domain to a free one raise the bound margin to at most 5.8 % (28 nm) and 3.6 % (16 nm);
the 4.8 / 3.0 % of the single-clock designs do not cover them. See scripts/s38_findings.md.

## S39 workloads (2026-12-24)

Dhrystone instead of the random firmware on picorv32: median +0.03 pp (28 nm) and -0.22 pp (16 nm), single implementations -0.01 to +0.20 and
-0.46 to +0.28 pp. serv and xgmii_tx fit the picture of the six designs. Glitches lower the 28 nm margin by up to 0.51 pp, only through the
frequency factor, and do not change the 16 nm margin; functional simulation is conservative. See scripts/s39_findings.md.

## S40 self-heating (2026-12-24)

Tj is at most 1.3 degC (28 nm) and 2.1 degC (16 nm) above ambient at the shortest period. The 100 degC of the margins is a junction
temperature and stays. See scripts/s40_findings.md.

## S41 transition edge (2026-12-24)

Following one transition through each path instead of ageing every element with its worst edge never raises the margin. Medians over eight
designs, running: 3.66 -> 3.47 % (28 nm), 1.34 -> 1.12 % (16 nm); bound 4.79 -> 4.77 % and 2.99 -> 2.98 %. Model v2 is conservative and stays
the reference. See scripts/s41_findings.md.
