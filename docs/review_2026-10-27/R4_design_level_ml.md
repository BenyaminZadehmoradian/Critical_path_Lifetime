# R4: design-level ageing estimation, clock networks, mitigation and machine learning

Line-by-line review, 2026-10-27. Scope (BRIEF.md): ageing-aware STA (ASIC and FPGA), FPGA
path/sensor/guardband estimation, clock-network ageing, mitigation, machine learning for
ageing. 44 sources were read in full from `sources/txt/`. Pages were rendered from the PDF
where the text layer lost a table or figure (renders in the scratchpad `r4/` folder).

The project context compared against is BRIEF.md, `vivado/local_run/analyze_aged.py`,
`analyze_clock.py` and `run_activity.tcl`, the results section of
`docs/STUDY_PLAN_2026-10-24.md`, and the novelty claims in `docs/PUBLISHABILITY.md`.

**Tags**
- [S]: the source states this.
- [C]: I computed this from source numbers. The arithmetic is shown.
- [J]: my judgement.

**Page citations.** I give the printed journal page where the text layer has one. Otherwise
I give "PDF p." (the page index in the PDF). For figures, the numbers are my readings of the
rendered page and are flagged "read off".

---

## 0. The five questions, answered briefly

1. **Novelty.** The claim as phrased in PUBLISHABILITY.md section 3c is not true. It says
   "nothing found that maps a measured commercial-FPGA drift model onto STA slack". Ebrahimi
   & Navabi, TCAD 2020, already did the following on the same 28 nm Artix-7 family:
   - fitted their own measured BTI and HCI models;
   - took per-node duty cycle and switching activity from SAIF/VCD through Xilinx XPA;
   - applied the models node by node to paths from the vendor timing report (.twr);
   - validated the result on the board for 6 months.

   What is still ours is narrower:
   - an independent, long-duration, voltage- and temperature-resolved published model
     (Coutet, Sobas) instead of a 4-month in-house fit with no voltage term;
   - the 16 nm UltraScale+ device;
   - the explicit RO-to-path mapping (κ, r, f_RO, the LUT-pin booking move) with ranges;
   - the end-of-life margin and lifetime framing with bounds;
   - a Vivado-native, reproducible flow and the S1–S12 study set.

   Against Amouri (2012/2015), our claim of a *measured* model holds: Amouri calibrated by
   assumption. Details in section 3.
2. **Board-free validation.** Five of the source validations can be reproduced, or adapted,
   without a board:
   - an STA-sufficiency bound (Lorenz 2010);
   - a cross-model check with Ebrahimi's published model form;
   - SDF timing simulation with aged delays, the "overclocking" emulation used by Amouri
     Ch. 8 and Ghaderi 2017, done in xsim instead of on silicon;
   - a representative-path linear-reconstruction check (Firouzi 2015);
   - a workload-coverage check (Klemme 2022a, Chen 2024).

   None of these validates the physics. They validate the pipeline and the completeness of
   the path set. Section 4.
3. **Clock networks.** The sources give extra skew of about 10 ps (Arasu 2014, Grossi 2019)
   to 17 ps (Lai 2014), and only when the clock is gated or held at a constant level (an
   asymmetric clock). A free-running, ungated clock gives zero extra skew (Arasu Table 3 row
   4; Lai). For our free-running BUFG clocks, the expected S10b effect is a few ps to a few
   tens of ps on hold slack. A small in-context S10b run is worth doing to close the reviewer
   question and to replace the out-of-context SP = 0.5 guess. It should not become a main
   study unless BUFGCE gating is used. Section 5.
4. **Mitigation.** Realistic in Vivado:
   - keep-alive toggling of idle logic (our S4: 48–90 % recovered);
   - LUT input reordering through LOCK_PINS/INIT (Ebrahimi TC 2020: MTTF +14.1 % for BTI at
     ≤ 1 % frequency cost, Table 5; model only);
   - alternating the polarity of a gated clock in RTL (Cho 2024, patent);
   - a margin imposed through `set_clock_uncertainty`.

   Not realistic for a user:
   - VTR/COFFE architecture changes (Amouri Ch. 10, Khaleghi 2019/2020);
   - periodic bit-flip reconfiguration (Mottaghi 2020: 50–500 ms stalls);
   - negative-voltage/high-temperature rejuvenation (Guo 2014/2016).

   Section 6.
5. **Machine learning.** No ML surrogate strengthens a board-free estimate here.
   - Our computation is already an exact, instantaneous sum. ML in these sources replaces
     SPICE characterisation, which we do not do.
   - Every ML accuracy figure in the set is measured against the authors' own SPICE or
     MOSRA labels, never against silicon.

   Bayesian model averaging (Yu 2012, Liu 2017) needs a likelihood of data under each
   candidate. There are no path-level data on the dynamic weight, so "BMA over weight models"
   would only re-label a subjective prior average. Both BMA papers show that averaging is
   least reliable for extreme quantiles, which is exactly where a guardband lives. ML or BMA
   applied that way would weaken the paper.

   One defensible use exists: averaging over *time-extrapolation laws* fitted to the
   published Coutet/Sobas drift series. That is where data and real model uncertainty both
   exist (Sobas & Marc 2026: a 1,000 h fit over-predicts 30-year drift by 50 %/210 %).
   Section 7.

---

## 1. Ranked findings that change the project

1. **Closest prior work is missing from PUBLISHABILITY.md, and the "nobody has done it"
   claim is wrong.**
   - [S] Ebrahimi & Navabi, TCAD 39(10) 2020:
     - Artix-7 XC7A200T;
     - own BTI and HCI model constants P_BTI = 3.9744e-4 and P_HCI = 3.5725e-13 (Eq. 4,
       p. 2981), fitted on five chips at five temperatures;
     - per-node duty cycle and switching activity from SAIF/VCD through XPA (p. 2982);
     - path delays from the PlanAhead .twr report (p. 2982);
     - path ageing as the sum of node ageing (Algorithm 1);
     - six-month on-board path-delay validation (Table V, p. 2987).
   - [J] The novelty statement must be rewritten. Section 3 gives the defensible wording.
     This is the most important finding of this review.
2. **The same paper's measured path drift is larger than the measured long-term model we
   use, by an order of magnitude in time.**
   - [S] Table V (p. 2987): measured ageing-induced delay of 0.22–0.27 ns after 4–6 months.
     Clocks are 136/131/156 MHz (Table III, p. 2986).
   - [C] The critical path is no longer than the period. So the relative drift is at least
     0.25/7.35 = 3.4 % (B20), 0.27/7.63 = 3.5 % (FIR) and 0.24/6.41 = 3.7 % (AES) after
     6 months.
   - [C] Their model predicts 0.37 ns, i.e. ≥ 5.0 % of the period, after 4 years for B20
     (p. 2987).
   - [S] (BRIEF) Coutet gives g = 3.34 % for an RO after 20 years at 100 °C and 1.05 V.
   - [J] There are two readings:
     - Either Ebrahimi's measurement includes non-ageing effects. Temperature during
       measurement, MMCM phase steps and the 0.01 ns reporting resolution are possible
       causes. Their "errors" of 0–4 % are below that resolution (0.01/0.22 = 4.5 %).
     - Or Coutet's RO-based model under-predicts application paths. That second reading is
       a direct counter-argument to our margin.
   - [J] The paper must address this explicitly. It is the only published *path-level*
     measurement on the same family.
3. **The dynamic-stress weight 0.1 (WP224) is contradicted by every source in this set
   that quantifies AC versus DC.** The independent values are 0.27–0.88, with a centre near
   0.5 (section 8):
   - Guo 2014: measured on a 40 nm FPGA, AC ≈ ½ DC.
   - Arasu 2014: [C] 0.49–0.50.
   - Khaleghi 2019: [C] 0.27–0.72.
   - Acharya 2025: [C] 0.82–0.88.
   - Ebrahimi 2020 Eq. 1: [C] 0.83 at Y = 0.5.
   - Yabuuchi 2010: assumed 0.3.

   The circuit-level workload guardbands are 70–84 % of the worst case (Klemme 2022a Fig. 5;
   Klemme 2022b Sec. V-F). [C] Our S2 ratios to the static bound are:

   | Model | aes | picorv32 | sha256 |
   |---|---|---|---|
   | wp224 | 0.28 | 0.67 | 0.10 |
   | sobas | 0.45 | 0.75 | 0.33 |
   | naouss_worst | 0.65 | 0.73 | 0.36 |
   | naouss_mean | 0.91 | 0.93 | 0.88 |

   [J] Present wp224 at most as a labelled lower bound from a 90 nm white paper. Make
   naouss_mean and sobas the main band. Change "activity removes 7–90 %" in the abstract
   accordingly.
4. **Simulated foundry and PTM ageing is 10× or more more pessimistic than measured FPGA
   drift. This explains, and defends, our smaller margins.**
   - [S] Hernandez-Martinez 2022, GlobalFoundries 22 nm, Cadence reliability model: 13-stage
     RO frequency loss after 20 years at 0.9 V of 28.03 % (25 °C) to 45.38 % (100 °C)
     (Table 1, p. 1548).
   - [S] Ye 2024: 10-year critical-path increases of 31.21 % and 28.24 % (Nangate 45 nm,
     RelXpert; p. 1870).
   - [S] Amouri assumed 15 % in 5 years. Srinivasan (PTM) reports about 10 % in 5 years.
   - [J] Measured FPGA RO drift is 1.2–3.3 % after 20 years (BRIEF). The paper should cite
     this gap as a reason why transistor-model flows are not comparable to measured-model
     flows. This strengthens the "measured, not modelled" claim.
5. **A Vivado-native and provably complete path-set rule exists for S11.**
   - [S] Lorenz 2010: only paths whose worst-case aged delay can exceed the fresh critical
     delay need to be analysed (Fig. 12, path-based reduction).
   - [C] With a maximum per-element coefficient a_max ≤ κ·g/(1 − f_RO·(1 − r)), every path
     with fresh slack > WNS_fresh + a_max·T cannot become the aged worst path.
   - [J] `report_timing -slack_lesser_than (WNS + a_max·T) -max_paths N` therefore gives a
     sufficient path set. This replaces the empirical "within the 100 worst paths" (S11) with
     a bound. For the Artix-7 static case, a_max·T is about 5 % of the period.
6. **The aged output slope is ignored in our method. The source estimates of the resulting
   underestimate are large.**
   - [S] Lorenz 2009: ignoring the aged slope underestimates degradation by 12.7 % on
     average (Table I, PDF p. 6).
   - [S] Lorenz 2010: up to 24 % underestimate without the aged slope (PDF p. 7–8).
   - [J] For us this is partly absorbed: Coutet's RO measurement already contains slope
     propagation along a chain. The path-to-RO transfer (κ, r) does not re-derive it.
     Add one sentence to Limitations. Do not try to model it: Vivado gives no slew per arc
     for FPGA primitives.
7. **Clock-network ageing is negligible for free-running clocks and matters only for gated
   or constant-level clocks.**
   - [S] Arasu 2014 Table 3 row 4: an ungated AC/AC clock adds 0 skew.
   - [S] Worst cases otherwise: 10.3 ps (Arasu, cseg5), 17 ps (Lai 2014, TD model),
     10.3 ps (Grossi 2019, Table 1).
   - [J] S10b should be one small in-context run, scoped to "does hold slack ever lose more
     than X ps". Write the expected sign before running, because it depends on which
     clock-path segment ages more.
8. **ML would weaken the paper.**
   - [S] All ML accuracies in this set are against simulation:
     - Klemme 2022a: R² 95.28 %, guardband error < 0.1 %;
     - Ye 2024: inference > 200× faster;
     - Zhang 2026: "entirely simulation-based ... no fabricated silicon" (p. 5);
     - MAPLE: RMSPE < 0.7 %;
     - Narwariya 2025: "not validated on real chips" (p. 1842).
   - [J] A surrogate of an exact sum adds error and no information. Section 7 lists the one
     defensible exception.
9. **BMA cannot be used on our weight models, but its lesson can.**
   - [S] Yu 2012 and Liu 2017: model selection gives over-confident extreme quantiles. With a
     mis-specified model, coverage fell to 0.141 (Liu Table III, p. 611).
   - [J] A guardband is an extreme quantile. With no data to weight the candidates, the
     honest output is the envelope (the static bound) plus a scenario band. A posterior mean
     is not honest here. State this in the paper; it pre-empts the reviewer request "give a
     confidence interval".
10. **Mitigation effect sizes from the literature cannot be achieved in Vivado, except
    three.**
    - [S] Achievable through the user flow:
      - LUT input reordering: MTTF +14.1 % BTI, ≤ 1 % frequency (Ebrahimi TC 2020, Table 5);
      - signal flipping: 11.3 → 2.76 % (Yabuuchi 2012, PDF p. 6);
      - keep-alive (our S4).
    - [S] VTR-only methods report 14–32 % guardband reduction (Khaleghi 2019) and about
      20 % BTI reduction (Amouri Ch. 10).
    - [J] Cite these as context only. Our S4 keep-alive result is in line with the
      user-level signal-flipping data.
11. **`set_clock_uncertainty` turns our margin into an implementation constraint.**
    - [S] UG903 v2026.1, p. 95–96 (from earlier work): supported, per-clock and
      inter-clock.
    - [S] Karapetyan 2015 integrates ageing into PrimeTime by annotating delay deltas. This
      cannot be done in Vivado, because `set_timing_derate` is unsupported (UG903
      p. 188–189).
    - [J] The closest Vivado equivalent is a uniform uncertainty equal to the static-bound
      margin of the worst path. This gives the paper a usable "how to apply it" section.
      It is a uniform margin, not path-specific.
12. **Edge asymmetry κ is supported by two more sources.**
    - [S] Yabuuchi 2012 Table 2 (PDF p. 6): routing rise +7.64 % versus fall +1.16 % under
      NBTI.
    - [S] Koppaetzky 2016: rising and falling slopes must be treated separately.
    - [J] Add both as supporting citations next to Coutet Fig. 105.
13. **Amouri's own validation is a 2-input-LUT HSPICE trend check, and Amouri says it is
    insufficient for margin determination.**
    - [S] 14 of 16 configurations, about 90 % trend agreement (thesis Sec. 7.4.1, p. 101).
      Amouri: "may not be enough to have an accurate design margin determination".
    - [J] Quote this sentence in the related-work section. It is the strongest possible
      statement of the gap we fill against Amouri.
14. **Recovery and short-stress results show that our idle equals static assumption is
    conservative but not extreme.**
    - [S] Amouri Ch. 5: unused, statically stressed CLBs degrade 4.10 % against 3.66–4.86 %
      for used ones (Tables 5.2/5.3, Spartan-6, 1 week, 80 °C, 1.8 V).
    - [J] Idle and static ≈ used. This is direct support for "idle returns to the static
      bound".

---

## 2. Comparison table: their method against ours

Ours (BRIEF):
- inputs: Vivado `report_timing` element delays plus xsim SAIF;
- ageing model: measured RO drift g (Coutet 28 nm, Sobas 16 nm; V, T, t resolved);
- mapping: κ, r, f_RO and the LUT-pin move;
- activity: per-net SP with a static/dynamic weight;
- path selection: the 100 (1000) worst fresh paths;
- validation: none on silicon; internal studies S1–S12.

| Work | Device / tool | Inputs | Ageing-model source | Path selection | Activity handling | Validation | Difference from ours [J] |
|---|---|---|---|---|---|---|---|
| Ebrahimi & Navabi, TCAD 2020 | Artix-7 XC7A200T (28 nm); ISE/PlanAhead, XPA, HotSpot | .twr path delays, .pwr activity from SAIF/VCD, PV map from ROs (311–333 MHz, Fig. 3) | Own measurement: 5 chips, 310–350 K, Y 10–90 %, about 4 months, 18 h stress / 10 min off cycles (Fig. 4); BTI ∝ t^{1/6}Λ^{1/6}e^{−E/kT}, HCI ∝ t^{1/2}αf (Eq. 1–2); constants in Eq. 4 | Delay filter → ageing-rate filter → fan-out → physical location (Table III) | Per-node duty cycle Y and α·f (XPA) | 6 months on board, MMCM phase sweep (Eq. 10), Table V errors 0–4.29 %, averages 1.41–2.92 % | Same idea, same family, own data. No voltage term, E_AIT not given numerically, aim is sensor placement not margin, horizon ≤ 5 years, no routing/logic split, no edge asymmetry. They have silicon; we do not. |
| Ebrahimi et al., DATE 2016 | Virtex-6 (40 nm) | Timing and activity reports | A_BTI/A_HCI set so that the worst case is 15 % in 5 years (assumption) | Sensor path selection | Stress functions | None | Calibration by assumption, like Amouri. |
| Amouri & Tahoori, FPL 2012 / thesis 2015 | Virtex-5/6; ISE, XPower (VCD), XDL, HotSpot with leakage loop | Timing report, power report, netlist, thermal | BTI Eq. 2.4 (A·Y^n·t^n·e^{−Ea/kT}·d0), HCI Eq. 2.5; A from an assumed 15 % in 5 years (thesis p. 103; FPL Sec. 5.2) | Critical paths of the timing report | SP from VCD, interpolated along an inverter-chain node model (Eq. 3/7.1) | HSPICE trend on a 2-input LUT (PTM 22 nm): 14/16 configs (Sec. 7.4.1, p. 101) | Same pipeline concept; model calibrated by assumption; their own validation is a self-declared insufficient trend check. Our measured-model claim holds against this one. |
| Srinivasan et al., DAC 2006 / TDSC 2008 | Generic FPGA, PTM | Netlist plus SPICE of FPGA structures | PTM transistor ageing (HCE, NBTI, TDDB) | Critical path | SP of resources | None | Model-only; mitigation focus. |
| Yabuuchi et al., FPT 2010 / IPSJ 2012 | 65 nm FPGA fabric (SPICE) | Structures | Assumed static ΔVth 10 %, dynamic 3 % (2010) | ROs, routing structures | Static/dynamic split | SPICE | Gives an edge-asymmetry and a dynamic-weight assumption. |
| Khaleghi et al., TVLSI 2019 / ICFPT 2020 | COFFE/VTR, 22 nm PTM | Architecture plus benchmarks | Transistor ageing, 10 years | VTR STA | SP per routing mux | Simulation | Academic architecture; gives routing SP dependence (Fig. 6b). |
| Ghavami et al., MAPLE, FPL 2021 | VTR 8, Stratix-IV-like, 22 nm PTM, 0.7 V | Block-level DNN features (T, λ, C, Vdd, Vth0, tox, L, W, t) | HSPICE MOSRA labels | VTR Tatum STA | Signal probability from an activity estimator | Against SPICE: RMSPE 0.26–0.61 % (Tables I–II), cRMSPE about 1 % (Table III) | Surrogate of a simulator, not of silicon. |
| Lorenz et al., IOLTS 2009 / ICCAD 2010 | ASIC 90 nm | Gate netlist, workload | Device ageing → gate-level delay model with aged slope | All paths, then path-based reduction (Fig. 12) | Per-gate stress probabilities | Against SPICE | Gives the slope error and the sufficiency bound (findings 5, 6). |
| Karapetyan & Schlichtmann, VLSI-DAT 2015 | PrimeTime, 90 nm | Netlist, workload | AgeGate delay deltas | PrimeTime | Per-gate | Simulation | Annotation in a commercial STA tool; Vivado lacks the hook. |
| Koppaetzky et al., DATE 2016 | RT level, 65 nm | RTL operations | Affine combination of aged-inverter delay functions | Paths | Per-signal | RMS 1.79–1.92 % against gate level | Prior art for a reference-element-to-path mapping, like our RO-to-path step. |
| Acharya et al., TDMR 2025 (DAAS) | STM 28 nm foundry age model, ASIC STA | Liberty, activity factor | Foundry model ΔVth = (M + α·C)·t^n (Eq. 9) | STA | Activity α | Average error 2.5 % against SPICE | Foundry-model ASIC analogue; gives the dynamic weight 0.82–0.88 [C]. |
| Firouzi et al., TODAES 2015 | 45 nm Nangate | Path feature matrix | Gate-level ageing | SVD-QRcp, fuzzy c-means representative paths | Workload-dependent | rRMSE about 1 % with 18–38 RCPs (Table I) | Path compression; assumes linear features. |
| Vijayan et al., TCAD 2018 | 45 nm Nangate, Leon3/OR1200 | SAIF SP → gate ΔVth → aging STA (pp. 1066–1067) | NBTI model | Block-based STA | Flip-flop SP sampling | Pearson 0.96–0.98 against own STA | Same SAIF→STA pipeline (ASIC); runtime monitoring focus. |
| Klemme & Amrouch, TCSI 2021/2022a/2022b | 14 nm FinFET (BSIM-CMG, Intel-calibrated), PrimeTime | Per-instance duty cycle → ΔVth → per-instance Liberty | Physics BTI model plus SPICE characterisation | PrimeTime | Per-transistor duty cycle | Against their own SPICE libraries | Workload guardband 70–84 % of worst case (independent benchmark for our weight band). |
| Ye et al., TCAD 2024; Zhang et al., MR 2026 | Nangate 45 nm / commercial node | Device biases, topology | RelXpert / foundry reliability model | PrimeTime | Input waveforms, SP and toggle | Against SPICE; Zhang top-10 overlap 83–97 % (Table 6) | Surrogate cell characterisation. |

---

## 3. Q1: is our novelty claim true? (strict)

The claim in BRIEF and PUBLISHABILITY.md: a measured same-node drift model, applied to the
STA slack of real designs, activity-aware, in Vivado.

| Element of the claim | Already done by | Verdict [J] |
|---|---|---|
| Combine vendor timing reports with ageing models at path level | Amouri 2012/2015 (FPL Sec. 3–5; thesis Ch. 7); Ebrahimi 2016/2020 | Done |
| Activity-aware through simulation activity files (SAIF/VCD) | Amouri (XPower + VCD); Ebrahimi 2020 (XPA + SAIF/VCD, p. 2982); Vijayan 2018 (ASIC) | Done |
| *Measured* ageing model on the *same FPGA family* | Ebrahimi 2020: own 5-chip, about 4-month fit on Artix-7, Eq. 4 | Done, with a short-duration in-house model |
| Long-term (thousands of hours), V- *and* T-resolved published model, used by a third party | none found | Ours |
| 16 nm FinFET FPGA (UltraScale+) | none found in this set | Ours |
| Explicit RO-to-path transfer with edge asymmetry, routing/logic ratio, RO routing share, pin booking | Koppaetzky 2016 (concept, ASIC RT level); Sengupta & Sapatnekar 2014 (ASIC ratios) | Concept exists; the FPGA bounding is ours |
| End-of-life margin/lifetime framing with explicit envelope and scenario band | Firouzi 2015 and Klemme 2022a frame guardbands, in ASIC and simulation | Ours for FPGA |
| Silicon validation | Ebrahimi 2020 has it (6 months); we do not | Against us |

[J] Defensible wording:

> "Design-level FPGA ageing estimation from vendor timing and activity reports exists
> (Amouri 2012/2015 with transistor-model parameters; Ebrahimi & Navabi 2020 with a
> four-month in-house BTI/HCI fit on Artix-7 and six-month path measurements). We apply,
> for the first time to our knowledge, the long-duration, voltage- and
> temperature-resolved drift models published for the same 28 nm and 16 nm devices to
> end-of-life slack, with an explicit, bounded RO-to-path transfer, and quantify the
> activity effect as a band."

Also add to Related Work:

- Ebrahimi 2020's model has no voltage dependence. Its E_AIT is not reported numerically
  (Eq. 1 and 5 print the symbol only), so its 100 °C/20-year extrapolation cannot be
  reproduced.
- Its measured 4–6-month path drifts (≥ 3.4–3.7 % of the period [C]) need discussion
  (finding 2).

[J] Ebrahimi 2020 is closer than Amouri 2015. Amouri's case study (15 % in 5 years) is
already quantified in PUBLISHABILITY §3. Ebrahimi's numbers are not mentioned anywhere I
read in the project documents. (I did not search `paper/*.tex` exhaustively; the owner
should check `paper/references.bib`.)

---

## 4. Q2: which validation approaches can be reproduced without a board

Ranked by value per effort [J].

1. **Sufficiency bound for the path set (Lorenz 2010).** Report all paths with fresh slack
   below WNS + a_max·T. The aged worst path is then provably inside the set. This turns S11
   from evidence into a guarantee. Cost: one `report_timing` per design.
2. **SDF timing simulation with aged delays.** This is the board-free version of the
   overclock emulation:
   - [S] Amouri thesis Ch. 8: Virtex-5 square-root design, 325 → 400 MHz.
   - [S] Ghaderi 2017: ageing emulated by raising the clock on Artix-7.

   Procedure:
   - write the post-route SDF;
   - scale each element delay by its (1 + a_e·w_e);
   - run xsim timing simulation at decreasing periods;
   - check that the first functional failure appears at the period predicted by the aged
     STA.

   This validates our annotation and arithmetic, and our claim that the failing path is the
   predicted one. It does not validate the physics. It uses only Vivado (owner constraint
   met). [J] Check SDF editing licensing and feasibility in xsim before committing.
3. **Cross-model check with Ebrahimi's published model form.** Use the duty factor
   Λ(Y)^{1/6} from Eq. 1 as an alternative weight model ([C] w = 0.83 at Y = 0.5, 0.63 at
   Y = 0.1) and the HCI term ∝ α·f. Run it through `analyze_aged.py` as a sixth weight
   model. The absolute level cannot be reproduced, because E_AIT is missing. The *relative*
   activity effect can be compared with ours. Cost: one function.
4. **Representative-path reconstruction (Firouzi 2015).** Check that aged path delays are
   reconstructable, at about 1 % rRMSE (Table I), from a few representative paths and the
   element-class sums. This is an internal-consistency check of the mapping, not of the
   physics. Low priority.
5. **Workload coverage (Klemme 2022a Sec. V-A; Chen 2024).**
   - [S] Klemme: unseen workloads with low coverage gave > 1 % guardband error (Fig. 13,
     Table IV, p. 2153).
   - [S] Chen: one stimulus systematically underestimates the worst-case degradation; the
     industry uses 10 stimuli (p. 73:5, 73:13).
   - [J] Our S-studies use a few testbenches per design. Add a "coverage" statement: the SP
     histogram of each new workload falls inside the range already simulated. Otherwise
     report the static bound. Cost: low.

Not reproducible without a board:
- Ebrahimi's Table V path measurements;
- Ghaderi's sensor;
- Yu 2010's RO additivity on silicon (estimated against measured loop delays agree within
  4–11 %, Table VI, PDF p. 8);
- Leong 2013's headroom measurement;
- Guo's recovery experiments.

Yu 2010's additivity is already mirrored in our runs 3/4, but on STA delays only.

---

## 5. Q3: clock-network ageing, magnitudes, and whether S10b is worth it

| Source | Setting | Extra skew / delay | Condition |
|---|---|---|---|
| Arasu 2014 [S] | 45 nm, RelXpert | Per segment, edge shift AC 4.6–15.2 ps, DC 9.3–30.1 ps over 12–32 levels (Table 5, PDF p. 5); worst extra skew 10.3 ps (cseg5) | Asymmetric (gated / constant-level) segments; ungated AC/AC → 0 (Table 3 row 4) |
| Lai 2014 [S] | sub-32 nm | Up to 17 ps (TD model), about 10 ps with other models (PDF p. 7–8); about 10 % delay at 100 % stress for a buffer chain (PDF p. 6) | Gated clocks; ungated 50 % duty → no extra skew |
| Grossi 2019 [S] | 32 nm deskew buffers | +28–30 % buffer delay in 5 years at 100 °C; max ΔdACDB 10.3 ps falling edge at 100 °C (Table 1, PDF p. 4); Δd ∝ delay (Table 3) | Deskew buffers under DC |
| Ramadan 2024 [S] | 28 nm GPGPU clock tree | Example δL = 0.02, δC = 0.1 → setup −90.8 ps, hold +22.4 ps (Eq. 8/9, PDF p. 5–6) | Asymmetric clock tree; assumes nets do not age (not true for FPGA routing) |
| Ramadan 2025 [S] | Mission profile | T_eff (Arrhenius-weighted, Eq. 5) 57.3 °C / 73 °C; degradation 45–60 % lower than at 125 °C (PDF p. 3) | Mission profile vs constant worst case |
| Cho 2024 patent [S] | Simulated | Duty-cycle shift up to 12 % under DC1 stress at low voltage ([0038]) | Gated clock held at one level |
| Acharya 2025 [S] | 28 nm H-tree | Table I(A) skew 0.0059–0.0091 "ps" (unit suspicious, see section 10) | Activity-aware |

[J] Verdict for S10b:

- **Physics.** For free-running BUFG/BUFGCTRL clocks, each clock buffer sees duty 0.5 and
  both edges equally. Common-path ageing cancels in CRPR. Only the divergent segments A and
  C (`analyze_clock.py`) contribute. Their difference is dC − dA = a_clk·(C − A).
  - [C] With a_clk ≈ 0.5·a_L (AC weight about 0.5, section 8), a_L ≈ 5 %, and a divergent
    difference |C − A| of a few hundred ps, the result is a few ps.
  - This matches the ungated "0 extra skew" results.
- **Our S10 out-of-context result is not physical.** Hold rose (aes 0.058 → 0.060–0.077 ns)
  because there was no routed clock tree and clock nets were given SP 0.5. One in-context
  implementation per part is enough to replace this. Use a top-level wrapper with real I/O
  and an MMCM/BUFG clock, and keep `analyze_clock.py` unchanged.
- **Worth it?** Yes, as a small, closing study. Expected result: |Δhold| at most about
  10–20 ps. The only scenario that matters is BUFGCE gating with the clock parked at one
  level (the Arasu, Lai and Cho cases).
  - If none of our designs gates clocks, state that and cite the asymmetric-clock
    literature for the gated case.
  - If a design does gate clocks, add Cho's alternate-polarity parking as a mitigation
    note.
- **Mission profile.** Ramadan 2025's T_eff method is a cheap way to report a
  "realistic-use" lifetime next to the 100 °C bound. [J] Optional; it uses only Arrhenius
  weighting of the existing Coutet/Sobas temperature law.

---

## 6. Q4: mitigation realistic for an FPGA user, with reported effect sizes

| Method | Source [S] | Effect size [S] | Doable in Vivado? [J] |
|---|---|---|---|
| Keep-alive / periodic toggling of idle signals | Our S4; Yabuuchi 2012 signal flipping | S4: aes 62 %/48 %, sha256 90 % recovered; Yabuuchi: 11.3 % → 2.76 % (SS corner, PDF p. 6) | Yes (RTL) |
| Bit flipping of stored configuration/data | Srinivasan 2008; Mottaghi 2020 | SNM 58 % recovered (TDSC PDF p. 11); flipping about hourly keeps CP < 3 %, each flip stalls 50–500 ms (PDF p. 10); for 5–9 % tolerance, flip every 12 h to every 4 years (Table V, PDF p. 11) | Partly (RTL data inversion yes; LUT-content flipping needs partial reconfiguration) |
| LUT input reordering / rotated bitstreams | Ebrahimi TC 2020 | MTTF +14.1 % (BTI), +263 % (HCI); frequency cost ≤ 1 % (Table 5, PDF p. 6–7) | Partly, through LOCK_PINS and INIT re-encoding; conflicts with our pin-delay observation (A6 vs A1 booking up to 0.53 ns) |
| LUT-level ageing-aware mapping | Amouri thesis Ch. 10 | About 20 % less BTI, about 200 % lifetime; TG average 9.00 % → 7.28 % (Tables 10.2–10.3) | No (VTR) |
| Routing-aware stress balancing | Khaleghi 2019 | Worst mux stress 0.7 → 0.25 (64.3 %), buffers 33.8–45.2 %, guardband −14.1 to −31.7 % (PDF p. 12–13) | No (VTR) |
| VTD-aware place and route | Khaleghi 2020 | 11.0 % (PDF p. 2, 6) | No |
| Critical-path-aware rerouting (RCPFR) | Srinivasan 2006/2008 | +28 % lifetime at 1.53 % performance (DAC PDF p. 5); TDDB +24 % | No (needs architecture or tool access) |
| Accelerated self-healing / proactive rejuvenation | Guo 2014/2016 | 72.4 % margin relaxed at 110 °C and −0.3 V (2014, PDF p. 5); > 60× margin reduction, about 9 % performance (2016) | No (negative supply) |
| Alternate parking polarity of gated clocks | Cho 2024 | Avoids up to 12 % duty shift (simulated) | Yes (RTL) |
| Margin as constraint | UG903 `set_clock_uncertainty` | Applies our static-bound margin during implementation | Yes |
| Adaptive guardband with sensors | Firouzi 2015; Ghaderi 2017; Leong 2013 | Adaptive vs static: 22–30 % at t = 0, 10 % at 5 years (Firouzi Table II); SENSIBLE 1.17 % power, 2.96 % area for 15 sensors (PDF p. 5–6) | Needs a board and runtime control; out of scope |

[J] The S4 result is consistent with the only user-level literature numbers (signal
flipping). Mitigation remains a side section; the paper should not promise more than S4.

---

## 7. Q5: does ML give a defensible way to strengthen a board-free estimate?

What the ML sources actually do [S]:

- **Replace SPICE characterisation of cells or blocks.**
  - Klemme 2021/2022a/2022b: ridge regression and kNN per Liberty component. Combined
    R² 95.28 %, guardband error < 0.1 % (2022a p. 2148–2149). Training data cost about
    4,200 h of characterisation (p. 2154).
  - Ye 2024: GTU + GraphSAGE.
  - Zhang 2026: R-GCN + GAT, few-shot. MRE 2.31–5.54 % pre-trained (Table 2); 1.35 %
    after 100-shot fine-tuning (Table 4).
  - MAPLE: DNN per FPGA block.
- **Predict age or RUL from an RO frequency.** Hernandez-Martinez 2022 (SVR); Narwariya
  2025 (GPR, Matern 5/2 kernel). Both are trained on simulated 13/21-stage RO curves.
- **Predict ageing from flip-flop signal probabilities at runtime.** Vijayan 2018 (SVR);
  Karimi 2016 (MARS).
- **Estimate worst-case ΔVth from under-stimulated labels.** Chen 2024 (Wages, analog,
  5 nm).
- **Quantify model uncertainty in life-test extrapolation by BMA.** Yu 2012 (lognormal vs
  Weibull ALT); Liu 2017 (Wiener/Gamma/IG ADT).

Why a surrogate or GNN does not help us [J]:

- Our per-path computation is a closed-form sum over Vivado-reported elements. It is
  already exact for the model and instantaneous. A surrogate can only add approximation
  error.
- The uncertainty that dominates our result is *epistemic*: the dynamic weight, κ, r and
  f_RO. No training labels exist for it. An ML model trained on our own outputs would be
  circular.
- Every ML accuracy in the set is against the authors' simulator:
  - Zhang 2026 p. 5: "no fabricated silicon measurement is involved", and "the data ... is
    confidential" (p. 8).
  - Narwariya 2025 p. 1842: "not been validated on real chips".
  - Hernandez-Martinez 2022 shows the risk. Its simulated 20-year RO losses of 28–45 %
    (Table 1) are 10× the measured FPGA drift. A model trained on such labels would be
    precise and wrong.
- Reviewers in the reliability community will read an ML layer without silicon labels as
  adding unvalidated machinery.

Uncertainty quantification:

- **GPR (Narwariya)** gives a predictive variance, but the paper reports only "accuracy
  within one month". It shows no calibration of that variance (Tables I–VI are images in
  the text layer). In Chen 2024 Table 3, GPR scored average R² 0.319 against ground truth
  (p. 73:19).
  - [J] A GPR over our weight-model outputs would interpolate between five hand-picked
    models and return a variance that reflects our choice of models, not the physics. Not
    defensible.
- **BMA (Yu 2012; Liu 2017)** requires the marginal likelihood f(D|M_c) of observed data
  under each candidate model:
  - Yu Eq. 4: weights from data.
  - Liu Eq. 24–28: weights P(M_c|D) ∝ f(D|M_c)P(M_c), e.g. 0.8146/0.1854/7.1e-5 for
    Gamma/IG/Wiener on stress-relaxation data (p. 609).

  We have no path-level data relating SP to drift on 28/16 nm FPGAs, so the posterior
  equals the prior. Liu also states the core assumption: the true model must be in the
  candidate set (p. 604). For our weight models that is doubtful: the range 0.1–0.9 is
  set by sources on different nodes.
  - [J] "BMA over our weight models" would therefore be a subjective average dressed as
    Bayesian inference. Do not do it.

The defensible options [J]:

- **(a) Envelope plus scenario band.**
  - Report the static bound as the guaranteed envelope.
  - Report the weight models as named scenarios, with the band of section 8.
  - Cite Yu 2012's conclusion (p. 82): with model uncertainty, extreme quantiles from a
    single selected model are over-confident. Extreme quantiles are what a guardband is.
- **(b) Transparent Monte Carlo propagation.**
  - Draw κ, r, f_RO and w from stated ranges (uniform or triangular, sources cited).
  - Report the 5th/50th/95th percentiles of the margin, labelled "sensitivity under stated
    priors, not a confidence interval".
  - This is a few lines in `analyze_aged.py` and matches the PUBLISHABILITY §4 caveat "no
    parameter covariances exist".
- **(c) BMA where data exist: the time law.**
  - Coutet and Sobas publish drift-vs-time series. Sobas & Marc 2026 show that the
    extrapolation law is the largest risk (1,000 h fit → +50 %/+210 % at 30 years).
  - Fitting two or three time laws (power law; power law with saturation; log-time) to the
    published series and averaging them à la Liu 2017 would give a model-averaged g(20 y)
    with a credible interval grounded in data.
  - Requires digitising published figures, with the digitising error stated. This is the
    only ML/statistics addition I would consider strengthening.

---

## 8. Cross-cutting evidence on the dynamic-stress weight w (AC/DC ratio)

| Source | Node / setting | Quantity | Value | Type |
|---|---|---|---|---|
| Xilinx WP224 (current model wp224) | 90 nm | dynamic weight | 0.1 | vendor white paper (from BRIEF) |
| Yabuuchi 2010 (PDF p. 1) | 65 nm SPICE | dynamic/static ΔVth | 3 %/10 % = 0.3 | assumption [S] |
| Sobas (current model sobas) | 16 nm | weight | 1/3 | (from BRIEF) |
| Khaleghi 2019 Fig. 6(b) (PDF p. 8) | 22 nm PTM, 10 years | routing buffer Δd(SP 0.5)/max(Δd(SP 0), Δd(SP 1)) | PG 0.27, PG-Boost 0.41, TG 0.72 | [C], read off |
| Arasu 2014 Table 5 (PDF p. 5) | 45 nm RelXpert | AC/DC edge shift | 4.6/9.3 = 0.49, 15.2/30.1 = 0.50 | [C]; text cites Reisinger for "AC about half of DC" (PDF p. 6) |
| Guo 2014 Fig. 4 (PDF p. 4) | 40 nm commercial FPGA, measured RO, 24 h, 110 °C | AC/DC degradation | about 0.5 | measured [S] |
| Amouri thesis Ch. 2 (citing Stathis & Zafar 2006) | general BTI | ΔVth at 50 % duty / DC | < 0.5 | [S] |
| Ebrahimi 2020 Eq. 1 (p. 2979) | model form | Λ(Y)^{1/6}/Λ(1)^{1/6} | 0.83 (Y = 0.5), 0.63 (Y = 0.1), 0.95 (Y = 0.9) | [C] |
| Acharya 2025 Fig. 5 (PDF p. 4–5) | STM 28 nm foundry | (M + 0.5C)/(M + C) | 0.82–0.88 | [C], read off |
| Klemme 2022a Fig. 5 (p. 2149) | 14 nm FinFET circuit | workload guardband / worst case | 0.70–0.82 | [S] |
| Klemme 2022b Sec. V-F (p. 5245) | 14 nm FinFET circuit | same | 0.8359 (Bubblesort), 0.7616 (CRC32) | [S] |
| Lorenz 2009 (PDF p. 1, 6) | 90 nm | ignoring workload overestimates by | ≥ 2.6 percentage points | [S] |

[J] Element-level ratios cluster at 0.3–0.9, with the measured FPGA point at about 0.5.
Circuit-level guardband ratios are 0.70–0.84. Our S2 circuit-level ratios for sobas
(0.33–0.75) and naouss_mean (0.88–0.93) bracket the ASIC benchmark. wp224 (0.10–0.67) falls
below it. Caveat: the circuit-level ratio also depends on how many path elements are static,
which differs between ASIC cells and FPGA LUT/routing. The match is indicative only.

---

## 9. Per-source sections

### 9.1 Ageing-aware STA and estimation, FPGA

**Ebrahimi & Navabi 2020, TCAD 39(10) 2976–2989, representative critical paths**
- [S]
  - Artix-7 XC7A200T. PV map from ROs at 311–333 MHz (Fig. 3, p. 2979).
  - Model: d_BTI = P_BTI·t^{1/6}·Λ^{1/6}·e^{−E_AIT/kT}·d0 with Λ = Y/(1 + √((1−Y)/2))
    (Eq. 1); d_HCI = P_HCI·t^{1/2}·(α·f)·d0 (Eq. 2).
  - Fitted on five chips, one temperature each, with heater ROs. Stress 18 h / relax /
    measure cycles (Fig. 4, Sec. V-B, p. 2980–2981). Constants in Eq. 4 (p. 2981).
  - XPA activity from SAIF/VCD; PlanAhead .twr (p. 2982).
  - Filtering stages in Table III, clocks 131–201 MHz (p. 2986).
  - Six-month board measurement with MMCM phase sweep (Eq. 10). Table V shows model and
    measured 0.18–0.27 ns, average errors 1.41–2.92 % (p. 2987).
  - B20 model predicts 0.37 ns at 4 years against 0.33 ns for CP4 (p. 2987).
- [C]
  - The relative drift is at least 3.4–3.7 % of the period after 6 months (finding 2).
  - The duty factor gives w(0.5) = 0.83.
  - The measured values in Table V have 0.01 ns resolution, so a ±0.005 ns rounding is
    ±2 % of a 0.22 ns value. The reported errors (0–4.29 %) are of the order of the
    rounding.
- [J] Closest prior work (findings 1–2). The model has no voltage term and E_AIT is not
  given numerically, so extrapolation to 100 °C/20 years cannot be reproduced. The
  validation is same-lab and same-family, but it is real silicon.
- **Meaning:** counter-argument (novelty); validation idea (cross-model weight);
  parameter (w = 0.83).

**Ebrahimi et al. 2016, DATE, path selection for sensors**
- [S] Virtex-6, 40 nm. A_BTI and A_HCI chosen so that the worst case (PMOS always on,
  500 MHz, 380 K) reaches 15 % in 5 years (PDF p. 5). Stress function with C2 = 3·C1.
  Sensor counts in Table I. No measurement.
- [J] Calibration by assumption, the same as Amouri.
- **Meaning:** related work only.

**Ebrahimi et al. 2020, IEEE TC, LUT input reordering**
- [S] Kintex-7. Xilinx-patent LUT transistor model. Four rotated bitstreams. MTTF +14.1 %
  (BTI), +263 % (HCI); frequency cost ≤ 1 % (Table 5, PDF p. 6–7). Model-only.
- [J] Partly doable with LOCK_PINS/INIT. It trades against LUT pin delay (our
  PIN_7S_SLOW A1 0.528 ns versus A6 0).
- **Meaning:** mitigation context.

**Ghaderi & Navabi 2017, IEEE TC, SENSIBLE sensor**
- [S] One-slice sensor; 15 sensors cost 1.17 % power and 2.96 % area (PDF p. 5–6). Ageing
  emulated by increasing the clock on Artix-7. AES detection at 9.78 weeks/122 ps against
  33 weeks/193 ps for the model-based reference [5] (PDF p. 6).
- [J] Over-clocking as ageing emulation is the board-based form of our SDF validation idea.
- **Meaning:** validation idea (section 4, item 2).

**Amouri & Tahoori 2012, FPL, high-level ageing estimation**
- [S] Flow: ISE timing report, XPower with VCD, XDL, HotSpot with leakage loop. Node as an
  inverter chain with SP interpolated (Eq. 3). BTI and HCI power laws. A_BTI and A_HCI from
  an assumed worst case of 15 % in 5 years (Sec. 5.2, PDF p. 4).
- [J] Concept prior art; calibration not measured.
- **Meaning:** related work (already in PUBLISHABILITY).

**Amouri et al. 2012, FPT, routing ageing**
- [S] PTM 32 nm, 3 years. BTI > 10 % for PT-keeper, TS-buffer and MUX structures, strongly
  SP-dependent (PDF p. 3–5). A higher Vdd lowers the ageing of pass-transistor structures
  (text).
- [J] Fig. 3 axis text is garbled, so curve readings were not attempted. Supports a
  routing-specific coefficient (our r).
- **Meaning:** parameter context for r.

**Amouri 2015, PhD thesis KIT (201 pages): estimation flow, parameters, case studies,
validation**
- [S] Ch. 7 estimation flow, as FPL 2012.
  - BTI Eq. 2.4: Δd = A·Y^n·t^n·e^{−Ea/kT}·d0. HCI Eq. 2.5 with t^0.5.
  - A from an assumed 15 % in 5 years (p. 103). Footnote: it could come from measurements
    (Ch. 5 or [53]) but did not.
  - Validation: HSPICE, 2-input LUT, PTM 22 nm, 14/16 configurations, about 90 % trend
    agreement. Amouri: "may not be enough to have an accurate design margin determination"
    (Sec. 7.4.1, p. 101).
  - Table 7.1 (Virtex-6, ITC'99): NBTI 10.05–14.67 %, HCI 0.50–5.61 %. Lifetime-extension
    formulas Eq. 7.2/7.3.
- [S] Ch. 5 measurements: Spartan-6 (45 nm), LIRMM EM-probe setup, 1 week at 80 °C and
  1.8 V (150 % of nominal).
  - Delay increase up to 5.17 %. Day 7 means (Table 5.2): S1 4.33 %, S2 4.86 %, S3 3.66 %,
    S4 4.43 %.
  - Unused, statically stressed CLBs: 4.10 % (Table 5.3).
  - 2.5× higher toggle frequency gives only 12–21 % more ageing.
  - Sensors enabled 10 % of the time (SP 5 %/95 %).
  - Process variation uncorrelated with ageing; recovery observed on day 8.
- [S] Ch. 6: thermal model within about 1 °C of an IR camera (Virtex-5, Table 6.2).
- [S] Ch. 8: sensor overheads 1.3 % area, 1.6 % performance, 1.5 % power. "Emulation" by
  over-clocking a Virtex-5 square-root design from 325 to 400 MHz.
- [S] Ch. 10: ageing-aware LUT mapping in VTR, about 20 % less BTI, about 200 % lifetime.
  TG average 9.00 → 7.28 % (Tables 10.2–10.3). Table 10.1: TG 4-LUT BTI 10.50 % for
  configuration 0000 (3 years, PTM).
- [C] The used and unused CLB results are nearly identical: 4.10 % against a mean of the
  four used sets of 4.32 %.
- [J]
  - The Ch. 5 sensors are quasi-static (SP 5/95 %), so they give no dynamic weight.
  - The weak HCI frequency dependence supports our BTI-dominated treatment.
  - The validation quote is valuable for related work (finding 13).
- **Meaning:** counter-argument handled; parameter support (idle = static; HCI small);
  validation idea (over-clock emulation).

**Amouri 2015, PhD forum overview**
- [S] A summary of the thesis flow. No numbers beyond the thesis.
- **Meaning:** irrelevant beyond the thesis.

**Khaleghi et al. 2019, TVLSI, routing ageing (COFFE/VTR, 22 nm PTM, 10 years)**
- [S] Fig. 6(b) routing-buffer delay change against SP, read off (PDF p. 8):

  | Structure | SP 0 | SP 0.5 | SP 1 |
  |---|---|---|---|
  | PG-Boost | about 9 % | about 5.5 % | about 13.5 % |
  | PG | 4 % | 8 % | 29.5 % |
  | TG | 5.3 % | 5.5 % | 7.6 % |

  Mitigation: worst mux stress 0.7 → 0.25 (64.3 %), buffers 33.8–45.2 %, guardband −14.1
  to −31.7 % (PDF p. 12–13).
- [C] Dynamic/worst-static ratios 0.27–0.72.
- [J] Routing ageing depends strongly on the circuit style; commercial styles are unknown.
- **Meaning:** parameter (w band); mitigation context.

**Khaleghi et al. 2020, ICFPT, routing under operating conditions**
- [S] L1 against L6 switch-box degradation 1.17× and 1.09× (Fig. 2c, PDF p. 3, 22 nm).
  VTD-aware P&R gains 11.0 % (PDF p. 2, 6). LUT VTD 1.28–1.37× (PDF p. 4).
- [J] Supports a wire-length-dependent routing coefficient (not in our model; a second-order
  effect inside the r range). Table III glyphs are broken.
- **Meaning:** limitation note.

**Yabuuchi et al. 2010, FPT, NBTI guardband**
- [S] Assumed ΔVth: static 10 %, dynamic 3 % (PDF p. 1). Routing with level restorers is
  almost unchanged at TT. 5-stage RO +1.65–2.86 % at 10 years (PDF p. 2).
- [J] Its 0.3 is an assumption, not a measurement.
- **Meaning:** parameter context.

**Yabuuchi et al. 2012, IPSJ, routing NBTI**
- [S] 65 nm, 100 °C, assumed DC ΔVth. Routing structure rise +7.64 % against fall +1.16 %
  (Table 2, PDF p. 6). Signal flipping 11.3 % → 2.76 % (SS) (PDF p. 6).
- [J] Supports κ > 1 (edge asymmetry) and keep-alive mitigation.
- **Meaning:** parameter support (κ); mitigation.

**Srinivasan et al. 2006, DAC (FLAW), and 2008, TDSC, FPGA lifetime**
- [S]
  - PTM-based. HCE about 6 % over 3.5 years. NBTI on level restorers +6.63 % critical path
    after 1 year (TDSC PDF p. 6). About 10 % in 5 years.
  - RCPFR +28 % lifetime at 1.53 % performance cost (DAC PDF p. 5; TDSC PDF p. 9).
  - TDDB +24 %. Bit flipping recovers 58 % of SNM (TDSC PDF p. 11).
- [J] PTM magnitudes are far above measured FPGA drift (finding 4). The text layer is
  partly garbled (section 10).
- **Meaning:** context (simulation pessimism); mitigation.

**Mottaghi et al. 2020, IEEE TR, ageing mitigation**
- [S] Bit flipping with periods of 10–10^5 min gives a critical-path increase of 0.4–10 %
  over 3 years. Flipping about hourly keeps it below 3 %. Each flip stalls 50–500 ms
  (PDF p. 10). For a 5–9 % tolerance, flip every 12 h to every 4 years (Table V, PDF p. 11).
- [J] Requires reconfiguration. Not realistic for a Vivado user's design.
- **Meaning:** mitigation context.

**Guo et al. 2014, DAC, accelerated self-healing (40 nm commercial FPGA, measured)**
- [S] AC stress ≈ half of DC (RO, 24 h, 110 °C; Fig. 4, PDF p. 4). Recovery at 110 °C and
  −0.3 V relaxes 72.4 % of the margin (PDF p. 5).
- [J] The only measured FPGA AC/DC point in this set (w ≈ 0.5). Short stress (24 h), so the
  long-term ratio may differ.
- **Meaning:** parameter (w).

**Guo et al. 2016, ASP-DAC, proactive rejuvenation**
- [S] Claims a > 60× margin reduction and about 9 % performance gain (PDF p. 1). Says
  lifetime margins exceed 20 % (citing [1], [19]) (PDF p. 4).
- [J] The 20 % figure is cited, not measured. Same impractical recovery conditions as 2014.
- **Meaning:** context.

**Leong et al. 2013, FPL, local ageing sensors (Spartan-6)**
- [S] ISE f_max 166 MHz; board correct up to 190 MHz (+14.5 %); first TMR error at 240 MHz
  (PDF p. 3).
- [J] A data point on vendor timing headroom. It shows that Vivado/ISE slack contains
  margin, consistent with PUBLISHABILITY §2.1 ("vendor already did it").
- **Meaning:** counter-argument context (vendor guardband).

**Yu et al. 2010, FPT, process variation (Spartan-3E)**
- [S] RO differential characterisation. Within-die 3σ is 11–15 % of LE delay. Chip-to-chip
  7.6 % (PDF p. 7). Estimated and measured RO loop-delay differences agree within 4–11 %
  (Table VI, PDF p. 8).
- [J] Process variation (several %) is of the same order as our ageing margin. Our margin is
  relative to the vendor's corner-based delays, which already cover process variation.
  Additivity of element delays is supported.
- **Meaning:** limitation note; supports additivity.

### 9.2 Ageing-aware STA, ASIC

**Firouzi et al. 2015, TODAES, representative critical paths**
- [S] 45 nm Nangate. SVD with QR column pivoting and fuzzy c-means. rRMSE about 1 % with
  18–38 representative paths (Table I). Adaptive against static guardband: 22–30 % gain at
  t = 0, 10 % at 5 years (Table II).
- [J] Assumes path ageing is linear in features. Usable as an internal-consistency check
  only.
- **Meaning:** validation idea (low priority).

**Karapetyan & Schlichtmann 2015, VLSI-DAT, ageing-aware STA in a commercial tool**
- [S] AgeGate annotates delay deltas into PrimeTime. 90 nm, 10 years, 125 °C, 1.32 V. ISCAS
  degradation 5.58–11.90 % (Table I, PDF p. 4). The critical path changes after ageing.
- [J] Vivado has no equivalent per-arc annotation (`set_timing_derate` unsupported), so our
  post-processing approach is the necessary alternative. `set_clock_uncertainty` is the
  closest constraint.
- **Meaning:** justification of method; implementation note.

**Lorenz et al. 2009, IOLTS, NBTI and HCI timing**
- [S] Ignoring the aged output slope underestimates degradation by 12.7 % on average
  (Table I, PDF p. 6). Ignoring individual workload overestimates by ≥ 2.6 percentage
  points. 90 nm, 10 years, 125 °C, 1.32 V. Combined BTI and HCI 12.3–19.5 % (PDF p. 5).
- **Meaning:** limitation (finding 6); w context.

**Lorenz et al. 2010, ICCAD, gate and macro-cell ageing**
- [S] Without individual drifts: overestimate by 20 %. Without the aged slope: underestimate
  by 24 % (PDF p. 7–8). RO iteration with aged waveforms: 5.35 % against 5.43 %, so no
  iteration is needed (PDF p. 7). Path-based reduction (Fig. 12).
- **Meaning:** validation (sufficiency bound, finding 5); limitation.

**Koppaetzky et al. 2016, DATE, RT-level ageing timing**
- [S] Aged path delay as an affine combination of basic aged-inverter delay functions. Path
  RMS 1.79–1.92 % (PDF p. 3–4). 65 nm, maximum about 5 %. Rise and fall must be separated.
- [J] Prior art for "reference element → path" (our RO → path).
- **Meaning:** related work; κ support.

**Acharya et al. 2025, TDMR, DAAS**
- [S] STM 28 nm foundry age model: ΔVth = (M + α·C)·t^n (Eq. 9). Average error 2.5 %
  (PDF p. 1).
- Fig. 5, read off (PDF p. 4–5):

  | Device | 1.2 V: M | 1.2 V: C | 1.0 V: M | 1.0 V: C |
  |---|---|---|---|---|
  | PFET | about 27.3 | 10.9 | 10.4 | 4.2 |
  | NFET | 8.1 | 4.5 | 1.95 | 0.65 |

  C is labelled "(Mag.)".
- Table I(A), read from the rendered table: H-tree skew 0.0059–0.0091 "ps"; setup slack
  183.8–185.2 ps at a 1 ns period.
- [C] (M + 0.5C)/(M + C) = 0.82–0.88.
- [J] This is a foundry-model analogue at the same 28 nm node. The sign of C is ambiguous,
  and the fit gives non-zero ΔVth at α → 0. The skew units look wrong (section 10).
- **Meaning:** parameter (w).

### 9.3 Clock-network ageing

**Arasu et al. 2014, ISQED** [S] Section 5 table. [J] Gated or constant-level only.
**Meaning:** S10b scope.

**Lai et al. 2014, JETCAS, BTI gater** [S] Section 5 table. Short paths give very small
skew. **Meaning:** S10b scope.

**Grossi et al. 2019, JETTA, BTI clock deskew** [S] Section 5 table. [J] Δd is
proportional to delay, which is consistent with our proportional model.
**Meaning:** parameter context.

**Ramadan et al. 2024, IEEE Access, asymmetric clock tree** [S] Section 5. It assumes nets
do not age. [J] Not applicable to FPGA programmable routing. The Eq. 8/9 formulation
matches our A/B/C decomposition. **Meaning:** method cross-check.

**Ramadan et al. 2025, VLSI-SoC, mission profile** [S] Section 5. Margin 10 % against 5 %.
**Meaning:** optional realistic-use lifetime.

**Cho et al. 2024, patent US 2024/0137016** [S] Section 5 ([0038]). Scanned and OCR'd.
**Meaning:** mitigation for gated clocks.

### 9.4 Machine learning

**Klemme & Amrouch 2021, TCSI 68(6), ML reliability libraries**
- [S] Ridge regression per Liberty component. 14 nm FinFET calibrated to Intel. R² > 99 %,
  STA error ±0.5 %. ΔVth 40 against 60 mV gives 6.7 % less critical-path delay (8.5 % with
  variability) (PDF p. 8–9).
- [J] Needs foundry SPICE and Liberty; not applicable to FPGA.
- **Meaning:** irrelevant to method; context.

**Klemme & Amrouch 2022a, TCSI 69(5) 2142–2155, scalable ML under workload**
- [S]
  - Per-instance aged cells for the PULP RISC-V over 10 workloads. 2,272 estimators;
    combined R² 95.28 % (Fig. 3, p. 2148).
  - Workload guardband 70–82 % of worst case, prediction error < 0.1 % (Fig. 5, p. 2149).
  - Unseen-circuit error > 1 % on the EPFL "bar" circuit, caused by a poorly covered
    INV_X12 (coverage 7.14 %) (Fig. 13, Table IV, p. 2153–2154).
  - Coverage metrics: distance to centre, nearest neighbour, multi-estimator agreement
    (Sec. V-A, pp. 2150–2152).
  - Cost: about 4,200 h characterisation, 1 h training, 4 h inference (p. 2154).
- [J] An independent benchmark for the workload effect, and the coverage idea transfers.
- **Meaning:** parameter context (w); validation idea (coverage).

**Klemme & Amrouch 2022b, TCSI 69(12) 5233–5246, efficient learning strategies**
- [S] Duty-cycle→ΔVth curve; most duty cycles map to 10–23 mV (Fig. 1, p. 5234). Active
  learning cuts training samples by 77 %/64 % for 90/93 % accuracy (p. 5234). Guardband
  83.59 % (Bubblesort), 76.16 % (CRC32) of worst case. With 20 samples the error is 3–4 %
  and over-optimistic; with 100 samples < 1 % (Fig. 18, p. 5245).
- [J] Shows that an under-trained surrogate is *optimistic*: a risk, not a help, for a
  guardband.
- **Meaning:** counter-argument against ML; w context.

**Ye et al. 2024, TCAD 43(6) 1862–1871, TS-GNN ageing STA**
- [S] Nangate 45 nm. RelXpert labels, stress VDD 1.1–1.4 V, 0.5–15 years, 0.5–2 GHz; about
  72,000 points (p. 1867). Inference ≥ 300× faster (p. 1869). ADDER/FIFO critical path
  +31.21 %/+28.24 % after 10 years (p. 1870).
- [J] Simulation pessimism example; no silicon.
- **Meaning:** context (finding 4).

**Zhang et al. 2026, Microelectronics Reliability 186:116319, ATAN**
- [S]
  - Hybrid R-GCN/GAT, few-shot. MRE 2.31–5.54 % (Table 2, p. 5); 1.35 % at 100 shots
    (Table 4, p. 6).
  - Circuit-level critical-path error 1.80–2.53 %; top-10 overlap 83–97 %; the maximum
    path is identical for all circuits (Table 6, p. 7).
  - Simulation only (p. 5); data confidential (p. 8).
- [J] Its "the aged worst path is among the fresh top paths" observation agrees with our
  S11.
- **Meaning:** weak support for S11; no method use.

**Ghavami et al. 2021, FPL, MAPLE**
- [S] VTR 8 Stratix-IV-like architecture. 22 nm PTM at 0.7 V; MOSRA; T 10–120 °C, λ 0–1,
  t 0–10 years (p. 372). RMSPE 0.26–0.53 % (Table I), hard blocks 0.54–0.61 % (Table II),
  cRMSPE 1.01–1.10 % (Table III). The architecture choice changes after ageing, K4N9 to
  K4N10, at 10 years and 50 °C (Fig. 4, p. 373).
- [J] Architecture exploration, not user designs.
- **Meaning:** irrelevant to method.

**Karimi & Huang 2016, DFT, ML NBTI prognosis**
- [S] MARS regression per critical path. 45 nm Nangate, HSPICE MOSRA, 8 years, 25–75 °C,
  2,000 LHS samples. Mean errors 2.43–2.67 % (Table I), 2.57–3.15 % with process variation
  (Table II).
- **Meaning:** irrelevant.

**Vijayan et al. 2018, TCAD 37(5) 1064–1075, run-time stress monitoring**
- [S]
  - SAIF SP → ΔVth → aging-aware STA (pp. 1066–1067). SVR on flip-flop SPs; Pearson
    0.9784/0.9603 with 64 flip-flops and 0.9514/0.8993 with 8 (pp. 1071–1072).
  - A 1 ps sensor needs about 44 days to see a change after 3 years at 1 GHz (Fig. 1,
    p. 1066).
- [J] An ASIC instance of our SAIF→STA pipeline. Fig. 1 is a good citation for why
  board-based validation of decade-scale ageing within a project is impractical.
- **Meaning:** related work; justification.

**Hernandez-Martinez et al. 2022, TETC 10(3) 1546–1557, SVR RUL**
- [S]
  - GlobalFoundries 22 nm, Cadence reliability. 13-stage RO 20-year frequency loss 28.03 %
    (25 °C) to 45.38 % (100 °C) (Table 1, p. 1548); 21-stage RO 30.96–47.42 %
    (Table 2, p. 1549).
  - 100 % stress (p. 1553). Initial frequency 20.1 MHz with a 200 fF load (p. 1550).
  - RUL deviation: 90 % of cases within 0.2 years. A ±5 °C sensor error gives a worst case
    of 1.8 years (p. 1554).
- [J] An extreme simulation pessimism example (finding 4).
- **Meaning:** context.

**Narwariya et al. 2025, TCAD 44(5) 1833–1844, GPR IC age**
- [S] 32 nm PTM and Synopsys models, HSPICE MOSRA, 0–100 °C, 0.80–1.05 V, 20 years.
  "Accuracy within one month": 85.36 %/87.09 % (linear sampling) and 98.62 %/98.56 % (log
  sampling) (p. 1833). Not validated on real chips (p. 1842). Tables I–VI are images (no
  text).
- [J] GPR uncertainty is mentioned but not evaluated.
- **Meaning:** irrelevant (ML verdict).

**Chen et al. 2024, TODAES 29(5) art. 73, Wages (analog, 5 nm)**
- [S] One stimulus underestimates the worst ΔVth; industry uses 10 stimuli (p. 73:5,
  73:13). Domain-generalisation relabelling. GPR baseline average R² 0.319 at 1 year
  (Table 3, p. 73:19).
- [J] The lesson transfers: a few testbenches can underestimate worst-case stress. Our
  "idle → static bound" rule is the right safe fallback.
- **Meaning:** validation idea (coverage); limitation.

**Liu et al. 2017, IEEE TR 66(3) 603–612, model uncertainty in ADT**
- [S]
  - BMA over Wiener, Gamma and inverse-Gaussian degradation processes. AIC 458.5/439.8/443.1
    (Table I, p. 607). Posteriors 7.1e-5/0.8146/0.1854 (p. 609).
  - Medians differ by about 300 h at p = 0.5 and about 10,000 h at p = 0.99 (Table II,
    p. 610).
  - A mis-specified model gives coverage as low as 0.141 (Table III, p. 611).
  - Assumes the true model is in the set (p. 604).
- **Meaning:** statistics method; usable only for the time-law extrapolation (section 7c).

**Yu & Chang 2012, IEEE TR 61(1) 74–83, BMA for ALT quantiles**
- [S] Lognormal against Weibull. Extreme-quantile intervals do not overlap: the MLE of one
  model falls outside the other's 90 % interval (p. 76). The posterior weight was printed as
  0.084 (p. 79). BMA intervals are wider but have better coverage (Sec. VI, p. 82).
  Acceleration-relationship uncertainty is left to future work (p. 83).
- [J] Supports reporting envelopes for guardbands.
- **Meaning:** framing argument (finding 9).

---

## 10. Unreadable, missing or ambiguous items

- **Ebrahimi 2020 TCAD.**
  - Table V and Table III exist only as images (rendered p. 2986–2987; numbers above read
    from the render).
  - Table I contains an apparent typo "206 %" (340 K, Y = 40 %). Its duty-cycle trend is
    non-monotonic (310 K: 421 ps at Y = 10 % against 353 ps at Y = 50 %). It is unclear
    whether the values are delays or shifts.
  - E_AIT is not given numerically.
  - Absolute path delays are not reported; only clock frequencies (Table III).
- **Amouri 2012 FPT.** Fig. 3 axis text is garbled; no curve values were read.
- **Acharya 2025.**
  - The Fig. 5 values are my readings of a bar chart.
  - C is labelled "(Mag.)", so its sign is uncertain.
  - The Table I(A) skew is printed in "ps" at 0.0059–0.0091; the unit is likely wrong
    (ns?).
  - The text layer has no Table I values; they were read from the render.
- **Srinivasan 2006/2008.** The text layer is partly garbled, including the equations. The
  numbers quoted above are those that were legible.
- **Khaleghi 2020.** Table III glyphs are broken.
- **Khaleghi 2019.** Fig. 6(b) values are read off at plot resolution, about ±0.5 %.
- **Yabuuchi 2012.** The assumed DC ΔVth value was not re-checked for unit; not used.
- **Narwariya 2025.** Tables I–VI have no text layer.
- **Yu 2012.** Most equations, Table I (data) and Tables II–III (coverage) have no text
  layer. Only the prose numbers are quoted.
- **Cho 2024 patent.** OCR; no page breaks; cited by paragraph.
- **MAPLE.** Fig. 4 delay values were not read.
- **Arasu 2014, Lai 2014, Grossi 2019.** Values come from tables and text. Figure curves
  were not digitised.
- **No source in this set is missing from `sources/txt/`.** All 44 assigned files were
  present and read.

---

## 11. Suggested document edits (for the owner; no changes made)

1. `docs/PUBLISHABILITY.md` §1 table and §3c: add Ebrahimi & Navabi 2020 TCAD (and
   Ebrahimi 2016 DATE). Rewrite "nothing found that maps a measured commercial-FPGA drift
   model onto STA slack" as in section 3.
2. Paper, Related Work: add the Amouri p. 101 quotation and the Ebrahimi 6-month drift
   discussion (finding 2).
3. Paper, Results/Abstract: demote wp224 to a labelled lower bound. Report the activity
   effect with the sobas–naouss_mean band and the external benchmark of section 8.
4. Paper, Limitations: aged-slope effect (Lorenz) and wire-length dependence (Khaleghi
   2020). Note that the clock network is negligible for ungated clocks (section 5).
5. Study plan:
   - S11 → sufficiency bound;
   - S10b → one in-context run per part;
   - optional SDF over-clock emulation;
   - optional Monte Carlo sensitivity;
   - optional time-law averaging (section 7c).
