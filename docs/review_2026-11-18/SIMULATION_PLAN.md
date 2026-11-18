# Inventory of estimates and the Vivado runs that would replace them

Date: 2026-11-18. Model: claude-fable-5-2 (configured session model; Claude Code, Anthropic). Requested by the
user: nothing that the vendor tools can compute should remain an estimate or a bound. Sources: the Limitations
sections of studies S13-S32, params/element_model_v2.yaml, docs/review_2026-10-31/REVIEW.md, ANALYSIS.md.
Nothing here has been prepared or run yet.

## A. Estimates that a Vivado / xsim run can replace

| # | Estimate or bound today | Where | Run that replaces it |
|---|---|---|---|
| V4 | Only the 100 worst paths are aged; the rest is covered by the Lorenz bound (2 of 336 cases open, up to +0.23 pp); paths that are not the worst of their endpoint are covered for the bound model on one implementation only (S19b) | S19, S19b, S26, S32 | Rebuild the 42 implementations per part (deterministic) and report all 2000 exported endpoints, plus the 10 worst paths of the 50 worst endpoints, with both workloads |
| V5 | Every element is aged with its worst edge because the edge each element passes was not exported | S15 (largest conservative term of the model) | Same rebuild, exporting for each endpoint the worst rise-ending and fall-ending path with the edge at every pin (report_timing prints r/f); then an edge-resolved element model with the per-edge data of Coutet Fig. 105 and the 16 nm edge model |
| V6 | A cell takes the stress of its output net; the LUT inputs that are not on the path are unknown ('worst pin' variant +2 to +9 %, S25) | S15, S25 | Export, for every LUT on a reported path, all input nets and the INIT string; their duties come from the existing SAIF |
| V7 | 12 distributed-RAM nets of picorv32 have no SAIF value and take the largest duty factor (-18 % bracket) | S29 | Export the driver net of every path net that has no SAIF match (picorv32, both parts, all implementations) |
| V8 | Clock tree: out-of-context designs carry the clock as one estimated net; real clock tree and hold only for aes and sha256, at the bound, without activity | S10, S21, S26 | All six designs in context (IBUF, BUFG, clock-capable pin) at the shortest period, with post-route simulation (SAIF), setup and hold reports with expanded clocks |
| V9 | Gated-clock result from one implementation of one synthetic design; hold loss scales with the gated-branch delay | S30 | ic_xdomain under the five placer directives and at the shortest period, both parts |
| V10 | Functional (zero-delay) simulation; glitches checked by timing simulation on three reference implementations only (<= 0.09 pp) | S6, timing tier | Timing simulation (SDF) of the six shortest-period implementations, both parts |
| V11 | Junction temperature fixed at 100 degC for every design; self-heating at the shortest period not computed | S7/S8 (three designs) | report_power with the SAIF on the six shortest-period implementations, both workloads: Tj rise per design at a stated ambient |
| V12 | Workloads are synthetic (random, constant, idle); picorv32 runs a random-instruction firmware | S2-S6 | picorv32 with a real program (Dhrystone from the picorv32 repository) on its seven implementations, both parts |
| V13 | One control-dominated design (picorv32), the outlier in every implementation result | S28, S29, S31 | Two further processor / control designs through tiers spreadwl and tightb (new testbenches) |
| V14 | One speed grade and one device per family (xc7a35t-1, xczu3eg-1I) | all | The six shortest-period implementations on a second speed grade and a larger device of each family |

V4-V7 can be one driver tier (one rebuild of the 42 implementations per part); V8, V10 and V11 one in-context
tier at the shortest period.

## B. Estimates that no simulation can replace (measured device data or literature)

- 28 nm drift amplitude and its spread between data sets (0.54-2.4 of the model; Coutet 1.0 V points).
- 16 nm amplitude (one laboratory), edge factor kappa at 20 years (extrapolated from <= 4,000 h, 20,000 h for
  the RO mean), duty models (two published, disagreeing), the 0.05 quasi-static threshold of that model.
- Time exponent to 20 years, recovery, HCI at 16 nm, population factor (form and sigma).
- f_RO and r of the published oscillators (16 nm values printed in the thesis; 28 nm reproduced with Vivado).
- Ageing of carry, DSP, BRAM, clock buffers and clock routing (no published per-resource data).
These need a board measurement, the authors' raw data, or the papers listed in docs/review_2026-10-31/REVIEW.md
part A.
