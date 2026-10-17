# Literature check, October 2026 (25 papers read or checked)

Sources: backward chase of the Coutet, Sobas and Naouss thesis bibliographies; OpenAlex
citation graph around 18 of our references (376 candidates, 106 relevant); topic searches.
PDFs are in `sources/` on the user's machine; file names and full citations: `sources/INDEX.md`
(not committed: copyright). Numbers below carry the page/table of the source.

## 1. Effect on the novelty claim (paper, "Gap addressed here")

| Paper | What it already does | What it does not do |
|---|---|---|
| Ebrahimi & Navabi, IEEE TCAD 39(10) 2020, 10.1109/TCAD.2019.2953174 | **Closest prior work.** BTI (Eq. 5) and HCI (Eq. 6) models fitted to Artix-7 28 nm RO measurements (5 chips, 310-350 K, duty 10-90 %, Table I p.2981), applied per node to post-route PlanAhead/ISE timing paths with HotSpot temperature and XPA activity; 6-month on-chip validation (Table V p.2987). | No slack-to-lifetime, no voltage dependence, no validity ranges; one factor applied to logic and routing alike (implicitly kappa = 1, rho = 1); E_A value not printed. |
| Aguirre-Morales, Marc, Bensoussan, Durier, MR 88-90 (2018) 1130, 10.1016/j.microrel.2018.07.151 | Measured Naouss 65 nm per-LUT NBTI+HCI model applied to Cyclone IV circuits (Quartus SDO back-annotation, ModelSim); failure = slowest LUT chain exceeds the clock period; closed-form T_fail (Eqs. 3-8). Same aggregation as our R8/R9. | Coefficients from another family at one accelerated condition (1.8 V); routing not aged; no STA slack; no V/T law. |
| Aguirre-Morales & Marc, MR 117 (2021) 113964, 10.1016/j.microrel.2020.113964 | Same flow plus process dispersion and a failure-time distribution (Eqs. 16-21). Voltage dependence listed as future work (p.6). | As above. |
| Ghavami et al., MAPLE, FPL 2021, 10.1109/FPL53798.2021.00070 | Ageing-aware STA of whole designs in VTR/Tatum with DNN block models (22 nm PTM, HSPICE MOSRA). | No measured model, no commercial tool, no lifetime at slack 0. |
| Karapetyan & Schlichtmann, VLSI-DAT 2015 | ASIC analogue: aged delays annotated into PrimeTime. | ASIC; model calibration not stated. |
| Mottaghi et al., IEEE TR 69(2) 2020, 10.1109/TR.2019.2897591 | Closed-form aged delay of a synthetic 15-element path (45 nm simulated). | No real design, no tool, no measured model. |

Rewording required: prior work has applied measured FPGA ageing models to FPGA timing
(Ebrahimi 2020: same device family, post-route paths; Aguirre-Morales 2018/2021: failure time
of FPGA circuits). What remains ours: same-technology **V- and T-resolved** model to **slack
and lifetime** with the exact drift-to-delay mapping; the bounded RO-to-path factor
K = kappa * rho (prior work sets it to 1 implicitly); validity ranges and parameter trail;
the Vivado pin-delay booking measurement; the required-margin framing.

## 2. Inputs

**kappa (edge factor)**
- Babaei, Powell, Koch, TCHES 2026(3) 1256: XCZU9EG/XCVU9P (16 nm), falling degrades
  1.14-2.6x rising (Figs. 11, 14, 17; Table 5 p.1274; Table 6 p.1278) -> kappa ~1.07-1.43 if fresh
  edges are equal (derived). First measured edge asymmetry on UltraScale+.
- Naouss, Alghoul, Saadi, Marc, MR 186 (2026) 116314 (65 nm, 1.8 V): at duty 0 or 1 one edge
  *improves* while the other degrades (Fig. 20) -> worst/mean 2.8-3.8 (derived from Eq. 14 /
  Table 3). The kappa <= 2 envelope assumes both edges degrade; must be stated or widened.
- Yabuuchi & Kobayashi, IPSJ TSLDM 5 (2012) 143, Table 2 (65 nm NBTI-only simulation):
  routing worst/mean 1.4-1.74 (TT/FF/SF), 2.7-2.8 (SS/FS).
- Amouri, Kiamehr, Tahoori FPT 2012; Kiamehr et al. FPT 2011 (PTM): one edge can speed up
  while the other slows; STA-style max(rise, fall) used.

**r (routing vs LUT relative degradation)**
- No measured value for 28 nm in any of the 17 papers.
- Cook & Goeders, FPL 2024 (XC7S50, 7-series 28 nm, >170 degC self-heated, 1.1 V, 168 h):
  qualitatively "LUTs cause more aging than routing" (Table I p.181); LUT ageing PBTI-dominated,
  no measurable LUT NBTI (pp.182-183).
- Babaei 2026 (16 nm): routing ps degradation ~1.06-1.10x LUT pass-through (Table 5),
  opposite to Sobas; weak (below 0.744 ps resolution, HCI-heavy stress).
- Simulations (Yabuuchi 2010: r ~ 0; Amouri 2012 + Kiamehr 2011: 0.2-1.4) are mutually
  inconsistent -> r must come from measurement; keep Sobas/Stott range, note the 16 nm
  counter-indication. Note: r -> 1 drives rho -> 1, so the envelope extremes depend on low r.

**Recovery**
- Cook et al., TRETS 15(4) 2022 Art. 41 (XC7A35T, >=177.7 degC lower bound, 0.95 V): ~0 %
  recovery after 26-30 days (pp.41:16-22); Cook et al., ICFPT 2022: none under real workloads.
- Slimani 2017: partial recovery (Fig. 8); Gaskin FPL 2020 p.170 quotes it as 1.8 % -> 0.8 % in 8 days
  (~56 %).
- Gaskin et al. FPL 2020 (XC7A35T, 0.95 V, >=177.7 degC, 864 h): no recovery in 16 days
  (Table I, resolution ~0.02 %).
- Babaei 2026: 0.7-40 % after two weeks (pp.1275-1277). Amouri FPL 2014: ~25 % after 1 day (45 nm).

**Naouss section**: Naouss et al. 2026 re-fits the same 1.8 V / 316 K / 3000 h Cyclone III
data with a 5-term-per-edge model (Eq. 14, Table 3, n = 0.28874; in-sample R^2 0.989-0.994,
Table 4). Letter roles differ from 2016. Our 5F+5R example: 15.3 ps at 3000 h (2016: 20.7 ps);
T_fail for 20 ps ~4270 h (extrapolated). Sec. 6.3: not transferable to other V/T.

**Path selection (worst-slack path fails first)**: Ebrahimi 2020 shows selected paths
accumulate more delay only through non-uniform HotSpot temperature and XPA duty/activity;
its Fig. 8 has the critical path still reaching the clock period first. Firouzi et al.
TODAES 2015 and Karapetyan 2015 (ASIC) show reordering only under workload-dependent stress.
Aguirre-Morales 2021 assumes the slowest chain fails (p.3). Consistent with our result under
uniform stress; state the assumption.

**Vivado pin finding**: Ebrahimi, Sadeghi, Navabi, IEEE TC 69(10) 2020, Fig. 1: A1 drives the
first (deepest) stage, A6 the output stage (from Xilinx patent US 7471104B1) - consistent
with A1 slowest. Cook & Goeders 2024: internal-path ageing differs up to ~50 % (Table III).
Amouri et al. FPL 2014 p.3 fixed the LUT input configuration to keep internal paths equal.

**No usable temperature**: Cook 2022/2024 and Babaei 2026 do not know T_J, so none can test
the Coutet model; TRETS says so itself (p.41:30).

## 3. Papers received second (Slimani 2017, Wang 2015, Khaleghi 2019)

**Slimani, Benkalaia, Naviner, MR 76-77 (2017) 168, 10.1016/j.microrel.2017.07.006** -
Basys3 boards, i.e. **XC7A35T-1CPG236C, the part we model**; 17 devices, 200 manually placed
RO CUTs per device; heater plate / Peltier at 0, 35, 125 degC (plate temperature, not T_J);
VCCINT not stated (Basys3 nominal 1.0 V); DC0/DC1 and AC 10-300 MHz stress, ~312-336 h.
- DC0 > DC1 > AC at every temperature: NBTI dominant (Sec. 4.4) - consistent with Coutet's
  DC0 fit governing at nominal voltage.
- Time exponent 0.25 for DC0 at 35 and 125 degC (Sec. 4.6, Fig. 9) vs Coutet DC0 n = 0.262.
- Mean degradation 0.3 % at 35 degC and 1.8 % at 125 degC (Sec. 4.4, conclusion).
- Partial recovery after power-off, fast in the first hours (Fig. 8).
- **Check of the Coutet DC0 model (Table 27) at 1.0 V, 312 h:** 0.32 % at 35 degC (Slimani 0.3 %,
  agrees) but 0.69 % at 125 degC (Slimani 1.8 %, factor 2.6 low). Implied activation energy
  0.21 eV vs Coutet 0.089 eV. Both temperatures lie outside Coutet's stated validity
  (55-115 degC, p.164), the plate temperature underestimates T_J, and the voltage is not
  stated, so this is a consistency test, not a refutation. If Slimani's Arrhenius slope held
  at 85-115 degC, drift would be 1.8-2.4x Coutet's, i.e. lifetimes ~9-28x shorter (n = 0.262)
  and the 20-year margin at 100 degC ~2x larger. Must be discussed in the paper.

**X. Wang et al., IEEE TVLSI 23(2) 2015 280, 10.1109/TVLSI.2014.2307589** (65 nm ASIC silicon,
interconnect odometer, 2.4 V stress on a 1.2 V core): defines alpha = (df/f)interconnect /
(df/f)logic (Eq. 1) - the same quantity as our r - and a closed form (Eq. 5) that is the
r = 0, f_RO = 0 special case of our rho. Measured BTI ratio 0.76 (250 um), 0.47-0.80 (500 um),
0.25-0.41 (1000 um) (Fig. 9); HCI ratio 1.1-1.7 (Fig. 12). **Cite as prior art for the rho/r
concept**; r < 1 is a BTI-regime statement.

**Khaleghi et al., IEEE TVLSI 27(3) 2019 651**: 22 nm PTM, COFFE/VTR, routing mux/buffer delay
+6 to +16 % in 10 years (Fig. 4), config-SRAM ageing < 0.2 % on delay; no LUT ageing, no r, no
path slack. Our one-line description is accurate; can add these facts.

## 4. Second temperature check: Li et al., Sensors 22(12) 2022 4439, 10.3390/s22124439

Already cited (related work) but not previously checked against the model. 24 "XILINX
7-series (28 nm)" devices (part not stated), 1.1 V core (Table 1), 1000 h; frequency drift
1.8 % at 100 degC and 0.9 % at 25 degC (Sec. 4.2.1, Fig. 5); stress signal for these values
not stated (tests at 50/100/300 MHz, LUT BUFFER/AND/XOR/INV); Ea 1.5 eV and gamma 6-8 are taken
from literature, not fitted (Sec. 3.2); no time exponent.
- Coutet DC0 (Table 27) at 1.1 V, 1000 h: 0.89 % at 100 degC, 0.44 % at 25 degC -> ratio 2.00.
  Li's ratio is 2.0 -> implied Ea 0.089 eV (0.101 eV if Li's temperatures are ambient and
  converted with Li's own CT = 0.9375 AT + 15, Fig. 3). **Li supports Coutet's temperature
  slope, not Slimani's 0.21 eV.**
- Absolute level: Li is 2.0x Coutet DC0 at 100 degC. Plausible causes, none testable from the
  text: stress type (AC/HCI contribution), LUT function, part/grade, measurement method.
- Net reading of the two independent same-family datasets: the temperature slope is
  disputed (Li agrees with Coutet, Slimani is ~2.4x steeper at 125 degC, outside validity),
  and both absolute levels at the hot point are ~2-2.6x above Coutet DC0. The paper should
  report this as an absolute-level uncertainty of up to ~2-2.6x on the drift amplitude
  (lifetime factor (1/2.6)^(1/n) ~ 0.026 to (1/2)^(1/n) ~ 0.071 at n = 0.262), not as a
  confirmed Ea error.

## 4b. Papers received third (Gaskin 2020, Lorenz 2010, Leong 2013, Koppaetzky)

**Gaskin, Cook, Stirk, Lucas, Goeders, Hutchings, FPL 2020, 169-175, 10.1109/FPL50879.2020.00037**
- Arty A7-35T, **XC7A35T, the part we model**; one board; VCCINT 0.95 V from an external
  supply (0.95 +- 0.0005 V); 20,798 configured LUT/FF short circuits, 7.9 A; on-chip sensor
  177.7 degC (lower bound for the burn region, p.173); ambient 35 degC; 36 x 24 h burn
  (864 h); three 159-stage ROs (top/mid/bottom) (pp.170-172).
- Table I p.173: Mid-RO 5.13 %, Bottom-RO 4.81 % (in the burn region), Top-RO 1.35 % (outside);
  measurement spread ~0.02 %. Zero recovery in 16 days.
- Time exponent from Table I (Mid-RO, 5 -> 36 days): n = 0.39 (derived), vs Coutet DC0 0.262.
- Coutet DC0 at 0.95 V, 177.7 degC, 864 h: 1.14 % -> burn region 4.5x higher; Top-RO is close
  (1.35 %), but its temperature is not stated. Authors attribute the excess in the burn
  region to the high DC current (electromigration hypothesis, p.174). Far outside Coutet's
  validity (Tj > 115 degC) and not a BTI-only stress: not usable to test the model's level,
  only as evidence that local current/heat produces **4x spatially non-uniform ageing**.
- Use: (i) recovery limitation (with Cook 2022): no recovery on 7-series after high-T stress;
  (ii) path-selection section: our "worst-slack path fails first" result assumes uniform
  stress; Gaskin shows 4x spatial non-uniformity is possible on the same part.

**Lorenz, Barke, Schlichtmann, ICCAD 2010, 77-84, 10.1109/ICCAD.2010.5654309**: ASIC 90 nm,
simulated NBTI/HCI gate and macro-cell models for ageing-aware STA; Fig. 1 contrasts the
worst-case aged delay of ISCAS c7552 with a "pessimistic guardbanding (e.g. 110 % fresh delay)".
Related work only (ASIC precedent for aged STA, with Karapetyan 2015).

**C. Leong et al., FPL 2013**: Spartan-6, local delay sensors on critical paths; ageing is
*emulated* by frequency/VDD changes, no ageing measured. Related work only (monitoring).

**Koppaetzky, Metzdorf, Eilers, Helms, Nebel (OFFIS), "RT Level Timing Modeling for Aging
Prediction"**: ASIC, SPICE/BSIM4 NBTI, RT-level path model (RMS 1.8-1.9 %). Not relevant
beyond one related-work mention; not cited.

## 5. Screening status
- Read in full or checked: 25 papers (17 + Slimani, Wang, Khaleghi, Li, Gaskin, Lorenz, Leong,
  Koppaetzky).
- Screened by title/abstract only: the remaining OpenAlex candidates (106 relevant of 376).
- Not useful: Elsayed, Electronic Design 2025 (trade article, simulated 16 nm, no new data).
- Checked, low relevance: Diaz-Fortuny, Saraza-Canflanca, Bury, Degraeve, Kaczer, Micromachines
  15(6) 2024 769, 10.3390/mi15060769 (imec 28 nm HKMG ASIC test chip, stress 60 ms-3000 s at
  1.0-2.4 V; not an FPGA). Yu, Xu, Leong, FPT 2010 (10.1109/FPT.2010.5681770) is about process
  variation, not ageing guardband (earlier note was wrong); dropped.

## 6. Completion sweep (2026-10-17)

Sources: the 106 OpenAlex candidates of section 1 re-screened; Consensus semantic search
(7 queries); arXiv API (FPGA + ageing, newest first); web search for 2024-2026 work by the
known groups (Marc/Sobas/Naouss, BYU Cook/Goeders, Lanzieri, Koch/Babaei). OpenAlex daily budget
was exhausted, so the 2025-2026 citing-paper sweep should be repeated once.

**Priority A - needed (data or direct prior art)**
1. Coutet, Marc, Clement, "Investigation of CMOS Reliability in 28 nm through BTI and HCI
   Extraction", MR 146 (2023) 115007, 10.1016/j.microrel.2023.115007. Cited but never read:
   all our parameters come from the 2020 thesis; the journal version has 12,000 h on 45 FPGAs
   and may revise fits.
2. Amouri & Tahoori, "High-level aging estimation for FPGA-mapped designs", FPL 2012,
   10.1109/FPL.2012.6339194. Cited as closest prior work, never read in full.
3. Sengupta & Sapatnekar, "Estimating Circuit Aging Due to BTI and HCI Using
   Ring-Oscillator-Based Sensors", IEEE TCAD 2017. Extends sengupta2014 (RO-to-circuit
   calibration factor) to HCI: prior art for K.
4. H. C. Cook, "Characterizing and Manipulating Intra-Die Performance Variation of FPGAs and
   its Application in Security", PhD thesis, BYU 2024, https://scholarsarchive.byu.edu/etd/10482
   (open access; download blocked here). Likely per-path LUT/routing ageing on 7-series.
5. Gehrer, Leger, Sigl, "Aging effects on ring-oscillator-based physical unclonable functions
   on FPGAs", ReConFig 2015, 10.1109/ReConFig.2015.7393289. 28 nm Zynq, accelerated at several
   T and V: possible third temperature check of Coutet.

**Priority B - useful (one sentence each in the paper)**
6. Kerber et al., "Reliability Characterization of Ring Oscillator Circuits for Advanced CMOS
   Technologies", IEEE TDMR 2020 (RO degradation correlates with product Fmax).
7. Nogueira et al., "Auto-Tuning Aging Sensor Validated Under Burn-In, Temperature, and Voltage
   Variations", SBCCI 2025 (FPGA; failures observed when sensed slack approached zero).
8. Kobayashi et al., "Ultra Long-term Measurement Results of BTI-induced Aging Degradation on
   7-nm Ring Oscillators", IRPS 2023; Kishita et al., "Investigation of the Time-Dependent
   BTI-induced Degradation Distribution for Ring Oscillators in Ultra-Long-Term Stress
   Conditions", IRPS 2025 (t^n holds for 5-10 months: extrapolation).
9. Dogan, Forte, Tehranipoor, "Aging analysis for recycled FPGA detection", DFT 2014,
   10.1109/DFT.2014.6962099 (accelerated ageing on commercial FPGAs).
10. "Design and implementation of a low cost test bench to assess the reliability of FPGA",
   MR 2015, 10.1016/j.microrel.2015.06.087 (Marc group bench; 9 citation links to our set).

**Priority C - optional related work**: Ghaderi & Bozorgzadeh, SENSIBle, IEEE TC 2017 (Artix-7
path sensors); Srinivasan et al., "Toward Increasing FPGA Lifetime", IEEE TDSC 2008; FLAW, DAC 2006;
Lorenz et al., IOLTS 2009; Miyake et al., PRDC 2019 (Cyclone IV in-field delay test).
Not needed: PUF-only, recycled-detection ML, mitigation frameworks (Ada-FA, AM&FT, FIFA, BAS),
ASIC test chips (Diaz-Fortuny JSSC 2026, Santana-Andreo JSSC 2026), arXiv 2605.18444.

## 7. Papers received fourth (17 papers, 2026-10-17)

**Coutet, Marc, Clement, MR 146 (2023) 115007** - read in full.
- Tables 4/5 (p.6) are identical to thesis Tables 26/27 (exp and power forms, DC0 and DC1): our
  parameters are confirmed. Lognormal Table 7 (p.7) = thesis Table 29: confirmed.
- **Part number XC7A15T** (p.1), not stated in the thesis. Our target is XC7A35T: same
  family/node; die identity not documented in our sources. Recorded in params.
- Junction temperature from on-die sensor + PT-100 (p.3); measurement precision 0.4 % near
  200 MHz (p.2); noise ~0.3 %; drifts up to 10 % at 115 degC / 1.5 V after 12,000 h (p.5).
- "Ea within 0.01-0.4 eV" (DC0, p.6) is the **literature NBTI range** quoted to interpret the
  fit, not a confidence interval of the fit.
- 50 % duty degrades closer to DC1 than midway: recovery at 25-75 % duty, none in DC (p.5).
- Functional SRAM/IO/DSP tests: no error after 12,000 h up to Vnom+50 %, 115 degC; "design
  margin was greater than the degradation" (p.4).
- Lifetime statement: MTTF > 1200 y, t10% > 76 y (95 % conf.) at Tj 100 degC, Vnom+5 %, 10 %
  criterion (p.7).

**Temperature/level check, three independent 28 nm 7-series datasets vs Coutet DC0**
| Source | Part | Slope vs model | Level vs model |
|---|---|---|---|
| Li 2022 | 7-series (part n.s.), 1.1 V | Ea 0.089-0.10 eV: agrees | 2.0x higher (stress n.s.) |
| Slimani 2017 | XC7A35T, V n.s. | Ea ~0.21 eV: steeper | 1.0x at 35 degC, 2.6x at 125 degC |
| Gehrer 2015 | XC7Z020, 85 degC/1.0 V and 125 degC/1.1 V | Ea ~0.15-0.17 eV (if gamma fixed): steeper | 0.55x (85 degC), 0.7x (125 degC) |
Kerber TDMR 2020 (14 nm, RO, AC BTI): Ea 0.17 eV, 0-125 degC. Reading: the absolute level
scatters by ~0.5x-2.6x around Coutet DC0 across labs; two of three slopes are steeper. The paper
should carry an amplitude band of about x0.5 to x2.6 (lifetime factor (1/A)^(1/n)) and an Ea
sensitivity case (0.089 vs ~0.17-0.21 eV), stated as cross-lab scatter, not as a model error.

**Other papers (details from three review passes)**
- Amouri & Tahoori FPL 2012, pp.284-291, 10.1109/FPL.2012.6339194: ISE STA + XPower + HotSpot
  on Virtex-6; BTI/HCI magnitude **assumed** (15 % in 5 years worst case, or user/measured input),
  22 nm PTM used only for HSPICE trend validation; no V dependence; every node (LUT, routing)
  modelled as an inverter chain; ageing rate of the critical path, no time-to-slack-zero.
  **Our current description ("assumed degradation from 22 nm PTM") must be corrected.**
- Sengupta & Sapatnekar, IEEE TCAD 36(10) 2017 1688-1701, 10.1109/TCAD.2017.2648840: RO-to-circuit
  ratio xi = K_circuit/K_RO of absolute delay-shift coefficients (includes path-length ratio),
  xi_B 0.72-6.49, xi_H 0.85-9.73 (Table II), 45 nm simulated, V/T-independent for BTI. Prior art
  for the calibration-ratio idea; our K (relative drifts, worst edge kappa, LUT/routing rho,
  FPGA, measured models) is a different construction. Fig. 2: critical path changes with ageing.
- Nogueira et al., SBCCI 2025, 10.1109/SBCCI66862.2025.11218640: Artix-7 Nexys 4 DDR, 50-inverter
  path, MMCM phase-step slack sensor; burn-in 115 degC/+30 % and 125 degC/+40 %; slack loss
  294-470 ps in 2 weeks (Table I). **Failure at slack ~0 was induced by lowering V, not by
  ageing**: do not cite as ageing-failure validation.
- Kerber et al., IEEE TDMR 20(2) 2020 230-241, 10.1109/TDMR.2020.2981010: RO/product-Fmax
  correlation stated in the abstract only (no numbers); static stress 1.5-2x dynamic.
- Cook PhD thesis, BYU 2024 (ETD 10482): XC7A35TICSG324-1L and XC7S50; routing share of total
  RO slowdown 1.5 % (DC1) to 7.5 % (DC0) (p.106) - supports r < 1 but no routing delay fraction
  given; long VLong12 wires degrade ~1.1 % under DC0 and DC1 (Table 5.4, p.108) - r may be
  larger for long-wire paths; internal LUT path difference 34.2 % in text vs "up to 50 %" in
  Table 5.1; Vivado puts critical nets on I3-I5 (pp.70-71, 111) - supports our pin finding;
  no recovery; drift ~linear after ~300 h; no lifetime method.
- Gehrer, Leger, Sigl, ReConFig 2015: see table above; 4 x XC7Z020, 120 days cycled, n ~0.24.
- Naouss & Marc, MR 55 (2015) 1341-1345, 10.1016/j.microrel.2015.06.087: Cyclone III; static
  DC0 at 1.8 V: fall +47 ps, rise ~-2 ps - one edge only, supports kappa near 2.
- Kobayashi et al. IRPS 2023 (7 nm, 1.25e7 s) and Kishita et al. IRPS 2025 (65 nm FDSOI,
  ~2.6e7 s): t^n with no saturation; long-term n 0.21-0.27; short-term bias of n differs in
  sign between the two - supports an n-uncertainty band for 20-year extrapolation.
- Lorenz et al. IOLTS 2009; SENSIBle (Ghaderi et al., IEEE TC 66(5) 2017 919-926): output/path
  order changes over lifetime under workload/thermal non-uniformity - state the uniformity
  assumption of our path-selection result.
- FLAW (DAC 2006), Srinivasan et al. TDSC 5(2) 2008 115-127: simulated FPGA critical-path
  delay vs years (+6.6 %/1 y at 100 degC; ~10 %/5 y): assumed-model class, related work.
- Dogan et al. DFT 2014 (Spartan-3E, 1.28 % in 3 h at 125 degC/1.8 V; 0.257 % recovery in 1 week);
  Miyake et al. PRDC 2019 (no ageing measured); Sato et al. PRDC 2014 (Cyclone IV, NBTI-tolerant
  RO): related work at most.

## 8. Papers received fifth (4 papers) and closure

- **Yu, Xu, Leong, FPT 2010, 10.1109/FPT.2010.5681770** (Spartan-3E, 2 chips, tool version/corner,
  V and T not stated): measured RO loop delay = 0.55 x tool delay, F_S 0.546-0.559 (Table III,
  p.5). **Correction: the "7.9 % (4.1-11.1 %)" quoted in Cook's thesis is the paper's
  estimation error R_err (Table VI, mean 7.88 %), not tool-vs-silicon; do not cite it.** Use:
  qualitative evidence, with Sobas 2023 (RO 50-70 % of Vivado's best expected performance), that
  STA corners are pessimistic; our slack is computed at the slow corner, so the lifetime
  estimate is conservative w.r.t. this margin (not quantifiable for Artix-7 from these data).
- **Ebrahimi, Ghaderi, Bozorgzadeh, Navabi, DATE 2016, 792-797** (Virtex-6, ISE/PlanAhead,
  XPower, HotSpot; ageing magnitude assumed 15 %/5 y): a selected near-critical path ages more
  than CP1-CP4 (Fig. 7) only through temperature (344-362 K, Fig. 3) and stress gradients.
  Complementary to our uniform-stress result; cite as the reason the claim is conditional.
- **Lu & Jenkins, IRPS 2013, 10.1109/IRPS.2013.6532003** (IBM 45 nm SOI z196, field): 1.35 % at
  ~500 days, ~50 degC; 0.65 % at ~450 days, ~38 degC; n = 0.174 with unknown time-zero (0.42
  naive); "same power law dependence" as accelerated data, magnitudes not compared. Use: field
  t^n persists over >1 year (extrapolation discussion).
- **Mahapatra et al., IRPS 2014, 10.1109/IRPS.2014.6860615**: n ~1/6 (interface traps), circuits
  slightly higher due to measurement delay; Ea ~0.6 eV (device level); AC frequency-independent;
  DC ~1.3-3x 50 % AC; **circuit/RO drift ~1:1 for ordinary paths but up to ~3x for half-cycle
  and clock paths (Fig. 15b)** - supports keeping K explicit; our envelope K <= 2.7 (kappa 2 x
  rho 1.34) covers ordinary full-cycle paths only; half-cycle/clock paths are out of scope.

**Closure.** 46 papers read or checked. The last two rounds produced no new FPGA measurement
data. Search closed for this revision; optional only: Krishnan et al., "Product drift from
NBTI: guardbanding, circuit and statistical effects", IEDM 2010 (RO vs product drift ratio).
