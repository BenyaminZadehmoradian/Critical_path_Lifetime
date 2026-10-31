# Synthesis of the referee review of 2026-10-28

Paper: `paper/main.tex` as committed in 8092027 (rewrite of 2026-10-27). Ten reviewers (R1-R10, brief in
`BRIEF.md`) read the 153 source texts in `sources/txt/` completely, by topic. R8 read the Vivado guides section by section.
R9 audited the code and numbers, and R10 refereed the paper without seeing the others. All ran on claude-opus-5-5
(the configured session model; Claude Code, Anthropic) on 2026-10-27/28.

Items marked **[verified]** were re-checked by the main session against the source or the data:

- **[verified]**: checked by me in the main session.
- **[reviewer computation]**: rests on the reviewer's own script (paths in the report). These have to be redone in a
  study record before they enter the paper.

## 1. What holds

- **Code and numbers.** All numbers of the paper are reproduced by the code and the study CSVs (R9, R10). An
  independent re-implementation gives the run-6 margins to four digits; the S13-S15 re-runs are byte-identical. g,
  a_L and the S16 ratios are reproduced (R9).
- **Transcription and digitisation.** Coutet Figs. 99/103/105 agree with an independent re-digitisation within 0.1
  points and 0.4 ps (R1). The 16 nm κ reading agrees within 0.04 (R2). The 16 nm duty model matches MR 2023
  Eqs. 3, 7-10 and Table 2 (R2, R9).
- **Central physical argument at 28 nm.** At 1.1 V and 115 °C the edge mean stays at 0.98-1.02 of static while the
  worst edge falls to 0.69-0.89 (R1, R5). The WP224 weight 0.1 is unsupported (R5, R7).
- **Vivado mechanics.** SAIF static probability is the right quantity and is read correctly. No mis-parse was found
  in 23 report files of both parts (sums within 3 ps). Out-of-context and in-context bounds agree within 4 % (R8).
- **Vendor and standard numbers.** WP517 10 y, AN950 11.4 y, AEC-Q100 12,000 h, UG116 v10.21, DS925 0.876 V and the
  WP224 quotes are verbatim correct (R7). The patents of Azizi, Subbareddy and Cho do not anticipate the method as
  claimed (R7).

## 2. Errors and weaknesses that change the paper

### Results

**R-1 Headline medians are counted over reruns, not designs [verified].** The 79/81 "conditions" are nine
implementations per node: AES 28-29 rows, SHA-256 26-28, picorv32 13-14. With one value per design under the random
workload:

| Node | Bound | Activity |
|---|---|---|
| 28 nm | 4.88 % (not 4.23 %) | 3.65 % (not 3.53 %) |
| 16 nm | 2.67 % (not 2.14 %) | 0.88 % (not 1.00 %) |

(R9, R10.) Fix: report per design, with the spread over workloads.

**R-2 The 16 nm margins are normalised to a period with 8-25 % unused slack [verified].** The second pass leaves
WNS at 8.1-24.8 % of the period on zu3eg (28 nm: -3.6 to +12.4 %). Against the fresh critical delay (P - WNS) the
results become 28 nm bound 4.79 %, activity 3.62 %; 16 nm bound 2.78 %, activity 1.12 % (R8). Fix: normalise to
P - WNS (analysis), or iterate the period (Vivado).

**R-3 Implementation-to-implementation spread at 16 nm is large and not in the budget [verified; resolved 2026-10-31 by S28 and S27 rev.].** The re-implementation
of the clock study gives activity margins of 0.61 % instead of 1.07 % (AES zu3eg) and 1.33 % instead of 0.84 % (picorv32
zu3eg). The claim that every Vivado-side choice carries less than 2 % of the variance is therefore not shown (R10).

### Data and external evidence

**R-4 Ebrahimi & Navabi is misstated [verified].** Their Table III gives the clock frequencies: B20 136, FIR 131,
AES 156 MHz. The measured increases are therefore 2.8-3.7 % of the period after 4-6 months (R4). That is above
Coutet's model by a factor of at least 1.8-2.0 at 100 °C, but their supply and junction temperature are not stated
(318/348 K in the model section). The paper's sentence "path delays, clock period ... are not stated" is wrong.
Ebrahimi's Table I also contains a measured Artix-7 duty law (50 %/extreme 0.76-0.91) that the paper does not use (R4).

**R-5 The 28 nm amplitude band has no sourced distribution [verified in part].**

- Coutet's own 1.0 V data (Fig. 118, thesis p. 166) lie below the 1.0 V model line at 55, 90 and 115 °C — seen in the
  rendered page; the reviewer's medians are 0.58-0.78×. These are the data closest to nominal voltage and are not in
  S16 (R1).
- Slimani's 1.8 % is a text "average"; his Fig. 9 DC0 gives 2.36 (R1).
- Gehrer's value is a cold median after recovery (R1).
- Bernstein 2017 implies about 0.14 (R1) [reviewer computation].
- The band 1.9-7.9 % is the log-uniform input range reproduced (R10). Depending on the distribution, the median P95
  runs from 6.25 to 11.9 % (R6) [reviewer computation].

**R-6 The voltage law is under-weighted [reviewer computation].** Coutet 1.0 V and 1.1 V data together imply a
voltage slope of about 6 per volt (DC0 fit: 1.23). Bernstein and Sangani imply 3-9 per volt. The 1.00-1.05 V input
then matters more, and the amplitude at 1.05 V is about 0.8-0.9 of the model (R1).

**R-7 The 16 nm band is too narrow.**

- κ grows with time: DC0 goes from 2.73 at 1,000 h to 3.24 at 4,000 h (R2), and extrapolates to 3.3-4.2 at 20 y (S14
  "not used" rows). The bound would then be 2.6-3.4 % and the activity margin 1.2-1.6 % (R2) [reviewer computation].
- The thesis' separate LUT and routing fits disagree with the MR 2023 duty model: κ about 3.6, D(0.5) about 1.23 (R2).
- The amplitude range comes from one laboratory; Bender 2020 tested the same part and is uncited (R2).
- The duty model was fitted at 10-90 % duty. D drops from 2.66 to 1.40 between SP 0 and 0.05, exactly at the arbitrary
  quasi-static cut-off (R2, R10).

### Checks with Vivado

**R-8 Path completeness is shown only for the bound model.** Under the activity model, AES 28 nm has 103-113 candidate
endpoints, more than the 100 reported paths, in 19 of 79 conditions. The 1,000-path run covers the random workload
only (R4, R9) [reviewer computation].

**R-9 The hold result is an artefact of a setup-side choice.** Hold data paths are aged with the worst edge, which
adds hold slack; on 16 nm the fast edge improves instead. With fresh data the hold slack drops by up to 6 ps (R6).
With zero data ageing the worst aged hold slack is 25-52 ps (R8). No violation either way for one clock domain, but
the paper's reason is wrong.

**R-10 Clock pessimism is removed by net name, not by divergence point.** The error is up to 1.8 ps, conservative
(R6, R8). UG906 states that the common point cannot be recovered by subtracting clock delays after routing. Also, all
zu3eg in-context runs used a non-dedicated clock route (R8).

**R-11 Gated clock: the dangerous case is not simulated.** The dangerous case is a free-running and a long-disabled
BUFGCE domain on the same source, with crossing paths. The reviewer's analytic bound is 18-64 ps of hold loss against
25-58 ps fresh hold slack (R6) [reviewer computation]. Either simulate it in context or state it as out of scope.

### Model structure

**R-12 Stress taken from the output net.**

- The worst-pin variant (worst of the LUT inputs and the output) raises a LUT's D by 1.09-1.27 by design, at most 1.44,
  still below the bound (R3) [reviewer computation].
- r depends on the stress state: Stott 0.64-0.77 at DC0 and 0.07 at DC1; Cook VLong12 equal at DC0/DC1 (R3).

**R-13 A naive model gives nearly the same answer.** Scaling every element by g lands within -22 % to +34 % of the
activity-aware margin on all twelve design-parts. That is inside the factor-4.8 amplitude range (R10) [reviewer
computation]. The value of the element model must therefore be argued, not assumed.

### Text and claims

**R-14 Wrong or unsupported statements:**

- **10 % clock margin.** "The customary 10 % covers the P95 of every condition" ignores the population factor
  (9.78 × 1.31 = 12.8 %) [verified arithmetic]. The 10 % has no source for clock margins: Iyer's 10 % is a voltage
  guard band; Miyake cites 3-5 % (R4, R6).
- **Prediction box.** The DC1 edge ratio is 1.61, not 1.24 (1.24 is relative to the DC0 mean) [verified: D(1)=1.235 is
  normalised to the DC0 RO mean].
- **Coutet 2023 recovery.** It is described as a possible sign, with DC also recovering (R1).
- **Self-heating.** Cook and Gaskin could not determine Tj, so "self-heated to target Tj" is wrong (R3).
- **Recovery data.** The 0.029 % comes from short-circuit heating, which Cook says contradicts BTI (R3). Cook's thesis
  shows slow recovery under workloads (R3).
- **Sobas p. 156 (factor 3).** It is circuit level, per edge — not device level. It supports the 16 nm result, and the
  paper's explanation of the 0.3-0.4 device ratio is contradicted by 65 nm LUT data (R2, R3).
- **Pin delays.** Sobas Table 3.3 is the Vivado regression: Fig. 3.26 bars match the Vivado series within 1-3 ps.
  The 0.94 agreement is Vivado against Vivado (R2).
- **Misattributions.**
  - stott2009 is a 45 nm simulation.
  - Naouss 2026 republishes the 2016 coefficients; it is not a re-fit.
  - Aguirre-Morales already models per input pin and per edge, which narrows novelty claim (ii).
  - The Cook figure is 22-34 %, not 34-50 %.
  - Naouss measured 65 nm HCI of the same order as BTI at ≥100 MHz (R3).
  - Simulation pessimism is 2.6-25×, not "an order of magnitude or more" (R4, R6).
- **Activity numbers.**
  - The S7 vectorless numbers have no study record; the S7 CSVs show zero matched nets (R9).
  - "175 Mt/s most active": 16 nm reaches 317 Mt/s (R9).
- **Data-set and table details.**
  - "Two points just outside" the fitted range: there are four (R9).
  - Whole-design quasi-static shares count unconnected CARRY outputs (R8).
  - 19 Zybo boards should be 20 chips; Hesselbarth 4.8 % (R1).
  - Karapetyan's first name in the bib (R4).
  - The Coutet noise page reference (R10).

**R-15 Novelty is moderate, not as claimed.**

- Amouri 2012/2015 already has the flow: timing report, signal probabilities, thermal model, re-sorting, sensor
  placement.
- Srinivasan 2008 and Khaleghi 2019 simulated edge-asymmetric, duty-dependent element models.
- Aguirre-Morales models ageing per pin and per edge.
- New and defensible: the measured same-node voltage term at the data-sheet supply; the measured duty law acting on
  edge asymmetry; the inter-laboratory uncertainty budget; the Vivado checks (R3, R4, R10).

## 3. Is more simulation needed?

Yes, but little, and none of it needs hardware.

| # | Work | Tool | Changes |
|---|---|---|---|
| 1 | Implementation spread of the activity-aware margin: 5 placer directives (or seeds) × 6 designs × 2 parts, each with post-route xsim SAIF | Vivado + xsim | adds the missing Vivado-side term to the budget (R-3) |
| 2 | Tight timing closure on 16 nm (iterate the period until WNS ≈ 0), or only renormalise to P - WNS | Vivado, or analysis only | 16 nm level +30 % (R-2) |
| 3 | 1,000-path reports for every workload, or re-use of the kpaths netlists with the other SAIFs | Vivado + xsim, or analysis only if the nets match | closes R-8 |
| 4 | Gated clock with crossing paths: BUFG + long-disabled BUFGCE domains on one source, in context | Vivado (in-context driver exists) | closes R-11, or restrict the scope |
| 5 | Vectorless activity re-run into a study record (S7) | Vivado | fixes R-14 |

Analysis only (existing data):

- per-design medians (R-1);
- the amplitude distribution rebuilt with Fig. 118, the Slimani figure values, Ebrahimi as % of period and Bernstein,
  plus a sensitivity over distributions (R-5);
- voltage-slope sensitivity (R-6);
- κ16 growing to 20 y, separate LUT/routing duty at 16 nm, sensitivity to the SP threshold (R-7);
- S19 against the activity margin (R-8);
- hold with fresh and improving edges (R-9);
- a CPPR property export, or a statement of the ±1.8 ps error (R-10);
- worst-pin LUT stress and SP-dependent r (R-12);
- comparison with the naive model (R-13);
- larger Monte Carlo N with confidence intervals;
- all text fixes (R-14, R-15).

## 4. Verdict

Major revision. R5 alone recommends minor revision; R1-R4, R6, R8, R9 and R10 list major issues.

The work is publishable after revision as a methods-and-budget paper, best in IEEE TDMR (R10). An alternative is ACM
TRETS, if the Vivado flow and checks are the focus.

The result that survives every review:

- At 28 nm, measured same-node data put the end-of-life BTI margin of routed paths at about 4-5 % of the period for
  20 years at 100 °C and 1.05 V (mean device).
- Switching activity reduces it only by about 20 %.
- The scatter of the drift amplitude between laboratories — and Ebrahimi's hardware data, which lie 2× above the
  model — dominate everything a designer can compute with Vivado.

The paper should therefore lead with the amplitude question and the single-board test, not with the activity model,
and must be cut to 12-14 journal pages.

The amount of further work is small compared with what has been done: five Vivado/xsim items and about fifteen
analysis items. None needs a board.
