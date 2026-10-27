# R3: LUT-level and 65 nm sources

Reviewer R3, 2026-10-27. Paper: `paper/main.tex` (651 lines, read in full).

**Conventions.**
- Sources are cited as `file:line`, with files in `sources/txt/`.
- My computations are scripts in `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/r3/` (called `SCR` below). Each is run as `python3 -I SCR/<script> [args]`.
- `RUN` = `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261017T125327Z_activity`. This is the only activity run that has `activity.saif`, `netlist.v` and `arcs.csv` for all three designs.
- Figures that exist only as images were rendered with `pdftoppm -r 150` and read visually:
  - Stott FPGA'10 Figs. 6, 7 and 9;
  - Naouss 2015 Fig. 6;
  - Naouss 2026 Figs. 19–21 and Eq. 14;
  - Kiamehr Fig. 10.

  Values read from these figures carry about ±0.3 percentage points of reading error and are marked "(fig.)".

All 19 assigned sources were read line by line, completely. For the TRETS paper, the preprint was used only to check differences; it agrees at `cook2022_trets…:181-183, 931, 1072`.

---

## 1. Per-source facts

**cook2024_phd-byu_intra-die-variation (Cook thesis).**

*Chapters 3–4: material shared with the papers, and recovery.*
- Chapter 3 repeats TRETS 2022. Its Table 3.1 is at l.2793-2830 and its recovery results at l.2841-2846 and 3087-3093.
- Physics stated:
  - A 7-series pass-transistor LUT is PBTI-dominated. NBTI on the mux tree is negligible (l.1786-1794, 5519-5522).
  - "BTI usually recovers once bias removed" (l.1123-1132).
- Disabled ROs: an inverter LUT whose input is low holds the on-path pass transistors in positive bias, and routing held at '0' is biased (l.3709-3872, 3938-3947).
- Pin placement: Vivado places the oscillating input on I3–I5, the pins nearest the output (l.3949-3967, 5906-5913).
- Enabled ROs (about 250 MHz, up to 500 MHz) "protect" (l.3970-3975).
- 30 d result (l.3991-4011), relative to the surrounding shorted region: disabled ROs +0.45 pp, enabled ROs −0.25 pp. Blank (constant-0) LUTs age like the shorted region.
- Inversion experiment at 1.05 V for 19 d (l.4764-4767):

  | Region | Slowdown |
  |---|---|
  | Short-circuit regions | 5.34–6.73 % |
  | Enabled (toggling) ROs | 3.18–4.84 % |
  | Disabled (DC) ROs | 5.00–7.92 % |

  The toggling/DC ratio is therefore about 0.6–0.7 at 28 nm, for LUT plus routing.
- **Recovery** (l.4313-4333): after 14 d of stress, 67 d running four real benchmark designs recovered 0.006 MHz. The fitted rate of 0.032 MHz/yr gives "~4.4 years to fully recover".
- After 1.05 V stress, "no significant recovery" in 5 d. Ageing "may be permanent if performed at high enough voltage" (l.4786-4822).
- Raising VCCINT from 0.95 to 1.05 V "greatly increases the effects of BTI" (l.4651-4658).

*Chapter 5: the FPL 2024 experiments, with differences from the paper.*
- Setup: one XC7S50 board; ≥35 instances per circuit, but only 4 for the long-wire circuits (l.5191-5199); 1.1 V; 168 h (l.5289-5296).
- Table 5.2 (l.5496-5502), Table 5.3 (l.5597-5598) and Table 5.4 (l.5779-5784) are identical to the FPL tables.
- **Discrepancy with the FPL paper.** The thesis text says the 6.1 % vs 4.0 % difference "can be as large as 34%" (l.5589-5592). Its Table 5.1 says "up to 50%" (l.5323), and the FPL says "as large as 50%" (FPL l.558-562).
- Routing in Exp. 3: 0.08 pp (DC1) and 0.50 pp (DC0), i.e. 1.5 % and 7.5 % of the buffer-chain slowdown (l.5653-5660).
- High-frequency stress on routing: 0.05 pp, negligible (l.5698-5701).
- Long wires: DC0 and DC1 become "nearly identical" at VLong12. The authors' hypothesis is that larger CMOS drivers age by NBTI (l.5791-5799).
- "A majority of the delay from critical nets comes from global routing" (l.5731-5733).
- Bias diagrams are "a good predictor"; the LUT is "heavily influenced by both the LUT's input values, as well as the LUT's memory configuration" (l.5914-5917, 5962-5964).
- Unused LUTs (INIT 0x00, i.e. constant-0) age the most. Setting them to constant-1 reduces degradation "by up to 15%" (l.5922-5929).
- Chapters 6–7 (CRO PUF, future work) contain no further ageing data. They note that FinFET/transmission-gate devices see both NBTI and PBTI (l.6727-6742).

**cook2022_trets_nonuniform-aging-short-circuits.**
- Setup: XC7A35T, 4 boards with one experiment each (l.435-439, 518-522), 0.95 V, 35 °C ambient.
- The on-die sensor read 177.7 °C. The junction is "likely higher" (l.611-616), and the uncertain Tj prevents an acceleration factor (l.1098-1102).
- Slowdown: 5.1 % (mid region) after 35 d; 8.5 % after a second burn, 129 d in total (l.572-601, 869).
- Recovery:
  - −0.0090 / −0.0323 / +0.0006 % over 25 d (l.606-609);
  - at most +0.029 % over 30 d (l.738-741, 946-949);
  - checkerboard: 0.0082 % (l.795-809).
- The authors on the missing recovery: "we do not see recovery in any of our experiments. This contradicts our belief that BTI is a major factor" (l.1019-1023). They name heat as the primary cause and HCI/EM as possible (l.952-959, 982-986).
- Slimani is quoted at 125 °C in the text (l.166-169) but at 120 °C in Table 2 (l.881).
- Board-to-board fresh spread: 2.5 % and 7.7 % (l.1055-1071).

**cook2024_fpl_lut-routing-aging-28nm.**
- Setup: XC7S50, one board, >20,000 shorts, VCCINT 1.1 V, 12 h stress cycles, 168 h in total (l.212-217, 285-293).
- PBTI dominates; NBTI is negligible in the LUT mux tree (l.142-144, 213-217).
- Table II (l.326-331), % slowdown, inputs Low/High:

  | Function | Low | High |
  |---|---|---|
  | Inverter | 5.49 | 6.11 |
  | Buffer | 6.19 | 4.99 |
  | Const 0 | 6.35 | 6.16 |
  | Const 1 | 5.65 | 5.20 |

- My regrouping of Table II by the stressed output value:
  - output = 0 (Inv-High, Buf-Low, C0 ×2): mean 6.20 %, range 6.11–6.35;
  - output = 1 (Inv-Low, Buf-High, C1 ×2): mean 5.33 %, range 4.99–5.65.

  The ratio is 1.16, and the two ranges do not overlap. In this experiment, the output value explains the ordering better than the input value does.
- Table III (l.340-345): difference between targeted and non-targeted path, as % of the total: Stress RO 26.4, Const 0 34.2, Const 1 21.7.
- Text (l.558-562): "6.1% … 4.0% … as large as 50%, depending on the values of the LUT inputs and configuration". 6.1/4.0 − 1 = 0.525.
- Exp. 3 routing: 1.5 % (DC1) and 7.5 % (DC0) of the slowdown (l.512-520). Exp. 4: 0.05 pp (l.563-565).
- Table IV (l.598-613), main − alt CRO difference:

  | Wire | En RO | DC0 | DC1 |
  |---|---|---|---|
  | Single | −0.16 | −1.02 | −0.50 |
  | Double | −0.16 | −1.10 | −0.41 |
  | VQuad | +0.30 | −0.86 | −0.70 |
  | VLong12 | −0.14 | −1.12 | −1.13 |

- Exp. 6: 6.9 % maximum vs 3.1 % minimum; constant-1 with low inputs gives 4.4 % (l.682-694).
- RO stressors slow the stressed path more than the non-stressed paths; the authors attribute this to HCI (l.540-545).

**gaskin2020_fpl_accelerated-aging-short-circuits.**
- Setup: one Arty A7-35T (l.243-244), 20,798 shorts (l.111-117), 0.95 V, 35 °C ambient.
- The sensor's 177.7 °C reading is a "lower bound"; the junction is "likely much higher" (l.296-302, 317-319).
- Results after 36 × 24 h burns: Mid 5.13 %, Bottom 4.81 %, Top 1.35 %. After 1/8/16 d of recovery the mid region reads 5.15/5.17/5.17 %, i.e. no recovery (l.272-289, 378-380).
- Slimani as quoted: "increasing the temperature by 400% of the nominal value for 14 days … recovers 1.0%, from 1.8% to 0.8%" (l.73-76). "125 °C" appears only as the temperature needed for "pronounced NBTI" (l.342-343).
- Also: "up to 56% of slowdown lost during recovery [14]" (l.367-369).
- EM is hypothesised as a primary cause alongside NBTI (l.331-362).

**naouss2016_thesis.**
- Campaign at 1.8 V (Cyclone III absolute maximum), about 316 K, 3000 h (l.3150-3243):
  - 120 CUTs of 9 LUT buffers in one LAB;
  - LF 25 Hz, MF 100 MHz, HF 402 MHz;
  - fresh delays 2.4 / 2.35 ns per CUT (l.3222-3224).
- **Table 4.3** (l.3234-3243), ps per CUT (fall / rise):

  | Stress | Fall | Rise |
  |---|---|---|
  | DC0 | 58.7 | −26.2 |
  | 25 Hz, 10 % | 53.33 | −18.5 |
  | 25 Hz, 30 % | 32.25 | −7.5 |
  | 25 Hz, 50 % | 17.7 | 6.25 |
  | 25 Hz, 70 % | 6.14 | 19.75 |
  | 25 Hz, 90 % | −14 | 36.85 |
  | DC1 | −20.5 | 44.57 |
  | 100 MHz, 10 / 50 / 90 % | 58.28 / 32.78 / −5.5 | −11.24 / 11.07 / 46.14 |
  | 402 MHz, 10 / 30 / 50 / 70 / 90 % | 77.4 / 61.7 / 43 / 25.57 / 9.4 | −3.38 / 8.85 / 18.14 / 33.85 / 51.07 |

- High frequency adds about 20 ps (fall) and 14 ps (rise) independent of duty, attributed to HCI (l.3817-3839).
- Nominal 1.2 V near room temperature, 1300 h of self-oscillation (l.2949-3004): 110 MHz gives +25 ps (2.3 %), 85 MHz +18 ps. Extrapolation to zero frequency gives 7 ps (0.7 %).
- Pin and transistor dependence:
  - The transistor stress duty depends on both inputs' duties and the configuration (Fig. 5.3, l.4406-4458): "duty of propagated signal and stress duty are not the same" (l.4451-4457).
  - The IN0 path has extra first-stage transistors (l.4937-4943).
  - Three transistor groups act per edge: conducting, blocking, and input-independent (l.5479-5492).
- The §5.6.1 model parameters (l.5635-5640) are identical to Naouss 2026 Table 3.
- A temperature test was still in progress, with no data (l.5877-5880).

**naouss2015_mr_low-cost-test-bench.**
- 1.2 V, 1300 h, self-oscillating CUTs at 17–110 MHz: about 10 ps/LUT (17 MHz) up to 22–26 ps/LUT (110 MHz), on LUT delays of about 1 ns (fig. 6; l.211-219). The authors attribute this to HCI or EM (l.173-181).
- 1.8 V, 360 h: DC0 fall +47 ps, DC1 +2 ps (l.216-219).
- Table 1 (l.288-299), Δt_fall in ps:

  | Stress | Δt_fall |
  |---|---|
  | DC1 | 0 |
  | DC0 | 45 |
  | HF (300 MHz), 90 % | 35 |
  | HF (300 MHz), 10 % | 55 |
  | LF (25 Hz), 90 % | 5 |
  | LF (25 Hz), 10 % | 30 |

- At the same duty, high frequency degrades more than low frequency (l.267-277).

**naouss2016_fpl_lut-nbti.**
- Same 1.8 V / 316 K / 3000 h campaign, 56 CUTs (l.60-64, 165-176).
- At 50 % duty: fall 20 ps and rise 8 ps per CUT, i.e. about 2 / 0.8 ps per LUT (l.82-85).
- Fit: m = 0.3, A = 0.0492, B = −0.1902, Kf = 0.02, C = 0.03787, D = −0.2146, Kr = 0.05 (l.236-238, 334).
- The K terms cover duty-independent transistors, such as unused inputs and SRAM configuration (l.239-243).
- PBTI and HCI are excluded at 25 Hz (l.181-200).

**naouss2016_mr_lut-hci.**
- Same campaign: 120 CUTs, 15 stress types × 8 CUTs (l.64-89).
- HF adds about 20 ps fall / 14 ps rise (l.109-114). HCI is independent of duty (l.96-102).
- Power law Δt = X(fT)^m with m = 0.6 (l.130-179).

**naouss2026_mr_duty-cycle-bti-lut.**
- 65 nm Cyclone III at 1.8 V, 316 K, 3000 h, 25 Hz, duties 0/10/30/50/70/90/100 %, 56 CUTs × 9 LUTs (l.521-573).
- At 50 % duty, about 2 ps fall and 0.8 ps rise per LUT (l.550-551).
- The text says fall degradation is worst "near α = 50%" (l.535-537). This contradicts Fig. 20a (rendered), where 0 % is the largest at about 6 ps/LUT.
- Fit limitations:
  - in-sample fit only (l.36-39, 711-715);
  - confidential data (l.729);
  - the coefficients are not to be transferred to other V or T (l.625-631);
  - the largest residuals are at 0 and 100 % (l.719-720).
- Table 3 (l.693-701) equals thesis §5.6.1 (l.5635-5640).

**naouss2026 — my computations.**
- `SCR/R3x_naouss26.py` evaluates Eq. 14 / Table 3 at 3000 h. Expressed like the paper's D (worst edge / static RO-mean, l.258):

  | Duty | 0 | 0.1 | 0.3 | 0.5 | 0.7 | 0.9 | 1 |
  |---|---|---|---|---|---|---|---|
  | D | 3.52 | 2.74 | 1.94 | 1.21 | 1.19 | 1.91 | 2.66 |

  Worst edge at 50 % / static worst = 0.34. Mean / static mean = 1.00–0.70.
- `SCR/R3x_naoussT43.py` applies the same normalisation to the measured Table 4.3:

  | Duty | 0 | 0.1 | 0.3 | 0.5 | 0.7 | 0.9 | 1 |
  |---|---|---|---|---|---|---|---|
  | D | 3.61 | 3.28 | 1.98 | 1.09 | 1.22 | 2.27 | 2.74 |

  At 50 %: worst/static worst = 0.30. At 50 % duty the worst edge is 1.85× the 25 Hz value at 100 MHz and 2.43× at 402 MHz.
- `SCR/R3x_naouss16.py` (FPL 2016 model) gives D = 2.83 / 1.12 / 2.35 at duty 0 / 0.5 / 1, and worst/static worst at 0.5 = 0.40.

**stott2009_fpt_lut-degradation.**
- **Simulation only:** Spectre, 45 nm PTM, 2-LUT (l.134-138).
- NBTI makes rising edges faster and falling edges slower (l.248-256).
- With random inputs, "all propagation paths similarly affected" (l.355-363).
- HCI stress varies ×27 with the LUT function (l.234-237).

**stott2010_fpga_degradation-measurement-modelling (FPGA'10).**
- Setup: 2 × EP3C25, one stressed and one control (l.454-462), at 2.2 V / 420 K (l.287-304), measured at 1.2 V / 30 °C (l.466-469), for 75 d.
- Modes: DC0, DC1, 1 Hz at 50 %, 300 MHz at 50 % (l.432-450).
- LUT slow edge (fig. 6): DC0 −13.7, 300 MHz −13.9, 1 Hz −9.5, DC1 −5.3 %.
- LUT mean of edges (fig. 9): DC0 −9.0, DC1 −7.9, 1 Hz −9.6, 300 MHz −12.4 %.
- Derived ratios:
  - mean, 1 Hz / DC0 ≈ 1.07;
  - slow edge, 1 Hz / DC0 ≈ 0.69;
  - DC0, slow / mean ≈ 1.52.
- Interconnect slow edge (fig. 7): C4 DC0 −10.5, DC1 −5.2, 1 Hz −5.3, 300 MHz −10 %. R24 is similar.
  - Interconnect/LUT ratio: DC0 ≈ 0.77, 1 Hz ≈ 0.56–0.64, DC1 ≈ 0.85–0.98.
  - The interconnect CUTs contain three LUTs (l.270-272).
- Under DC1, the interconnect degrades more than the LUTs (l.484-490).
- "Possible delay between removing stress and testing allows recovery" (l.488-492).
- The control device slowed about 0.5 % (l.773-780).

**stott2010_fpl_degradation-mitigation (not cited by the paper).**
- Medium regime 1.8 V / 400 K, 1000 h, Cyclone III (l.90-97, 341-342).
- LUT chain (l.319-381): DC0 +266 ps (7 %), DC1 +29, LF +144, HF +161 (4.3 %), unused +109 (2.8 %).
- R24 (l.438-464): DC0 +169, DC1 +2, LF +80, HF +95, unused alternative +43 ps. "2.7 % … 5.2 % in worst case" (l.486-489).
- Spare LUT paths CD0..CD3, ps (l.496-532):

  | Mode | CD0..CD3 |
  |---|---|
  | DC0 | 242 / 235 / 225 / 201 |
  | DC1 | 55 / 57 / 46 / 31 |
  | LF | 152 / 150 / 140 / 119 |
  | HF | 166 / 160 / 152 / 130 |
  | Inactive | 109 / 90 / 86 / 97 |

- NBTI degrades "any part of the circuit that is powered up, regardless of its activity level" (l.272-274).
- Derived ratios:
  - least-stressed path (CD3) / stressed path (CD0): 0.83 (DC0), 0.78 (LF, HF), 0.56 (DC1);
  - LF/DC0: 0.54 (LUT), 0.47 (R24);
  - R24/LUT in absolute ps: DC0 0.64, LF 0.56, HF 0.59, DC1 0.07.

**aguirre-morales2018 / 2021.**
- Cyclone IV with Quartus SDO back-annotation and ModelSim simulation, using the Naouss NBTI form plus an HCI term.
- "Frequency and duty cycle of every port of every LUT" are computed and applied "to each of the input-to-output paths" for rise and fall separately (2018 l.120-123, 287-293; 2021 l.109-115).
- Validation is simulation only (2021 l.338-342).

**kiamehr2011_fpt_lut-nbti-pbti.**
- **Simulation only:** HSPICE, 22 nm PTM HK/MG (l.283-286). The amplitude is set so that an inverter gains 10 % in 3 y (l.290-293).
- Configuration, SP and implementation all matter (l.345-351).
- For a pass-transistor 2-LUT with NBTI+PBTI (fig. 10), sweeping the input SPs within one configuration changes ageing ×1.3–2.6. Examples: OR 9.5–23 %, NAND 10–26.5 %. The overall range is 9.5–28 %.

**yabuuchi2010_fpt_nbti-guardband.**
- **Simulation only:** 65 nm, NBTI only; dynamic/static Vth ratio assumed 0.3 (Table I, l.98-109).
- In a routing path, rise delay decreases; fall increases +0.7–3 % (FF) or stays about constant (SS) (l.252-255).
- "Pull-up PMOS in level restorer relieves NBTI" (l.286-291).

**yabuuchi2012_ipsj_routing-nbti.**
- **Simulation only:** 65 nm, 100 °C, 1.2 V, 10 y.
- Routing switch at FO4: rise +3.46 %, fall −3.36 %. FO2/4/8: rise 2.59/3.46/4.85 % (l.236-245).
- With 1 mm of wire (TT): rise +7.64 %, fall +1.16 %. The fall sign changes at about 120 µm of wire (l.330-357).

**leong2013_fpl_local-aging-sensors.**
- No ageing is measured. Ageing is emulated by raising f_clk; the board works at 190 MHz against ISE's 166 MHz (l.208-218).
- "CMEs with low switching activity (mainly '0' at inputs) will age faster" (l.114-117).

**amouri2014_fpl_aging-effects-experimental.**
- Setup: Spartan-6 (45 nm), 1.8 V, 80 °C, 7 d (l.172-174, 210-234). Degradation reaches 5.17 % (l.203-206).
- Day 7: S1 (internal SP 5/95/5 %) ages about 18 % more than S3 (95/5/95 %); S2 about 10 % more than S4 (l.213-218).
- Within one day of recovery these differences equalise (l.218-223, 317-327).
- S2 runs about 250 % faster but shows only about 12 % more ageing, so HCI < BTI (l.230-239, 313-315).

---

## 2. Claim check

**C1 — l.132.**
- Paper: "hot-carrier injection (HCI) is measured to be two to three orders of magnitude smaller at ordinary operating conditions~\cite{coutet2020}".
- Sources:
  - 65 nm, 1.8 V: 402 MHz adds about 20 ps/CUT for every duty (naouss2016_thesis:3817-3839), against 17.7 ps of BTI at 50 % and 25 Hz (Table 4.3, l.3234-3243).
  - 65 nm, nominal 1.2 V: a frequency-dependent part of 2.3 % at 110 MHz against 0.7 % extrapolated to zero frequency (thesis l.2998-3001).
  - 28 nm: Cook attributes the stressed-path ageing under RO stress to HCI (cook2024_fpl:540-545).
  - 45 nm: HCI is smaller than BTI, but only by a factor (amouri2014:230-239).
- Verdict: **imprecise.** The statement is Coutet-specific (28 nm, below 60 °C). LUT-level measurements on other nodes do not show orders of magnitude.
- Fix: write "at 28 nm in Coutet's data", and add one sentence that 65 nm LUT data show an HCI contribution of the same order as BTI at ≥100 MHz.

**C2 — l.144 (Stott).**
- Paper: "Stott et al.\ aged 65~nm Cyclone III devices with ROs~\cite{stott2009,stott2010}".
- Source: stott2009 is a simulation, "Spectre … 45nm PTM" (stott2009:134-138).
- Verdict: **wrong for stott2009.**
- Fix: cite stott2010 (FPGA'10) and stott2010fpl for the measurement, and stott2009 for the LUT model.

**C3 — l.144 (Naouss).**
- Paper: "re-fitted their data with a duty-resolved per-edge model in 2026~\cite{naouss2026}".
- Sources: Table 3 in naouss2026 (l.693-701) is identical to the 2016 thesis parameters, for example n = 0.28874, A = −0.0996598, X = 0.0286882 (naouss2016_thesis:5635-5640).
- Verdict: **imprecise.**
- Fix: "published in 2026 the duty-resolved per-edge model of the 2016 thesis~\cite{naouss2016thesis,naouss2026}".

**C4 — l.144 (Gaskin, Cook).**
- Paper: "Gaskin, Cook et al.\ aged LUTs and wires with configuration-induced short circuits and found no recovery~\cite{gaskin2020,cook2022,cook2024,cook2024thesis}".
- Sources:
  - Gaskin and Cook 2022 measured whole ROs.
  - The thesis reports recovery under real workloads: 0.006 MHz in 67 d, "~4.4 years to fully recover" (cook2024_phd:4313-4333).
  - Cook states that the absence of recovery "contradicts our belief that BTI is a major factor" (cook2022:1019-1023).
- Verdict: **imprecise.**
- Fix: "found no or very slow recovery after short-circuit heating (>170 °C sensor reading), which the authors themselves find inconsistent with BTI".

**C5 — l.148.**
- Paper: "Aguirre-Morales and Marc applied the 65~nm per-LUT model to Cyclone IV circuits through Quartus back-annotation".
- Source: "frequency and duty cycle of each input of every LUT … drift of TRise and TFall corresponding to each of the input-to-output paths" (aguirre2018:287-293; aguirre2021:109-115).
- Verdict: **imprecise, and it matters for the novelty claim.** The prior work already did per-pin, per-edge, duty-resolved ageing on post-route designs. Point (ii) of l.148 ("a duty law … acting on the edge asymmetry, instead of a fitted device-level law") is new only in that the duty law is 28 nm measured RO data rather than a 65 nm LUT model.
- Fix: describe Aguirre's per-pin, per-edge method, and narrow claim (ii) accordingly.

**C6 — l.224.**
- Paper: "0.67 from Stott's long-path oscillators (via Sobas p.~52) … range 0.47--0.67".
- Sources:
  - Stott FPGA'10 interconnect/LUT on the slow edge (fig. 7 vs fig. 6): DC0 ≈ 0.77, 1 Hz ≈ 0.56–0.64, DC1 ≈ 0.85–0.98. The interconnect CUTs include three LUTs (stott2010_fpga:270-272).
  - Stott FPL R24/LUT in ps: DC0 0.64, LF 0.56, HF 0.59, DC1 0.07 (stott2010_fpl:319-381, 438-464).
  - Cook: DC0 > DC1 on short wires, equal at VLong12 (cook2024_fpl:598-643).
  - Yabuuchi 2012: routing ageing depends on wire length and load (l.236-245, 330-357).
- Verdict: **imprecise.** 0.67 lies within Stott's values, but r depends on the stress mode (0.07–0.98) and on the wire. The used range, 0.47–0.67, does not include DC0 short-wire values up to about 0.77, nor DC1 values below 0.1.
- Fix: cite Stott directly with the stress mode, and widen the range or state the restriction. See §4b.

**C7 — l.244.**
- Paper: "Stress frequency up to 50~MHz does not reduce the drift."
- Source: at 65 nm the drift rises with frequency, ×1.85 at 100 MHz and ×2.43 at 402 MHz for the worst edge at 50 % (Table 4.3; `SCR/R3x_naoussT43.py`).
- Verdict: **correct for 28 nm.** The 65 nm data agree in direction (no reduction), and ignoring the frequency increase is not conservative there.
- Fix: none needed for 28 nm. Mention it under the HCI scope.

**C8 — l.245.**
- Paper: "Device-level measurements give lower ratios … because they measure one transistor, which recovers, while an RO stage contains the transistors of both edges."
- Source: LUT-chain measurements, which contain both edges, give worst-edge-at-50 % / static-worst-edge of 0.30 (naouss Table 4.3), 0.34 (Naouss 2026 model) and 0.40 (FPL 2016 model). Stott FPGA'10 gives 0.69 for the slow edge at 1 Hz/DC0, and Stott FPL gives LF/DC0 = 0.54 for the mean.
- Verdict: **unsupported as an explanation.** A circuit-level, both-edge measurement can show ratios as low as the device level.
- Fix: say that 0.69–0.89 is what Coutet's 28 nm ROs show, and that 65 nm LUT chains gave 0.30–0.69.

**C9 — l.464, first part.**
- Paper: "Cook et al.\ found no recovery larger than 0.029\% over 30 days~\cite{cook2022} and Gaskin et al.\ none over 16 days".
- Sources: cook2022:738-741; gaskin2020:378-380.
- Verdict: **correct as numbers, but incomplete as evidence** about BTI recovery at operating conditions. These are short-circuit heating experiments, EM is hypothesised (gaskin2020:331-362), and Cook doubts BTI (cook2022:1019-1023).
- Fix: add that context, plus the thesis result (cook2024_phd:4313-4333) and Amouri's recovery within 1 d (amouri2014:218-223, 317-327).

**C10 — l.464, Slimani.**
- Paper: "Slimani et al.\ observed 1.8\% recovering to 0.8\% in eight days at \SI{125}{\celsius} (as quoted by Gaskin et al.)".
- Source: Gaskin quotes "400% of the nominal value" (gaskin2020:73-76). 125 °C is Cook 2022's wording (cook2022:166-169), and Cook's own Table 2 says 120 °C (cook2022:881).
- Verdict: **wrong attribution.**
- Fix: quote Slimani's primary source (R1), or say "as quoted by Cook et al. (125 °C; 120 °C in their Table 2)".

**C11 — l.464, conclusion.**
- Paper: "for duty-cycled stress it is already contained in the measured duty data".
- Verdict: **correct in principle**, for Coutet's 25 Hz data.

**C12 — l.571.**
- Paper: "The test needs no thermal chamber if the device is self-heated to the target junction temperature, as Cook et al.\ and Gaskin et al.\ did".
- Source: neither held a target Tj. The sensor reading is a "lower bound … junction likely much higher" (gaskin2020:317-319), and the uncertain Tj prevented an acceleration factor (cook2022:1098-1102).
- Verdict: **wrong as stated.**
- Fix: "Cook et al. and Gaskin et al. self-heated devices with short circuits but could not determine Tj; a self-heated test must read and regulate it".

**C13 — l.580.**
- Paper: "Cook and Goeders measured 34--50\% differences in LUT ageing depending on which input is stressed~\cite{cook2024}".
- Sources: Table III gives 21.7–34.2 % of the total (cook2024_fpl:340-345). The "50 %" is (6.1 − 4.0)/4.0 for one case (l.558-562), which the thesis calls "34%" (cook2024_phd:5589-5592). The variable is the path selected by all five select inputs together (0x00 vs 0x1F) and the INIT, not "which input".
- Verdict: **imprecise.**
- Fix: "the targeted LUT path aged 22–34 % more (as a share of total slowdown; up to 1.5× in one case) than a path selected by the opposite input values (Cook and Goeders, Table III)". Add the quantification from §4a.

**C14 — l.580, assumption.**
- Paper: "Cells are stressed like their output net".
- Sources:
  - In favour: Cook's Table II, grouped by output value (output 0: 6.20 %, output 1: 5.33 %, no overlap).
  - Against: transistor duty depends on all inputs and the configuration (naouss2016_thesis:4406-4458; kiamehr2011:345-351).
- Verdict: **acceptable approximation, bounded by the bound case; not stated quantitatively.**
- Fix: see §4a.

**C15 — l.266.**
- The 28 nm D values (1.534, 1.150, 1.064, 1.363, 1.235) match `studies/S15_element_model_v2/duty_factor.csv`.
- Verdict: **correct transcription.** See §3d on support.

---

## 3. Missing

**a. Pin and path dependence of LUT ageing.**
- The paper should state the measured size of input and path dependence:
  - Cook Table III: 21.7–34.2 %.
  - Stott FPL: a LUT path not selected during stress still ages 0.56–0.83 of the selected path. "Unused parts of LUT … suffered less degradation than default path" (stott2010_fpl:484-489, 496-532).
- Cook's warning on generalising should be noted: Vivado routes critical nets through I3–I5, which "skip over the left half of the LUT's multiplexer tree" (cook2024_phd:5906-5913).

**b. Routing under DC0 vs DC1, and long wires.**
- The paper does not mention either effect:
  - DC1 barely ages routing: R24 +2 ps against +169 ps for DC0 (stott2010_fpl:438-464).
  - DC0 ≈ DC1 at VLong12 (cook2024_fpl:630-643).
- These matter because a single r is applied to every net, whatever its SP, and to every wire type.

**c. Recovery outside short-circuit experiments.**
- Amouri: the differences equalise within 1 d (amouri2014:218-223).
- Stott FPGA'10: recovery possible during measurement (l.488-492).
- Cook thesis: slow, about 4.4 y to full recovery under real workloads (l.4313-4333).

**d. Duty data from the LUT level.**
- The paper does not use the LUT-level duty data: Naouss Table 4.3 and Stott FPGA'10/FPL. On the paper's own normalisation, 65 nm LUT chains give D(0) ≈ 3.5–3.6 and D(0.5) ≈ 1.1–1.2.
- Their shape is like the 16 nm model (2.658 / 0.762 at SP 0 / 0.5) rather than the 28 nm table (1.534 / 1.064). This supports the paper's statement that the duty law is node-specific.
- The paper should say plainly that the 28 nm table rests on one RO type at one condition (it does so at l.579), and that LUT-level 65 nm data have a smaller D(0.5)/D(0).
- The 28 nm table (D(0.5)/D(0) = 0.69) sits at the top of the LUT-level range, 0.30–0.69. So for the activity case at 28 nm the table is on the conservative side, not the optimistic one.

**e. HCI at high toggle rates.**
- Naouss measured HCI = X(fT)^0.6 (naouss2016_mr_lut-hci:130-179). Scaled by (f/402 MHz)^0.6, the 402 MHz HCI increment (about 20 ps/CUT) becomes 0.145× at 16 MHz and 0.22× at 32 MHz. That is about 3–4 ps per CUT against 17.7 ps BTI at 50 % duty: 15–25 % at 65 nm and 1.8 V.
- This is a different node and voltage. It nonetheless argues against "two to three orders" as a general statement (C1).

**f. Uncited sources.**
- stott2010_fpl, naouss2016_thesis, kiamehr2011, amouri2014, yabuuchi2010/2012 and leong2013 are not cited.
- At least stott2010_fpl (for §3a–b) and naouss2016_thesis (for §3d–e) should be.

---

## 4. Simulation and analysis needs

**a. Per-pin SP correction — Vivado/xsim data only. A first screening is done here.**

What I ran, on `RUN`:
- Command: `python3 -I SCR/R3x_pinsp.py RUN`.
- Method:
  - parse `sim_<d>/activity.saif`, with SP = T1/(T0+T1);
  - parse `sim_<d>/netlist.v` for the LUT port connections;
  - for every LUT on the reported paths in `arcs.csv`, evaluate the 28 nm 1.10 V table with the quasi-static band 0.05, as in `s15 make_dfun`.
- Comparison: D(SP_out) against max(D(SP_out), max over input pins D(SP_in)).
- Coverage: LUTs with all pins resolved: aes 83 of 120, picorv32 90 of 90, sha256 55 of 100. Some bus nets did not match by name. `SCR/R3x_pinsp_avail.py` gives the same result using the resolved pins only, over 296 LUTs.

Results, as the ratio max(D_in, D_out)/D_out (fully resolved LUTs):

| Design | Median | Mean | LUTs with ratio > 1.05 |
|---|---|---|---|
| aes | 1.058 | 1.089 | 66 % |
| picorv32 | 1.313 | 1.265 | 88 % |
| sha256 | 1.342 | 1.218 | 76 % |
| All designs | — | 1.19 | — |

- The maximum over all designs is 1.436. Every value is ≤ D_max/D_out, so the bound case (D = 1.534 everywhere) still covers the correction.
- Using resolved pins only, the mean is 1.165.

What it would change:
- Taking the worst pin multiplies the LUT and pin-delay (logic) part of the activity-aware ageing by about 1.1–1.3 on average.
- That moves the 28 nm activity margin (3.53 %) toward the bound (4.23 %), by at most the logic share of the path increment times that factor.
- I did not compute the margin itself. Doing so needs one re-run of S15 with this variant, using Vivado data already on disk.

The worst-pin rule is conservative, not physical. A physical correction needs a bias model of the 7-series LUT, either Cook's bias diagrams or Naouss's transistor-group model; there is no published 28 nm calibration. **Recommendation:** report the worst-pin variant as the upper activity case next to the output-net case.

**b. Routing ratio — analytic, no Vivado run needed.**
- Command: `python3 -I SCR/R3x_rho.py RUN`. It uses the composition factor ρ = [1 − f_path(1 − r)]/[1 − f_RO(1 − r)] from l.292, with f_RO = 0.30.
- Over 5587 paths in `design_paths.csv`, the Vivado route share (without the pin correction) has median 0.818 and p5–p95 0.604–0.897.
- At f_path = 0.818, ρ for each r:

  | r | 0.07 | 0.47 | 0.57 | 0.67 | 0.77 |
  |---|---|---|---|---|---|
  | ρ | 0.332 | 0.673 | 0.744 | 0.810 | 0.872 |

- Inside 0.47–0.67, ρ moves about ±10 %. This is why the Sobol index of r is below 0.01 (l.452).
- Over Stott's mode-dependent range, ρ moves from −55 % to +17 %. The pin correction lowers f_path, which reduces this sensitivity.
- What is needed:
  - Either make r depend on the net's SP (DC1-dominated nets low, DC0 nets about 0.64–0.77, from Stott) and widen the S18 range accordingly,
  - or state that the bound uses a DC0-like r and that r ≥ 0.47 is conservative only if DC0-held nets dominate.
- 28 nm data giving r by SP do not exist. Cook Table IV gives differences, not ratios.

**c. Recovery.** No simulation needed. The text fixes in C4 and C9–C10 are enough.

**d. Duty table.** No new simulation is strictly needed.
- An optional analytic check is to re-run S15 with the D(0.5)/D(0) ratio set to 0.30–0.40, the 65 nm LUT-level range. The activity margin would fall, so the current table is the conservative choice. This would show how much activity-awareness could gain if 28 nm LUT-level duty data were like 65 nm data.
- There is not enough to justify replacing the table: different node, 1.8 V, 43 °C, and Naouss forbids V/T transfer (naouss2026:625-631).

---

## 5. Referee verdict

**Novelty.** The paper converts same-node measured RO drift into a design margin using Vivado STA and simulated activity. This is useful, but closer to prior work than §2 states:
- Aguirre-Morales and Marc already applied a per-pin, per-edge, duty-resolved LUT model to back-annotated post-route designs (C5).
- Naouss's model is a measured circuit-level per-edge duty law (65 nm).

The new elements are:
- the 28 nm and 16 nm calibration;
- the voltage and supply term;
- the uncertainty budget;
- the Vivado-based checks.

**Correctness.** The LUT-level and 65 nm statements are mostly sound in substance. The errors are of attribution and wording:
- C2 and C10 are wrong attributions; C12 is wrong as stated.
- C1, C3–C6, C8 and C13 are imprecise or unsupported.

None of these changes the 28 nm bound. The main model risks within my scope are:
1. The output-net SP. My screening gives +9–27 % on LUT D, inside the bound.
2. A single r for all nets. ρ is sensitive outside 0.47–0.67.

**Significance.** The measured data on which the activity-aware margin rests are: one 28 nm RO type at 1.10 V/115 °C; one board each in the Cook and Gaskin experiments; and confidential in-sample 65 nm fits. The bound result is robust; the activity-aware reduction (4.23 → 3.53 %) is the less certain part.

**Major issues.**
- **M1.** Quantify the output-net assumption. Add the worst-pin variant from SAIF and netlist (§4a) and report its margin.
- **M2.** Justify the r range against stress-mode and wire-length dependence, or make r SP-dependent (§4b; C6).
- **M3.** Correct the recovery paragraph and the self-heating statement (C4, C9, C10, C12).
- **M4.** Restate the novelty against Aguirre/Naouss (C5) and the explanation of the duty ratio (C8).

**Minor issues.**
- C2: stott2009 is a simulation.
- C3: the 2026 "re-fit" is the 2016 model.
- C13: the 34–50 % figure.
- C1: the scope of the HCI statement.
- Cite stott2010_fpl and naouss2016_thesis.
- Note the internal inconsistencies of the cited sources (Naouss 2026 text vs Fig. 20; Cook FPL "50 %" vs thesis "34 %"; Slimani at 125 °C vs 120 °C) wherever the paper uses those numbers.
