# Analysis of the Vivado runs of 2026-11-02/04 and verdict on further simulation

Date: 2026-11-18. Model: claude-fable-5-2 (configured session model; Claude Code, Anthropic). Follows
`docs/review_2026-10-31/REVIEW.md` (items V1-V3 and audit findings B1-B11). The paper PDF was not rebuilt.

## Runs analysed

| Item | Run | Study |
|---|---|---|
| V1 gated + free clock domains | 20261102T091759Z_xdomain (xdomain-2; identical to 20261101T062339Z) | S30 |
| V2 idle workload on the spread implementations | 20261102T093407Z_activity_spreadwl_a35t, 20261103T165536Z_activity_spreadwl_zu3eg | S29, S31, S32 |
| V3 shortest met period | 20261104T115256Z_activity_tightb_a35t, 20261104T133544Z_activity_tightb_zu3eg | S29, S31, S32 |

All five finished without an error line. The spread runs of 2026-10-31 (activity-13) and the second
spreadwl_zu3eg run (20261102T235145Z) are repeats and are not used, except as evidence of determinism.

## Results

1. **Determinism (S29 part 1).** 72 of 72 rebuilt implementations have the period and WNS of S28; margins agree
   within 0.0005 pp.
2. **Idle implementation spread (S29 part 2).** Five designs: max/min 1.02-1.08. picorv32: 1.25 (28 nm), 1.72
   (16 nm); its reference implementation is the lowest at 16 nm (0.65 of the median idle, 0.59 random).
3. **Shortest-period implementations (S29 part 3).** tightb ends within |WNS| <= 2.1 % of P. Critical delay
   against the two-pass Default: 28 nm median 1.02 (0.85-1.04), 16 nm median 0.83 (0.65-0.94). Margin in % of
   the critical delay: bound x1.01 / x1.04, activity x1.01 / x1.05 (medians); picorv32 at 16 nm x2.08 (random),
   x1.66 (idle), with a -18 % bracket from unmatched distributed-RAM nets.
4. **Budget v3 (S31).** 28 nm unchanged (median P95 6.4-8.2 %, x population up to 11.4 %; amplitude 0.94-0.97
   of the variance). 16 nm random 1.03 / 1.67 / 2.24 % (S27: 0.87 / 1.44 / 2.05), largest P95 3.94 % (2.50),
   x population 5.1 % (3.25). Implementation total index: picorv32 0.57, aes 0.50, others 0.02-0.06. Idle 16 nm
   3.06 / 4.05 / 5.32 %. Without the Coutet 1.0 V points the 28 nm P95 is 10.7 % (n = 3 lognormal).
5. **Path completeness (S32).** 334 of 336 implementation-workload-cases complete; aes Default and
   ExtraTimingOpt on xc7a35t (random, activity) have 6 and 23 candidate endpoints beyond the 100 reported paths,
   possible increase at most 0.07 and 0.23 pp (bound; S26 found <= 0.004 ps with 1,000 reported paths on aes
   Default).
6. **Gated clock (S30).** No violation in any scenario. Free -> gated crossing paths lose 20-31 ps (28 nm) and
   11-24 ps (16 nm, up to 71 % of the fresh hold slack of 34 ps) of hold slack when the gate is held disabled;
   gated -> free paths lose 19-31 ps of setup slack through skew. A hold uncertainty of about 31 ps (28 nm) /
   24 ps (16 nm) on such crossings covers it.

## Consistency findings for the paper (no simulation needed)

- **16 nm central values are below the budget.** The headline 16 nm numbers (bound 3.0 %, running 1.1 %) use the
  largest duty factor of the RO-level model (2.66), while the measured edge factor is already 3.25 (DC0) and
  2.84 (DC1) at 4,000 h and extrapolates to 3.07-3.93 at 20 years (S24). The budget median is 4.05 % (idle,
  equal to the bound for bus designs) and 1.67 % (running). The paper should state the 16 nm margins with the
  kappa range, not the 2.66 value alone.
- **The running-workload medians should be those of the design medians** (3.82 % / 1.22 % at central
  constants), not of the Default implementations (3.65 % / 1.09 %).
- **P - WNS is the critical delay of an implementation**, not the shortest period the design meets (16 nm: the
  shortest met period is 6-35 % shorter than the two-pass value).
- **S27 statements to withdraw:** "placement and routing carries 28 % of the variance at 16 nm"; 16 nm band
  0.87-2.05 %; largest population-adjusted value 3.3 %.
- The text errors of audit finding B9 and the voltage-slope sentence (B5) remain to be corrected in the text.

## Is further simulation needed?

**No Vivado run is required to support the claims as they now stand.** Every check that needed the vendor
tools has been run and analysed: activity (six designs, three workloads), simulation length, seeds, timing
simulation, vectorless activity, path completeness, half-cycle paths, in-context clock tree, hold, clock
pessimism, gated and free domains with crossings, implementation spread (five directives, random and idle),
shortest-period closure, determinism.

What simulation cannot settle:
- the 28 nm drift amplitude (0.54-2.4 of the model between data sets; the Coutet 1.0 V points) - only a board
  measurement or the authors' raw data can;
- the 16 nm second laboratory, the population-factor form, HCI at 16 nm, recovery credit - literature
  (docs/review_2026-10-31/REVIEW.md part A; PDFs still to be obtained).

Optional runs that would widen the claims (not required):
1. **Design diversity.** picorv32 is the only control-dominated design and the outlier in every
   implementation-sensitivity result. One or two further processor/control designs (tiers spreadwl and tightb)
   would show whether "two of six designs" is typical of such designs. Needs new testbenches.
2. **A real program on picorv32** (for example Dhrystone or CoreMark firmware) next to the random, constant and
   idle workloads, on the S29 implementations.
3. **Distributed-RAM nets.** Export the activity of the driver nets of the register-file write pins of picorv32
   so that the 12 unmatched path nets get a measured duty (removes the -18 % bracket of one implementation).
