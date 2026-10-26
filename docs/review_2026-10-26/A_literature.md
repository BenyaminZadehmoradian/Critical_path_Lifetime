# A. Literature review, 2026-10-26 (new sources beyond the 51 already covered)

Scope: papers 2019-2026 (emphasis 2023-2026) on (a) measured ageing of commercial FPGAs, (b) ageing-aware
STA / guardband, (c) mitigation, (d) RO-to-path mapping, edge and LUT-pin effects, routing/logic ratio,
(e) dynamic vs static stress at 28 nm or below. A few pre-2019 papers are included where they give a
number the project lacks; they are marked "pre-2019".

Baseline: `docs/LITERATURE_REVIEW_2026-10.md`, `docs/PUBLISHABILITY.md`, `docs/STUDY_PLAN_2026-10-24.md`
(incl. results of plan run PLAN_20261025T081610Z), `docs/RELATED_CODE_REVIEW_2026-10.md`,
`docs/IDEA_AUDIT_2026-10.md`, `sources/INDEX.md`, `paper/references.bib`. Papers already there are not
re-reported unless something in them was missed (section 2).

Method: Exa web search and fetch (about 25 queries), Claude WebSearch, Consensus (1 query; the account
had 3 searches left), Crossref API (title search and DOI check for every citation below), Semantic
Scholar API (forward-citation chase of Cook FPL 2024, Coutet MR 2023, Sobas Micromachines 2024, Sobas MR
2023, Cook TRETS 2022, Ebrahimi TCAD 2020, Slimani 2017, Li 2022, Gaskin 2020, Amouri 2012, Ebrahimi
TC 2020, Khaleghi TVLSI 2019, Bender MR 2020), arXiv API, HAL API (Sobas deposits). Scite needs a paid
plan and OpenAlex's free daily budget was used up, so neither could be used. Open full texts were read
in their methods and results sections (listed per entry). Every DOI below was resolved on Crossref on
2026-10-26. Nothing below is cited from memory alone.

Notation as in the project: kappa = edge factor, r = routing/LUT relative degradation ratio,
rho = resource-mix factor, K = kappa*rho, w = dynamic-stress weight (static = 1).

---------------------------------------------------------------------------------------------------

## 1. Top 15 findings ranked by impact on the project

| # | Finding | Source(s) | What to do |
|---|---|---|---|
| 1 | **An independent 28 nm Xilinx dataset backs a DC1-like voltage law, not DC0's.** Zynq-7000 (Zybo, 28 nm HPL), BTI only: Ea = 0.52 eV, gamma = 17.2 /V at time-to-10 %-failure level, t^(1/4) law, no HCI/EM/TDDB up to 1.6 V. At drift-amplitude level (x n = 1/4) this is gamma ~4.3 /V and Ea ~0.13 eV. Coutet's own conversion (thesis Eq. 111, p.172) gives 18 /V and 0.6 eV from DC1, which matches. DC0 (1.23 /V) would give only 4.7 /V. | Bernstein, Bensoussan, Bender, MR 68 (2017) 91-97 (pre-2019, not in the 51); Coutet thesis pp.171-172 | Add it as a fourth dataset in the IDEA_AUDIT A1 table. It is the strongest published argument that the headline's DC0 amplitude at 1.0-1.05 V is pessimistic (IDEA_AUDIT what-if with gamma = 4.80 /V: 4.33 % at a 1.1 V anchor, 2.09 % at 1.3 V, 1.02 % at 1.5 V, against 5.21 %). Also run the sensitivity case "gamma_drift = 4.3 /V, Ea = 0.13 eV". |
| 2 | **A 28 nm duty-cycle dataset already sits in the project's own source.** Coutet measured 0/25/50/75/100 % duty at 25 Hz for 12,000 h (Figs. 98-99, pp.140-142; 8-16 RO per point). At high V a higher duty degrades more, at low V a lower duty does. The pure inverter chain is "insensitive to duty cycle". The claim "no 28 nm dynamic-stress weight" is therefore not true; the weight has simply not been extracted. | Coutet 2020 thesis (local PDF), Coutet MR 2023 (abstract: "BTI drifts modelled as a function of duty cycle") | Digitise Figs. 98/99 (and MR 2023 Fig. 7) at the lowest voltage, then w28(0.5) = nu(50 %) / max(nu(DC0), nu(DC1)). Feed it into S2 as model (e) "coutet_25Hz". Note that 25 Hz is slow toggling, so this gives an upper bound for MHz-toggling nets (finding 7). |
| 3 | **r may be as low as 0.2 at 16 nm, which is outside the project's [0.47, 0.67].** The same paper gives two values: LUT relative degradation about 5x routing (Fig. 16, L3_XB_I1 with equal LUT/routing delay; Long-Path RO with routing delay 15x the LUT delay but only 3x the degradation, so r ~0.2; Conclusions), and "two times lower" in the static model (Sec. 5.3, so r ~0.5). Routing shows larger edge *improvements* than LUTs. | Sobas & Marc, Micromachines 15(1):19 (2024), open | Widen r to [0.2, 0.67] or justify the choice. rho at the Vivado shares (f_path 0.74, f_RO 0.64): 0.84 at r = 0.2 against 0.92 at r = 0.47. The envelope's low end becomes kappa*0.2. Quote the internal 0.2 vs 0.5 inconsistency. |
| 4 | **There is a silicon-measured LUT-pin delay table for UltraScale+.** It allows a board-free test of Vivado's 16 nm pin booking. Regression on 5103 RO: A1 104, A2 91, A3 69, A4 62, A5 31, A6 14 ps (Table 3); stage increments 13/22/7/31/17/14 ps. Vivado also *underestimates* routing-dominated ROs (Long Path, L3_XB_I5), Fig. 5b. | Sobas Micromachines 2024 | Extract the same quantities from Vivado on xczu3eg (site-pin delays A1..A6, LUT arc). Compare the ratio A1/A6 (silicon 7.4x) and the differences. This is the 16 nm counterpart of the 7-series prjxray table (RELATED_CODE_REVIEW §2.1) and bears directly on the pin finding and on the net-share proxy for rho. |
| 5 | **Direct measurement of routing BTI on UltraScale+ near nominal, with edge resolution.** ZCU102, factory-new, 60 degC oven, 200 h static burn: (fall - rise) delay difference ±1-2 ps per 1000 ps of route (0.1-0.2 %), proportional to route length (1/2/5/10 ns routes). Recovery is asymmetric: burn-1 routes recover in 30-50 h, burn-0 routes take >200 h. On AWS F1 (Virtex UltraScale+; about 4 years in service per the authors) only ±0-0.2 ps per 1000 ps, about 10x less. | Drewes et al., ASPLOS 2024 (Pentimento), open arXiv | (i) A routing-only, per-edge check of the Sobas routing model at 60 degC / ~0.85 V / 200 h: compute the predicted fall-rise difference with `params/sobas2023_zynqusp_16nm.yaml`. (ii) Evidence that kappa for routing is near the single-edge limit under static stress. (iii) Field-aged parts show strongly reduced increments, consistent with t^n. (iv) A cited mitigation: periodic data inversion. |
| 6 | **The time exponent is correlated with Ea, which can explain the disputed temperature slope.** In the 16 nm MTOL data (Bender 2020), n varies from RO to RO under identical stress (m = 5.30 / 3.83 / 2.80, i.e. n = 0.19 / 0.26 / 0.36) and drifts with T. The apparent Ea falls from 0.49 to 0.08 eV once n(T) is used. The baseline (S0) ambiguity biases n (Micromachines 16:1055). | Bernstein, Micromachines 17(8):903 (2026), open; Bernstein MR 181 (2026) 116147 (paywalled); Bernstein Micromachines 16(9):1055 (2025), open | The Coutet (0.089 eV) vs Slimani (0.21 eV) vs Gehrer (0.15-0.17 eV) dispute may partly reflect different n at different T. Add a sentence and one sensitivity run: per-T n from Coutet Table 26 vs a single n. Also supports the n-band for the 20-year extrapolation. |
| 7 | **The dynamic weight depends on toggle frequency, not only on static probability.** Sobas (16 nm, 20,000 h): "for dynamic stress, degradation decreases when frequency of stress signal increases" (100 Hz worst). Li 2022 (28 nm 7-series): at 25/50/75 % duty, 25 % > 50 % > 75 %; the effect is stronger at 300 MHz than 10 MHz and at 100 degC. Coutet treats 25 Hz as HCI-free BTI. | Sobas & Marc ESREF 2025 (HAL hal-05323090; conference version of MR 116048, which was read before but this detail not recorded); Li et al. Sensors 2022 Figs. 5-6 | S2 refinement: use the SAIF toggle count (TC/T) too. Nets toggling below ~kHz (control or configuration registers) get w close to 1 even when SP is ~0.5. Report the share of path nets in that class. |
| 8 | **Device-level AC/DC anchor:** a 50 % duty AC stress gives 30-40 % of the DC Delta-VT (1 µs measurement delay). The ratio is flat for duty 10-90 %, rises sharply above 90 %, and is independent of stress time and voltage. | Reisinger et al., IIRW 2010 (pre-2019), open | Gives physics support for w ~0.3-0.45 (Sobas 1/3, Naouss_worst 0.34-0.45) and shows WP224's 0.1 as the outlier. It also supports the S2 binary "quasi-static band" (SP > 0.9 or < 0.1). Cite it next to WP224. |
| 9 | **28 nm HKMG RO, static vs dynamic, near nominal:** "similar degradation levels" in the bulk of the stress maps, dynamic lower in the centre, and dynamic higher by ~10 % only at >=2.1 V and >100 s (HCD). A static RO stresses one device per stage while a dynamic one stresses all at 50 %. Equal RO-level drift therefore implies a per-device AC/DC of ~0.5 (my inference). A foundry PDK without recovery over-predicts dynamic RO ageing. | Diaz-Fortuny et al., Micromachines 15(6):769 (2024) (marked "low relevance" before; it is relevant to (e)); Sangani et al., TDMR 23 (2023) 346-354 (accepted version open) | A 28 nm (non-FPGA) cross-check of the S2 band. It also argues that `naouss_mean` (rise+fall almost duty-independent) is the physically expected RO-level behaviour. |
| 10 | **Asymmetric clock-tree ageing: formulas and magnitudes.** Aged setup and hold slack with separate launch/capture derates (Eqs. 4-9). Example: delta_L = 2 %, delta_C = 10 % gives setup degradation 90.8 ps and hold degradation 22.4 ps. Three causes: clock gating, cell-vs-net delay asymmetry, useful skew. BTI-Gater measured up to 17 ps of BTI skew on commercial processors. | Ramadan et al., IEEE Access 12 (2024) 177781-177794, open; Lai et al., JETCAS 4 (2014) 180-189; Arasu et al., ISQED 2014 484-489 | Use them as the analysis template for S10b. Caveat: these ASIC papers assume nets do not age, but FPGA clock routing contains active buffers, so Vivado's clock "net" segments must be derated too. A BUFGCE-gated domain is the FPGA analogue of the clock-gating case and is worth one S10b variant. |
| 11 | **Vendor guardband scale, measured on a current AMD device:** Versal VCK190 under high-activity workloads shows 18-31 % frequency headroom even with droops of ~100 mV. On ZU+ silicon, Vivado's mean (fast_max + slow_max)/2 is 1.21x the measured falling-edge delay ("21 % margin"). | Iyer, Pawar, Gaitonde (AMD), Rao, ICFPT 2024; Sobas Micromachines 2024 Sec. 5.5 | Strengthens the "double counting / hidden allowance" paragraph with a 2024 AMD-coauthored number and a definition of Vivado margin different from the project's silicon/Slow ratio (~0.5). Reconcile the two definitions in the text. |
| 12 | **Rejuvenation on commercial FPGAs:** stressed 40 nm FPGAs returned to within 90 % of their original margin after active and accelerated recovery (high T, negative V) lasting 1/4 of the stress time. The "irreversible" part becomes partly reversible with suitable scheduling. | Guo, Burleson, Stan, DAC 2014; Guo & Stan, ASP-DAC 2016 (pre-2019) | Mitigation section: contrast with Cook/Gaskin (no recovery on 7-series after >170 degC) and Pentimento (recovery in 30-200 h at 60 degC). Negative bias is not available to FPGA users; idle-high-T is. The project's recovery = 0 assumption stays conservative. |
| 13 | **16 nm, 1000 h at 100 degC / 1.0625 V:** drifts below 0.5 %, n = 0.28-0.35; LUT ROs age more under static (DC0, DC1, 100 Hz) than under high-frequency stress; **routing (Long Path) ROs age most under DC1 and least under DC0**, the opposite polarity to LUTs. | Sobas, Airimitoaie, Marc, MR 138 (2022) 114698, open on HAL (not in the bib) | Implies that rho depends on the logic value a net holds: a net held at 0 ages its LUT more and its routing less. Add rho(SP) as a sensitivity in the activity analysis. Also cite as the 16 nm short-time n (0.28-0.35) against the 20,000 h n (0.20-0.24). |
| 14 | **Burn-in thermal-control architecture changes the delivered stress:** on an FPGA aging-slack sensor at 1.3 V and a 115 degC die target, the mean Tj differed by 9.37 degC between bang-bang and PID ovens, giving 1.65x in AF at Ea = 0.7 eV. T and V explain 92 % vs 59 % of slack variance. | Alencar et al., SBCCI 2026 (follow-up of Nogueira SBCCI 2025) | Supports the decision to use SYSMON/XADC junction temperature in the minimal validation experiment (PUBLISHABILITY §6). Also a reviewer argument that oven or plate temperatures (Slimani) carry an AF error of this order. |
| 15 | **No follow-up to Cook & Goeders FPL 2024 exists (2026-10),** and no 2019-2026 *measured* ageing paper was found for Intel/Altera Agilex/Stratix 10/Cyclone V/10, Lattice, Microchip PolarFire or Versal fabric (only lifetest FIT reports and the Versal timing-margin paper above). FPL 2024 has zero citing papers on Semantic Scholar, and the BYU CCL list shows none. | negative search result | Can be stated in the paper: "to our knowledge the only fine-grained LUT-pin ageing data on 28 nm remain Cook 2024 / Cook thesis". The Intel side stays vendor-statement-only (WP-01139, Altera reliability report). |

---------------------------------------------------------------------------------------------------

## 2. Things missed inside sources already covered

### 2.1 Coutet 2020 thesis (local PDF `sources/coutet2020_thesis.pdf`)
* **Duty-cycle data at 28 nm** (Sec. 3.3.2.1.3, pp.140-142, Figs. 98-99): duty 0, 25, 50, 75, 100 % at
  25 Hz; 16 RO / 4 DUT at 115 degC & 1.5 V, 8 RO / 2 DUT otherwise; n of all conditions 0.2-0.3. Text: at
  high voltage, higher duty degrades more; at low voltage, lower duty degrades more, with much smaller
  drifts. Coutet attributes this to combined NBTI + PBTI with different gamma. The pure inverter chain is
  little sensitive to duty; buffer chains are. **Use:** finding 2. The dynamic weight extracted at the
  lowest voltage (1.0-1.1 V) is the only same-node FPGA value available. Since the worst *static* polarity
  flips with voltage, the "worst of DC0/DC1" envelope should be taken at the operating voltage. The
  project already does this by using DC0 near nominal, but the paper should state the reason.
* **TTF-level acceleration (Table 29, p.172) and the drift/TTF identity (Eq. 111):** Ea_stat = Ea_drift/n,
  gamma_stat = gamma_drift/n; from the DC1 drift fit Coutet obtains 0.6 eV and 18 /V, and from the MLE on 432
  RO (39 FPGAs, DC1, buffer chains, Table 28) 0.81 eV and 11.9 /V. **Use:** finding 1. This is the bridge
  that makes Bernstein's FIT-level numbers comparable with the drift parameters.
* Coutet p.172 states: "if the frequency of a test RO drifts by 10 %, the maximum frequency of any path
  (including the critical one) drifts by 10 %", i.e. K = 1 by assertion. Quote it as the explicit
  statement of the assumption the project bounds.

### 2.2 Sobas & Marc, Micromachines 15(1):19 (2024), open — read in full (Secs. 3-5, Tables 2-4)
Cited in the paper but the following was not used:
* r: about 5x (Fig. 16, Conclusions) and 2x (Sec. 5.3) → finding 3.
* Table 3 silicon LUT-input delays → finding 4.
* Fig. 5b: Vivado underestimates the delay of routing-dominated ROs (LP, L3_XB_I5) on all nine FPGAs.
  So Vivado's net share *underestimates* the physical routing share on 16 nm, the opposite of the
  7-series direction assumed in `params/path_mapping_factors.yaml` ("Vivado's net fraction OVERSTATES the
  true routing share"). The two are not necessarily contradictory: Vivado books pin delay as net on
  7-series, while on ZU+ the absolute routing delay is low. Both should be stated.
* Sec. 5.5: Vivado critical time = (fast_max + slow_max)/2 = 1.21x measured → 21 % margin. Measured worst
  drift ~2 %. Half the ROs reach the Vivado limit after ~10^6 years (115 degC, 1.15 Vnom).
* Table 4 (16 nm, model 10): degradation LUT gamma 4.21 /V, Ea 0.31 eV, b 0.27; ROUT 5.17 /V, 0.29 eV, 0.29.
  Improvement LUT 5.98 / 0.31 / 0.24; ROUT 3.16 / 0.34 / 0.29.
* Table 2: the 16 nm RO model vs Coutet's Artix model; ZU+ degradation 10x lower at Vnom / 25 degC and
  1.5x lower at 1.2 Vnom / 115 degC.
* Dynamic model (Eqs. 16-19): recovery fraction RF = 1/(1 + B (t_rec/t_stress)^beta) per level, with B0,
  B1, beta0, beta1 as 2nd-order polynomials in T and V (values not printed). Duty cycle "no significant
  effect" on RO frequency at 100 MHz (Fig. 7a); no frequency effect on amplitude in the routing model
  (Fig. 21).
* Methods: Vivado ML 2023.2; 9 FPGAs (ZU3EG on Ultra96-V2); 25-115 degC, Vnom 0.85 V to 1.3 Vnom
  (Table 1); 21 stresses (DC0, DC1, 100 Hz-1.5 GHz, duty 0.1-0.9); 8000 h.

### 2.3 Li et al., Sensors 22(12):4439 (2022), open — re-read Secs. 3-4
* Stress: DC0, DC1, 50, 100, 300 MHz; duty 25/50/75 %; LUT as BUFFER/AND/XOR/INV; 1.1 V; 24 devices (part
  not stated); CT = 0.9375 AT + 15.
* Sec. 4.2.2: 25 % duty > 50 % > 75 % in degradation, stronger at 100 degC and at 300 MHz than at 10 MHz.
  Sec. 4.2.1: "no regularity in degradation caused by dynamic AC stress" (NBTI and HCI frequency trends
  oppose). The γ = 6-8 and Ea = 1.5 eV of Table 1 are literature values (project note confirmed).
* **Use:** Fig. 5 (DC vs MHz) and Fig. 6 (duty) can be digitised for a second 28 nm 7-series dynamic/static
  ratio. These are averages over 6 CUTs and the stress level behind the 1.8 %/0.9 % is still not stated.

### 2.4 Diaz-Fortuny et al., Micromachines 15(6):769 (2024), open — previously "low relevance"
Read in full (Secs. 2-4). imec 28 nm HKMG (0.9 V nominal) test chip, 51-stage RO at ~1.8 GHz, NAND-gated
for dynamic (closed loop) vs static (open loop) stress; eMSM 60 ms-3000 s, stress 1.0-2.4 V, 100 s recovery
with 100 µs delay; on-chip heater anneal to 325 degC; Delta-f resolution ~0.03 %. Static vs dynamic: similar
in the bulk of the stress maps (Fig. 11), less degradation for dynamic in the map centre, ~10 % more for
dynamic only at >=2.1 V and >100 s (HCD). Low-voltage pre-stress anneals ~50 % at 25 degC (Fig. 13a).
**Use:** finding 9 (dynamic weight at 28 nm, non-FPGA) and recovery (room-temperature recovery of
low-voltage BTI can be large; measurement delay matters).

---------------------------------------------------------------------------------------------------

## 3. New papers by topic

Format: citation (DOI) | access | what was measured or modelled | usable numbers | how it improves
the project.

### (a) Measured ageing of commercial FPGAs

**A1. J. B. Bernstein, A. Bensoussan, E. Bender, "Reliability prediction with MTOL", Microelectron.
Reliab. 68 (2017) 91-97, 10.1016/j.microrel.2016.09.005** (pre-2019).
Access: accepted manuscript readable at https://www.sciencedirect.com/science/article/am/pii/S0026271416303341
(read in full).
Measured: Spartan-6 XC6SLX9 (45 nm, Mojo) and Zynq-7000 (28 nm HKMG HPL, Zybo, 1.0 V nominal); 140 ROs from
3 to 4001 stages (~200 kHz-700 MHz), oscillating during stress (dynamic stress, no recovery window);
oven; -50 to 150 degC; core up to 2.4 V (45 nm) and 1.3-1.6 V (28 nm, Fig. 5 of the chapter version);
100-200 h per test (some 1000 h).
Numbers (Table 1): 28 nm BTI Ea 0.52 eV, gamma 17.2 /V (FIT = e^{gamma V} e^{-Ea/kT}); 45 nm BTI 0.52 eV /
3.8 /V; 45 nm HCI -0.4 eV / gamma 22.7 (power law), EM 1.24 eV / 3.8. 28 nm: no HCI, no EM, no TDDB,
degradation proportional to t^(1/4), "no effect of frequency". Transition in F/F0 vs T near 60 degC on
28 nm (ballistic-transport hypothesis).
Use: finding 1. For a t^n drift and a fixed failure criterion, A ∝ FIT^n, so the amplitude level is
gamma ≈ 17.2 × 0.25 = 4.3 /V and Ea ≈ 0.13 eV. Compare Coutet DC1 4.80 /V / 0.160 eV, DC0 1.23 /V / 0.089 eV,
Sobas 16 nm 2.96-3.16 /V. This also counters the reviewer claim "HCI at 28 nm is ignored" (none up to 1.6 V
in an independent dataset) and supports the frequency-independent dynamic weight. Caveat: FIT is defined by
extrapolation to 10 % with the 1/4 law, and the voltages are far above nominal.
Related (chapter, open): J. B. Bernstein, "Reliability Prediction Considering Multiple Failure
Mechanisms", IntechOpen 2017, 10.5772/intechopen.69500. Sec. 3: n = 4 (t^(1/4)) fits 28 and 20 nm;
1000 h data at 1.3-1.6 V, 30 and 120 degC.

**A2. C. Drewes, O. Weng, A. Meza, A. Althoff, D. Kohlbrenner, R. Kastner, D. Richmond, "Pentimento: Data
Remanence in Cloud FPGAs", ASPLOS 2024, pp. 862-878, 10.1145/3620665.3640355.** Open: arXiv
https://arxiv.org/abs/2303.17881 (read Secs. 3, 5-8).
Measured: (Exp. 1) factory-new ZCU102 (XCZU9EG) in a 60 degC forced-convection oven, 64 routes (16 each
at 1000/2000/5000/10000 ps nominal delay), 200 h static burn at a random value, then 200 h at the
complement. (Exp. 2-3) AWS F1 (Virtex UltraScale+ VU9P per AWS documentation, part not stated in the paper), eu-west-2, about 4 years in service, 63 W heater design, 200 h burn,
25 h recovery. TDC sensor; 2.8 ps per bit; ~10 ps precision; quantity = (fall - rise) transition delay.
Voltage: board default (not stated).
Numbers: after 200 h, ±1-2 / 2-3 / 5-6 / 10-11 ps for 1/2/5/10 ns routes (≈0.1-0.2 %, linear in length).
Burn-1 routes recover to t0 within 30-50 h; burn-0 routes need >200 h. AWS: ±0-0.2 / 0-0.4 / 0-1 / 0-2 ps.
OpenTitan Earl Grey route lengths on Virtex UltraScale+: up to ~4 ns (Table 1).
Use: finding 5. (i) The only per-edge, routing-only BTI measurement on 16 nm near nominal T; a test case
for the Sobas routing edge model. (ii) Edge-asymmetric recovery (NBTI vs PBTI) argues that a recovery
credit should be edge-specific. (iii) Older field parts show ~10x smaller 200 h increments, consistent
with the t^n law: like Lanzieri, it is time-dependence-only evidence. (iv) Mitigation ideas: hourly
inversion, partial-reconfiguration relocation (a wear-levelling analogue).

**A3. J. Sobas, T.-B. Airimitoaie, F. Marc, "Development of a high accuracy and stability test bench for
ageing measurement of 16 nm FinFETs based FPGA", Microelectron. Reliab. 138 (2022) 114698,
10.1016/j.microrel.2022.114698.** Open: https://hal.science/hal-04017664/document (read in full).
Measured: XCZU3EG (Ultra96-V2), 567 RO (8 LUT architectures of 13 stages + 2-stage long-path routing ROs),
21 stresses; 1000 h at 100 degC, Vnom + 25 % (~1.065 V); T regulated ±0.05 degC, V ±3.9 mV; GPS reference;
accuracy 0.9e-4.
Numbers: drifts <0.5 %; n = 0.28-0.35; LUT ROs: DC0 / DC1 / 100 Hz > MHz-GHz stress; long-path ROs: max
for DC1, min for DC0. Table 1 lists earlier FPGA ageing tests (incl. a ZynqUS+ test at 1.3 V, 107 degC,
0.33 % in 100 h).
Use: finding 13 (SP-dependent rho, opposite LUT/routing polarity); short-time n for the n band; a citation
for the measurement-floor discussion.

**A4. J. B. Bernstein, "Hidden Order in the Apparent Chaos of Bias Temperature Instability",
Micromachines 17(8) (2026) 903, 10.3390/mi17080903.** Open (read in full).
Re-analysis of the 16 nm FinFET MTOL dataset of Bender et al. 2020 (already cited as bender2020).
Numbers: three identical neighbouring ROs under identical stress give m = 5.30, 3.83, 2.80 (n = 1/m =
0.19, 0.26, 0.36); the mean n has a systematic 1/T trend (Fig. 3); conventional Ea 0.49 eV vs 0.08 eV with
the measured n(T).
Companions: J. B. Bernstein, "Power-Law Reliability Plotting for Microelectronics", Micromachines 16(9)
(2025) 1055, 10.3390/mi16091055 (open; baseline S0 ambiguity can bias m and the extrapolated TTF by orders
of magnitude). J. B. Bernstein, "Lifetime projection for BTI assuming non-constant power law exponent",
Microelectron. Reliab. 181 (2026) 116147, 10.1016/j.microrel.2026.116147 (paywalled; not read).
Use: finding 6. Also a reviewer argument against Lanzieri-type n inference with unknown t0 (the project
already notes "unknown time-zero" for Lu & Jenkins).

**A5. D. Alencar, A. Barros, A. Pamplona, A. Grangeiro, L. Nogueira, J. Silveira et al., "Quantifying the
Effect of Burn-In Thermal Control on Delivered Acceleration Factor and On-Chip Slack-Sensor Fidelity in an
FPGA Target", SBCCI 2026, pp. 1-5, 10.1109/SBCCI69725.2026.11706782.** Paywalled (abstract only).
Numbers: 80 degC oven air, 1.3 V, 115 degC die target, 23.08 h; bang-bang vs PID: Delta-Tj = 9.37 degC →
AF ratio 1.65 (Ea 0.7 eV; 711 h vs 1182 h equivalent at 55 degC); V-rail SD 1.7x; T + V explain 92.1 % /
59.2 % of slack variance. Device: probably the Artix-7 Nexys 4 DDR of Nogueira 2025 (to be checked).
Use: finding 14.

**A6. M. Dhyani, T. Avraham, J. B. Bernstein, E. Bender, "Cross Comparison Between Thermal Cycling and
High Temperature Stress on I/O Connection Elements", Micromachines 17(1) (2026) 88, 10.3390/mi17010088.**
Open (abstract and introduction read). Spartan-6 I/O paths with shorted pins; 80-120 degC dwell vs 80-140 degC
cycling; power-law resistance drift; Ea ≈ 0.62 eV (dwell, on-die I/O) vs ≈1.3 eV (cycling, package).
Use: low. One sentence for the "I/O and package are out of scope" limitation.

**A7. C. Guo, M. Dou, Z. Wang, Z. Ren, Q. Zhang, "Research on the method of efficiently extracting the
activation energy and acceleration coefficient of ROPUF using gate voltage and temperature stress",
Microelectron. Reliab. 182 (2026) 116183, 10.1016/j.microrel.2026.116183.** Paywalled; no abstract
available. It cites Coutet 2023. It may contain a further FPGA Ea/gamma extraction; download to check
the device.

**A8. E. Bender, J. B. Bernstein, D. Boning, "The Effects of Process Variations and BTI in Packaged FinFET
Devices", IRPS 2023, 10.1109/IRPS48203.2023.10117980.** Paywalled (abstract). The variance of RO TTF grows
with scaling over three generations; there is a precision limit for TTF averaging. Use: population or
spread argument at 16 nm (A8 in IDEA_AUDIT).

**A9. B. Babaei, D. Koch: "Tunable Fine-grained Clock Phase-shifting for FPGAs", FPL 2022, pp. 384-390,
10.1109/FPL57034.2022.00064 (88 fs phase step on UltraScale+); "Ph.D. Project: ManAge", FCCM 2024,
pp. 239-240, 10.1109/fccm60383.2024.00054.** Method papers behind Babaei 2026 (already covered). Use:
cite as the measurement method if a sub-ns path validation is proposed. Paywalled (IEEE).

**A10. Field and vendor lifetest (2023-2025):** Altera's reliability report (the "2025 Reliability
Monitoring Report" is already in the bib). Its life-test Table V lists dynamic (clocked) lifetest for Cyclone III
onward and static for Stratix II/Cyclone II; Agilex 10 nm 72.2 FIT (1 fail), Stratix 10 16.9 FIT,
28 nm LP 12.0 FIT at 70 degC; life test at 125 degC, 1.1 x Vmax; useful life 100,000 h. Use: the paper can
note that Altera's HTOL is a *dynamic* stress for the relevant families, so passing it says nothing about
the static-stress envelope. URL seen: https://docs.altera.com/api/khub/documents/4Qfw4WxouRJJWe6i7VMDLw/content

### (b) Ageing-aware STA, guardband, clock-tree and hold ageing

**B1. F. Ramadan, M. Ganaeim, M. Ella, F. Gabbay, "The Impact of Asymmetric Transistor Aging on Clock
Tree Design Considerations", IEEE Access 12 (2024) 177781-177794, 10.1109/ACCESS.2024.3506059.** Open
(read Secs. II-V).
Modelled: setup/hold slack with launch/capture BTI derates d_L, d_C (Eqs. 4-9); GPGPU blocks (Volta V100,
RTX 2060 units) with useful skew and clock gating.
Numbers: delta_L = 0.02, delta_C = 0.10 → setup degradation +90.8 ps, hold +22.4 ps (Table 2 example).
Hold violations appear only with useful skew plus cell/net asymmetry (I-EXU 8, RF 4, FPU 7; WNS about -1 ps).
FPU setup WNS goes from -270 to -348 ps.
Use: finding 10. Template for S10b (in-context BUFG). Point out the FPGA difference: clock routing is
active, so "nets don't age" does not transfer.
Follow-up: F. Ramadan, M. Ella, F. Gabbay, "Mission Profile-Driven Transistor Aging Modeling and
Simulation Flow", VLSI-SoC 2025, 10.1109/VLSI-SoC64688.2025.11421718 (paywalled; variable-temperature
mission profiles). Use: supports replacing the constant 100 degC by a mission profile (S8 shows
self-heating <2 degC, but ambient profiles matter).

**B2. S. Arasu, M. Nourani, F. Cano, J. M. Carulli, V. Reddy, "Asymmetric aging of clock networks in power
efficient designs", ISQED 2014, pp. 484-489, 10.1109/ISQED.2014.6783365.** Paywalled. 45 nm test-chip
validated asymmetric-ageing model; S3A static asymmetric-ageing analysis; setup and **gross hold** violations;
**pulse-width compression** affecting half-cycle paths. Use: S10b and the scope statement (half-cycle
paths excluded, as in IDEA_AUDIT A2).

**B3. L. Lai, V. Chandra, R. C. Aitken, P. Gupta, "BTI-Gater: An Aging-Resilient Clock Gating
Methodology", IEEE JETCAS 4 (2014) 180-189, 10.1109/JETCAS.2014.2315882.** Paywalled. N/PBTI skew of up
to 17 ps on commercial processors; alternating the idle level of the gated clock balances the duty to ~50 %.
Use: magnitude anchor for clock-skew ageing; FPGA analogue = BUFGCE idle state.

**B4. J. B. Velamala, K. B. Sutaria, V. S. Ravi, Y. Cao, "Failure Analysis of Asymmetric Aging Under
NBTI", IEEE TDMR 13 (2013) 340-349, 10.1109/TDMR.2012.2235441.** Paywalled. Asymmetric (non-recovering)
delay shift; timing violations are sensitive to the standby regime. Use: supports C9 / S4 (idle returns
to the static bound).

**B5. M. Grossi, M. Omaña, "Impact of BTI Aging Phenomenon on Clock Deskew Buffers", J. Electron. Test.
35 (2019) 261-267, 10.1007/s10836-019-05788-x.** Paywalled. Use: one sentence in S10b related work.

**B6. K. B. Sutaria, P. Ren, A. Mohanty, X. Feng, R. Wang, R. Huang et al., "Duty cycle shift under
static/dynamic aging in 28nm HK-MG technology", IRPS 2015, 10.1109/IRPS.2015.7112785** (pre-2019).
Paywalled. 28 nm HK-MG NBTI/PBTI/CHC calibration; duty-cycle shift monotonic under static stress,
converging to 50 % under dynamic stress; PBTI speeds up the shift. Use: (i) kappa for toggling nodes
tends to 1 (edge shifts balance), so the kappa = 1.56 static value is a worst case for active nets;
(ii) pulse-width ageing of clock trees at 28 nm.

**B7. F. Klemme, H. Amrouch, "Scalable Machine Learning to Estimate the Impact of Aging on Circuits Under
Workload Dependency", IEEE TCSI 69 (2022) 2142-2155, 10.1109/TCSI.2022.3147587.** Paywalled
(abstract). Workload-specific aging libraries; STA guardband error <0.1 %; **guardband up to 30 % lower
than worst case**. Use: ASIC precedent for the project's activity-aware margin reduction (C4: 7-90 %
depending on weight). The ranges are comparable.

**B8. L. C. Acharya et al., "DAAS: Differential Aging-Aware STA for Precise Timing Closure With Reduced
Design Margin", IEEE TDMR 25 (2025) 810-819, 10.1109/TDMR.2025.3603098.** Paywalled (abstract). ST 28 nm;
ECSM coefficients updated from one MOS ageing simulation; Liberty output for PrimeTime; 2.5 % error vs full
ageing simulation. Use: related work for "aged delays inside a commercial STA" (with Karapetyan 2015).

**B9. D. Sangani, J. Diaz-Fortuny, E. Bury, J. Franco, B. Kaczer, G. Gielen, "Modeling Analysis of
BTI-Driven Degradation of a Ring Oscillator Designed in a 28-nm CMOS Technology", IEEE TDMR 23 (2023)
346-354, 10.1109/TDMR.2023.3288380.** Open accepted version:
https://digital.csic.es/bitstream/10261/418991/1/TDMR_final_accepted_version.pdf (read in full).
Measured: commercial 28 nm bulk CMOS; 2500 pFET/nFET device arrays (50 devices per condition, 1-100 s,
25 degC); 51-stage RO (~2 GHz) static vs dynamic, 1.4-2.4 V, 60 ms-3000 s, eMSM 100 µs delay.
Numbers: PDK model agrees with static RO ageing up to 1.8 V and over-estimates dynamic RO ageing (no
recovery in the PDK). The time exponent beta_acc first falls with V, then rises above 2.0 V (static) and
above 1.8 V (dynamic, HCI). Time-0 and time-dependent variability are averaged out in a 51-stage RO.
Companion: IRPS 2023, 10.1109/IRPS48203.2023.10118026 (mobility degradation matters; paywalled).
Use: finding 9; a reviewer counter-argument that a foundry ageing model (if Xilinx uses one) without
recovery would be pessimistic under dynamic stress.

**B10. A. S. Iyer, N. Pawar, D. Gaitonde, N. Rao, "Sensing Timing Margin Contingencies in the
Programmable Fabric of FPGAs", ICFPT 2024, 10.1109/ICFPT64416.2024.11113452.** Paywalled (abstract).
Versal VCK190, soft digital sensor; droops of ~100 mV; **18-31 % frequency headroom** across high-activity
designs. Use: finding 11.

**B11. A. Krishnan, F. Cano, C. Chancellor, V. Reddy, Z. Qi, P. Jain, "Product drift from NBTI:
Guardbanding, circuit and statistical effects", IEDM 2010, 10.1109/IEDM.2010.5703294** (pre-2019).
Paywalled; already flagged as optional in the old review. The RO-vs-product drift ratio would be a direct
prior for K. Download if possible.

### (c) Mitigation

**C1. X. Guo, W. Burleson, M. Stan, "Modeling and Experimental Demonstration of Accelerated Self-Healing
Techniques", DAC 2014, 10.1145/2593069.2593162; X. Guo, M. R. Stan, "Work hard, sleep well - Avoid
irreversible IC wearout with proactive rejuvenation", ASP-DAC 2016, pp. 649-654,
10.1109/ASPDAC.2016.7428085** (pre-2019). Paywalled; slides open at
https://www.aspdac.com/aspdac2016/technical_program/pdf/7A-4.pdf. 40 nm commercial FPGAs, 75-LUT RO CUT,
thermal chamber; high-T and negative-V accelerated recovery; return to within 90 % of the original margin
with rejuvenation for 1/4 of the stress time; ">60x design margin reduction" claimed for 10 years.
Use: finding 12.

**C2. B. Khaleghi, B. Omidi, H. Amrouch, J. Henkel, H. Asadi, "Stress-aware routing to mitigate aging
effects in SRAM-based FPGAs", FPL 2016, pp. 1-8, 10.1109/FPL.2016.7577341** (requested in the study plan;
pre-2019). Open author copy: https://cseweb.ucsd.edu/~bkhalegh/papers/FPL16-Aging.pdf. Simulated
(routing mux stress); -41 % average stress time, -18.3 % ageing-induced routing delay, +130 % lifetime.
Use: S4 related work; not measured.

**C3. B. Khaleghi, S. Salamat, T. Rosing, "Revisiting FPGA Routing under Varying Operating Conditions",
ICFPT 2020, 10.1109/ICFPT51103.2020.00022.** Paywalled (abstract). Switch-box wire lengths differ in V/T
and degradation sensitivity; condition-aware P&R. Use: supports r depending on wire type (Cook: VLong12
behaves differently), i.e. rho should depend on the routing composition of the path.

**C4. Pentimento mitigation (A2, Sec. 8):** periodic inversion of long-held values (e.g. hourly),
shuffling, relocation by partial reconfiguration. These are the FPGA-user equivalents of S4's keep-alive.
Inversion balances the duty to 50 %, which according to Sobas/Naouss gives about 1/3 (worst edge), not 0.1.

**C5. Already listed in the old review as not needed:** BAS (MR 2022, 10.1016/j.microrel.2022.114820),
Ada-FA (JIOT 2024, 10.1109/JIOT.2024.3361036). No change.

### (d) RO-to-path mapping, edges, LUT pins, routing/logic

* Sobas Micromachines 2024: r = 0.2-0.5; silicon LUT-pin table; Vivado underestimates routing-dominated
  delay (sections 2.2 and 1, items 3-4).
* Pentimento: routing edge asymmetry 0.1-0.2 % at 200 h / 60 degC; scales with length, so per-length
  relative ageing is constant across 1-10 ns routes (no length dependence of r on 16 nm in this range;
  contrast Wang 2015 at 65 nm, where r falls with length).
* Sobas MR 2022: routing ROs age most under DC1, LUT ROs under DC0 → SP-dependent rho.
* Sutaria IRPS 2015: dynamic stress drives the duty cycle back to 50 % → kappa → 1 for toggling nodes.
* **D1. S.-H. Hsu, K. Yang, R. Zhang, L. Milor, "Lifetime Estimation Using Ring Oscillators for Prediction
  in FinFET Technology", IIRW 2018, 10.1109/IIRW.2018.8727080** (pre-2019). Paywalled (abstract): mapping
  of circuit TDDB/EM/SIV lifetimes onto an "equivalent" RO from layout and stress probability (14 nm
  FinFET). Use: prior art for an RO-to-circuit mapping beyond Sengupta, for wear-out rather than delay.
* Cook & Goeders follow-ups: none (finding 15).

### (e) Dynamic vs static stress at 28 nm or below

| Source | Node / device | Condition | Dynamic/static result | Weight implied |
|---|---|---|---|---|
| Coutet thesis Figs. 98-99 (local) | 28 nm Artix-7 (XC7A15T) | 25 Hz, duty 0-100 %, 12,000 h | duty dependence flips with V; inverter chain insensitive | to be digitised (finding 2) |
| Li 2022 Figs. 5-6 (open) | 28 nm 7-series | 1.1 V, 10-300 MHz, duty 25/50/75, 1000 h | 25 % > 50 % > 75 %; DC vs AC "no regularity" | to be digitised |
| Bernstein MR 2017 (am open) | 28 nm Zynq-7000 | always-oscillating RO, 1.3-1.6 V | no frequency effect, BTI only | no static reference |
| Diaz-Fortuny Micromachines 2024 (open) | 28 nm HKMG ASIC | 1.0-2.4 V, ≤3000 s | similar RO-level levels; dynamic lower at mid stress | per-device ~0.5 (inference) |
| Sangani TDMR 2023 (open) | 28 nm bulk ASIC | 1.4-2.4 V | PDK (no recovery) over-predicts dynamic | qualitative |
| Sutaria IRPS 2015 (paywalled) | 28 nm HK-MG | NBTI/PBTI/CHC | duty shift monotonic static, converges dynamic | qualitative, kappa → 1 |
| Sobas Micromachines 2024 (open) | 16 nm ZU+ | 100 Hz-1.5 GHz, duty 0.1-0.9 | dynamic < static; duty "no significant effect" at 100 MHz | ~1/3 (thesis p.156) |
| Sobas ESREF 2025 / MR 116048 | 16 nm ZU+ | 20,000 h | dynamic degradation falls with frequency | w(f) (finding 7) |
| Chang et al. ICSICT 2024, 10.1109/ICSICT62049.2024.10831709 (paywalled) | FinFET wafer-level | MSM | dynamic vs static n, AF, recovery compared | to be read |
| Diaz-Fortuny et al. IRPS 2023, 10.1109/IRPS48203.2023.10118108 (paywalled) | 16 nm FinFET + 28 nm | odometer ROs | BTI dominates dynamic RO stress | qualitative |
| Reisinger et al. IIRW 2010, 10.1109/IIRW.2010.5706474 (open: https://www.iue.tuwien.ac.at/pdf/ib_2010/CP2010_Grasser_5.pdf) | SiON / HiK devices (pre-2019) | 100 kHz, duty 0-100 % | 50 % AC = 30-40 % of DC; flat 10-90 % | 0.3-0.4 (finding 8) |
| Ramey et al. IRPS 2014, 10.1109/IRPS.2014.6861180 (paywalled) | 22 nm tri-gate | recovery | source of Sobas' RF model | parameters for RF |

Conclusion for S2: the measured or physical anchors cluster at w ≈ 0.3-0.5 (worst edge) and near
duty-independence at RO level (sum of edges). WP224's 0.1 is the outlier and should be presented as the
optimistic end, not the reference. A same-node FPGA value can be obtained by digitising Coutet Figs. 98-99.

---------------------------------------------------------------------------------------------------

## 4. Proposed additions to the study plan (Vivado-only, no board)

1. **S2e "coutet_25Hz" weight** (analysis only): digitise Coutet Figs. 98-99 (1.0-1.1 V curves, 25 Hz,
   duty 0.25/0.5/0.75) and MR 2023 Fig. 7. Fit w(SP) and add it as a fifth S2 model for the xc7a35t runs.
   Report the band with all five models.
2. **S2f toggle-rate class:** read TC from the existing SAIFs; nets with mean toggle rate below a threshold
   (e.g. <1 kHz, the Sobas "100 Hz worst" regime) get w = 1 regardless of SP. Rerun run 6 / act6 / mix.
3. **S13 Vivado vs silicon LUT-pin check on xczu3eg:** extract site-pin delays A1..A6 and the LUT arc for
   SLICEL/SLICEM (as for prjxray on 7-series) and compare with Sobas Table 3 (104/91/69/62/31/14 ps). Also
   rebuild Sobas' LP and L3_XB_I5 ROs to test the "Vivado underestimates routing-dominated delay" finding.
4. **rho sensitivity:** r in [0.2, 0.67] (Sobas Micromachines); rho(SP) with routing weighted to DC1 and LUT
   to DC0 (Sobas MR 2022) as an exploratory case for 16 nm.
5. **Voltage-law case:** gamma_drift = 4.3 /V, Ea = 0.13 eV (Bernstein 2017 converted) anchored at 1.3 V
   (Coutet's best-measured DC0 voltage), next to the IDEA_AUDIT what-ifs.
6. **Pentimento check:** predicted (fall-rise) routing difference from the Sobas routing edge models
   (Micromachines Eq. 14, Table 4) at 60 degC, 0.85 V, 200 h, against 0.1-0.2 % measured. Only a check if
   the Sobas per-edge routing amplitudes are available in the thesis (they are not printed in the paper).
7. **S10b clock variant:** a BUFGCE-gated domain with the gate held off for a fraction of time
   (Ramadan / Lai case); apply static weight to the gated branch and dynamic to the free branch; report
   hold-slack change with Ramadan Eqs. 4-9.

---------------------------------------------------------------------------------------------------

## 5. Negative results (searched, nothing usable found)

* Measured BTI/HCI ageing on Intel/Altera Agilex, Stratix 10, Cyclone V/10, MAX 10; Lattice; Microchip
  PolarFire (flash/SONOS); Versal fabric ageing: no 2019-2026 measurement paper found (Exa, WebSearch,
  Crossref, Semantic Scholar). Only lifetest FIT reports and Versal timing-margin sensing (B10).
* Follow-ups to Cook & Goeders FPL 2024 on LUT-pin ageing: none.
* Measured ageing of FPGA clock networks (BUFG / clock routing skew drift): none; only ASIC work (B1-B5).
* Measured EM or TDDB on commercial FPGA core logic 2019-2026: none. Bernstein 2017 reports no
  EM/TDDB at 28 nm up to 1.6 V; Gaskin's EM hypothesis (2020) remains untested.
* Use of `set_timing_derate` or an equivalent in Vivado/Quartus for ageing in a publication: none found.
  The project's activity-aware aged STA in Vivado appears to be new.

---------------------------------------------------------------------------------------------------

## 6. Paywalled or not accessible here (for the user to download)

Priority A (contain numbers the project would use):
1. Bernstein, Bensoussan, Bender, MR 68 (2017) 91-97, 10.1016/j.microrel.2016.09.005: the publisher PDF
   for Figs. 8a/8b (28 nm gamma and Ea plots) and Fig. 10. The accepted manuscript text was readable, the
   figures were not.
2. Sutaria et al., IRPS 2015, 10.1109/IRPS.2015.7112785 (28 nm HK-MG static/dynamic duty-cycle shift).
3. Sobas & Marc, MR 150 (2023) 115065, 10.1016/j.microrel.2023.115065 (static and dynamic 16 nm; may print
   the B, beta recovery-fraction parameters missing from Micromachines).
4. Bernstein, MR 181 (2026) 116147, 10.1016/j.microrel.2026.116147 (non-constant n lifetime projection).
5. Krishnan et al., IEDM 2010, 10.1109/IEDM.2010.5703294 (RO vs product drift, guardband).
6. Iyer, Pawar, Gaitonde, Rao, ICFPT 2024, 10.1109/ICFPT64416.2024.11113452 (Versal 18-31 % headroom).

Priority B:
7. Arasu et al., ISQED 2014, 10.1109/ISQED.2014.6783365.
8. Lai et al., JETCAS 2014, 10.1109/JETCAS.2014.2315882.
9. Alencar et al., SBCCI 2026, 10.1109/SBCCI69725.2026.11706782.
10. Guo et al., MR 182 (2026) 116183, 10.1016/j.microrel.2026.116183 (ROPUF Ea/gamma; check device).
11. Chang et al., ICSICT 2024, 10.1109/ICSICT62049.2024.10831709.
12. Diaz-Fortuny et al., IRPS 2023, 10.1109/IRPS48203.2023.10118108.
13. Ramey et al., IRPS 2014, 10.1109/IRPS.2014.6861180.
14. Klemme & Amrouch, TCSI 2022, 10.1109/TCSI.2022.3147587.
15. Guo, Burleson, Stan, DAC 2014, 10.1145/2593069.2593162; Guo & Stan, ASP-DAC 2016, 10.1109/ASPDAC.2016.7428085.
16. Velamala et al., TDMR 2013, 10.1109/TDMR.2012.2235441.

Priority C: Acharya et al. TDMR 2025 (10.1109/TDMR.2025.3603098); Bender et al. IRPS 2023
(10.1109/IRPS48203.2023.10117980); Ramadan et al. VLSI-SoC 2025 (10.1109/VLSI-SoC64688.2025.11421718);
Khaleghi et al. ICFPT 2020 (10.1109/ICFPT51103.2020.00022); Grossi & Omaña JETTA 2019
(10.1007/s10836-019-05788-x); Hsu et al. IIRW 2018 (10.1109/IIRW.2018.8727080); Sangani et al. IRPS 2023
(10.1109/IRPS48203.2023.10118026); Babaei & Koch FPL 2022 (10.1109/FPL57034.2022.00064) and FCCM 2024
(10.1109/FCCM60383.2024.00054); Zick, Li, French FPL 2014 (10.1109/FPL.2014.6927475, Kintex-7 LUT burn-in,
pre-2019).

Open and read here: Sobas Micromachines 2024; Sobas MR 2022 (HAL); Sobas ESREF 2025 (HAL hal-05323090);
Pentimento (arXiv 2303.17881); Bernstein Micromachines 2026 (17:903) and 2025 (16:1055); Bernstein MR 2017
accepted manuscript; Bernstein IntechOpen chapter 2017; Diaz-Fortuny Micromachines 2024; Sangani TDMR 2023
accepted version; Ramadan IEEE Access 2024; Li Sensors 2022; Reisinger IIRW 2010 (TU Wien PDF); Dhyani
Micromachines 2026 (abstract and introduction); Coutet thesis (local).

## 7. Verification log

All DOIs above were resolved on Crossref (api.crossref.org) on 2026-10-26: title, venue, year,
volume/pages and first authors match. Exceptions: none. Figures quoted as "(inference)" or "(derived)"
are computations here, not statements of the source: the per-device AC/DC ≈ 0.5 from Diaz-Fortuny, the
amplitude-level gamma/Ea from Bernstein 2017 via A ∝ FIT^n, and r ≈ 0.2 from Sobas Fig. 16 (the text says
"about five times").
