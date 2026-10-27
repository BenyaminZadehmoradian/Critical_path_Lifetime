# R2 — 16 nm / FinFET ageing literature: line-by-line review

Reviewer scope (from the request): the 16 nm model source (Sobas 2023 thesis) and 20 related papers, plus a
number-by-number check of `params/sobas2023_zynqusp_16nm.yaml`, `params/path_mapping_factors.yaml` and
`docs/OFFICIAL_METHOD_MAP.md` (with the places in `paper/main.tex`, `vivado/local_run/analyze_aged.py` and
`docs/STUDY_PLAN_2026-10-24.md` where these numbers are used).

Conventions used in this report
- **[S]** = what the source states (page / section / equation / table / figure).
- **[C]** = what I computed from the source (method stated; scripts were throw-away Python in the
  scratchpad, not added to the repository).
- **[J]** = my judgement.
- Thesis page numbers are PRINTED page numbers (PDF page = printed + 19, as the yaml says; verified).
- Figure readings are by eye from 110–130 dpi renders; reading precision is given where it matters.
- Drift model used for all recomputations (Sobas Eq. 4.16 / Sobas 2026 Eq. 3):
  Δf_R = A·exp(γV)·exp(−Ea/kT)·t^b, V in volt (absolute), T in K, t in hours, Δf_R in percent
  (units verified: Table 4.4 a(V,T) rows reproduce, see §1.10).

---------------------------------------------------------------------------------------------------

## Part A — Per-source review

### 1. Sobas 2023 thesis (`sobas2023_thesis.pdf`) — the 16 nm model source

Read: Ch. 2 (pp. 57–88), Ch. 3 (pp. 89–131), Ch. 4 (pp. 133–166), conclusions (pp. 167–170), and Ch. 1
pp. 50–55 where the project cites them. Rendered and read as images: pp. 91, 94, 105–106, 117–119, 121–123,
135, 140–142, 144, 147, 151–152, 154–155, 157, 158.

#### 1.1 Test bench and campaign
- [S] ZU3EG on Avnet Ultra96-V2 boards (p. 58); Vnom = 0.85 V (p. 58, p. 138; Ch. 2 conclusion p. 167);
  Peltier temperature regulation ±0.05 °C, PMIC voltage regulation 3.9 mV steps (pp. 83, 87); GPS time base
  (Sec. 2.5, pp. 68–72); relative accuracy 9×10⁻⁵ (p. 86).
- [S] 567 ROs per FPGA = 21 internal stresses × 9 architectures × 3 copies (p. 62). Stress table 2.1
  (p. 61): DC0, DC1; 100 Hz/50 Hz/11 Hz…(duty 0.1–0.9); 1 MHz, 500 kHz, 111 kHz; 100 MHz (duty 0.1–0.9);
  600 MHz; 1500 MHz. RO in stress mode 99.6 % of the time (p. 60).
- [S] Short-path (SP) ROs: 13 LUT stages incl. the input mux, placed in one slice (L1 I, L1 B, L2 XI, L2 XB)
  or two slices (L3 XB, L3 XB I1, L3 XB I5, L5 XB) (pp. 61, 92). Long-path (LP): 2 LUTs at opposite sides of
  the die (p. 61). Placement fixed by LOC, routing and LUT pins left to Vivado except L3 XB I1 / I5 (p. 62).
- [S] Nine FPGAs, conditions (Fig. 3.3 p. 91, read from the figure; identical to Sobas 2023 MR Table 1):
  25 °C × {1, 1.15, 1.3}·Vnom; 65 °C × {1.15, 1.3}; 100 °C × {1, 1.1, 1.2}; 115 °C × 1.15.
- [S] Boards at 100 °C/1.2 Vnom and 115 °C/1.15 Vnom stopped working at about 2000 h, 100 °C/1.1 Vnom at about
  7500 h (p. 101; cause external to the FPGA presumed). Results analysed for 8000 h (p. 90).
  [J] Consequence: the two hottest/highest-voltage conditions that anchor the top of Table 4.4's γ and Ea
  contain only ~2000 h of data — the same short window that Sobas 2026 later shows to have a steeper slope
  (§5). Fig. 4.1 (p. 135) indeed shows the 115 °C curves ending at ~2000 h.
- [S] No TDDB signature in any RO (p. 102).

#### 1.2 Vivado versus silicon (Sec. 3.3.2, pp. 92–97) — relevant to key question 4
- [S] Fig. 3.5a (p. 94, equations printed on the figure, r² 0.90–0.99), measured period T_m at 25 °C, Vnom:
  T_fastmin = 0.728·T_m − 335.2 ps; T_fastmax = 0.922·T_m + 21.6 ps; T_slowmin = 0.906·T_m + 376.3 ps;
  **T_slowmax = 1.544·T_m + 278.5 ps**. Measured silicon lies close to Slow-Min and Fast-Max.
- [S] Slow-Min under-estimates LP and L3 XB I5 ROs, the routing-dominated ones (p. 93, Fig. 3.5b).
- [S] Silicon performance is 50–70 % of the way from Vivado's slow-medium to its fast-medium reference
  (Eq. 3.1–3.3, Fig. 3.5d, p. 95).
- [S] Table 3.1 (p. 97): inter-FPGA variation measured 10.3 % (SP) / 5.4 % (LP) versus Vivado 93.5 % /
  78.2 %; intra-FPGA 0.6 % (SP) versus 37.7 %.
- [S] Failure threshold from Vivado τ_vivado = (τ_fast,max + τ_slow,max)/2 is on average 1.21× the measured
  fresh falling-edge delay, i.e. 21 % margin (p. 158). The chapter summary later says "en moyenne à 26.4 %"
  (p. 163). [J] Internal inconsistency of the thesis (21 % vs 26.4 %); the 21 % value is the one repeated in
  Sobas 2024 Sec. 5.5.
- [C] At a 3 ns RO period, Slow-Max/measured = (1.544·3000+278.5)/3000 = 1.64; Slow-Min/Slow-Max = 0.62.

#### 1.3 LUT-pin delays (Sec. 3.5.2, pp. 113–119) — key question 4
- [S] Least-squares decomposition of RO period into 23 node categories + 6 LUT-input categories (Eq. 3.12,
  pp. 115–116); three regressions: (1) Vivado Slow-Min, 567 ROs; (2) measured, 1 FPGA; (3) measured, 9 FPGAs
  (p. 116); residuals 2.39/2.47/3.48 % (Fig. 3.25, p. 116).
- [S] Table 3.3 (p. 118): A1 104, A2 91, A3 69, A4 62, A5 31, A6 14 ps; stage increments 13/22/7/31/17/14 ps
  (inverters between stages 2–3 and 4–5).
- [C/read] Fig. 3.26 (p. 117) shows Vivado (blue) and 1-FPGA measurement (red) side by side. Read bar
  heights (±3 ps): Vivado ≈ 104 / 90 / 69 / 61 / 31 / 15 ps; silicon ≈ 107 / 97 / 75 / 62 / 26 / 12 ps.
  **Table 3.3 therefore lists the Vivado Slow-Min regression (regression 1), not the silicon values.** The
  silicon values exist only as bar heights in Fig. 3.26.
- [S] LUT share of RO delay (Fig. 3.27, p. 119): L1 I 0.39, **L1 B 0.39**, L2 XI 0.36, **L2 XB 0.36**, L3 XB
  0.35, L3 XB I1 0.50, L3 XB I5 0.22, L5 XB 0.39, LP 0.04. I.e. even in one slice the routing share is
  0.61–0.64.
- [S] Table 3.4 (p. 124), L1 B at t0, 100 °C/Vnom: RO τ_fall 1889 ps, LUT 785 ps, routing 1104 ps
  (LUT share 0.42, consistent with Fig. 3.27).

#### 1.4 RO-level degradation, voltage, temperature (Sec. 3.4, pp. 100–112)
- [S] Drifts 0–1 % after 8000 h; <0.2 % at 25 °C/Vnom; ×4 spread between ROs at 115 °C/1.15 Vnom
  (p. 101). Power-law exponent b 0.24–0.29 at 100 °C (Fig. 3.12), 0.23 (65 °C), 0.30 (115 °C), **0.86 at 25 °C**
  interpreted as HCI (p. 103). Table 3.2 (p. 104, b fixed 0.29): a = 2.4/3.7/4.9 ×10⁻⁴ at 100 °C × {1, 1.1,
  1.2}·Vnom; 2.9 (65 °C) / 8.1 (115 °C) at 1.15 Vnom.
- [J] The 25 °C exponent of 0.86 (p. 103) and the later conclusion that HCI is negligible at 25 °C (p. 164,
  Fig. 4.24b) are in tension. Table 4.4 (§1.10) includes the 25 °C data in its fit (p. 156).

#### 1.5 Stress frequency and duty at RO level (Secs. 3.4.4–3.4.5) — key question 2
- [S/read] Fig. 3.15 (p. 106), L1 B, duty 0.5, 1.15 Vnom, final drift relative to DC0 (read ±0.03):
  65 °C: DC1 0.89, 100 Hz 0.83, 1 MHz 0.71, 100 MHz 0.72, 600 MHz 0.73, 1500 MHz 0.80;
  115 °C: DC1 0.93, 100 Hz 0.96, 1 MHz 0.75, 100 MHz 0.73, 600 MHz 0.65, 1500 MHz 0.76;
  25 °C: DC1 0.94, 100 Hz 0.77, 1 MHz 0.31, 100 MHz 0.81, 600 MHz 0.97, 1500 MHz 1.05.
- [S] "100 Hz < [1/τe, 1/τc] < 1 MHz" (p. 106); BTI amplitude independent of frequency above 100 Hz at
  ≥65 °C; at 25 °C amplitude rises with frequency above 1 MHz (HCI signature) (p. 106).
- [S] At 100 MHz no significant effect of duty on the RO frequency drift (p. 107, Fig. 3.16).
- [J] **At RO-period level (mean of the two edges) dynamic stress gives 0.65–0.97 of DC0, not 1/3.** The
  factor of ~3 (p. 156) is an edge-and-resource-level statement (§1.8). This matters because the project
  applies the factor to element ageing after the edge factor κ, which is the edge-level reading — correct in
  kind, see Part C.

#### 1.6 RO architecture effects (Sec. 3.4.6)
- [S] SP ROs degrade more than LP; LP degrades more under DC1 than DC0 (p. 108, Fig. 3.17); number of LUT
  inputs used has no effect (Fig. 3.19); input A1 (longest LUT path) degrades more than A5 because the LUT
  share is larger (Fig. 3.20, p. 110, Ratio_LR, Eq. 3.10–3.11).

#### 1.7 LUT/routing separation and per-edge degradation (Secs. 3.5.3–3.5.5, 4.2)
- [S] Per-resource extraction of degradation (Eq. 3.19, p. 121), residual <5 % (Fig. 3.29).
- [S] Share of the final degradation that is in LUTs (Fig. 3.31, p. 122, 100 °C/Vnom, all stresses):
  **L1 B 0.73, L2 XB 0.71**, LP 0.14, mean 72 % for SP (p. 124).
- [S/read] Fig. 3.32 (p. 123), 100 °C/Vnom, degraded edge only (τ_fall for DC0, τ_rise for DC1), absolute
  Δτ(t_fin) vs τ(t0): **LUT slope 0.017, routing slope 0.009** (printed on the figure).
- [C] Per-edge static routing-to-LUT ratio r = 0.009/0.017 = **0.53**.
- [C] Period-level ratio (both edges, all stresses) from Figs. 3.27 + 3.31 for L1 B:
  r = (0.27/0.61)/(0.73/0.39) = **0.24**; for L2 XB (0.29/0.64)/(0.71/0.36) = 0.23.
- [S] Edge mechanism (pp. 134–136, Fig. 4.3): under static stress only the conducting transistors age; in an
  inverter the opposite edge gets faster; in a pass gate it is unchanged. The RO period gives the mean
  (τ_rise+τ_fall)/2 and "tends to under-estimate the apparent degradation" (p. 134).
- [S] Max relative degradations: LUT ≈ 3.8 %, routing ≈ 1.8 %; max improvements LUT ≈ 0.1 %, routing ≈ 1.5 %
  (p. 143). [J] The two bullets on p. 143 swap the words "améliorations" and "dégradations" (typo): the
  figures (Fig. 4.9 vs 4.11) show the degradation maxima are 3.8 % (LUT) and 1.8 % (routing).
- [S] LUT model Eq. 4.4 (p. 141), uses (V−Vop) with Vop = 0.85 V and (1/Top − 1/T) with Top = 298 K (Eq. 4.2,
  p. 138). Table 4.1 (p. 141; read from the image, text layer garbled): degradation γ = 4.21 V⁻¹,
  Ea = 0.31 eV, b = 0.27; C_ILUT (10⁻³ ps·h⁻ᵇ) fall/DC0: A1 15.4, A2 17.1, A3 11.4, A4 12.2, A5 7.6,
  A6 5.1; rise/DC1: 10.0, 10.6, 2.9, 12.8, 4.9, 1.4. Improvement γ 5.98, Ea 0.31, b 0.24.
- [C] Per-pin relative amplitude C/τ_pin (τ from Table 3.3), fall/DC0: A1 0.148, A2 0.188, A3 0.165,
  A4 0.197, A5 0.245, A6 0.364 (×10⁻³ h⁻ᵇ). **The fast pins age 2.5× more relative to their own delay than
  A1.** Absolute ratio A1/A6 = 3.0 (Sobas) vs 4.5 for the arc delays (our lutarc) → a uniform relative
  LUT coefficient gives A6 arcs about 1.5× too little absolute ageing compared with Sobas.
- [S] Routing model Eq. 4.6 (p. 144), Table 4.2: degradation γ 5.17, Ea 0.29, b 0.29;
  A = A_t0·τ(t0) + B with A_t0 = −16.6 (fall/DC0) / −12.5 (rise/DC1) ×10⁻⁹ ps⁻¹h⁻ᵇ,
  B = 12.4 / 11.4 ×10⁻⁵ h⁻ᵇ: **shorter routing degrades more relative to its delay** (more PIPs per ps,
  p. 144). Prediction error at t_fin ≈ 10 % (p. 145).

#### 1.8 Dynamic stress: duty and recovery (Sec. 4.3) and frequency (Sec. 4.4) — key question 2
- [S/read] Fig. 4.15 (p. 147), final degradation relative to static, per edge and resource (±0.05):
  - LUT fall/DC0: α = 0.1 → 0.7–0.8; 0.25 → 0.3–1.5 (noisy); **0.5 → 0.45–0.5**; 0.75 → 0.3–0.4;
    0.9 → 0.15–0.35; DC1 → −0.3–0.1.
  - Routing fall/DC0: α = 0.1 → 0.45–0.5; 0.25 → 0.1–0.35; **0.5 → 0.15–0.2**; 0.75 → 0–0.15; 0.9 → −0.15–0.05;
    DC1 → −0.5 to −0.6. (Text p. 147: "avec α = 0.1 … 0.5 puis −0.03 lorsque α = 0.9".)
  - rise/DC1 mirror images.
- [S] Static models summed by time at each level over-estimate dynamic degradation (Eq. 4.8, Fig. 4.16);
  recovery fraction RF0/RF1 (Eqs. 4.10–4.12, from Ramey 2014) fitted; B, β polynomial in (T, V)
  (Eqs. 4.13–4.14, Table 4.3 p. 152); model residual ~10 % (p. 151).
- [S] Mean relative degradations over all ROs/stresses (Fig. 4.20): LUT 0.02, routing 0.01 (p. 151).
- [S/read] Fig. 4.22 (p. 154), L1 B RO, 100 °C/Vnom, α = 0.5, at ~7500 h: τ_fall DC0 ≈ +1.35 %, DC1 ≈ −0.2 %,
  dynamic (1 MHz–1.5 GHz) ≈ +0.45–0.55 %; τ_rise DC1 ≈ +1.1 %, DC0 ≈ −0.4 %, dynamic ≈ +0.15–0.35 %.
- [S/read] Fig. 4.23 (LUT) / Fig. 4.25 (routing), α = 0.5, relative to static (±0.05):
  LUT fall: 100 Hz 0.65–0.75, 1 MHz–1.5 GHz 0.2–0.5 (25 °C lowest); LUT rise: 100 Hz 0.5–0.6,
  1 MHz–1.5 GHz 0.3–0.6. Routing fall: 100 Hz 0.3–0.37, 1 MHz–1.5 GHz 0.1–0.3 (falls with frequency,
  "no interpretation", p. 155); routing rise ≈ −0.15–0.35.
- [S] Conclusion of Sec. 4.4 (p. 156, top): effect of frequency is small; "les dégradations sont environ
  trois fois plus faibles pour un stress dynamique que pour un stress statique"; frequency not modelled.
- [S] HCI at 25 °C: Δτ vs time·frequency does not align except 600/1500 MHz → HCI weak vs BTI (p. 155).

#### 1.9 Edge factor κ at 16 nm (my derivation from the thesis figures) — affects the project directly
- [C] From Fig. 4.22 readings (L1 B, 100 °C/Vnom, ~7500 h): DC0 worst edge 1.35 %, mean
  (1.35 − 0.40)/2 = 0.475 % → **κ = 2.8**; DC1: 1.1 %, mean (1.1 − 0.2)/2 = 0.45 % → **κ = 2.4**.
  The RO-mean value agrees with the Table 4.4 model at 100 °C/0.85 V/8000 h (0.485 %, [C]), so the readings
  are consistent.
- [C] Same from Fig. 4.1 (p. 135): 100 °C/Vnom DC0 fall ≈ +1.3 %, rise ≈ −0.45 % → κ ≈ 3.0; 115 °C/1.15 Vnom
  fall ≈ +2.3 %, rise ≈ −0.75 % → κ ≈ 3.0; 25 °C/1.3 Vnom +0.3/−0.2 → κ ≈ 6 (noise-dominated).
- [C] Independent check with the per-edge model of Sobas 2023 MR (Table 2, RO B, "A***" with b 0.312,
  Ea 0.366, γ 4.12 for degradation; b 0.392, Ea 0.451, γ 5.96 for improvement), 100 °C/0.85 V/5000 h:
  DC0 fall +1.17 %, rise −0.21 % → κ = 2.4; DC1 rise +0.98 %, fall −0.32 % → κ = 3.0.
- [J] **At 16 nm, the measured edge factor of the same RO architecture that underlies g is 2.4–3.0, outside
  the project's range [1, 2] and well above κ = 1.56 (Coutet, 28 nm, 1.10 V).** Because the improvement
  model has a larger time exponent (0.39 vs 0.31), κ grows with time if extrapolated.

#### 1.10 Table 4.4 and Eq. 4.16 (pp. 156–157) — the numbers the project uses
- [S] Fit on RO L1 B and L2 XB ("architectures logiques identiques de celles utilisées dans [2]"), conditions
  25–115 °C, Vnom–1.3 Vnom (p. 156). DC0: A −21.3, b 0.251, Ea 0.275, γ 2.957; DC1: −15.3, 0.240, 0.268, 3.156.
  a(Vnom, 25 °C) −5.9/−6.6; a(1.2 Vnom, 115 °C) −117/−127 (×10³·h⁻ᵇ, as printed).
- [C] With A in percent, absolute V and Vnom = 0.85 V: a rows = −5.91/−6.60 and −116.85/−126.76 →
  reproduced. Fig. 4.26 (p. 157) at 100 °C/Vnom/8000 h shows ~0.4–0.5 %; model gives 0.485 % (DC0) →
  units consistent.
- [S] FinFET NBTI and PBTI show the same T and V dependence (p. 157); Zynq degradations 10× lower than Artix
  at Vnom/25 °C and 1.5× lower at 1.2 Vnom/115 °C (p. 157).
- [S] Failure modelling (Sec. 4.6): lognormal TTF, γ_def 11.18, Ea_def 0.97 (10 % threshold, Table 4.5,
  p. 162); γ_deg = γ_def·b = 3.35, Ea_deg = 0.29 (b = 0.3 used) vs 4.21 / 0.31 (p. 162); MTTF ~10⁵ years.

#### 1.11 Meaning for this project
- Parameter source for g (Table 4.4): correctly transcribed (Part B).
- **Counter-evidence to κ = 1.56 at 16 nm** (§1.9) and to f_RO = 0.45 at 16 nm (Fig. 3.27 gives 0.61–0.64
  for the ROs behind g) — see Part C findings 1 and 4.
- Dynamic weight: edge-level data support ~0.45 (LUT) and ~0.2 (routing) at α = 0.5 and a strong duty
  dependence (§1.8); RO-level data 0.65–0.97. See finding 3.
- r: per-edge static 0.53 (Fig. 3.32), max-based 0.47 (p. 143), period-level 0.24 (Figs. 3.27/3.31).
- LUT-pin delays: Table 3.3 = Vivado Slow-Min regression, not silicon (finding 6).

---------------------------------------------------------------------------------------------------

### 2. Sobas, Airimitoaie, Marc 2022, MR 138:114698 (`sobas2022_mr_16nm-test-bench`)
- [S] Test bench paper (Ultra96-V2, XCZU3EG, Vnom 850 mV, PMIC step 3.9 mV, SYSMON 0.0458 mV, Peltier
  15–115 °C ±0.05 °C). 1000 h at 100 °C and Vnom+25 %; accuracy 0.9×10⁻⁴ after compensation
  (1.5×10⁻⁴ before) (Sec. 3.3, Conclusion); exponent 0.28–0.35 (Fig. 8). LP RO: maximum degradation under
  DC1, minimum under DC0 (Fig. 7c text). Table 2: GPS vs quartz σ almost equal over short tests.
- [S/J] Inconsistency: abstract "clear RO frequency drifts lower than 0.1 %", Table 1 "Max drift 0.5 %";
  thesis p. 85 reports 0.3 % after 1000 h for the same test.
- Meaning: bench validation only; confirms early exponent 0.28–0.35 (≤1000 h) — consistent with the later
  "steeper slope before 1000 h" (§5). Not a parameter source.

### 3. Sobas & Marc 2023, MR 150:115065 (`sobas2023_mr_16nm-static-dynamic-bti`)
- [S] 5000 h data, same nine conditions (Table 1). FPGA 1 and 2 (25 °C, Vnom/1.15 Vnom) "no significant
  drift"; FPGA 8 technical problems (Sec. 3.1). Per-edge model Eq. 3: Δτ = A·τ_t0·e^{γ(V−Vop)}·
  e^{Ea/k(1/Top−1/T)}·t^b, Vop 0.85 V, Top 298 K.
- [S] Table 2 (degradation): average b 0.312, Ea 0.366 eV, γ 4.12 V⁻¹; A*** (×10⁻⁶ h⁻ᵇ) RO B 46.7 (DC0 fall),
  39.2 (DC1 rise), LP 32.1 / 22.1. Improvement: b 0.392, Ea 0.451, γ 5.96; RO B −2.2 (DC0 rise), −3.3 (DC1
  fall).
- [S/J] Table 2 τ_t0 row (DC0 columns) gives RO I1 = 1173 ps and RO LP = 97 ps, whereas the DC1 columns give
  RO I1 199 ps and RO LP 1505 ps — the two DC0 values appear swapped (source typo).
- [S] Recovery fit: B0 0.9287, B1 1.2369, β0 0.0934, β1 0.0191; at α = 0.5 RF0 = 0.52, RF1 = 0.45, "around
  half of the degradation are recover[ed]", close to Ramey 2014 Fig. 2 (RF = 0.4 at t_rec = t_stress)
  (Sec. 4). Recovery "nearly independent of the stress frequency for 100 Hz–1500 MHz" (Fig. 13).
- [C] Per-edge dynamic/static weight at α = 0.5: 0.5^0.312·0.52 = **0.42** (fall), 0.5^0.312·0.45 = **0.37**
  (rise).
- [C] 20-year extrapolation (100 °C, 0.90 V) with the 5000 h per-edge model, RO B DC0 fall: **4.35 %**
  (vs RO-mean 1.22 % from thesis Table 4.4). [J] Upper estimate: b = 0.312 from a 5000 h window is likely
  biased high (§5, §15).
- Meaning: second, independent derivation of κ_16nm ≈ 2.4–3.0 (§1.9) and of the dynamic weight ≈ 0.4.

### 4. Sobas & Marc 2024, Micromachines 15:19 (`sobas2024_micromachines_16nm-model`)
- [S] Journal version of thesis Ch. 3–4 (8000 h). Same Table 2 = thesis Table 4.4 (printed "R² = 0.04" for
  both DC0 and DC1 — [J] implausible as an R²; probably a misprint). Table 3 = thesis Table 3.3
  (104/91/69/62/31/14 ps), extracted "by linear regression (9)" with regressions 1–3 described; no statement
  in the caption which regression the table lists.
- [S] **r inconsistency:** Sec. 4.3 / Fig. 16: L3 XB I1 has T_LUT(t0) = 2692 ps and T_ROUT(t0) = 2122 ps but
  "the amplitude of the degradations is about five times greater in the logical resources"; LP: routing
  delay 15× LUT delay but routing degradation only 3× → Conclusion (Sec. 6): "relative degradations in
  logical resources around five times higher than … in routing resources". Sec. 5.3: "degradations are two
  times lower in routing resources than in logical resources" (edge level, static, Figs. 18 vs 19).
- [C] From Fig. 16 numbers: L3 XB I1 r = (1/2122)/(5/2692) = 0.25; LP r = (3/4830)/(1/354) = 0.22.
- [J] **Reconciliation:** the "five times" (r ≈ 0.2) is a *period-level* ratio (mean of rising and falling
  edge, mixed stresses), in which routing's much larger opposite-edge improvement (≈1.5 % vs ≈0.1 % in LUTs,
  thesis p. 143) cancels part of its degradation; the "two times" (r ≈ 0.5) is the *degraded-edge* ratio under
  static stress, confirmed by thesis Fig. 3.32 (0.53) and p. 143 (0.47). Both are correct for what they
  measure. See key question 3.
- [S] Vivado critical delay τ_vivado is 1.21× the fresh falling-edge delay; max measured edge degradation
  ≈2 % (115 °C/1.15 Vnom, DC0) (Sec. 5.5).
- Meaning: r source (edge-level 0.5); same 16 nm parameters as the thesis.

### 5. Sobas & Marc, ESREF 2025 (HAL hal-05323090) (`sobas2025_esref_20000h-hal`) — key question 1
- [S] >20,000 h; two strongest-stress boards fail ~2500 h, the next two before 10,000 h; lower-stress
  measurements "interrupt (around 10000 hours)" due to bench power (Sec. 3). 25 °C/Vnom: <0.05 % (noise);
  25 °C/1.3 Vnom ≈0.1 % at 20,000 h. Dynamic stress: degradation decreases when stress frequency increases
  (Fig. 4, 65 °C/1.15 Vnom).
- [S] **DC0** models (Table 1, HT ≥ 65 °C): HT short (≤1000 h) A −0.143 h⁻ᵇ, γ 2.38, Ea 0.26, b 0.32;
  HT long A −0.097, γ 2.05, Ea 0.22, b 0.23. Table 2 (|Δf_r| %): 65 °C/1.15 Vnom 20,000 h short 0.474, long
  0.399, measured 0.417; 30 y 1.078 / 0.729; 25 °C/1.3 Vnom 20,000 h 0.194 / 0.189 / measured 0.118. Text:
  HT short over-estimates by 20 % at 20,000 h, 50 % at 30 y; HT models over-estimate 25 °C by 60 %.
- [C] A in this paper is a *fraction* (not percent): ×100 reproduces Table 2 (0.40, 0.73, 0.19 for HT long;
  0.50, 1.10, 0.19 for HT short) within print rounding.
- [C] 100 °C, 20 y: **HT long DC0 = 0.95 % (0.85 V), 1.00 % (0.876 V), 1.05 % (0.90 V)**; HT short 1.59 /
  1.69 / 1.79 %. Thesis DC0: 1.05 / 1.14 / 1.22 %.
- Meaning: **this is the long-window counterpart of the DC0 fit that defines the project's envelope g**;
  the yaml and paper only use the DC1 numbers of Sobas 2026. See finding 2.

### 6. Sobas & Marc 2026, MR 179:116048 (`sobas2026_mr_20000h-extrapolation`) — key question 1
- [S] Journal version of the ESREF paper, now **DC1** and split SP/LP (Sec. 3–4). Table 1 (SP, DC1): HT short
  A −25.9, γ 2.57, Ea 0.29, b 0.33; HT long −13.8, 2.09, 0.24, 0.24. Table 3 (LP): short −6.6, 3.37, 0.29,
  0.35; long −1.9, 1.16, 0.15, 0.20. Tables 2/4 at 65 °C/1.3 Vnom: SP 15,000 h 0.53/0.44/meas 0.45, 30 y
  1.37/0.89; LP 0.40/0.29/0.27, 1.08/0.51. Short-window over-estimate 20 % (SP, 15,000 h) → 50 % (SP, 30 y);
  50 % → 210 % (LP).
- [S] Slope change at ~1000 h attributed to **saturation** of the same mechanism (Sec. 4.3); at **115 °C the
  measured slope is higher than the long model → "time exponent become temperature-dependant"** (Sec. 4.1).
- [S] Arrhenius from ≥65 °C over-predicts 25 °C/1.3 Vnom/20,000 h by 200 % (0.16 % predicted) (Sec. 5,
  Fig. 10).
- [S] **No GPS in this setup** ("the use of a GPS signal was not possible due to the lack of GPS accessibility
  in the experimental room"); systematic variations attributed to room temperature acting on the quartz time
  base (Sec. 3). [J] The 10,000–20,000 h data therefore have lower accuracy than the thesis data; the paper
  does not quantify it.
- [S/J] "13 LUTs which are in the same slice" (Sec. 2) vs thesis "une ou deux slices" (p. 61, p. 92): minor
  inconsistency between the two sources (the yaml copies the 2026 wording).
- [C] 100 °C/0.90 V/20 y: SP long 0.94 %, LP long 0.57 %; thesis DC1 1.14 % (matches paper l. 731 and
  VERIFICATION.md). At 0.876 V: SP long 0.90 %, thesis DC1 1.06 %.
- [C] Table 2 recomputed from Table 1 (yaml note): SP long 0.37/0.74 vs printed 0.44/0.89 (×1.19–1.21);
  SP short 0.50/1.30 vs 0.53/1.37 (×1.05); LP long 0.27/0.48 vs 0.29/0.51; LP short 0.38/1.03 vs 0.40/1.08.
  The yaml explanation (Ea printed to ±0.005 eV ⇒ ×1.19 at 338 K) is arithmetically right; only SP-long needs
  the full factor.
- Meaning: see finding 2 and key question 1.

### 7. Bender, Bernstein, Bensoussan 2020, MR 114:113809 (`bender2020_mr_finfet-fpga-mtol`)
- [S] Ultra96 (TSMC 16 nm, the same ZU3EG board family as Sobas), free-running ROs of 3–333 inverters
  (10 MHz–1 GHz), −50 to 125 °C, up to 1.27 V (Sec. 1.3, Table I). Power-law n 0.241–0.253 (Fig. 2, 107 °C,
  1.1 V); 10 % failure criterion; TTF Weibull β ≈ 3 (Fig. 4, early failures); R(t) = exp(−(t/1.4×10⁸ h)³)
  (Eq. 1, 117 °C/1.06 V). Ea = 0.49 eV and γ = 11.7 V⁻¹ in the TTF domain (Figs. 5–6); SHE α = 3.85×10⁻⁹.
  Table II: junction temperature 62.3 °C (10–30 MHz) vs 66.2 °C (1 GHz) vs 74.2 °C (3 GHz, extrapolated);
  TTF 96.0 % / 33.9 % / 3.7 % of 0 Hz. Fig. 3: 1 GHz TTF ≈ 75 % of low frequency (117 °C/1.06 V).
- [C] Drift-domain equivalents with n = 0.25: γ = 2.9 V⁻¹ (Sobas 2.96 — agreement), Ea = 0.12 eV (Sobas
  0.275 — ×2.3 lower).
- [C/J] Internal inconsistency: a 3.9 °C rise with Ea = 0.49 eV explains only TTF × 0.82, not × 0.339
  (Table II). The 1 GHz TTF reduction is larger than its own SHE temperature rise supports.
- Meaning: independent same-device confirmation of γ; lower Ea (questions the Arrhenius extrapolation
  below 65 °C, consistent with Sobas 2026 Sec. 5 in the opposite direction — see §10); for clock nets and
  high-toggle nets a SHE term could make dynamic stress *worse* than the 1/3 weight (finding 3). Not a
  parameter source (free-running, no static reference).

### 8. Bender, Bernstein, Boning 2023, IRPS (`bender2023_irps_finfet-variation-bti`)
- [S] Table I (p. P65.TX-4, read from image): Weibull β of RO TTF for 3/5/11/101 stages: 16 nm 2.8 / 3.55 /
  4.95 / 5.97; 28 nm 3.089 / 5.035 / 10.763 / 15.181; 45 nm 3.521 / 5.307 / 10.38 / 20.228. 16 nm single
  element β < 1 suggested; scenario 0.85 V/80 °C/30 MHz TTF ≈ 6×10⁹ h.
- [C] σ(ln TTF) = 1.2825/β; drift amplitude spread σ(ln a) = n·σ(ln TTF) ≈ 0.25×1.2825/β: **5.4 %
  (101-stage) to 11.5 % (3-stage)** at 16 nm.
- Meaning: population term for S14 (variance): a critical path of 5–15 stages has a per-path drift spread of
  roughly 7–10 % of the mean; the worst of many paths is a further +20–30 % (my estimate). The project's
  margins are mean-device values (paper Sec. "population"); this quantifies the 16 nm correction.

### 9. Bernstein 2025, Micromachines 16:1055 (`bernstein2025_micromachines_power-law-plotting`)
- [S] The fitted exponent is very sensitive to the baseline S0: a 2.5 % error in S0 gives m ≈ 8 instead of
  2.5 (Fig. 2). Proposed: plot S(t) vs t^(1/m), choose m that zeroes the x² term. 28 nm Xilinx RO at 140 °C:
  log-log fit n = 0.647 → TTF 2 y; linearised m = 2.733 (n = 0.366) → TTF 192 y (Sec. 5).
- [J] Sobas's baseline is the mean of the first 30 h (thesis Eq. 3.8) or the first day (2022 Eq. 4); his fits
  are direct non-linear power-law fits, which reduces but does not remove this sensitivity. The direction of
  the bias (apparent exponent too high early) matches the Sobas 2026 "slope change at 1000 h".
- Meaning: methodological; supports preferring the long-window exponents (Q5).

### 10. Bernstein 2026, Micromachines 17:903 (`bernstein2026_micromachines_bti-hidden-order`)
- [S] Re-analysis of the Bender 2020 16 nm ZU3EG MTOL data. Three adjacent, identical ROs under identical
  stress: m = 5.30 / 3.83 / 2.80 → **n = 0.19 / 0.26 / 0.36** (Fig. 2). n depends systematically on 1/T
  (Fig. 3). Incorporating measured n into Arrhenius (Eq. 6: n·ln TTF = Ea/kT + C) lowers Ea from 0.49 eV to
  **0.08 eV** (Sec. 3, 4.2).
- [C] Device-to-device n spread, anchored at 8000 h: n 0.36 vs 0.25 → ×1.40 at 20 y; 0.19 vs 0.25 → ×0.83.
- [J] Eq. 6's Ea is a drift-domain prefactor activation energy; 0.08 eV conflicts with Sobas's direct 16 nm
  temperature data (×10 between 25 °C and 100 °C at Vnom, thesis Fig. 4.26; Sobas 2026 finds the low-T drift
  *below* the HT Arrhenius line). Perspective paper, no new data ("No new data were created or analyzed").
- Meaning: (i) individual elements of one critical path can have very different exponents → tail of the path
  population (with §8); (ii) weak evidence for a lower Ea.

### 11. Bernstein 2026, MR 181:116147 (`bernstein2026_mr_nonconstant-n-bti`)
- [S] Baseline offset gives apparent slope n/(1 − (t0/t)ⁿ) (Eq. 21) → curvature without a second mechanism;
  n decreases with gate stress (GAA, FinFET; Figs. 2–3), m(V) = α(V − Von), α ≈ 0.1 V⁻¹ (Eq. 30); TTF-domain
  γ and Ea are γ/n and Ea/n (Eq. 36); use TTFⁿ (Eqs. 37–38); constant-n projections diverge at low voltage
  (Fig. 4).
- [S/J] Citation problem: the text attributes "Intel 4 GAA silicon devices" to Liao et al. [21], but [21] is
  "Detailed degradation analysis of N-FinFET under mixed AC stress". "No data was used for the research".
- [J] For the project: Sobas fits A(V,T) in the drift domain with a common b — exactly the "intrinsic"
  form of Eq. 38, so the γ/n coupling does not apply to the project's g. What does apply: (a) n may depend
  on V (decreasing with stress ⇒ larger n at 0.85–0.90 V than at 1.1–1.3 Vnom, where the γ fit is
  anchored) and on T (Sobas 2026, 115 °C); (b) the baseline curvature (Eq. 21).
- Meaning: Q5; widens the exponent band, does not change the direction already documented.

### 12. Drewes et al. 2024, ASPLOS "Pentimento" (`drewes2024_asplos_pentimento`) — key question 6
- [S] TDC measurement of Δps = T_PHL − T_PLH on routes of 1, 5, 10 ns. New ZCU102 (16 nm UltraScale+) at
  60 °C, 200 h burn-in then 200 h complement: |Δps| ±[1,2] ps (1 ns routes), ±[5,6] ps (5 ns), ±[10,11] ps
  (10 ns) (Sec. 5.1) — **≈0.1 % edge asymmetry after 200 h at 60 °C**, sign set by the held value.
  Recovery: routes burned with 1 return to the pre-burn state in **30–50 h**; routes burned with 0 recover
  "much slower (over 200 hours)" (Sec. 5.1). AWS F1 (UltraScale+, possibly ~4 years old): ±[0.5,1.5] ps on
  10 ns routes after 24 h (Sec. 5.2); AES key routes 6–10 ns at 100 MHz; full key recovery under threat
  model 1 on several boards (Sec. 6.2).
- [C] Cross-check with Sobas 2023 MR per-edge model (LP RO, DC0 fall, A* 32.1×10⁻⁶, 60 °C, 0.85 V, 200 h):
  +0.075 % degraded edge; with the opposite-edge improvement the edge difference is ≈0.1 % — **consistent
  with Pentimento's ±0.1 %**.
- [J] Independent 16 nm evidence that routing ages per edge asymmetrically (supports κ > 1 for routing and
  value-dependent stress), that recovery is value-dependent and slow for one polarity, and that BTI on
  UltraScale+ routing is measurable within hours. No delay-increase-in-percent statement beyond this.
- Meaning: validation of edge asymmetry and of the 16 nm routing amplitude; recovery credit for idle
  periods should be polarity-dependent (0-held nets keep their stress >200 h).

### 13. Chang et al. 2024, ICSICT (`chang2024_icsict_wafer-level-ro-finfet`)
- [S] HiSilicon "advanced" HKMG FinFET (node not stated), NAND + 100-inverter RO, 2 V, 125 °C (overstress).
  Static/dynamic frequency degradation **1.85×** (dynamic/static 0.54); n 0.23 static, 0.27 dynamic;
  voltage AF 6.14 vs 7.33; Ea 0.17 eV (static) vs 0.12 eV (dynamic); recovery after 1 ks: 28.3 % (static) vs
  11.4 % (dynamic) (Sec. III.B–C). Measurement delay 40.88 s → 0.092 s changes n 0.32 → 0.26 (Fig. 3).
- [J] Free-running GHz toggling with HCI contribution at overstress; RO-level (mean edge). Not comparable to
  a per-edge weight but brackets the free-running case from above (0.54).
- Meaning: S2 upper bracket for high-toggle nets; supports a non-constant n caused by measurement delay.

### 14. Kobayashi et al. 2023, IRPS (`kobayashi2023_irps_7nm-ultra-long-bti`)
- [S] 7 nm FinFET, 125 °C, 0.75 V nominal, static, 1.25×10⁷ s (≈3470 h): NBTI-RO −3.62 %, NBTI-R-RO
  +0.91 % (faster); ratio −0.25 matches simulation −0.24 (Table I); PBTI negligible. Exponent before 10⁵ s:
  0.29–0.35; after 10⁶ s: 0.23–0.25 (Fig. 10 legend); model fit n = 0.21 (Fig. 14). No saturation within
  3470 h.
- Meaning: same qualitative pattern as Sobas (higher early exponent, ~0.24–0.25 late) on FinFET at nominal V;
  supports b ≈ 0.24–0.25 for long extrapolation (thesis 0.251/0.240). Contradicts Sobas's PBTI > NBTI
  extraction (thesis p. 127, which Sobas himself questions).

### 15. Kishita, Kishida, Kobayashi 2025, IRPS (`kishita2025_irps_ultra-long-bti-distribution`)
- [S] 65 nm FDSOI (not FinFET), 840 ROs, 125 °C, 1.2 V nominal, >300 days. Long-term n ≈ 1/4 vs 1/5
  short-term for the same structure (Sec. IV); NBTI 1.2× PBTI; distribution broadens after ~10⁶ s,
  kurtosis −0.4 → −1.2 (Gaussian mixture; RTN; traps close to the gate) (Sec. V).
- Meaning: opposite exponent trend to Sobas/Kobayashi (long > short): the direction of short-term bias is
  technology dependent (the paper's statement l. 841 is right). Distribution broadening supports a
  population term growing with time.

### 16. Su et al. 2018, IRPS (`su2018_irps_intel-22ffl-reliability`)
- [S] Intel 22FFL: BTI lifetime FOM = 10 % Idsat loss at **110 °C, spec gate voltage, 50 % activity**, all
  devices >10 years (Fig. 5); PBTI low; BTI decreases with WF-tuned Vt (Fig. 6); self-heating models used
  for HCI; RO aging model matches silicon (Sec. IV).
- Meaning: industry qualification assumes 50 % activity, not DC → the project's static bound is more
  conservative than a vendor-style FOM; supports reporting the activity-aware number as the realistic case.
  Different vendor/node; not a parameter source.

### 17. Ramey et al. 2014, IRPS (`ramey2014_irps_bti-recovery-22nm`)
- [S] Intel 22 nm tri-gate PMOS NBTI recovery follows RF = [1 + B(t_rec/t_stress)^β]⁻¹ over 10 decades
  (Eq. 1; source of Sobas's RF form); recovery activation energy ≈1.6× degradation Ea (Sec. IV); recovery
  depends on stress time, not stress voltage (Figs. 4–5); recovery reduced under inversion bias (Fig. 8);
  **complete recovery after a bake; re-degradation identical to fresh** (Fig. 11).
- Meaning: recovery is real and temperature-accelerated → power-off/cold periods reduce field drift
  (project ignores this: conservative). Nets that keep a level during idle are not "recovering" (consistent
  with the project's S11 "idle returns to static bound").

### 18. Hsu et al. 2018, IIRW (`hsu2018_iirw_ro-lifetime-finfet`) — text layer broken; read from renders of
all 4 pages
- [S] 14 nm IBM/GF/Samsung PDK; maps FEOL/MOL/BEOL TDDB, EM, SIV lifetimes (Eqs. 1–5) of circuits to ROs by
  stage count (Eqs. 6–10); Table I (25 °C?, 0.8 V): 501-stage RO characteristic life FEOL TDDB 10 y, MOL 15 y,
  BEOL 20 y, EM 25 y, SIV 30 y; 2-4 decoder 85.2 / 1081.2 / 119.2 / 2040.7 / 577.8 y; 2-1 mux 108.7 / 3664.5 /
  120.3 / 2172.4 / 1201.6 y; FEOL TDDB dominant; matching error 3.5–4.4 % (Sec. IV). No BTI.
- Meaning: out of scope for the parametric method (hard failures); a limitation statement only. Sobas saw no
  TDDB in 8000–20,000 h (thesis p. 102; 2026 Sec. 3).

### 19. Babaei & Koch 2022, FPL (`babaei2022_fpl_clock-phase-shifting`)
- [S] Cascaded phase shifting on UltraScale+ (ZCU104): phase step tunable 11.16–22.32 ps with granularity
  0.004–0.22 ps; resolution 0.088 ps (Table III); one path rise 0.9061 ns vs fall 0.9133 ns (7.2 ps); 179
  identical paths: mean 0.7408 ns, σ 0.0389 ns, **Vivado reported 0.786 ns** (Fig. 7a, read from image).
  Table II: 16 nm (ZYNQ US+) inter-die 12 %, intra-die 9.9 % (from other works).
- [C] Vivado/measured mean = 1.06; intra-column σ/μ = 5.3 %; fresh edge asymmetry 0.8 %.
- Meaning: a sub-ps per-edge measurement method for UltraScale+ (validation instrument if a board ever
  becomes available — outside the owner's constraints now); Vivado-vs-silicon datum.

### 20. Babaei & Koch 2024, FCCM PhD forum (`babaei2024_fccm_manage`)
- [S] ManAge tool (CPS method) on XCZU9EG; rising/falling heat maps differ slightly; routing below/above the
  horizontal clock spine differ (Sec. IV). No numbers in the text; Fig. 4 heat maps not quantifiable.
- Meaning: irrelevant to parameters; related work only.

### 21. Iyer et al. 2024, ICFPT (`iyer2024_icfpt_versal-timing-margin`) — key question 6
- [S] Versal VCK190 (MP family, 0.8 V): worst droops 50–102 mV (Table III), average droop 28–72 mV,
  dynamic IR 14–29 mV; assumed guardband 2×3.4 % = 6.8 % = 55 mV (Sec. IV-C); **frequency headroom vs
  Vivado 18–31 %, voltage headroom 5–12 %** (Table IV); temperature rise ≤12 °C; "the estimated VF headroom
  cannot be completely exhausted as some guardband related to … aging effects … must be considered"
  (Sec. V-C).
- Meaning: guardband scale. Vivado's sign-off corner on a real device leaves 18–31 % frequency headroom; BTI
  ageing at 16 nm is 1–4 % (this review) — small against the vendor corner, comparable to a 50–100 mV droop
  (6–13 % of supply). Different device (7 nm Versal); qualitative support only.

---------------------------------------------------------------------------------------------------

## Part B — Number-by-number check of the project files

### B.1 `params/sobas2023_zynqusp_16nm.yaml`

| item | yaml | source check | verdict |
|---|---|---|---|
| part ZU3EG, Ultra96-V2 | p. 58 | p. 58 (l. 3597, 3632) | OK |
| technology TSMC 16 nm | p. 58 | p. 58 | OK |
| vnom 0.85 V | p. 138 | p. 138 (Eq. 4.2 text) | OK |
| 9 devices | p. 90 | p. 90 | OK |
| ageing hours | ~10,000 h, analysed 8000 h (pp. 89–90; p. 129) | p. 89, 90, 129 | OK |
| equation | Eq. 4.16 p. 156 | p. 156 | OK |
| units % and h | yes | reproduced a(V,T) rows and Fig. 4.26 level | OK |
| DC0: −21.3, 0.251, 0.275, 2.957 | Table 4.4 p. 157 | p. 157 | OK |
| DC1: −15.3, 0.240, 0.268, 3.156 | Table 4.4 | p. 157 | OK |
| a rows −5.9/−6.6/−64.0/−15.6; −117/−127/−182/−174 | Table 4.4 | p. 157 | OK |
| validity Tj 25–115 °C, V 0.85–1.105 V | p. 156 | p. 156 | OK, **but** add: the 100 °C/1.2 Vnom and 115 °C/1.15 Vnom data stop at ~2000 h (p. 101), and the 25 °C data have b = 0.86 (p. 103) |
| structure L1 B, L2 XB, static | p. 156 | p. 156 | OK |
| dynamic ≈3× lower (p. 156) | p. 156 | p. 156 (end of Sec. 4.4) | Page OK. **Context missing:** the statement is about edge-level LUT/routing degradations (Figs. 4.23, 4.25, α = 0.5, ≥65 °C); at RO-period level dynamic/DC0 is 0.65–0.97 (Fig. 3.15) |
| LUT/routing models Eq. 4.12 p. 150, Eqs. 4.13–4.15 p. 151, Table 4.3 p. 152 | | pp. 150, 151, 152 | OK |
| sobas2026 Tables 1–4 values | | Tables 1–4 | all OK |
| "13 LUTs in one slice" | | Sobas 2026 Sec. 2 says so; thesis pp. 61, 92 say 1–2 slices | source inconsistency, not a transcription error |
| slope_change_h 1000 (Sec. 4.3) | | Sec. 4.1–4.3 | OK |
| overestimation 50 / 210 % | | Sec. 4.1, 4.2 | OK (30 y) |
| Arrhenius 25 °C 200 % (Sec. 5) | | Sec. 5 | OK |
| max_drift_20000h 1.0 % | | Sec. 3, Sec. 6 | OK |
| note: Table 2 recomputed 0.37/0.74 | | [C] 0.37/0.74 | OK; the ±0.005 eV argument holds |
| lut_input_delays 104/91/69/62/31/14 ps, Table 3.3 p. 118, Eq. 3.12 pp. 115–116 | | p. 118, pp. 115–116 | Values OK. **Missing/misleading:** Table 3.3 is the regression on **Vivado Slow-Min** delays (regression 1), not on silicon; silicon values (Fig. 3.26 red, read ≈107/97/75/62/26/12 ps) agree within ~10 % for A1–A4 |
| missing | — | ESREF 2025 DC0 long/short-window models (Table 1) | **Add**: the project's envelope is DC0, and ESREF gives the DC0 long-window fit (A −0.097 as a fraction, γ 2.05, Ea 0.22, b 0.23) |
| missing | — | GPS not used after ~10,000 h (Sobas 2026 Sec. 3) | **Add** as a data-quality caveat on the 20,000 h fits |

### B.2 `params/path_mapping_factors.yaml`

| item | check | verdict |
|---|---|---|
| Sobas p. 134 quote | p. 134 | OK |
| Sobas p. 135 inverter/pass-gate statement | p. 135 | OK |
| "Sobas p. 143 reports larger improvements in routing than in LUTs" | p. 143 (≈1.5 % vs ≈0.1 %) | OK (note the thesis typo swapping the two words) |
| κ range used [1, 2], κ = 1.56 | Coutet only (28 nm, 1.10 V) | **Discrepancy for 16 nm:** Sobas's own data on the RO behind g give κ ≈ 2.4–3.0 at 100 °C/Vnom (§1.9, [C] from Figs. 4.1, 4.22 and MR 2023 Table 2). The yaml applies the 28 nm range to both nodes |
| sobas_max r = 0.4737 (1.8/3.8, p. 143) | p. 143 | OK (degraded-edge, static, maxima) |
| sobas_mean r = 0.5 (0.01/0.02, p. 151) | p. 151 | Page OK. **Caveat:** these are one-significant-digit means over all ROs and all stresses (Fig. 4.20, incl. dynamic and improvement points); rounding alone spans r ∈ [0.2, 1.0]. A better 16 nm value is Fig. 3.32 (p. 123): 0.009/0.017 = **0.53** (static, degraded edge, 100 °C/Vnom) |
| stott_ro 0.6667 via Sobas p. 52 | p. 52, refs [114] Stott 2010 and [126] Stott | OK as transcription; it is an RO-level (LP vs classic RO) ratio at 65 nm, not a routing-only ratio — the yaml says so |
| r range used [0.4737, 0.6667] | | For 16 nm the edge-level data cluster at 0.47–0.53; 0.67 has no 16 nm support |
| ro_routing_share_range [0, 1]; "Sobas separates LUT and routing delays … at 16 nm only (pp. 113–118)" | | OK; **but** Sobas Fig. 3.27 (p. 119) gives the routing share of the very ROs used for Table 4.4: L1 B 0.61, L2 XB 0.64. The 16 nm runs use f_RO = 0.45 (Coutet packing on xczu, analyze_aged.py docstring) instead |
| dynamic_over_static_16nm 0.333 (p. 156) | | Page OK; same context caveat as B.1 |
| vivado_sta_run3/run4 | not 16 nm literature | not checked (outside scope) |

### B.3 `docs/OFFICIAL_METHOD_MAP.md` and the places that use the numbers

| item | check | verdict |
|---|---|---|
| g = 1.234 % (ZU+ 16 nm, 0.90 V) | [C] DC0 frequency drift 1.219 % at 100 °C/0.90 V/20 y → delay 1/(1−0.01219)−1 = 1.234 % | Arithmetic OK. **Supply discrepancy:** 0.90 V is the VCCINT of the −3E speed grade (DS925 v1.30 Table 3). The target part xczu3eg-sbva484-**1-i** is −1I: VCCINT 0.85 V nominal, recommended max **0.876 V** (DS925 v1.30 Table 2 "Recommended Operating Conditions", txt l. 194). At 0.876 V: 1.136 % (frequency) → **1.149 % delay (−6.9 %)**. The paper's Table "margin" caption justifies 0.90 V by "Sobas's fitted range (0.85 V nominal, p. 138)" — inside the fitted range but outside the part's data sheet. Same 0.90 V in analyze_aged.py, analyze_power.py, scripts/run_simulations.py, README |
| κ = 1.56, r = 0.57 (0.47–0.67) | | see B.2 (16 nm κ; 16 nm r) |
| f_RO 0.45 (UltraScale+) "Coutet's chain packing … run 5" | | **Mismatch with the source of g:** g at 16 nm comes from Sobas L1 B/L2 XB ROs, whose routing share is 0.61–0.64 (Fig. 3.27). [C] With r = 0.57: ρ denominator 1 − 0.45·0.43 = 0.807 vs 1 − 0.625·0.43 = 0.731 → ρ and every 16 nm margin **×1.10** (×1.13 with r = 0.5) |
| dynamic weight 1/3 (16 nm), Sobas p. 156 | | page OK; applied in analyze_aged.py as `_binary(1/3)` for 0.05 < SP < 0.95, also to 28 nm (STUDY_PLAN l. 49) — see finding 3 |
| paper l. 124/1377: "the same extraction recovers the pin hierarchy and magnitude that Sobas measured on silicon (five pins, correlation 0.94)" | | **Imprecise:** the compared numbers (Table 3.3, used in analyze_resources.py l. 22) are Sobas's Vivado Slow-Min regression; silicon is shown only in Fig. 3.26 and agrees with it within ~10 % for A1–A4 (A5/A6 silicon lower). The correct statement is "matches Sobas's Vivado-based extraction, which Sobas showed to agree with silicon (Fig. 3.26)" |
| paper l. 731: "Both findings act in the conservative direction" | Sobas 2026 Sec. 4.1 | **Incomplete:** Sobas 2026 also reports that at 115 °C the measured slope exceeds the long model (temperature-dependent exponent) — a non-conservative direction at the hottest corner; and the 10–20 kh data lack GPS |
| paper l. 774/1072 "dynamic … ages about three times less (Sobas, p. 156)" | | correct for edge level; add that at RO-period level it is 0.65–0.97 and at SP 0.1/0.9 the edge-level factor is 0.45–0.8 |

---------------------------------------------------------------------------------------------------

## Part C — Answers to the key questions

### Q1. Does Sobas 2026 / ESREF 2025 (20,000 h) change the 16 nm 20-year drift, by how much, which direction?
[C] 100 °C, 20 y, RO frequency drift (%), K = 1:

| fit | 0.85 V | 0.876 V (−1I max) | 0.90 V (used) |
|---|---|---|---|
| thesis DC0 (Table 4.4, envelope used) | 1.05 | 1.14 | **1.22** |
| thesis DC1 | 0.97 | 1.06 | 1.14 |
| ESREF 2025 DC0, HT long (≤20 kh) | 0.95 | **1.00** | 1.05 |
| ESREF 2025 DC0, HT short (≤1 kh) | 1.59 | 1.69 | 1.79 |
| Sobas 2026 SP DC1, HT long | 0.85 | 0.90 | 0.94 |
| Sobas 2026 LP DC1, HT long | 0.54 | 0.55 | 0.57 |

- Direction: **downward**. Like-for-like (DC0, 0.90 V) the long-window fit is **−14 %** (1.05 vs 1.22); DC1
  −17 % (0.94 vs 1.14). Combined with the supply correction to 0.876 V: **1.22 → 1.00 % (−18 %)**.
  The short-window fits are +30–46 % above the thesis — the thesis (8 kh) sits between.
- At lower temperatures the long-window DC0 fit is *higher* than the thesis (55 °C/0.876 V: 0.39 vs 0.35 %)
  because its Ea is lower (0.22 vs 0.275 eV) — relevant to the S7 Tj rows.
- Caveats [S/J]: (a) above ~2500 h the high-temperature set is dominated by 65 °C (the two hottest boards
  died at ~2000–2500 h, two more before 10 kh); (b) at 115 °C the measured slope is steeper than the long
  model (Sobas 2026 Sec. 4.1), so at the 100–115 °C corner the reduction may be smaller; (c) no GPS after the
  ~10 kh gap; (d) the long-window LP exponent 0.20 is lower than Kobayashi's FinFET 0.23–0.25 late values.
- [J] Recommendation: keep the thesis DC0 value as the bound, state the long-window value (1.00–1.05 %) as
  the central estimate, and move the supply to 0.876 V for the −1I part (or justify 0.90 V explicitly as a
  −3E/over-voltage sensitivity).

### Q2. Dynamic vs static stress at 16 nm: what weight do the data support; frequency and duty?
- Edge level, per resource, relative to the same edge under static stress, ≥65 °C, 1 MHz–1.5 GHz
  (thesis Figs. 4.15, 4.23, 4.25; read ±0.05):

| static probability (duty α) | LUT | routing |
|---|---|---|
| α = 0.5 | 0.35–0.5 | 0.1–0.3 |
| α = 0.25/0.75 (favoured edge) | 0.3–1.5 (noisy) / 0.3–0.4 | 0.1–0.35 / 0–0.15 |
| α = 0.1/0.9 (favoured edge) | **0.7–0.8** | **0.45–0.5** |
| 100 Hz, α = 0.5 | 0.65–0.75 | 0.3–0.37 |

- Model: Sobas 2023 MR RF0/RF1 0.52/0.45 → weight [C] 0.42/0.37 at α = 0.5.
- [C] Path-mix weight at α = 0.5 for a path with routing share f = 0.7 and r = 0.5:
  (0.45·0.3 + 0.2·0.5·0.7)/(0.3 + 0.5·0.7) = **0.32** — this is what "≈3× lower" means for a path.
  At α = 0.1/0.9: (0.75·0.3 + 0.47·0.35)/0.65 = **0.60**.
- RO-period level (mean edge): 0.65–0.97 (Fig. 3.15) — not the right quantity once κ is applied.
- Frequency: flat 1 MHz–1.5 GHz at ≥65 °C; higher (×1.5–2) at 100 Hz; at 25 °C high frequency (600–1500 MHz)
  reaches ~1.0 of DC0 at RO level (HCI). Bender 2020: free-running 1 GHz ROs age faster (TTF −25 % to −66 %)
  via self-heating (inconsistent with its own ΔT, §7). Chang 2024 (other FinFET, overstress): free-running
  dynamic/static 0.54.
- [J] The binary model (weight 1 for SP ≤ 0.05 or ≥ 0.95, 1/3 otherwise) **under-weights nets with
  0.05 < SP ≤ 0.25 or ≥ 0.75** (data: 0.45–0.8 at α 0.1/0.9) and nets switching at ≤100 Hz. A duty-dependent
  weight w(α) interpolating 1 (α ≤ 0.05) → ~0.6 (α = 0.1) → ~0.33 (α = 0.5) is what the 16 nm data support;
  for clock nets (α = 0.5, GHz) 1/3 is supported at ≥65 °C, but self-heating (Bender) and HCI at low T could
  push it up. Applying the 16 nm factor to 28 nm (STUDY_PLAN l. 49) has no 28 nm support.

### Q3. r (routing/LUT): 0.2 vs 0.5 in Sobas 2024 — which applies?
- [S/C] 0.2 (Sobas 2024 Sec. 4.3, Fig. 16, Conclusion; thesis Figs. 3.27/3.31 → 0.24; thesis Fig. 3.30 read
  with the Sobas 2024 Fig. 16 delays → 0.14–0.16, stress not stated) is a
  **period-level** ratio: rise+fall averaged, all stresses mixed, and routing's larger opposite-edge
  improvement (1.5 % vs 0.1 %, p. 143) subtracts from its degradation. 0.5 (Sobas 2024 Sec. 5.3; thesis
  Fig. 3.32 → 0.53; p. 143 → 0.47) is the **degraded-edge** ratio under static stress.
- [J] The project multiplies g (RO mean) by κ (edge factor) and maps resources with ρ(r); r must therefore be
  the degraded-edge ratio: **r ≈ 0.5 (0.47–0.53) at 16 nm**. Use r ≈ 0.2 only if κ is set to 1 (period-level
  bookkeeping). The upper value 0.67 (Stott, 65 nm, RO level) has no 16 nm support.
- Additional 16 nm structure: routing relative ageing falls with segment delay (Eq. 4.5, A_t0 < 0) → long
  Vivado nets (0.2–0.5 ns) age somewhat less per ps than Sobas's short SP nets; LUT relative ageing rises
  toward fast pins (Table 4.1: A6 2.5× A1 relative). Both are second-order versus κ.

### Q4. Sobas Vivado-vs-silicon and LUT-pin delays vs our lutarc results
- Our xczu3eg −1I Slow-Max arcs (LUT6): A1 0.174–0.179, A2 0.147–0.150, A3 0.114–0.116, A4 0.098–0.100,
  A5 0.062–0.064, A6 0.038–0.040 ns (results/studies/20261024T122427Z_lutarc_lutarc/SUMMARY_lutarc.md).
- Sobas Table 3.3 (Vivado **Slow-Min** regression): 104 / 91 / 69 / 62 / 31 / 14 ps.
- [C] Ratio Sobas/ours: 0.59 / 0.61 / 0.60 / 0.63 / 0.49 / 0.36. The A1–A4 ratio (~0.6) equals Sobas's
  RO-level Slow-Min/Slow-Max ratio (0.62 at 3 ns from Fig. 3.5a equations) → **the two Vivado extractions
  agree once the corner is accounted for**; A5/A6 deviate (regression noise, "A6-O6" lumps the output).
  Stage increments: ours 27/33/16/36/24 ps, Sobas 13/22/7/31/17 ps — same alternation (inverters after
  stages 2 and 4).
- Silicon (Fig. 3.26, 25 °C, Vnom) ≈ Slow-Min within ~10 % for A1–A4 → silicon ≈ 0.6 × our Slow-Max arcs.
- Vivado vs silicon at RO level: Slow-Max = 1.544·T_m + 278.5 ps (×1.64 at 3 ns); τ_vivado = (fast max +
  slow max)/2 = 1.21× fresh silicon (p. 158); inter/intra variation over-stated ~10× (Table 3.1). Babaei
  2022: Vivado 0.786 ns vs measured mean 0.741 ns (×1.06) on ZCU104.
- [J] Our Slow-Max includes the T/V corner (Tj 100 °C, VCCINT min) as well as process; Sobas's silicon is at
  25 °C/Vnom, so the 1.6× is not "pessimism" alone. The paper should say "agrees with Sobas's Vivado-based
  extraction (Slow-Min), which agrees with his silicon" rather than "Sobas measured on silicon".

### Q5. Does Bernstein's non-constant n change the temperature/time extrapolation?
- Time: [C] anchored at 8000 h, Δn = +0.03/+0.06/+0.11 → ×1.10/×1.20/×1.40 at 20 y (anchored at the ~2000 h
  hot data: ×1.14/×1.31/×1.64). Evidence on n for 16 nm: 0.24–0.25 (thesis, 8 kh), 0.23–0.24 (20 kh long
  fits, LUT-dominated), 0.20 (LP long), 0.31 (MR 2023, 5 kh), 0.32–0.35 (≤1 kh); device-to-device 0.19–0.36
  (Bernstein 2026 on the same ZU3EG family). Kobayashi (7 nm FinFET) 0.23–0.25 late.
  [J] Bernstein's baseline argument (Eq. 21) predicts exactly the "steeper before 1000 h" pattern; with the
  30-h baseline of Sobas, the short-window exponents are biased high, so the long-window values are the
  better extrapolation basis — downward for the mean. Two upward risks remain: n rising with temperature
  (Sobas 2026 at 115 °C; Bernstein 2026 Fig. 3) and n rising at lower voltage (Bernstein MR Eq. 30), both
  pointing to the hot, near-nominal corner that the project evaluates. Net: ±10–20 % band on the mean,
  +40 % for an individual element at the top of the n distribution.
- Temperature: the project fits in the drift domain with constant b, which is Bernstein's "intrinsic" form
  (MR Eq. 38), so the γ/n, Ea/n coupling does not bias g. But the effective Ea is not unique: 0.275
  (thesis), 0.22–0.24 (20 kh long), 0.15 (LP long), 0.31 (LUT edge), 0.12 (Bender TTF ×n), 0.08 (Bernstein
  2026). For 100 °C the model is interpolation (65–115 °C) and the choice matters little; for S7's 55–85 °C
  rows a lower Ea raises the drift relative to the thesis (55 °C: +12 % with the 20 kh DC0 fit), while
  Sobas 2026 shows the measured 25 °C drift *below* the HT Arrhenius line (−67 %). [J] Report the S7 low-Tj
  rows as an interval spanning the two Ea's, not one number.

### Q6. What do Pentimento and Iyer imply for guardband size and recovery?
- Pentimento: on 16 nm UltraScale+ routing, 200 h at 60 °C give a ±0.1 % rise/fall asymmetry, sign set by the
  held value; consistent with the Sobas per-edge model ([C], §12). Recovery is polarity dependent (1-held:
  30–50 h; 0-held: >200 h). Implications: (i) routing does age per edge → κ > 1 applies to routing too;
  (ii) any recovery credit for idle/power-off must be polarity-aware; nets held at 0 keep most of their
  degradation for >200 h even after the stress is removed; (iii) the per-edge drift is measurable in-system
  within hours (a monitor option, outside the no-board constraint).
- Iyer: Vivado's sign-off on a real 7 nm device leaves 18–31 % frequency headroom; droops of 50–100 mV
  (6–13 % of 0.8 V) are the largest dynamic guardband consumer; the authors state that ageing must be kept
  in the guardband. Sobas: Vivado's τ_vivado leaves 21 % above fresh 25 °C silicon.
- [J] The 16 nm BTI margin (this review: 1.0–1.2 % RO-mean, ×κ 2.4–3.0 → 2.4–3.7 % worst edge for an
  all-static path, × ρ) is small against the vendor's corner but of the same order as a droop allowance.
  It must not be "paid" from the corner pessimism (the corner covers process/voltage/temperature, which still
  occur at end of life); it is a separate adder of ~1–4 % of the period at 16 nm, depending on activity.

---------------------------------------------------------------------------------------------------

## Part D — Ranked findings that change the project

1. **16 nm edge factor κ is 2.4–3.0, not 1.56.** [C] from Sobas thesis Fig. 4.22/4.1 (L1 B, 100 °C/Vnom:
   DC0 fall +1.35 % vs RO mean 0.475 %; DC1 rise +1.1 % vs 0.45 %) and independently from Sobas 2023 MR
   Table 2 per-edge model (κ 2.4 DC0, 3.0 DC1 at 5000 h). The project uses Coutet's 28 nm κ = 1.56 (range
   [1, 2]) on 16 nm as well. Effect: 16 nm static-bound margins ×1.5–1.9 (e.g., 1.2–1.6 % → ~1.9–3.1 % of the
   period, before the other corrections below). The 28 nm range is unaffected.
2. **The 16 nm drift g should be ~18 % lower and is evaluated at the wrong supply.** g uses 0.90 V (the −3E
   VCCINT); the target is −1I, max 0.876 V (DS925 v1.30 Tables 2–3): −6.9 %. The DC0 long-window fit (ESREF
   2025 Table 1) is −14 % at equal supply; combined 1.22 → 1.00 % (frequency). Caveat: the 115 °C slope and
   the missing GPS (finding 9). The yaml/paper cite only the DC1 2026 numbers; the DC0 ESREF fit is the
   like-for-like comparison for the envelope.
3. **Dynamic weight: 1/3 is right only near SP ≈ 0.5.** Sobas edge-level data (Figs. 4.15, 4.23, 4.25):
   LUT 0.45/routing 0.2 at α = 0.5 ([C] path weight 0.32), but 0.7–0.8/0.45–0.5 at α = 0.1/0.9 ([C] 0.60) and
   ×1.5–2 at 100 Hz. The binary threshold at SP 0.05 therefore under-weights the 0.05–0.25 and 0.75–0.95 nets.
   Use a duty-dependent w(α) for 16 nm; label the 28 nm use of 1/3 as unsupported.
4. **f_RO at 16 nm should be Sobas's 0.61–0.64, not 0.45.** The RO behind g (L1 B, L2 XB) has LUT share 0.39
   / 0.36 (thesis Fig. 3.27, p. 119). [C] ρ and all 16 nm path margins ×1.10 (r = 0.57) to ×1.13 (r = 0.5).
5. **r: use the degraded-edge value 0.5 (0.47–0.53) at 16 nm; the 0.2 of Sobas 2024 is period-level.**
   Explained by routing's larger opposite-edge improvement. The current 0.57 (0.47–0.67) is acceptable; drop
   0.67 for 16 nm, and add Fig. 3.32 (0.53) as the cleanest 16 nm source.
6. **"Sobas measured on silicon" (paper l. 124, 1377) is imprecise.** Table 3.3 = Vivado Slow-Min regression;
   our Slow-Max arcs are 1/0.6 of it for A1–A4 (the corner ratio), and silicon agrees with Slow-Min within
   ~10 % (Fig. 3.26). Reword; the agreement itself is good evidence.
7. **Per-pin LUT ageing is not proportional to arc delay.** Table 4.1: relative amplitude A6 2.5× A1;
   absolute A1/A6 = 3.0 vs our 4.5 → fast-pin arcs under-aged by ~1.5× in the uniform model. Second order
   (LUT arcs are 10–30 % of a path), but it is a 16 nm parameter the project can transcribe directly.
8. **Population term at 16 nm.** Bender 2023 Table I (β 2.8–6.0) → per-RO drift spread 5–11 % [C];
   Bernstein 2026: identical ROs n 0.19–0.36 → ×0.83–×1.40 at 20 y [C]. A worst-path statement needs a
   +20–40 % tail on the mean-device margin (my estimate), or an explicit "mean device" label.
9. **Data-quality caveats on the 20,000 h record** (Sobas 2026 Sec. 3: no GPS after the ~10 kh gap; hot boards
   died at ~2000–2500 h; 115 °C slope above the long model). Paper l. 731 says both findings are
   conservative — the 115 °C observation is not; add it.
10. **Thesis-internal inconsistencies to avoid quoting blindly:** p. 143 swapped "améliorations/
    dégradations"; Vivado threshold 21 % (p. 158) vs 26.4 % (p. 163); 25 °C exponent 0.86 "HCI" (p. 103) vs
    HCI negligible (p. 164); Sobas 2023 MR Table 2 τ_t0 values swapped (RO I1/LP, DC0); Sobas 2024 "R² = 0.04";
    Sobas 2022 "<0.1 %" vs 0.5 %; Bender 2020 Table II TTF vs ΔT; Bernstein 2026 MR ref. [21].
11. **Recovery credit must be polarity-dependent** (Pentimento 30–50 h vs >200 h; Ramey: complete recovery
    only with bake). The project's choice to ignore recovery remains conservative; do not add a symmetric
    recovery credit.
12. **Guardband context:** BTI at 16 nm (≈1–4 % of a static path's delay over 20 y) is small against Vivado's
    corner (1.21× fresh silicon; Iyer 18–31 % headroom) but comparable to droop allowances; present it as a
    separate adder, not as something the corner already covers.

---------------------------------------------------------------------------------------------------

## Part E — Sources unreadable, partly read, or missing

- All 21 assigned files are present in `sources/` and `sources/txt/`.
- `hsu2018_iirw_ro-lifetime-finfet`: text layer unusable (as stated in the brief); **all 4 pages rendered and
  read as images** — content above.
- Thesis tables/figures whose text layer is garbled were read from renders: Table 4.1 (p. 141), Figs. 3.3,
  3.5, 3.15, 3.26, 3.27, 3.30–3.32, 4.1, 4.8, 4.15, 4.22–4.25, 4.26. Figure readings carry the precision stated.
  Table 4.3 (p. 152) was used only as the text layer (polynomial coefficients for B, β); not needed here.
- Bender 2023 Table I read from the page render (values above).
- Not rendered (values taken from text only; figure-only numbers not used): Kobayashi 2023 Figs. 9–14,
  Kishita 2025 Figs. 5–14 (so the paper's "0.24–0.27 late" for Kishita could not be checked against the
  figures — the text says "approximately 1/4"), Chang 2024 Figs. 3–7, Pentimento Figs. 5–9, Iyer Figs. 6–10,
  Bernstein 2026 Figs. 1–4, Babaei 2024 Fig. 4 (heat maps, no readable scale values).
- Not in scope but referenced by INDEX for the same topic: `babaei2026_tches_hotspot-aging-ultrascale`
  (INDEX: "16 nm edge asymmetry 1.14–2.6×; recovery 0.7–40 %") — not reviewed here; it should be checked
  against finding 1.
