# Is this work publishable, and why has nobody done it?

An honest assessment, written after a literature search on 2026-10-15. Every
reference below was verified on Crossref, arXiv or the publisher's page.

## 1. What already exists

| Group | Representative work | What it has | What it lacks for our question |
|---|---|---|---|
| Measurement on commercial FPGAs | Stott 2009/2010 (Cyclone III); Naouss 2016 (Cyclone III); Slimani 2017 (Artix-7, 17 devices); Coutet 2020/2023 (Artix-7); Li 2022 (7-series, 24 devices); Sobas 2023–2026 (Zynq US+); Lanzieri 2024 (298 Virtex-6 in the field) | measured drift, some with V/T/t models | no application to the slack of an implemented design; RO ≠ application path |
| Design-level ageing estimation | Amouri & Tahoori, FPL 2012; Amouri PhD 2015 (KIT) | the idea of combining vendor timing/power reports with BTI/HCI models | parameters from PTM 22 nm + literature + a calibration constant (10 % at 3 years assumed), not from measurements on the target device |
| RO-to-circuit mapping (ASIC) | Sengupta & Sapatnekar, ASP-DAC 2014 (DOI 10.1109/ASPDAC.2014.6742929) | infers circuit delay shift from on-chip RO measurements through a pre-computed table of RO/circuit degradation ratios — the ASIC analogue of our factor K | ratios computed from transistor-level ageing models, which commercial FPGAs do not expose; ASIC, not FPGA |
| Fine-grained FPGA resource ageing | Cook & Goeders, FPL 2024 (DOI 10.1109/FPL64840.2024.00033) | RapidWright stressors/characterisers for individual LUTs and routing resources on a 28 nm FPGA; signal/LUT configuration changes the ageing rate by > 2× | no V/T/t model, no path-level or STA use; it is evidence that one RO ratio cannot represent every path |
| Long-time validation of the 16 nm model | Sobas & Marc, Microelectron. Reliab. 179:116048, 2026 (20,000 h, same 9 FPGAs) | shows that a fit on the first 1,000 h over-predicts the 30-year drift by 50 % (LUT) / 210 % (routing) and that the Arrhenius law fitted at ≥ 65 °C over-predicts the 25 °C drift by ~200 % | measurement-only; still no path or slack; confirms the direction (conservative) of our 16 nm margins |
| Academic-architecture simulation | Khaleghi et al., TVLSI 2019 (COFFE/VTR) | transistor-level routing ageing | not a commercial device |
| Vendor practice | Intel WP-01139; Altera US 8,977,998 (2015), US 12,216,150 (2025); Xilinx US 7,979,834 (2011); AMD UG116; DS181 | end-of-life degradation is *inside* the delay databases; vendors have internal degradation data | nothing is public: no parameters, no size of the guardband |

## 2. Why nobody has closed the loop

1. **The vendor already did it, invisibly.** Intel states in writing that end-of-life
   degradation is modelled in its delay databases. Altera's patents treat it as a
   per-arc worst-case term that can be relaxed from signal probabilities. Xilinx holds
   a patent on predicting degradation from resource usage. A designer whose Vivado
   report shows positive slack is already covered by an undisclosed margin, so there
   has been no engineering need to compute one.
2. **The measured model only became available in 2020, in French.** Before Coutet's
   thesis there was no published 28 nm FPGA drift model with separate voltage and
   temperature acceleration. The thesis is in French and its journal version (2023)
   is short; the 16 nm models (Sobas) are also thesis-first.
3. **The RO-to-path step is an assumption, not a measurement.** Measurement groups
   do not need it; design-tool groups (Amouri) took parameters from transistor
   models instead. Combining both requires saying out loud that an RO ratio is being
   applied to a routed path, which a measurement paper would not claim.
4. **Reviewers ask for validation on silicon.** Any lifetime claim invites "where is
   the measured path?" With only simulation, there is no answer, which discourages
   submission.

## 3. What is new in this project

- A measured, same-technology, V/T-resolved model applied to STA slack with the
  **exact** inverse of Coutet Eq. (105) (not the first-order approximation), explicit
  fitted-range checking, and a parameter trail to page/table/equation.
- The reframing from "time to failure" to **required end-of-life margin**, which is
  robust (linear in the drift amplitude) where the lifetime is not (power −1/n ≈ −3.8).
  Headline (after §3b): +3.3 % delay in 20 years at the Artix-7 data-sheet limit with the
  RO-mean mapping, **+5.2 % with the measured edge factor**, +6.7 % at the single-edge limit,
  envelope 1.6–14.1 %; at 16 nm 1.2 % / 2.5 % (K = 1 / 2). The central value is inside a
  customary 10 % design margin; the upper envelope is not.
- Two devices under the same criterion (28 nm planar vs 16 nm FinFET).
- A verified erratum-level finding: the MTTF values in Coutet Tables 30 and 35 equal
  t50·e^(σ/4), not t50·e^(σ²/2) as the thesis's own Eq. (112) states; the quantiles
  are correct. Also two bibliographic errors in the prior draft.
- An open, tested tool chain from Vivado (`export_timing_paths.tcl` → CSV →
  per-path lifetime with validity warnings).

## 3b. Added after the simulation-only strengthening (2026-10-15, later)

- **The RO→path step is now bounded, not just stated.** A ring oscillator measures the mean
  of rise and fall delay; STA uses the slower edge; static stress degrades one edge and
  improves or leaves the other (Sobas pp.134–135; Coutet pp.146–147). With the sourced
  routing/LUT ratio r = 0.47–0.67 (Sobas pp.143, 151; Stott 2010 via Sobas p.52), the path
  factor K lies in 0.47–4.22 within the data-sheet voltage range (not an absolute maximum).
  Coutet's own per-edge data (Fig. 105, p.147) give κ ≈ 1.56 at 1.10 V and κ > 2 at 1.50 V.
  This *corrects* the earlier headline: the identical-edge assumption is optimistic.
  Artix-7, 20 y at 100 °C / 1.05 V: 3.3 % (K = 1) → **5.2 % (K = 1.56)** → 6.7 % (K = 2);
  envelope 1.6–14.1 %. Illustrative path: 47.9 y → **9.2 y** (K = 1.56) → 3.6 y (K = 2).
- **Independent field check (weak).** Two increments measured on 298 naturally aged
  Virtex-6 devices at the European XFEL (Lanzieri 2024) imply the same cumulative drift
  (2.2–3.0 %) with the published BTI exponent, of the same order as the 3–5 %
  used-vs-unused gap (an estimate of unknown bias). It shows equal rates in both campaigns
  and disfavours only n ≲ 0.12; amplitude-free, time dependence only.
- **Quantified comparison with the closest design-level estimator.** Amouri's case study
  assumed 15 % in 5 years; his flow keeps the slower edge, so the like-for-like measured
  value is K = 2: 3.8–4.6 % at 85–100 °C and 1.0–1.05 V, i.e. 3.3–3.9 times less. The
  28 nm model reaches 15 % (K = 2) only at 1.38–1.46 V. Amouri does not state a temperature.

## 3c. Re-check of 2026-10-15 (second literature pass)

- Searched again for "RO → path/STA margin" and "end-of-life timing guardband" work on
  FPGAs. Nothing found that maps a *measured* commercial-FPGA drift model onto STA slack.
  The closest items are now in the table above: Sengupta & Sapatnekar 2014 (ASIC, same idea,
  transistor-model ratios) and Cook & Goeders 2024 (28 nm per-resource ageing, no model).
- Sobas & Marc 2026 was already cited by DOI but had not been read; its content is now in the
  paper (Second Device section, Limitations) and in `params/sobas2023_zynqusp_16nm.yaml`
  (`sobas2026_long_window`, reference only, with a test). It strengthens rather than weakens
  the case: the authors of the model themselves quantify the extrapolation risk, and the
  direction is over-prediction, i.e. our margins are conservative. It also shows that the
  routing and LUT time exponents differ (0.20 vs 0.24), which makes our ρ factor slowly
  time-dependent (≈ −12 % over 20 years, inside the r range used).
- A trade-magazine article (Electronic Design, July 2026) describes a simulated aging-aware
  frequency controller for FinFET FPGAs with a 15 % static guardband baseline; not peer
  reviewed, no measurement, not a competitor.

## 3d. Vivado static-timing estimate of ρ (run 3, 2026-10-15)

- Vivado 2025.2.1, xc7a35t: LUT1 0.124 ns per stage; Vivado net share of a ring-oscillator
  stage 0.64 (free), 0.70 (4 LUTs/slice), 0.76 (1 LUT/slice), 0.92 (distant slices).
- Critical paths (50 per design) of picorv32 / AES / SHA-256 at their own timing limit:
  median net share 0.74 / 0.83 / 0.54 (SHA-256 is carry-dominated).
- ρ = 0.85–1.19 for the three dense placements, 0.97 at the centre → K = 1.33–1.86 with
  κ = 1.56, 20-year margin 4.4–6.2 %, reported next to the unconditional 1.6–14.1 %, which
  stays the reference.
- Conditional on Vivado's net delay as a routing proxy (UG906 p.236; biases ρ upward), on a
  one-stage-per-LUT6 chain (Coutet packed two stages per LUT6 on mixed pins, Fig. 111 p.154)
  and on three designs. Run 4 (sensitivity sweep) addresses tool settings, pins, packing,
  speed grade, corner and period. It answers the reviewer question "why ρ ≈ 1?"
  with data from the vendor tool instead of an assumption, which strengthens the
  bounds-framed paper; it does not replace a silicon measurement.

## 3e. What run 4 (sensitivity sweep) settled

Run 4 (150 oscillator and 84 design implementations, no tool errors; `results/studies/run4/`):

- ρ ≈ 1 is not an artefact of one setting: over every condition ρ = 0.79–1.34 (run 3:
  0.85–1.19), K = 1.24–2.09, 20-year margin 4.1–7.0 %; with Coutet's two-per-LUT6 packing
  0.91–1.25 and 4.7–6.5 %. Excluding the 11 design runs that missed timing changes ρ by < 0.005.
- Operating grade has exactly zero effect; speed grade ≤ 0.034 on f_RO; tool directives,
  period and congestion move a design's f_path by ≤ 0.08, while the three designs differ by
  0.29. The sample of designs, not the tool settings, dominates f_path.
- New, and a reviewer will ask about it: the LUT input pin. At identical placement Vivado
  books 0.39–0.57 ns per stage of pin delay as net (A1 vs A6), more than the routing itself.
  This quantifies the proxy bias that run 3 could only bound with an assumed 0.05 ns.

## 4. What is NOT new, and what a reviewer will say

- The physics and every parameter are Coutet's and Sobas's. The arithmetic (power-law
  inversion) is elementary.
- The design-level estimation concept is Amouri & Tahoori's (2012); the RO-to-circuit ratio
  concept is Sengupta & Sapatnekar's (2014) for ASICs. What is ours is bounding that ratio for
  an FPGA from published measurements instead of transistor models.
- No new measurement; the edge factor is read from a published figure at 1.10 V, the
  routing share of the reference RO is unknown (envelope 0.47–4.22); static-stress models
  are worst cases; clock-network ageing, HCI at cold, and process variation are not
  covered; no parameter covariances exist, so no honest confidence interval on
  lifetime can be given.
- The double-counting with the vendor guardband means a "time to failure" in years is
  a lower bound of unknown looseness.

## 5. Verdict

| Target | Chance as simulation-only | What it would need |
|---|---|---|
| Full paper in Microelectronics Reliability / IEEE TDMR, framed as *bounds* ("End-of-life timing margins for FPGA paths from measured BTI models: edge asymmetry, resource mix and field consistency") | **fair** (was low) | what exists now: per-edge factor from published data, sourced envelope, field consistency check, quantified comparison with prior estimator, open tool. A reviewer may still ask for silicon; the answer is that every input is measured data and the envelope is explicit |
| Same, framed as *prediction* of a failure date | low | one measured critical path on an aged board (section 6) |
| Short paper / conference (ESREF, IOLTS, DDECS, FPL) | good | the bounds table + field check fit in 4–6 pages |
| Comment/erratum on Coutet Table 30/35 MTTF | fair, but minor | a short note to the author or journal |
| Tool/reproducibility paper (e.g. workshop, arXiv + Zenodo DOI) | good | what exists now |
| Technical report / thesis chapter | ready | — |

**Recommendation.** Publish the repository (Zenodo DOI) and an arXiv preprint now
under the required-margin-with-bounds framing; submit the bounds + field check as a
conference paper (ESREF/IOLTS) or a Microelectronics Reliability article. If one aged board can be measured, the same
material becomes a full paper: the comparison "predicted vs measured slack loss on a
real design" is the validation every prior work lacks.

## 6. Minimal experiment that would make it a full paper

- One Artix-7 board (e.g. Arty A7), a design with a known critical path and a
  ring-oscillator monitor next to it, XADC logging of Tj and VCCINT.
- Stress at the highest allowed VCCINT and an elevated Tj (within DS181 absolute
  maxima) for 2,000–4,000 h; measure the path's maximum frequency weekly by sweeping
  the clock (the method of Stott 2010 and Naouss 2016).
- Compare the measured slack loss with the DC-envelope prediction and the RO drift.
  Either outcome (agreement, or a measured RO→path factor) is publishable.
- The two quantities that would close the K bound are exactly what this experiment
  measures: per-edge drift (duty-cycle measurement of the RO, as Coutet and Sobas did)
  and the routing share of the reference oscillator.
