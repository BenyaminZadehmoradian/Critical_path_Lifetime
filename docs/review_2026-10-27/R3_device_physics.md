# R3 — Device physics review: BTI/HCI, static vs dynamic stress, recovery, statistics, RO-to-path mapping

Reviewer scope: 29 sources listed in the R3 assignment (full texts in `sources/txt/`, figures rendered where
numbers were needed). Checked against `params/path_mapping_factors.yaml`, `vivado/local_run/analyze_aged.py`
(WEIGHT_MODELS, `_binary`, `a_logic`, `path_ageing`) and `docs/STUDY_PLAN_2026-10-24.md` (S2, S3, S4 results).

Tags used throughout: **[S]** = the source states it (page/figure/equation given); **[C]** = I computed it from
source numbers or from project data; **[J]** = my judgement. Numbers read from plots are marked "read" with the
precision I could achieve; nothing below is taken from memory.

Repository was not modified except for this file. One read-only scratch computation (re-running
`analyze_aged.analyse()` on `vivado/local_run/results_run6` with extra weight curves injected at run time) was done
in the scratchpad; its results are in Section B and are labelled [C].

---------------------------------------------------------------------------------------------------------------

## A. Per-source sections

### A1. Reisinger et al., IIRW 2010, "The impact of recovery on BTI reliability assessments" (40 nm, Infineon)
- [S] Fig. 1 (p.12): three identical 40 nm ROs, same BTI stress ("50 % BTI duty factor"), different HCI.
  At Vstress = 1.6·Vdd, ≈4000 s ≈ 10 y of operation; a measurable HCI contribution appears only after >10⁴ s;
  "for combinational CMOS logic the device lifetime is limited by BTI only and HCI is negligible" (p.13).
- [S] Fig. 2: RO Δf "can be perfectly explained by considering exclusively the pMOS ΔVT"; mobility
  degradation "may apparently be neglected to first order" (p.13).
- [S] Fig. 4 / p.13: recoverable ΔVT does not saturate after 1 s stress; no permanent plateau even after
  t_rec > 10⁵ s at 175 °C; after 1 ks stress, >50 % recovers between 1 µs and 1 s measurement delay.
- [S] Fig. 7 (p.15): ΔVT(AC)/ΔVT(DC) vs duty factor, 100 kHz, 10 ks, 1 µs delay, three PNO oxides.
  Text: "a roughly flat part between 10 % and 90 % and a sharp increase above 90 %". Read (±0.03):
  duty 10 % → 0.15–0.30; 30 % → 0.27–0.40; 50 % → 0.25–0.43; 70 % → 0.31–0.48; 90 % → 0.38–0.52;
  ≈98 % → 0.42–0.60; 100 % → 1.
- [S] Fig. 8 / p.15: 50 % AC → ≈40 % of DC, curves parallel in time, ratio "does not change significantly
  with the stress voltage"; "NBTI degradation is reduced to 30–40 % compared to DC stress" for logic.
- [S] Conclusion (2): DC lifetime from 1 µs-delay measurements is 10–100× longer than from 1 s-delay ones
  (because of extrapolation slopes), but the measured ΔVT itself is always larger with the fast delay (Q&A A2).
- Meaning for the project: **parameter** for the dynamic weight (device-level AC/DC 0.25–0.43 at duty 0.5);
  **counter-argument** to WP224's 0.1 (below every curve in Fig. 7 for duty ≥ 10 %); **caveat** on the
  measured RO drift g: any readout delay in the RO data used for g removes recoverable ΔVT that a statically
  stressed path does not get back before its first transition (see finding F7).

### A2. Velamala, Sutaria, Sato, Cao, DAC 2012, "Physics matters: statistical aging prediction under T/D" (65 nm)
- [S] Eq. 2/4: ΔVth = φ·(A + log(1+Ct)); φ is the per-device random parameter, σ/μ(φ) = 26 %, A, C σ/μ < 1 % (p.140).
- [S] p.142–143: σ of ΔVth = 22 % of μ (device); inserted into an 11-stage RO the delay-shift σ/μ ≈ 5 % (Fig. 9).
- [S] Table I / p.142: in a statically stressed inverter chain only the rising edges of alternate inverters shift
  (asymmetric aging); RD (power law) model overestimates path ageing vs TD (log) model.
- [S] Fig. 12: s5378, 179 paths: power-law model overestimates path-delay shift by 50 % and predicts ≈5× more
  setup violations than the log model at 2×10⁶ s.
- Meaning: **statistics** (stochastic σ averages down along paths); **counter-argument/caveat** on time-law
  extrapolation (power law extrapolated from short data overestimates — conservative direction for our g).

### A3. Velamala et al., IRPS 2012, "Aging statistics based on T/D: silicon evidence…" (65 nm, 256 pMOS)
- [S] Fig. 5: power-law exponent n: μ = 0.162, σ/μ = 37 %; φ: σ/μ = 26 %.
- [S] Fig. 7: parameters extracted from <20 ks, extrapolated to 200 ks: t^n model overestimates the mean by 40 %
  and the variance by 260 %; log model matches.
- [S] Fig. 6b / Eq. 6: σ(φ) ∝ 1/√(WL), slope 0.12 µm⁻¹ (units as printed).
- Meaning: **caveat** (extrapolation of a power law over one decade of time overestimates by ~40 % in 65 nm SiON;
  our g extrapolates Coutet's data ≈15× in time — direction conservative, magnitude not transferable).

### A4. Velamala et al., CICC 2012, "Statistical aging under DVS: a logarithmic model approach" (65 nm)
- [S] Eq. 6–11, Table 1: constant-stress, cycle-to-cycle and long-term (upper-bound) log models; Eq. 11 valid for
  switching activity 0.1–0.9 (formula garbled in the text layer). Fig. 1b, 8, 9: voltage lowering → partial
  recovery, then degradation resumes and converges to the lower-voltage curve.
- Meaning: background for recovery under changing stress; no FPGA parameter.

### A5. Velamala et al., IRPS 2013, "Logarithmic modeling of BTI under dynamic circuit operation" (65 nm)
- [S] Eq. 11–12, Table II (A = 3.6, C = 0.08 s⁻¹, k = 20, E0 = 0.011): long-term upper bound for alternating stress
  with period Tclk and duty α.
- [S] Fig. 11 (p.CM.3.5): ΔVth (a.u., curve → 1 at α → 1) vs α for **Tclk = 1000 s**, V1 = 1.8 V, V2 = 0 V.
  Read (±0.02): α 0.03 → 0.30; 0.05 → 0.37; 0.10 → 0.44; 0.30 → 0.56; 0.50 → 0.64; 0.70 → 0.69; 0.90 → 0.76;
  0.95 → 0.83; 0.99 → 0.89. Text: "degradation rate changes rapidly when α ≈ 0 or 1, gradual for intermediate".
- [S] Fig. 9c/d: validated at α = 0.03 and 0.97.
- Meaning: **parameter for long-period alternation** (idle/active phases of 1000 s): the reduction is much smaller
  (0.64 at 50 %) than for fast toggling (0.35–0.43, A1/A9). Directly relevant to S3 mixed profiles (F5).

### A6. Velamala et al., IEEE TED 2013, "Compact modeling of statistical BTI under T/D" (65 nm)
- [S] Fig. 1 / p.3645–3646: repeated stress/recovery on one device: end-of-stress ΔVth normal; "degradation can be
  almost entirely recovered when the stress is removed" in this 65 nm technology.
- [S] Fig. 8: 200 ks ΔVth ≈ normal; read: mean ≈ 0.02 V, σ ≈ 0.004 V (σ/μ ≈ 20 %).
- [S] Fig. 9 + p.3650: **σ²/μ depends only on device size, not on stress time or voltage** → σ/μ ∝ 1/√μ.
- [S] Fig. 18: same α-dependence as A5. Table III constants are an image — not read.
- Meaning: **statistics**: relative spread falls as the mean shift grows; at end of life it is smallest.

### A7. Velamala, Sutaria, Ravi, Cao, TDMR 2013, "Failure analysis of asymmetric aging under NBTI"
- [S] Fig. 1 / p.341: static stress → delay accumulates on one edge (asymmetric); dynamic → both edges (symmetric).
- [S] Fig. 2 / p.341: critical instant is **the end of a standby (static) phase**, where ΔVth is at its maximum;
  "traditional model predicts degradation using average duty cycle" and misses this.
- [S] Eq. 8: Δtd/td = ΔVth/(Vdd − Vth) — relative gate-delay shift independent of load C to first order.
- [S] p.348: degradation decreases with stress frequency up to ≈1 MHz, then "relatively unchanged".
- [S] Fig. 9: path-delay shift vs activity for INV/NAND2/NOR2 chains: steep near α = 0 or 1, flat in between.
- Meaning: **validation of the static-bound logic** (idle = static, worst at end of idle); **support for kappa**
  concept (single-edge accumulation); **counter-argument** to SP-averaging when phases are long (F5).

### A8. Sutaria et al., DAC 2014, "BTI-induced aging under random stress waveforms" (45/65 nm)
- [S] Fig. 1: Vth from a random DVS waveform "significantly deviates" from the averaged pattern.
- [S] Fig. 11: under constant duty cycles the random-input model equals the long-term model (RD simulation, not
  data). Read at 2×10⁵ s: α = 0.9 → 0.85, 0.5 → 0.59, 0.1 → 0.37 (a.u.).
- [S] Fig. 13 (45 nm RO, VRING switched VDD ↔ 0 V, 5000 s phases): frequency degradation rises in active, falls
  in sleep; same stress time, different pattern → different total degradation.
- Note: "sleep" here is **power removed** (VRING = 0), not clock-stopped idle with VDD on.
- Meaning: **recovery evidence for power-off**, not for powered idle; average-duty models fail for random/slow
  patterns (supports F5). The brief's "measured random waveforms" is partly simulation (Fig. 11).

### A9. Sutaria et al., TDMR 2014, "Aging statistics based on T/D: compact modeling and silicon validation"
- [S] Fig. 3: 36 stress/recovery cycles on one 65 nm device: nearly complete recovery, "almost no permanent
  component". [S] p.612: t^n calibrated on the mean of <20 ks data overestimates ΔVth at 200 ks by 17 % (40 % in
  the per-device approach); variance by 260 %.
- [S] Eq. 9: σ(φ) = 0.12 µm⁻¹/√(WL). [S] Sec. V: 80 ROs (65 nm, 2.0 V, RT, 10 ks): circuit variance smaller than
  device variance (averaging); σ²/μ constant with stress time for device and circuit.
- Meaning: **statistics** (as A6); **extrapolation caveat** 17–40 % (as A3).

### A10. Sutaria et al., IRPS 2015, "Duty cycle shift under static/dynamic aging in 28 nm HK-MG"
- [S] Fig. 2–5: 28 nm HK-MG NBTI, PBTI, CHC calibrated; extracted CHC time exponent ≈0.345; "CHC mechanism has lower
  impact on digital circuits compared to BTI… equally impacts both edges".
- [S] **Fig. 6 (p.CA.7.4): ΔVth,ac/ΔVth,dc vs duty cycle, 28 nm NBTI and PBTI data (from Subirats, IRPS 2014,
  not in our source set; frequency/temperature of that data not stated in this paper).** Read (±0.02):
  NBTI: duty 0 % → 0.03; 2 % → 0.13; 5 % → 0.22; 10 % → 0.25; 25 % → 0.29; 50 % → 0.35; 75 % → 0.45;
  90 % → 0.52; 95 % → 0.65; 99 % → 0.73; 100 % → 0.94–0.98.
  PBTI (x-axis is the same "duty", PBTI stressed during the complement): at x = 0 → 0.68; 4 % → 0.51; 12 % → 0.36;
  25 % → 0.32; 50 % → 0.24; 75 % → 0.20; 90 % → 0.17; 100 % → 0.02–0.05. Whether PBTI is normalised to its own DC
  or to NBTI DC is not stated; the PBTI value at x = 0 (0.68) suggests a common normalisation [J].
- [S] Fig. 7–11: static input → monotonic duty-cycle shift; dynamic → convergence to 50 %; long static phases
  (η = 0.1) give larger shift.
- Meaning: **the only 28 nm measured AC/DC-vs-duty curve in the set → primary parameter for the weight function**
  (Section B). Also relevant to clock-tree study S10 (gated clocks → duty shift).

### A11. Sutaria et al., TDMR 2015, "Accelerated aging in analog and digital circuits with feedback"
- [S] The "feedback" is a **closed control loop** (diode-connected bias → "bias runaway", Fig. 9–12; DVS loop
  raising VDD when delay grows, Fig. 17–19), not the RO's own oscillation feedback. 33-stage RO is only a case
  study of DVS. [S] Fig. 19: at low VDD a given ΔVth produces a larger frequency undershoot.
- [S] Eq. 3, Fig. 3–5 (28 nm): PBTI+CHC coupled n ≈ 0.25; intrinsic CHC n ≈ 0.35; loop gain for BTI always < 1.
- Meaning: the brief's description "(RO feedback accelerates ageing)" is **not what the paper says** (F11).
  Irrelevant to open-loop fixed-VCCINT FPGA operation; relevant only if a design uses AVS (not in the project).
  Supports S9: lower-voltage grades are more delay-sensitive per mV of ΔVth.

### A12. Sutaria et al. (Intel), IRPS 2020, "Novel re-configurable circuits for aging characterization" (22FFL FinFET)
- [S] Fig. 4: FO02 RO frequency shift tracks the slow pMOS although nMOS degrades more; with FO09 the RO shift is
  ≈ the average of p and n degradation. [S] Fig. 6: Pdeg time exponent ≈0.18 (NBTI signature); PBTI low in
  this technology; HCI raises n.
- Meaning: **RO frequency is a load-dependent weighted average of p and n ageing** → systematic RO-to-path
  mapping uncertainty when path elements have different loads/fanout than RO stages (F8).

### A13. Mahapatra, Huard, Kerber, Reddy, Kalpat, Haggag, IRPS 2014, "Universality of NBTI"
- [S] Fig. 1, 3, 6: n ≈ 1/6 for ΔNIT, DC and AC, devices and circuits. Fig. 7: field acceleration Γ ≈ 4 (higher
  for RMG HKMG). Fig. 8: Ea ≈ 0.6 eV (lifetime). Fig. 10: **frequency independence DC…10¹⁰ Hz** (devices and RO).
- [S] Fig. 9 (normalised to 50 % AC): read: 10 % → 0.5–0.7; 30 % → ≈0.8; 70 % → 1.05–1.1; 90 % → 1.2–1.5;
  DC → 1.3–3.0 ("scatter near DC due to fast hole trapping… depends on process and measurement speed").
  [C] Hence AC(50 %)/DC ∈ [0.33, 0.77] across the published sets.
- [S] p.3B.1.5: "RO frequency degradation is ~¼ of transistor drive shift for both static and dynamic stress";
  Fig. 15b: circuit vs RO degradation ≈1:1 for conventional paths, up to ≈3× for half-cycle paths.
- [S] Sec. III, Fig. 11–13: ΔVT distribution ≈ normal to first order, tails defect-centric (Gamma); variance ∝
  mean; BTI variance identical across three nodes once normalised; no correlation of time-0 and BTI variability.
- [S] Fig. 17: C432 ISCAS85: universal gate-activity dependence (steep near 0 and 1).
- Meaning: **parameter band** for the weight; **validation** that a conventional path tracks an RO ~1:1;
  **warning** for paths using both clock edges; **statistics** (σ ∝ √mean).

### A14. Sangani et al., IRPS 2023, "Role of mobility degradation in BTI-induced RO aging, 28 nm bulk"
- [S] Fig. 6 (51-stage RO, 25 °C, overvoltage 1.4–2.2 V, eMSM). Read at the last point (≈3000 s), ±10 %:
  static: 1.4 V ≈1.4 %, 1.5 V ≈2.2 %, 1.6 V ≈3.3 %, 1.8 V ≈6.3 %; dynamic: 1.4 V ≈1.5 %, 1.5 V ≈2.4 %,
  1.6 V ≈3.7 %, 1.8 V ≈7.5 %. **[C] RO-level dynamic/static ≈ 1.05–1.2.**
- [S] Fig. 9 / Conclusions: a ΔVth-only table model under-predicts the static RO shift; adding NBTI mobility
  degradation (mulu0) reproduces it. PDK models are pessimistic for dynamic stress (no recovery in the PDK model).
- Meaning: **validation of using a measured RO (which contains mobility effects) rather than a ΔVth model**;
  RO-level dynamic ≈ static at 28 nm, room temperature, high V (HCI contributes in dynamic) — see Section B.2.

### A15. Sangani et al., TDMR 2023, "Modeling analysis of BTI-driven degradation of a 28 nm RO"
- [S] p.348: 51-stage RO, f0 ≈ 2 GHz, 1.4–2.4 V, 60 ms–3000 s, 25 °C, ≤100 µs measurement delay.
- [S] Fig. 10, read at ≈3000 s: static 1.4 V 1.5 %, 1.6 V 3.4 %, 1.8 V 6.8 %, 2.0 V 12.5 %; dynamic 1.7 %, 3.9 %,
  7.8 %, 14.5 %. [C] dynamic/static ≈ 1.1–1.15.
- [S] Fig. 11: measured β_acc (time slope) 0.12–0.155 static, 0.12–0.15 dynamic.
- [S] p.352: in static mode 25 nFETs + 26 pFETs of the 51 stages are stressed (half the transistors).
- [S] Fig. 18 / p.354: pseudo-Monte-Carlo with measured Δdelvto/Δmulu0 spreads: "the RO relative frequency
  shift does not exhibit a significant variability" (averaging over many devices; Δf/f0 suppresses time-0 spread).
- Meaning: as A14; **statistics** (RO-level spread small); the "half the transistors in static mode" fact is the
  key to converting RO-level ratios into element weights (Section B.2).

### A16. Diaz-Fortuny et al., IRPS 2023, "Improving the tamper-aware odometer…" (28 nm planar, 16 nm FinFET)
- [S] Fig. 3 (28 nm, 1.4–2.4 V, ≤3000 s, 100 µs readout): static and dynamic maps show "similar degradation
  levels"; centre of the map: less for dynamic; ≥2.1 V, >100 s: ≈10 % more for dynamic (HCD).
- [S] p.4B.3-1: HCD "only occurs during ~1–2 % of the waveform cycle".
- [S] Fig. 11 (16 nm FinFET, 6 RO flavours), read: S1.6 ≈ 0.7–1.1 %, D1.6 ≈ 0.8–1.2 %; S1.8 ≈ 1.7–2.7 %,
  D1.8 INV ≈ 3.8–4.2 %, NAND ≈ 2.3–2.5 %; S2.2 ≈ 9–12 %, D2.2 INV 27–35 %.
- [S] Fig. 12: 16 nm static n ≈ 0.13 (INV) / 0.15 (NAND); dynamic, after ≈10 s, HCD-dominated n ≈ 0.33 (INV),
  0.25 (NAND, cascode reduces VDS).
- Meaning: **at 16 nm FinFET dynamic stress can exceed static** at overvoltage because of HCD with a larger time
  exponent; at 1.6 V dynamic ≈ static. No data at nominal voltage/100 °C → **open risk for UltraScale+** (F9).

### A17. Diaz-Fortuny et al., Micromachines 2024, "In-depth study of RO reliability… annealing" (28 nm)
- Text layer is duplicated/interleaved (two copies overlap); readable with effort; annealing-map figures not rendered.
- [S] Sec. 3–4.2: regular-RO "similar degradation levels for both static and dynamic operation, which indicates that
  BTI is also dominant in the latter"; after 3000 s at 2.4 V dynamic, ≈40 % Δf at start of recovery; 100 s at
  nominal voltage and RT "cannot fully recover".
- [S] Sec. 4.4: for 1.2 V pre-stress, ">45 %" anneals at 25 °C; ≥150 °C anneals ≈100 %; at higher pre-stress
  voltages less recovery at low T; HCD-dominated (True-HCD) monitors anneal ≤30 % even at high T.
- Meaning: **recovery evidence for unbiased (power-off) periods**: substantial for BTI, small for HCD (F6).

### A18. Kerber, Nigam, Paliwoda, Guarin, TDMR 2020, "Reliability characterization of RO circuits" (14 nm FinFET)
- [S] Fig. 9: time-zero RO frequency σ/μ = 3.3 % (101 stages, N = 70); measurement σ ≈ 0.02 %.
- [S] Fig. 11: sense (readout) duration changes the extracted time slope, **especially for static stress
  because of strong NBTI recovery**.
- [S] Fig. 12 / p.235: RO frequency 100 MHz–4 GHz has negligible impact (BTI-dominated); **static stress gives
  ≈1.5–2× higher RO degradation than dynamic, with ≈10 % lower time slope**; difference consistent with recovery
  and effective stress time ½ in dynamic.
- [S] Fig. 14–15: package-level dynamic RO data to 4×10⁶ s at 125 °C; RO degradation Arrhenius with Ea = 0.17 eV
  (0–125 °C, low stress voltage); HCI only at high voltage and low temperature; HCI ∝ (switching activity)^0.45
  (13 vs 479 stages ≈5×); nFET HCI dominates; DC-to-AC HCI scale factor ≈10⁴ for thin-oxide devices.
- Meaning: **RO-level dynamic/static = 0.5–0.67 at elevated temperature** (closest to our 100 °C use case);
  readout-delay caveat for static RO data (F7); HCI likely minor at nominal V and high T for thin-oxide core logic.

### A19. Wang, Tang, Jain, Jiao, Kim, TVLSI 2015, "Dependence of BTI and HCI frequency degradation on interconnect length" (65 nm)
- [S] Fig. 7–9: BTI-induced RO degradation **decreases monotonically with wire length** (0→1000 µm): slower
  transitions shorten the effective full-stress time (t_L/τ down 9.6 %); HCI peaks at ≈500 µm.
- [S] Eq. 1–5, Fig. 15: sensitivity factor α = Req(Cw+CL)/[Req(Cw+CL)+Rw(Cw/2+CL)]: the wire RC delay does not
  age; a 30 % Vt shift gives 12 % frequency shift with 1000 µm/stage vs 15 % with none.
- [S] Fig. 8b: crossover time HCI>BTI drops by almost three orders of magnitude from 0 to 1000 µm (2.4 V,
  300 MHz, 85 °C).
- Meaning: **physical basis for r < 1** (routing ages less relative to its delay because part of it is passive RC)
  and for r depending on wire length/load; for dynamic routing nets HCI grows with load (relevant to 16 nm).

### A20. Sengupta & Sapatnekar, ASP-DAC 2014, "Predicting circuit aging using ring oscillators"
- [S] Eq. 8, 13: degradation ratio D = k_CUT/k_ROSC is constant in time and independent of T and Vdd when CUT and
  RO share f(t); D from presilicon STA with per-gate sensitivities; RO characterised at SP = 0.5, CUT at a
  pessimistic SP = 0.95 for both NBTI and PBTI at every gate ("any input–output path goes through either the
  pMOS or the nMOS"). Table I: D = 1.51–12.78 (absolute delay ratio, grows with logic depth).
- Meaning: **validation of the structure of our mapping** (one constant RO-to-path factor per path, worst-case
  stress assumption). Differences: we use a static RO and relative delays; they use a dynamic RO and absolute
  delay sensitivities — both legitimate. Their pessimistic SP choice (0.95 = "static") mirrors our threshold.

### A21. Sengupta & Sapatnekar, TCAD 2017, "Estimating circuit aging due to BTI and HCI using ROSC sensors"
- [S] Eq. 1: ΔVth ∝ ξ·f(t) with stress probability α = 1 − s (pMOS) or s (nMOS); BTI frequency-independent >1 Hz.
- [S] Eq. 20, Theorem 2: separate BTI and HCI degradation ratios; ξ_B independent of Vdd, T; ξ_H nearly so.
- [S] Sec. V: realistic workloads (bimodal SPs at 0.1/0.9) vs worst case SPAF = 1 → speed wastage of 8.78 % on
  average (45 nm PTM simulation, 125 °C, 10 y).
- Meaning: **independent quantification that a worst-case (static) assumption is pessimistic**, of the same order
  as our activity-removed shares; HCI needs its own ratio (we have none) (F9).

### A22. Krishnan et al. (TI), IEDM 2010, "Product drift from NBTI: guardbanding, circuit and statistical effects" (65 nm product)
- [S] Fig. 1–2: **ROs under static stress (half the transistors DC) and dynamic stress (all transistors AC)
  degrade identically** over a range of voltages: static ½·½ DC = ¼; AC ≈ ½·DC (citing Chen 2002) on all → ¼.
- [S] Fig. 3–4: static stress degrades only one edge (tpHH or tpLL); the transistor-to-path multiplier spans 0–1
  depending on the stress bit pattern, vs ≈½ for an RO.
- [S] Fig. 5–8: half-cycle path: 1 % transistor drift → 3.2 % circuit drift; conventional path ≈1:1 with RO.
- [S] Fig. 9–10: beta-ratio dependence (weak-pMOS circuits degrade more). Fig. 14–15: σ of ln(ΔF/F) decreases
  monotonically with stress time (heteroskedasticity) for product and transistor. Fig. 11–13: re-ordering of
  critical paths makes drift distributions non-normal.
- Meaning: **validation of kappa in [1, 2] for conventional paths** and of the "RO ≈ conventional path" premise;
  **explicit derivation that RO-level dynamic/static ≈ 2 × device-level AC/DC** (Section B.2); statistics.

### A23. Cao et al., TCAD 2014, "Cross-layer modeling and simulation of circuit reliability"
- [S] Review of the ASU models: long-term model frequency-independent when Tclk < 0.01 s (p.13);
  α-dependence Fig. 13 (as A5); asymmetric aging at end of standby (Sec. IV-C); "degradation of carrier mobility
  under NBTI… negligible in digital design" (p.10) — contradicted at 28 nm by Sangani 2023 (A14).
- Meaning: background; no new number.

### A24. Lu & Jenkins (IBM), IRPS 2013, "A built-in BTI monitor for long-term data collection" (45 nm SOI, z196)
- [S] Fig. 10–11, read: AC-mode inverter RO degradation 1.35 % after 500 days (system 1, ≈50 °C) vs 0.65 % after
  ≈460 days (system 2, ≈13 °C cooler and ≈80 mV lower VDD). Naive power-law fit n = 0.42; with unknown
  time-zero t0 the fit gives n = 0.174 (Eq. 3). Ratio method noise σ/μ = 0.015 %.
- [C] Extrapolating system 1 with n = 0.174 to 20 y (×14.6 in time): ≈1.35 %·14.6^0.174 ≈ 2.2 % (different node,
  AC stress, ≈50 °C; order-of-magnitude sanity check only).
- Meaning: **field evidence** that in-use RO drift is of the same order as our g; demonstrates the
  burn-in/time-zero problem when fitting exponents; factor ≈2 spread between systems from V and T alone.

### A25. Sato, Monden, Miyake, Kajihara, PRDC 2014, "Reduction of NBTI-induced degradation on ROs in FPGA" (Cyclone IV, 60 nm)
- [S] Fig. 3–5, 7–10: LUT = SRAM cells + pass-transistor/transfer-gate selector tree driven by the LUT inputs;
  which selector pMOS/nMOS are stressed depends on the **static values of all LUT inputs, including off-path
  ones**, and on which pin carries the signal.
- [S] Table II: 7 RO variants, 85 °C 8 h/day, power off 16 h/day: degradation 0.156–0.236 % (51 % spread);
  "degradation recovers somewhat but not all during the powered-off times" (p.5).
- [S] Eq. 1 (regression): base 0.155 % + 0.064 (oscillation pin held 0 in sleep) + 0.018 (pin D vs A) + 0.003 per
  degrading P-selector + 0.011 per degrading N-selector.
- Meaning: **FPGA-specific counter-argument to "a cell is stressed like its output net"** (analyze_aged.py
  path_ageing, cell branch): LUT ageing depends on the input-pin values and pin position (F4); recovery during
  power-off is partial.

### A26. Alencar et al., SBCCI 2026, "Burn-in thermal control… slack-sensor fidelity" (Artix-7)
- [S] Tables II–III: same Artix-7, 80 °C oven, 1.3 V, 23.08 h; die 107.7 °C (bang-bang) vs 117.0 °C (PID);
  Ea = 0.7 eV assumed (not measured) → AF ratio 1.65×; T and V explain 92 % / 59 % of slack variance; residual
  σ 0.90 / 0.73 counts (19.85 ps/count); late-window residual slopes −6.5 and −5.3 milli-count/h, CIs overlap;
  "not sufficient to… separate a distinct permanent-aging trajectory".
- Meaning: **no usable ageing number**; shows that reversible T/V effects dominate a one-day Artix-7 measurement
  and that delivered die temperature can differ ~9 °C from the target — relevant if anyone proposes a quick
  bench validation.

### A27. Nogueira et al., SBCCI 2025, "Auto-tuning aging sensor validated under burn-in…" (Artix-7)
- [S] Table I: 50-inverter LUT chain, slack at 85 °C/1.00 V: 1518 ps (week 0) → 1355 ps (after 1 week at 115 °C,
  +30 % VDD) → 1113 ps (after a further week at 125 °C, +40 % VDD). At 0.95 V corners the losses are larger
  (744→357 ps; 704→234 ps) than at 1.05 V (1975→1681; 2233→1887 ps).
- Not stated in the text: the clock period / path delay, the logic state of the chain during burn-in (static or
  toggling). [J] Therefore the relative drift cannot be computed; it cannot calibrate g.
- Meaning: **candidate Artix-7 validation datum, insufficiently documented**; qualitatively confirms that the
  same ageing costs more delay at lower VDD (supports S9 direction).

### A28. Miyake, Sato, Kajihara, PRDC 2019, "On-chip delay measurement for in-field test of FPGAs" (Cyclone IV)
- Text layer uses a shifted font encoding; I decoded it by a constant +29 character shift; some digits are lost.
- [S] Method paper (PLL phase-shift BIST, temperature correction): delay temperature coefficient 7.34 ps/°C on a
  path of ≈8.8 ns at 70 °C (leading digit partly lost); "usually 3–5 percent delay degradation is taken into a
  design margin [23, 24]" (secondary citation). No ageing data.
- Meaning: irrelevant for parameters; the 3–5 % guardband statement is second-hand and should not be cited as
  evidence.

### A29. JEDEC JEP122H (2016), Sections 5.2 (HCI), 5.3 (NBTI), Table 6-1
- [S] 5.2.1: HCI "only occurs during the device turn-on and turn-off periods… typically 1–2 % of the overall cycle
  time"; DC→AC conversion "can be large"; transistor-to-circuit extrapolation "uncertain". Eq. 5.2.1–5.2.4:
  p = A·tⁿ, Eyring TTF with Isub^−N (N = 2–4), Eaa −0.2…+0.4 eV (n-ch).
- [S] 5.3.1: "AC-level NBTI is less than… DC… A general relation between DC and AC NBTI is not established yet. It
  is expected to be frequency independent, but duty cycle dependent." NBTI "sensitive to stand-by conditions".
- [S] 5.3.2: p = A0·exp(Eaa/kT)·V_G^γ·tⁿ or ·exp(βV_G)·tⁿ; Eaa −0.01…+0.15 eV, γ = 3–4, n = 0.15–0.25.
  Table 6-1: NBTI Eaa −0.02 eV (voltage power 3–4) or 0.55 eV (time power 1/6). No PBTI section.
- Meaning: **standard confirms the qualitative structure** (duty-dependent, frequency-independent, standby =
  worst) but gives **no AC/DC number** → the weight must come from the measured literature above.

---------------------------------------------------------------------------------------------------------------

## B. Weight function and mapping: what the evidence supports

### B.1 What the project does now [S, from code]
- `analyze_aged.py`: per element e, ageing = a_e·w(v)·d_e with a_L = κ·g/(1 − f_RO(1 − r)), a_R = r·a_L,
  κ = 1.56, r = 0.57, f_RO 0.30 (7s) / 0.45 (US+). v = static probability (SP) of the net; for a cell, the SP of its
  output net. No SAIF value → w = 1.
- Five weight models: static (1), wp224 (1 if v ≤ 0.05 or ≥ 0.95, else 0.1), sobas (same threshold, else 1/3),
  naouss_worst and naouss_mean (65 nm Cyclone III duty law, continuous).
- S2 result (run 6, xc7a35t, % of period): static 4.15/4.14/4.82; wp224 1.17/2.76/0.48; sobas 1.86/3.12/1.61;
  naouss_worst 2.69/3.03/1.73; naouss_mean 3.79/3.84/4.25 (aes/picorv32/sha256).

### B.2 The relation between duty / SP / toggle rate and BTI shift — what is measured

1. **Toggle frequency does not matter for BTI** above ~Hz–kHz: Mahapatra Fig. 10 (DC…10¹⁰ Hz), Kerber Fig. 12
   (100 MHz–4 GHz), Cao 2014 (Tclk < 0.01 s), Sengupta 2017 (>1 Hz), JEP122H 5.3.1. Velamala TDMR 2013 reports a
   decrease up to ≈1 MHz then flat. **SP (time fraction at 0/1) is the right variable for BTI** [S]; toggle rate
   matters only for HCI (Kerber: ∝ activity^0.45; JEP122H: 1–2 % of the cycle) [S].
2. **Device-level AC/DC ratio r(d) vs stress duty d** (fraction of time the transistor is stressed):
   | d | Sutaria 2015 Fig.6, 28 nm HKMG NBTI | Reisinger Fig.7, 40 nm PNO (range of 3 oxides) | Velamala 2013 Fig.11, 65 nm, Tclk = 1000 s | Mahapatra Fig.9 (derived) |
   |---|---|---|---|---|
   | 0.50 | 0.35 | 0.25–0.43 | 0.64 | 0.33–0.77 |
   | 0.75 | 0.45 | ≈0.31–0.48 (70 %) | ≈0.70 | — |
   | 0.90 | 0.52 | 0.38–0.52 | 0.76 | — |
   | 0.95 | 0.65 | ≈0.42–0.60 (98 %) | 0.83 | — |
   | 0.99 | 0.73 | — | 0.89 | — |
   | 1.00 | 0.94–0.98 (≈1) | 1 | 1 | 1 |
   All curves: flat between ≈10 % and ≈90 %, steep within a few % of DC [S]. Velamala's curve is for a 1000 s
   period, i.e. long stress/recovery phases, and lies systematically above the fast-toggling curves [S/J].
3. **RO-level dynamic/static ratio ρ_RO** (frequency shift of an oscillating RO vs a held RO, same V, T, time):
   Kerber 14 nm, elevated T: 0.5–0.67 (static 1.5–2× dynamic); Krishnan 65 nm: ≈1; Sangani 28 nm, 25 °C: 1.1–1.15;
   Diaz-Fortuny 28 nm: "similar"; 16 nm FinFET at 1.6 V: ≈1 (more at higher V, HCD) [S, read].
4. **Converting RO-level ratios to element weights** [C/J]. A held RO stresses only half the transistors (Sangani
   TDMR p.352; Krishnan Fig. 2) and degrades one edge per stage; κ = (worst edge)/(mean edge) for the held RO.
   An oscillating RO stresses all transistors at duty ≈0.5 and degrades both edges ≈ equally. Hence, for an
   element whose worst-edge static ageing is κ·g (the project's a_L), the dynamic worst-edge ageing is ρ_RO·g, so
   **w = ρ_RO/κ**, which for a pure single-edge RO (κ = 2) equals the device-level r(0.5) (Krishnan's ¼ = ½·½
   argument). Numbers: Kerber ρ 0.5–0.67 → w 0.32–0.43 (κ = 1.56) or 0.25–0.33 (κ = 2); Krishnan/Diaz-Fortuny ρ ≈ 1
   → w ≈ 0.5–0.64; Sangani ρ 1.1 (25 °C, includes HCI) → w ≈ 0.55–0.7.
   **Consequence for "sobas" (1/3):** if Sobas p.156's "about three times lower" is an RO-frequency ratio (I could
   not verify — Sobas is outside my scope), the element weight implied is (1/3)/1.56 ≈ 0.21, not 1/3; if it is a
   per-transistor or per-edge ratio, 1/3 is correct. This must be checked in Sobas before the paper cites it as a
   weight (F3).
5. **Where WP224 sits** [C]: w = 0.1 is below every device-level value (min 0.15 at d = 10 % in Reisinger, 0.25 at
   50 % in any 28–40 nm data) and below every RO-derived value. It is the least supported model and it is
   **non-conservative** (it under-ages dynamic elements).

### B.3 Candidate weight function (concrete)

    w(v) = f( max(v, 1 − v) ),   v = static probability of the net that drives the element's transistors
    f: piecewise linear through (0.50, 0.35), (0.75, 0.45), (0.90, 0.52), (0.95, 0.65), (0.99, 0.73), (1.00, 1.00)

- Source: Sutaria et al., IRPS 2015, Fig. 6 (28 nm HK-MG NBTI AC/DC vs duty, data of Subirats 2014). The
  max(v, 1−v) takes the worse of the pMOS (stressed when the input is 0) and nMOS (stressed when 1) duty, which
  is the transistor that sets the worst edge in STA (Sengupta 2014 p.432 uses the same "either pMOS or nMOS" logic).
  Using the NBTI curve for both is conservative at 28 nm because the PBTI curve in the same figure is lower [S/J].
- Validity: 28 nm HK-MG planar (matches Artix-7's node class; foundry/conditions of the underlying data not stated);
  fast toggling (period ≪ 1000 s); BTI only. **Not validated for 16 nm FinFET** (no duty-curve in the set) — for
  UltraScale+ use it only as sensitivity, with the upper band, and state the HCI caveat (F9).
- Band: lower = same shape scaled to w(0.5) = 0.25 (Kerber ρ_RO = 0.5, κ = 2); upper = Velamala Tclk = 1000 s curve
  (0.64 at 0.5 … 0.89 at 0.99), which is also the curve to use for long idle/active phases (B.4).
- [C] Run-6 margins (% of period; script injected these curves into `analyze_aged.analyse`, no repo change):

  | model | aes | picorv32 | sha256 | share of static bound removed |
  |---|---|---|---|---|
  | static | 4.15 | 4.14 | 4.82 | 0 |
  | wp224 (current headline) | 1.17 | 2.76 | 0.48 | 72 / 33 / 90 % |
  | **28 nm curve (central)** | **2.05** | **2.70** | **1.74** | **51 / 35 / 64 %** |
  | lower band (×0.71) | 1.46 | 2.21 | 1.24 | 65 / 47 / 74 % |
  | upper band (Velamala, 1000 s) | 3.05 | 3.40 | 3.12 | 27 / 18 / 35 % |
  | 28 nm curve without the jump to 1 at exact DC | 2.05 | 2.43 | 1.74 | — |

  Comparison with the five project models: the central curve lies between "sobas" and "naouss_worst" for aes and
  sha256 and is slightly below wp224 for picorv32 (picorv32 has many path nets with 0.01 < min(v,1−v) ≤ 0.05 that
  the binary rule counts as weight 1 but the measured curve gives 0.65–0.73; [C] histogram of path-net SPs in
  run 6: aes 220 of 986 net instances in (0.01, 0.05], none exactly 0/1; picorv32 59 exact 0/1, 147 in (0, 0.05];
  sha256 40 in (0, 0.01], 1026 in (0.2, 0.5]). naouss_mean is above the upper band for sha256 (4.25 %) — its
  near-duty-independence has no support in the 28–65 nm device data [J].

### B.4 Is the binary threshold 0.05/0.95 justified? (Q2)
- [S] The steep region is real: Reisinger "sharp increase above 90 %", Sutaria Fig. 6 (0.52 at 90 %, 0.65 at 95 %,
  0.73 at 99 %, ≈1 at 100 %), Velamala Fig. 11, Mahapatra Fig. 9, Velamala TDMR Fig. 9. Sengupta 2014 and the
  literature they cite use SP = 0.95 as a "pessimistic worst-case" assumption.
- [J] But a binary step at 0.05/0.95 is **not** what the data show: at v = 0.05 the measured weight is ≈0.65 (binary
  gives 1.0) and at v = 0.06 it is ≈0.62 (binary gives 0.1 or 1/3). The error is two-sided and design-dependent
  (picorv32 above). A continuous w(v) removes the arbitrary threshold and the sensitivity of results to where nets
  fall relative to 0.05.
- [J] The genuinely hard problem is the DC end: a net with SP exactly 0/1 in a 200 µs SAIF may toggle rarely in
  the field, and the curve between 0.99 and 1.00 jumps from 0.73 to 1. The simulation window cannot resolve this.
  Keep w = 1 for exact 0/1 and for nets without SAIF (as now); report the "no DC jump" variant as sensitivity
  (table above: changes only picorv32, 2.70 → 2.43 %).

### B.5 Mixed profiles and recovery (Q4)
- **Fast alternation (µs–ms, the S3 `mix` tier)**: averaging into SP is valid (frequency independence; Sutaria 2014
  Fig. 11: random-input model = long-term model at constant duty) [S].
- **Slow alternation (minutes–hours of powered idle, then activity)**: a powered idle FPGA holds its nets static →
  full static stress, no recovery during idle (JEP122H 5.3.1; Velamala TDMR Fig. 2; Krishnan clock gating) [S].
  The critical instant is the end of the idle phase. For a net static during idle and toggling during activity,
  the evidence-based weight is the long-period curve (Velamala Fig. 11, Tclk = 1000 s): w ≈ 0.44 at 10 % idle,
  0.56 at 30 %, 0.64 at 50 %, 0.76 at 90 % [S, read]. **[J] S3's µs-scale mix therefore understates ageing for
  real hour-scale mixes**; the "mix" margins should be recomputed with idle fraction α per net using the long-period
  curve (static-in-idle nets) or stated as a lower bound.
- **Power-off periods (unbiased)**: BTI recovers substantially (Sato 2014: "somewhat but not all" over 16 h nights;
  Diaz-Fortuny 2024: ≈50 % at 25 °C for low pre-stress, ≈100 % only at ≥150 °C; Reisinger: no permanent plateau
  visible after 10⁵ s at 175 °C), HCD hardly at all (Diaz-Fortuny 2024: ≤30 %) [S]. **[J] No source gives a 28 nm
  or 16 nm recovery fraction at use temperature over years; do not credit power-off recovery in the bound; at most
  report it as a qualitative relief.**
- **No recovery credit at path level**: a statically held path's first transition after the hold happens within
  ns; RO readouts that take ms–s (or more) after stress already include recovery (Reisinger Fig. 4: >50 % of ΔVT
  recovers between 1 µs and 1 s after 1 ks stress at 175 °C; Kerber Fig. 11: static-mode slopes depend on sense
  duration). → F7.

### B.6 RO-to-path mapping (κ, r, f_RO) against Sengupta, Krishnan, Sutaria 2015, Wang 2015 (Q3)
- **Structure — consistent** [J]: Sengupta's degradation ratio D = k_CUT/k_ROSC is exactly a constant RO-to-path
  multiplier, valid across V and T when f(t) is shared (Sengupta 2014 Eq. 13; 2017 Thm. 2). Our K = κ·ρ with
  element-level a_L, a_R is the relative-delay version of the same idea. Both assume worst-case stress for the
  path (Sengupta: SP 0.95 everywhere; ours: static) — consistent.
- **κ — consistent with Krishnan and Velamala** [S/J]: under static stress each element degrades the edge that
  drives its output **into** the held value, and the path transition returning to the held state exercises
  exactly those edges at every element, whatever the polarity; Coutet Fig. 105 (per yaml) shows the into-held edge
  is the larger one at both DC0 and DC1. So applying κ·g to every static element on the worst transition is
  physically consistent. Krishnan Fig. 4: transistor-to-path multiplier 0–1 vs RO ≈ ½ ⇒ path/RO between 0 and 2,
  i.e. κ ≤ 2 bounds conventional paths. **Exception:** paths that use both clock edges or whose timing depends on
  pulse width (half-cycle paths, gated clocks): up to 3.2× (Krishnan Fig. 7–8, Mahapatra Fig. 15b) — outside the
  κ range (F10).
- **κ for dynamic elements** [J]: both edges age ≈ equally, so κ should not amplify a dynamic element beyond its own
  AC ageing; the code multiplies κ·g·w, which is right only if w is the device-level r(d) (Section B.2 item 4).
  With the B.3 curve, consistent; with an RO-level ratio as w, inconsistent.
- **r — consistent in direction with Wang 2015** [S/J]: wire RC does not age (sensitivity α < 1) and longer/wider
  wires reduce BTI stress; so routing ages less than logic per unit delay, and r should depend on net length and
  fanout. Wang gives no FPGA value; the Sobas range [0.47, 0.67] remains the parameter source. [J] r is probably
  smaller for long/high-fanout nets than for the short RO loop nets — direction: our single r overestimates
  routing ageing on long nets (conservative).
- **Sutaria 2015 TDMR** — not applicable (closed-loop systems; see A11 and F11).
- **Could the RO systematically mis-estimate path ageing?** [J, with sources]
  - Under-estimation risks: (i) readout delay/recovery in the RO data (F7); (ii) RO frequency weights p and n by
    which is slower (Sutaria 2020 Fig. 4) — a path edge limited by the other device type can age more than the RO
    mean suggests (partly covered by κ); (iii) LUT configuration/off-path input states (Sato 2014: 51 % spread
    between RO configurations on one FPGA) — Coutet's packing (two stages per LUT6, pins A1–A5) is one point in
    that spread (F4); (iv) HCI on high-activity nets at 16 nm (F9); (v) half-cycle/pulse-width paths (F10).
  - Over-estimation risks: (i) power-law extrapolation of g over ≈15× in time (Velamala/Sutaria: +17 to +40 % over
    10× in 65 nm SiON; Mahapatra: n ≈ 1/6 is "universal" for ΔNIT, so the effect may be smaller at 28 nm HKMG);
    (ii) single r for all nets (above); (iii) w = 1 for nets with 0.01 < SP ≤ 0.05.
  - Net: no source supports a uniform systematic factor; the conventional-path/RO correlation is ≈1:1 in product
    data (Krishnan Fig. 8, Mahapatra Fig. 15b) [S].

### B.7 Statistics (Q5)
- Device level [S]: σ/μ(ΔVth) ≈ 20–26 % for 65 nm devices of W/L ≈ 0.36–0.7 µm/60–120 nm (Velamala, Sutaria);
  σ(φ) ∝ 1/√(WL); **σ²/μ constant in time** (Velamala TED Fig. 9; Sutaria TDMR) and universal across nodes
  (Mahapatra Fig. 13) ⇒ σ/μ ∝ 1/√μ, shrinking as ageing grows; tails defect-centric (Gamma) (Mahapatra Fig. 11);
  time-0 and ageing variability uncorrelated (Velamala TED Fig. 7; Mahapatra Fig. 14).
- Circuit level [S]: 11-stage RO σ/μ ≈ 5 % (Velamala DAC Fig. 9, simulation); 28 nm 51-stage RO "no significant
  variability" (Sangani TDMR Fig. 18); σ of ln(ΔF/F) decreases with time for products (Krishnan Fig. 14);
  field: ×2 between two systems from V/T differences alone (Lu Fig. 10–11).
- [J] For an FPGA path of 10–20 elements, each built from many transistors, the stochastic σ of the path's ageing
  is a few % of the mean shift, i.e. ≈0.1 % of the period at a 4–5 % margin — an order of magnitude below the
  systematic uncertainties (weight model 18–90 % of the margin, κ 1–2, r, f_RO, extrapolation). Time-zero
  variability is already in Vivado's slow corner and is independent of ageing.
- Recommendation [J]: **report the margin as a band from the systematic parameters (κ, r, f_RO, weight band, g
  model form), not as a probability distribution**. A distribution would need FPGA-level variability data that
  none of these sources provide. Add one sentence citing σ²/μ = const and the small RO-level spread to justify
  neglecting stochastic BTI variability at path level, and note the statistical-max effect over many near-critical
  paths (Krishnan re-ordering; Sengupta UofM bound) as small.

---------------------------------------------------------------------------------------------------------------

## C. Ranked findings that change the project

**F1 (high) — WP224's 0.1 is contradicted by every measured AC/DC source; the activity headline "removes 33–90 %"
is not supported.** Device-level AC/DC at duty 0.5 is 0.25–0.43 (Reisinger Fig. 7), 0.35 (Sutaria 2015 Fig. 6,
28 nm), 0.33–0.77 (Mahapatra Fig. 9), 0.64 for long periods (Velamala 2013 Fig. 11). With the 28 nm curve the
run-6 activity removes 51/35/64 % (band 27–65 / 18–47 / 35–74 %), not 72/33/90 % [C]. Action: replace wp224 as the
headline by the B.3 curve with its band; keep wp224 only as a historical lower bound labelled non-conservative.

**F2 (high) — Use a continuous w(v) = f(max(v,1−v)) instead of the binary 0.05/0.95 step.** The steep region near
DC is real but the step misassigns nets on both sides (v = 0.05 → measured 0.65, binary 1; v = 0.06 → measured 0.62,
binary 0.1). Source, validity, numbers: B.3/B.4.

**F3 (high) — Check what Sobas p.156's "≈3× lower" refers to.** RO-level ratios must be converted to element
weights by w = ρ_RO/κ (Section B.2.4; Krishnan Fig. 2 and Sangani TDMR p.352 for the half-transistor argument).
If Sobas's ratio is RO-level, the "sobas" model should use ≈0.21–0.33 (κ = 1.56–1, depending on whether Sobas's RO
was single-edge), not 1/3; if device/edge-level, 1/3 is right. Independent RO-level data put ρ_RO at 0.5–1.15
(Kerber, Krishnan, Sangani, Diaz-Fortuny), i.e. w ≈ 0.25–0.7.

**F4 (high, FPGA-specific) — "A cell is stressed like its output net" is not physically right for LUTs.** LUT
selector transistors are gated by the LUT input signals; their stress depends on the SPs of all inputs, including
off-path ones, and on the pin used (Sato 2014 Fig. 3–10, Table II: 51 % spread among RO configurations; Eq. 1).
For a LUT whose output is quasi-static while its on-path input toggles (or vice versa) the code assigns the wrong
weight. Action: weight a LUT element by the SP of its on-path input net (available in the SAIF) and, as a bound,
by the most static of its input nets; report the difference. State the Coutet-configuration dependence (packing,
pins A1–A5) as an additional ±25 %-class uncertainty of a_L [J, magnitude from Sato's spread].

**F5 (high) — S3 mixed profiles understate ageing for realistic (hour-scale) idle/active alternation.** Powered
idle = static stress with no recovery; the worst instant is the end of idle (Velamala TDMR Fig. 2; JEP122H 5.3.1).
For long phases the reduction follows the long-period curve (Velamala Fig. 11: 0.64 at 50 % instead of 0.35). The
µs-scale `mix` tier is valid only for fast interleaving. Action: either recompute mix margins per net with
α = idle fraction and the long-period curve, or label S3 as a lower bound on ageing for slow mixes.

**F6 (medium) — No recovery credit for power-off in the bound.** Recovery during unbiased periods is real but
unquantified at use conditions for 28/16 nm (Sato: partial; Diaz-Fortuny 2024: ≈50 % at RT for mild stress,
HCD ≤30 %; Reisinger: no plateau). Keep "idle = static bound"; mention power-off recovery only qualitatively.

**F7 (medium) — Readout delay in the RO data used for g may underestimate static path ageing.** A statically held
path switches within ns of leaving the hold; RO data read out ms–s later include recovery (Reisinger Fig. 4 and
conclusions: >50 % of ΔVT recovers between 1 µs and 1 s after 1 ks; Kerber Fig. 11: static-mode results depend on
sense duration; Sangani/Diaz-Fortuny use ≤100 µs). Action: R-reviewer of Coutet should extract Coutet's
measurement delay/sense duration; if it is ≫100 µs, add an under-estimation caveat (no correction factor exists
in the set for 28 nm FPGA fabric).

**F8 (medium) — The RO is a load-weighted average of pMOS and nMOS ageing.** Sutaria 2020 Fig. 4 (FO02 tracks the
slow pMOS; FO09 averages); Krishnan Fig. 9–10 (beta-ratio dependence). Path elements with other fanout/load than
Coutet's RO stages can deviate in either direction; partly covered by κ ≤ 2. State it as a limitation of the
mapping; no correction possible without element-level data.

**F9 (medium, 16 nm) — HCI on high-activity nets is not in the model and may not be negligible at 16 nm FinFET.**
28/40 nm: HCI negligible for logic (Reisinger Fig. 1; Sutaria 2015 IRPS; Kerber at elevated T). 16 nm FinFET RO
data show dynamic ≥ static at ≥1.8 V because of HCD with n ≈ 0.25–0.33 vs 0.13–0.15 for BTI (Diaz-Fortuny 2023
Fig. 10–12); no nominal-voltage/100 °C data in the set. A weight < 1 for dynamic nets at 16 nm is therefore an
assumption, not an evidence-backed relief. Action: for UltraScale+, report the activity-aware margin only as a
sensitivity and keep the static bound as the result; name HCI as an open item (Sengupta 2017's separate HCI
ratio is the method template).

**F10 (medium) — Paths that depend on both clock edges or on pulse width are outside κ.** Static stress of a
clock or half-cycle path gives up to 3.2× the RO-referred drift (Krishnan Fig. 7–8; Mahapatra Fig. 15b) and duty-
cycle shift (Sutaria 2015 IRPS Fig. 8–11; Velamala TDMR Fig. 13). Action: confirm the 11 designs contain no
falling-edge/both-edge timing paths and no gated clocks (BUFGCE); otherwise treat them separately; relevant to S10.

**F11 (low, correctness of citations) — Sutaria 2015 TDMR does not show "RO feedback accelerates ageing".** It shows
accelerated ageing in closed control loops (bias runaway, DVS). Not applicable to fixed-VCCINT FPGAs; cite it, if
at all, only for "lower VDD → larger delay sensitivity per mV of ΔVth" (Fig. 19), which also Nogueira 2025 Table I
shows qualitatively for Artix-7.

**F12 (low) — Statistics: report a band, not a distribution.** Stochastic BTI variability is small at path level
(σ²/μ constant ⇒ σ/μ shrinks with ageing; RO-level spread small: Velamala DAC Fig. 9, Sangani TDMR Fig. 18,
Krishnan Fig. 14) and an order of magnitude below the systematic uncertainties. One paragraph in the paper suffices.

**F13 (low) — Time-law extrapolation of g is conservative in direction but unquantified at 28 nm.** Power-law fits
from short data overestimate long-term ΔVth by 17–40 % per decade in 65 nm SiON (Velamala IRPS 2012 Fig. 7;
Sutaria TDMR 2014 p.612); Mahapatra reports n ≈ 1/6 as universal for long-time DC (so less overestimate where ΔNIT
dominates); Lu 2013 shows how unknown time-zero/burn-in biases fitted exponents (0.42 vs 0.174). Mention as a
conservative-side uncertainty of g.

**F14 (low) — Field/bench FPGA data in the set cannot validate g.** Nogueira 2025 (path delay and burn-in logic
state not reported), Alencar 2026 (no resolvable permanent drift in 23 h; T/V dominate), Miyake 2019 (method only).
Lu 2013 (IBM 45 nm SOI) gives an order-of-magnitude sanity check (≈2 % RO drift extrapolated to 20 y at ≈50 °C [C]).

---------------------------------------------------------------------------------------------------------------

## D. Unreadable, partly readable or missing material

- `miyake2019_prdc_in-field-delay-test.txt`: text layer in a shifted font encoding; decoded by a +29 character
  shift; several digits (e.g. leading digits of delays) are lost. No ageing data in the paper anyway.
- `diaz-fortuny2024_micromachines_ro-reliability.txt`: text layer duplicated/interleaved (two overlapping copies);
  read with effort; annealing-map figures (Fig. 13–17) not rendered — percentages quoted are from the text.
- `velamala2013_ted_statistical-bti-td`: Table III (model constants) is an image; not read (constants of the IRPS
  2013 version, Table II, were read instead).
- `velamala2012_cicc_aging-dvs-log-model`: Eq. 11 (long-term L factor) garbled in the text layer; not needed.
- All plot values quoted as "read" are by eye from 120–300 dpi renders: Reisinger Fig. 7 (±0.03), Velamala 2013
  Fig. 11 (±0.02), Sutaria 2015 Fig. 6 (±0.02), Sangani IRPS Fig. 6 and TDMR Fig. 10 (±10 % of value), Diaz-Fortuny
  2023 Fig. 11 (±0.3 %), Lu 2013 Fig. 10 (±0.05 %), Mahapatra Fig. 9 (±0.1).
- Not in the source set but needed: Subirats et al., IRPS 2014 (origin of the 28 nm AC/DC curve — stress
  frequency, temperature, measurement delay unknown); Sobas 2023 p.156 definition of the 3× ratio (other reviewer);
  Coutet's RO readout delay (other reviewer); any 16 nm FinFET AC/DC-vs-duty curve (none in the set).
