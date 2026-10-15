# Is this work publishable, and why has nobody done it?

An honest assessment, written after a literature search on 2026-10-15. Every
reference below was verified on Crossref, arXiv or the publisher's page.

## 1. What already exists

| Group | Representative work | What it has | What it lacks for our question |
|---|---|---|---|
| Measurement on commercial FPGAs | Stott 2009/2010 (Cyclone III); Naouss 2016 (Cyclone III); Slimani 2017 (Artix-7, 17 devices); Coutet 2020/2023 (Artix-7); Li 2022 (7-series, 24 devices); Sobas 2023–2026 (Zynq US+); Lanzieri 2024 (298 Virtex-6 in the field) | measured drift, some with V/T/t models | no application to the slack of an implemented design; RO ≠ application path |
| Design-level ageing estimation | Amouri & Tahoori, FPL 2012; Amouri PhD 2015 (KIT) | the idea of combining vendor timing/power reports with BTI/HCI models | parameters from PTM 22 nm + literature + a calibration constant (10 % at 3 years assumed), not from measurements on the target device |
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
  Headline: ≤ +3.3 % delay in 20 years at the Artix-7 data-sheet limit; ≤ +1.2 % at
  16 nm; both well inside a customary 10 % design margin.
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

## 4. What is NOT new, and what a reviewer will say

- The physics and every parameter are Coutet's and Sobas's. The arithmetic (power-law
  inversion) is elementary.
- The design-level estimation concept is Amouri & Tahoori's (2012).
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
