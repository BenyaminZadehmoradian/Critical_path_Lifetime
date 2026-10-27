# R4: design-level ageing estimation, path selection, guard bands

Reviewer R4, 2026-10-28. Scope: design-level FPGA/ASIC ageing estimation (Amouri, Ebrahimi, Srinivasan, Khaleghi, Firouzi, Ghaderi, Lorenz, Karapetyan, Koppaetzky), in-field sensing (Nogueira, Miyake, Drewes, Alencar), guard bands (Iyer), and process-variation (Yu). Focus items (a) to (d) of the brief are answered in Sections 2 to 5. Earlier reviews (docs/review_2026-10-27/) were not read.

Computations were run with scratch scripts in `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/`:
- `eb_cmp.py`: Coutet g at Ebrahimi's conditions, and Ebrahimi Table V as a fraction of the clock period.
- `r4_s19act.py`: S19 re-run with the activity-aware aged WNS. Output is `r4_s19_activity.csv` in the same folder.
- `r4_misc.py`: Drewes, Nogueira and Alencar cross-checks, plus the "order of magnitude" check.
- An inline Python snippet on `studies/C2_cross_c2/results.csv` (shown in Section 2, claim C11).

All of them use the Coutet constants as written in the paper: DC0 A=-0.5915, n=0.2620, Ea=0.0887 eV, gamma=1.231; DC1 A=-0.0661, n=0.2645, Ea=0.1604 eV, gamma=4.804. They use g = -nu/(1+nu), with the Sobas constants for 16 nm. Image-only tables and figures were rendered with `pdftoppm -r 150`: Ebrahimi TCAD pp. 4, 6, 7, 11, 12, and Miyake p. 131.

---

## 1. Sources: relevant facts

**ebrahimi2020_tcad_representative-critical-paths.txt (Ebrahimi & Navabi, TCAD 2020).**

Model fit:
- Five chips at five temperatures (L299-301).
- Table I (L342; rendered p. 7): T = 310-350 K, duty Y = 10-90 %, toggling at 3 M/s, read after 4 months. Values are "average delay (ps)" of 353-567 ps. The fresh delay d0 is not given.

Validation device and stress protocol:
- The validation device is an Artix-7 XC7A200T (L350, L458).
- Stress/measure protocol (Fig. 4, p. 6): 18 h stress, 10 min relaxation powered off at 298 K, measurement in under 1 s.
- **No supply voltage is stated anywhere** in the text. A grep for Vdd/VCC/voltage finds only generic statements (L47-48).

Model form (Eq. (1), p. 4):
- dd = P_BTI · t^(1/6) · Lambda^(1/6) · e^(-Ea/kT) · d0, with Lambda = Y / (1 + sqrt((1-Y)/2)). This is monotonic in Y.
- P_BTI = 3.9744e-4 and P_HCI = 3.5725e-13. Ea and the time unit are not given.

Thermal setup (Table II, L395): HotSpot with no heatsink, R_th = 19.88 °C/W, die 11.1 x 12.05 mm.

**Table III (L681; rendered p. 11) gives the clock frequencies:**

| Design | Clock |
|---|---|
| S15850 | 201 MHz |
| S38417 | 162 MHz |
| B20 | 136 MHz |
| FIR | 131 MHz |
| AES | 156 MHz |

Table V (L747; rendered p. 12), Model / Measured in ns, at 4 months -> 6 months:

| Design | RCP | CP1 | CP2 | CP3 |
|---|---|---|---|---|
| B20 | 0.244/0.24 -> 0.261/0.25 | 0.22 -> 0.23 | 0.22 -> 0.23 | 0.22 -> 0.23 |
| FIR | 0.25/0.27 | 0.22/0.22 | 0.23/0.24 | 0.22/0.25 |
| AES | 0.22/0.24 | 0.18/0.19 | 0.19/0.20 | 0.19/0.20 |

- Average model-vs-measurement errors are 1.41/1.72, 2.19/1.72 and 1.99/2.92 % (L799).
- The workload cycles W0-W3 (Fig. 15) with durations not stated. The die temperature during the six months is not stated.
- The sensor measures delay = tau - t1 by MMCM phase shift, "with picosecond resolution" (L771). Ghaderi 2017 L136-137 gives the phase-shift step as N·Tclk/256, about 25 ps at 156 MHz.
- The model's 6-month/4-month ratio is 1.0699 = 1.5^(1/6) (`eb_cmp.py`). Fig. 16 shows 5-year predictions of about 0.35-0.40 ns.

Internal inconsistencies:
- The model column of Table I is symmetric in Y (e.g. 400 ... 358 at 50 % ... 400). The monotonic Eq. (1) cannot produce that.
- One Table I error entry reads "206 %" for 449 vs 461.

Same-node duty data the paper ignores:
- Table I's measured duty dependence is U-shaped, with its minimum at 40-50 %.
- The ratio 50 % / max(10 %, 90 %) is 0.82, 0.81, 0.76, 0.90 and 0.91 at 310-350 K. Coutet's D(0.5)/D(0) is 0.69.
- The Table I temperature ratio 350 K/310 K at 50 % duty is 1.465. That equals Coutet's DC0 Ea (1.462); DC1 would give 1.986.

**ebrahimi2016_date_path-selection-sensors.txt (DATE 2016).**
- Virtex-6 (40 nm). It uses an assumed degradation of 15 % over 5 years at 380 K (L352-357), not Artix-7 measurements.
- Fig. 3 shows S38417 path temperatures of 344-362 K, i.e. intra-die gradients of about 18 K.
- Paths that are not critical when fresh become critical after ageing.

**ebrahimi2020_tc_lut-input-reordering.txt (TC 2020).**
- In the LUT, "inputs A1 and A2 are connected to 64 and 32 transistors" (L182), so stress depends on which input pin a net uses.
- This supports the paper's limitation on pin-dependent LUT stress and A1 being slowest.

**amouri2012_fpl_high-level-aging-estimation.txt (FPL 2012).**
- The flow is: timing report, then post-P&R VCD signal probabilities, then HotSpot temperature, then per-node aged delay.
- It assumes 15 % over 5 years (L589-590).
- Its path-selection criterion is paths within x % slack, where x = the maximum expected degradation (L280-284).
- It states that the abstraction "may not be enough to have an accurate design margin determination" (L549-551).

**amouri2012_fpt_routing-aging.txt (FPT 2012).**
- Routing ageing is taken as the maximum of rise and fall (L141).
- NBTI can speed up some transitions, and a higher Vdd gives less ageing for pass-transistor routing in their simulation (L289-306).

**amouri2015_phd-kit_fpga-degradation.txt (thesis).** Read: front matter and TOC, Sections 1.2-1.4, Ch. 2, Ch. 3 (summary and Table 3.5), Ch. 4 (via the FPT paper and summary), Ch. 5 in full, Sections 6.7-6.8, Ch. 7, Ch. 8 (L6672-7445), Ch. 9 (L7446-8618), Ch. 10 (L8619-9118) and Ch. 11.

Ch. 2: "At 50 % duty cycle, the net dVth is less than one-half of its DC value, with little or no frequency dependence up to 500 kHz [31]".

Ch. 3, Table 3.5: simulated LUT delay changes range from -2.37 % to 48.74 %.

Ch. 5 (measurement):
- Setup: Spartan-6 45 nm, 80 °C, 1.8 V (150 %), 7 days, measured at 1.2 V/25 °C.
- Ageing at day 7: S1 4.33 %, S2 4.86 %, S3 3.66 %, S4 4.43 %; the maximum is 5.17 %.
- Recovery: S1 fell to 3.37 % after one day.
- Signal probability matters: S1 aged 18 % more than S3, and S2 10 % more than S4.
- Frequency matters little: a sensor clocked 2.5x faster aged only 12 % more.
- Unused resources aged 3.60-4.57 %.
- No correlation was found between process variation and ageing.

Ch. 6: thermal camera error is about 1 °C (peak 3 °C). AES at 294 MHz on Virtex-5 reaches a 96.6 °C maximum with an 8-14 °C spread.

Ch. 7: the design-level flow as in FPL 2012, with an option to use measurements.

Ch. 8: a late-transition / warning sensor with sensitivity set by routing.
- Calibrated to about -50 ps on Virtex-6 (L7300-7330).
- Path selection: "sort the paths based on their timing slacks ..., estimate the aging of each path ..., resort the paths according to their aged delays" (L7196-7201).

Ch. 9: self-heating with 1805 SHEs.
- Power rises from about 2.5 W to 14 W, giving 126-132 °C (L8302-8312).
- The summary states "50 °C up to 125 °C ... with a high accuracy (± 1 °C)" (L8599-8605).

Ch. 10: LUT remapping in VTR.
- Routing ageing is "not considered in this work" (L8932-8933).
- Lifetime improvement is "more than 200 %" (L9105).

**amouri2015_phdforum_overview.txt.** An overview of the thesis only; its colour scale is 62-102 °C. It adds no further numbers.

**srinivasan2006_dac_flaw.txt (FLAW, DAC 2006).**
- Covers HCI, TDDB and electromigration on a 70 nm custom layout (L96), with VPR timing (L228).
- "nearly 6 % on an average ... over 3.5 years" (L225-231).
- BTI on paths is not the subject.

**srinivasan2008_tdsc_fpga-lifetime.txt (TDSC 2008).**
- "an average increase of 6.63 percent in the critical path delay after a period of one year" (L369-372), from simulation.
- Fig. 9 shows the rise and fall delays of buffers and level restorers trending differently with duty (L345-352). That is an edge-asymmetry, duty-dependent element model.

**khaleghi2019_tvlsi_routing-aging.txt (TVLSI 2019).**
- "routing resources contribute to 80 % of the total path delay" (L126).
- Fig. 6 plots the maximum of rise/fall versus signal probability. The minimum falls at ps 0.1 or 0.5 depending on architecture.
- A buffer degrades up to 9 % in 10 years at ps = 0, and 5.9 % at 0.46-0.57 (simulation).

**khaleghi2020_icfpt_routing-operating-conditions.txt (ICFPT 2020).** Operating-condition-aware P&R gives "an average frequency boost of 11.0 %" (L130, L653), in simulation.

**firouzi2015_todaes_representative-critical-path.txt (TODAES 2015).**
- "as highlighted by IBM, a 20 % timing margin is considered for voltage droop in POWER6" (L672-673).
- "Static guard-banding is the most common design-time technique to tackle aging" (L774).
- Table II: adaptive vs static guard-banding gains 22-30 % at t = 0 and about 10 % at 5 years.

**ghaderi2017_tc_sensible.txt (TC 2017).**
- The sensor's phase shift is N·Tclk/256 (L136-137).
- Ageing is emulated by over-clocking; there is no real ageing on hardware.
- The model gives AES 122 ps at 9.78 weeks.

**nogueira2025_sbcci_auto-tuning-aging-sensor.txt (SBCCI 2025).**
- Artix-7 on a Nexys 4 DDR (L138), testing a chain of 50 inverters (L191), with 19.85 ps phase steps (L106).
- Week 1 at 115 °C and +30 % VDD; week 2 at 125 °C and +40 % (L250-255).
- Slack at Corner 2 (85 °C, 1.000 V) went 1518 -> 1355 -> 1113 ps; at Corner 5 (33 °C, 1.000 V) 1607 -> 1488 -> 1208 ps (L205-208).
- The clock period is not stated.

**alencar2026_sbcci_burn-in-thermal-fpga.txt (SBCCI 2026).**
- Oven setpoint 80 °C, supply 1.3 V, 23.08 h (L25, L123, L144).
- Mean die temperature was 107.73 °C (bang-bang) vs 117.04 °C (PID), a difference of 9.37 °C. The paper reports an Arrhenius AF ratio of 1.65x at Ea = 0.7 eV (L29-30, L157-169).
- 19.85 ps per sensor count (L140).
- Residual slack sigma is 0.90/0.73 counts (about 17.9/14.5 ps). It cites Huang et al. 2022 (Sensors), a 28 nm 7-series ageing data set.

**drewes2024_asplos_pentimento.txt (ASPLOS 2024).**
- Experiment 1 uses a factory-new ZCU102 (UltraScale+, 16 nm) "in a Lab Companion OF-01E oven and set to 60 °C" (L456-459), with 200 h of static burn-in (L466).
- Routes of 1000, 5000 and 10000 ps (L462) show |TPHL - TPLH| differences of ±[1,2], ±[5,6] and ±[10,11] ps (L492-493, L544).
- Logic-1 burned routes recover in about 30-50 h; logic-0 routes take over 200 h (L499-507).
- AWS F1: ±[0.5,1.5] ps after 24 h vs ±10 ps on the new ZCU102 (L623).
- The TDC has "approximately 10 ps precision on the UltraScale+" (L813).
- The die temperature is not reported; the oven air was at 60 °C.

**miyake2019_prdc_in-field-delay-test.txt (PRDC 2019).** The txt is font-encoded with digits lost, so the PDF was rendered.
- p. 131: "Usually 3-5 percent delay degradation is taken into a design margin [23,24]".
- Cyclone IV (60 nm), 96.15 ps measurement step, 7.34 ps/°C (0.08 %/°C) on an 8942 ps path.
- No ageing is measured.

**lorenz2009_iolts_aging-timing-nbti-hci.txt (IOLTS 2009).**
- Worst-case assumptions overestimate path degradation "by at least 2.6" points (L41).
- "threshold voltage increases with lower supply voltage" sensitivity (L53).
- The critical path changes with workload (c880, SP = 0.2, L286).
- Analysis at 27 °C and 0.9 V vs stress at 125 °C and 1.32 V (L294-304). Degradation is 12.3-19.5 % (90 nm).

**lorenz2010_iccad_gate-macro-cell-aging.txt (ICCAD 2010).**
- Fig. 1 shows "pessimistic guardbanding (e.g. 110 % fresh delay)" (L24).
- Delay sensitivity to dVth "strongly increases with reduced supply voltage" (L158-159), and "the circuit's supply voltage over the lifetime is unknown" (L244).
- Sec. C: "To get D_age the upper bound of the edge weights must be used for calculating the path"; only paths with D_age > D0 can become critical (L473-483).
- Assuming all transistors drift like the worst one overestimates by about 20 % (L518). The aged slope is +24 %.

**karapetyan2015_vlsidat_aging-aware-sta.txt (VLSI-DAT 2015).**
- Author **Shushanik** Karapetyan (L4).
- Annotates aged gate delays into Synopsys PrimeTime (L24, L106, L200). 90 nm, 5.6-11.9 %, and the c5315 critical path changes.

**koppaetzky2016_date_rt-level-aging-timing.txt (DATE 2016).** RT-level ageing timing at 65 nm (L218), with RMS model error at most 0.53 % (L250). Not relevant to the FPGA claims.

**iyer2024_icfpt_versal-timing-margin.txt (ICFPT 2024).**
- Versal VCK190 at 0.8 V. Droops of "nearly 100 mV" (L33, L89) and 18-31 % frequency headroom vs Vivado (L34, L90).
- ASIC designers use "a 10 % voltage guardband" (L254). The vendor guardband is 2 x 3.4 % = 6.8 %, i.e. 55 mV (L262-265).
- Temperature rise is at most 12 °C (L277-280).
- Headroom "cannot be completely exhausted as some guardband related to ... aging effects ... must be considered" (L432-436).

**yu2010_fpt_process-variation.txt (FPT 2010).**
- On Spartan-3E, measured RO delay is 0.548-0.559 of the tool's timing value, "0.55 on average" (L390-402).
- This directly supports main.tex L533 ("slow corner about 1.95 times slower than typical"), but the paper does not cite it.

---

## 2. Claim check

**C1. L146:** "FLAW [srinivasan2006], Amouri and Tahoori, Khaleghi et al. and MAPLE estimate the ageing of mapped designs from device or SPICE models with an assumed amplitude".
- FLAW models HCI, TDDB and EM (srinivasan2006 L96, L225-231), not BTI path ageing.
- Amouri FPL assumes 15 %/5 y (L589-590), but thesis Ch. 5 also measures Spartan-6 drift, and Ch. 7 allows measured inputs.
- **Verdict:** imprecise.
- **Fix:** "FLAW (HCI/TDDB/EM) ..."; note that Amouri also measured 45 nm drift (4.3-5.2 % in 7 days at 1.8 V/80 °C).

**C2. L146:** "Simulation-based estimates are an order of magnitude or more more pessimistic than measured FPGA drift (review R4)."

Computed (`r4_misc.py`), using the Coutet bound path at 100 °C and 1.05 V (g x 4.23/3.34):

| Horizon | Coutet bound path | Simulation estimate | Ratio |
|---|---|---|---|
| 1 y | 1.89 % | Srinivasan 2008: 6.63 % | x3.5 |
| 5 y | 2.91 % | Amouri/Ebrahimi DATE: 15 % | x5.2 |
| 10 y | 3.51 % | Khaleghi 2019 buffers: 9 % | x2.6 |

- **Verdict:** wrong (the ratio is a factor of 2.6-5, not 10 or more). Also, "(review R4)" is an internal reference, not a citation.
- **Fix:** "are a factor of about 2.5-5 more pessimistic than the drift implied by measured 28 nm RO data", citing the three works with their numbers.

**C3. L146:** "Lorenz et al. and Karapetyan and Schlichtmann annotate aged delays into ASIC static timing".
- Supported by karapetyan L24, L106 and lorenz2010.
- **Verdict:** correct.
- **Fix:** references.bib gives the author as "Sergey Karapetyan"; the source says "Shushanik Karapetyan" (L4).

**C4. L148:** "Ebrahimi and Navabi fitted BTI and HCI models to RO measurements on five Artix-7 devices at 310-350 K and 10-90 % duty, ... measured those paths on hardware for six months [ebrahimi2020tcad, ebrahimi2016date]."
- Correct for TCAD (L299-301, L342, L763).
- DATE 2016 uses Virtex-6 with an assumed 15 %/5 y (L352-357). It contains no Artix-7 measurements.
- **Verdict:** imprecise.
- **Fix:** cite DATE 2016 only for path selection under thermal gradients.

**C5. L148, novelty (ii):** "a duty law measured on the same node acting on the edge asymmetry, instead of a fitted device-level law (Ebrahimi)".
- Ebrahimi's Table I is itself a measured duty dependence on the same node (Artix-7, 10-90 %). It is U-shaped, with 50 %/extreme = 0.76-0.91.
- Edge-asymmetric duty dependence for routing elements has been simulated before: Srinivasan 2008 Fig. 9 (L345-352), Khaleghi 2019 Fig. 6, Amouri FPT L141.
- **Verdict:** imprecise.
- **Fix:** what is new is the *measured* edge asymmetry (Coutet kappa) used as the element law. State that Ebrahimi measured a weaker duty effect (0.76-0.91 vs Coutet's 0.69 at 50 %), and discuss the difference.

**C6. L148, novelty (i), (iii), (iv):** voltage term, uncertainty budget, vendor-tool checks.
- No assigned source has a measured voltage term applied at the data-sheet supply. Ebrahimi does not state any voltage (grep).
- None has an inter-laboratory budget.
- **Verdict:** correct.

**C7. L388:** "The path delays, clock period and stress conditions of those values are not stated with the table".
- Table III (TCAD L681, p. 11) gives the clocks: B20 136, FIR 131, AES 156 MHz.
- The stress protocol is in Fig. 4 and Fig. 15. Only the voltage and die temperature are missing.
- **Verdict:** wrong.
- **Fix:** see C8.

**C8. L388:** "They are, however, of the same order as the 20-year delay increases computed here (0.38-0.59 ns, S21) ... would point to a drift amplitude well above Coutet's."

Computed (`eb_cmp.py`):
- Table V as a fraction of the clock period is **2.81-3.43 % at 4 months and 2.88-3.74 % at 6 months**. These are lower bounds on the fractional path drift, since path delay ≤ period.
- Coutet RO-mean g at 6 months (4380 h) is 0.66 % (37 °C, 1.0 V) to 1.24 % (100 °C, 1.05 V). With the paper's bound path factor (4.23/3.34 = 1.27) the path drift is at most about 1.58 %.
- **Ebrahimi/Coutet is therefore at least 1.8-2.0 at 100 °C, and about 3.2-3.5 at 37 °C**.
- Ebrahimi's 6-month values are already 60-80 % of the paper's own 20-year relative losses (S21: 0.379-0.594 ns at P = 9.83-13.06 ns, i.e. 3.85-4.7 %).
- Extrapolating to 20 years from 4 months multiplies by 60^(1/6) = 1.98 (Ebrahimi's exponent), e.g. 0.181 -> 0.358 ns (5.6 % of P), or by 2.9 with Coutet's exponent.

Caveats:
- (1) The supply voltage is unknown. If accelerated, the ratio falls.
- (2) The 4->6-month increments (0-0.03 ns) are at or below a 256-step MMCM phase resolution (about 25 ps at 156 MHz, ghaderi L136-137). The absolute values depend on the fresh-delay baseline of the sensor.
- (3) Table I's internal inconsistency (symmetric model column, "206 %" entry) lowers confidence in the data set.

- **Verdict:** imprecise. The comparison in absolute ns at different periods is the wrong one, but the conclusion ("well above Coutet's") is supported, and quantifiable.
- **Fix:** replace L388 with the relative comparison, ratio ≥1.8 (100 °C) to about 3.4 (37 °C) at unknown voltage. Include Ebrahimi as a fourth inter-laboratory point, or as an explicitly excluded outlier with reasons, in the amplitude sampling of Sec. interdataset.

**C9. L475:** "Lorenz et al. bound the paths that can overtake: a path can become critical only if its worst-case aged delay exceeds the fresh critical delay [lorenz2010], Sec. C."
- Matches lorenz2010 L473-483.
- The slack form with the aged WNS W (instead of the fresh critical delay) is a valid tightening, because W ≤ fresh WNS.
- **Verdict:** correct.

**C10. L478:** "In all 18 distinct implementations of the activity studies, every endpoint whose worst path can pass this bound is among the 100 reported paths (2-45 such endpoints per implementation)".
- `scripts/s19_path_completeness.py` computes W only for v1_static and v2_bound. My re-run with W from `margin_v2_activity` (`r4_s19act.py`, a_max = 0.0610 at 28 nm and 0.0433 at 16 nm) gives:
  - 28 nm: 4-113 candidates. **In 19 of 79 conditions, all of them AES (103-113 candidates), candidates lie beyond the 100 reported paths.**
  - 16 nm: 2-27 candidates, all within the reported paths.
- So the bound proves completeness for the bound model, but not for the activity margin that the paper reports for AES on 28 nm.
- Empirically, S11 (1000 paths, AES, random workload) gives an identical margin, but that covers one workload only. The constant, mix, keep, seeds, timing and len workloads are not covered.
- Second issue: SLICEM LUTRAM endpoints (e.g. picorv32, Setup_A5LUT) have negative setup time, with an incr of up to +0.118 ns and a clock uncertainty of 0.035 ns. There D ≤ R + skew - s understates D by up to about 0.083 ns, i.e. about 5 ps in the bound at a_max = 0.061.
- **Verdict:** imprecise. The claim holds for v2_bound only.
- **Fix:** state "for the bound model"; extend S19 to the activity W (or report 200 paths for AES 28 nm); bound D by the reported data-path delay rather than R + skew - s.

**C11. L479:** "Ageing all of them with the same model moves the aged worst slack by at most 0.62 ps".
- S19b ages with v2_bound without the LUT-pin split, and covers the 50 worst endpoints under the bound W.
- Under the activity W, AES 28 nm has candidates ranked 50-112 that S19b does not cover.
- **Verdict:** imprecise.
- **Fix:** "with the bound model (no pin split)"; extend to all candidate endpoints under the activity W.

**C12. L480:** "For 54 endpoints (45 of them in AES on 28 nm ...) ... excluded by the measured trend ... not by proof."
- Consistent with S19b, under the bound model.
- **Verdict:** correct (as far as it goes).
- **Fix:** add that under the activity model the AES count is 103-113.

**C13. L546:** "A guard written as a constraint is therefore a bias, not a guarantee".

Recomputed from `studies/C2_cross_c2/results.csv` with this inline Python snippet:

```
python3 -c "import csv;[print(r['node'][:4],r['design'],float(r['wns_flat'])>=float(r['flat_guard_ns']),float(r['aged_period_flat'])<=float(r['period_ns'])) for r in csv.DictReader(open('results.csv'))]"
```

- The flat guard is 5.21 % of P at 28 nm and 1.92-1.93 % at 16 nm.
- At 28 nm the guarded constraint was met in 5 of 11 designs (picorv32, fpu_add, serv, xgmii_tx, neorv32). All 5 meet aged timing at P.
- The 6 that did not close (aes, sha256, sha512, chacha, blake2s, biriscv) fail aged timing.
- So in this run, whenever the guard closed, aged timing was guaranteed under the model. The "bias" finding comes from over-constraining designs at their fmax, where the constraint is infeasible.
- At 16 nm the guard (1.9 %, from v1 constants) is below the v2 bound of 2.14 %. The implementations have large fresh slack (e.g. AES WNS 1.457 of 6.495 ns), so the 16 nm experiment cannot test the guard.
- C7's numbers match the paper (flat 11/11 shorter, median -1.97 %, p = 0.001; aware +3.32 %, p = 0.012).
- **Verdict:** imprecise.
- **Fix:** "A guard that cannot be met at the target period does not deliver its margin. Where it was met (5/11 on 28 nm), aged timing held". Separate feasibility from bias.

**C14. L114 and L595:** "The customary 10 % clock margin covers the 95th percentile of every 28 nm condition studied."
- No source supports a "customary 10 % clock margin" dedicated to ageing:
  - Iyer's 10 % is a *voltage* guardband (L254), and Iyer says the guard band must also absorb droop and jitter, with ageing held back on top (L432-436).
  - Firouzi's 20 % (POWER6) is for voltage droop (L672).
  - Lorenz 2010 gives "e.g. 110 % fresh delay" for ageing (L24).
  - Miyake says "3-5 percent delay degradation" (p. 131). That does not cover the 28 nm P95 (about 7.9 %).
- **Verdict:** unsupported.
- **Fix:** cite Lorenz 2010 Fig. 1 for 10 % and Miyake for 3-5 %. State that the clock margin is shared with voltage droop (Iyer: up to about 100 mV on Versal), jitter and temperature, so the ageing part of a 10 % margin is smaller than 10 %.

**C15. L533:** "the slow corner is a worst-case bound about 1.95 times slower than typical room-temperature silicon".
- Consistent with Yu 2010 (measured 0.548-0.559 x tool delay, L390-402).
- **Verdict:** correct.
- **Fix:** cite Yu 2010 as independent support.

**C16. L568:** "a register-to-register path with a phase-stepped slack sensor [nogueira2025, ghaderi2017] ... within the ±0.5 ps reading uncertainty of Coutet's Fig. 105".
- The cited sensors step in 19.85 ps (Nogueira L106) or about Tclk/256 (Ghaderi L136-137).
- The ±0.5 ps refers to Coutet's RO reading, not to the proposed path sensor.
- At 100 °C/1.05 V and 1000 h, g ≈ 0.83 % on a path of a few ns gives about 20-40 ps. That is 1-2 sensor steps, and Alencar's residual sigma is about 15-18 ps.
- **Verdict:** imprecise.
- **Fix:** state the sensor quantisation (≈20 ps) and the required averaging or path length, e.g. a path of at least 10 ns (≈80 ps at 1000 h) so that the predicted value is several steps.

**C17. L571:** "The test needs no thermal chamber if the device is self-heated ... [cook2022, gaskin2020]".
- Feasible per Amouri Ch. 9 (50-125 °C, ±1 °C, L8599-8605).
- Alencar shows that the control method changes the die temperature by 9.37 °C at the same setpoint (L29). With Coutet Ea that changes the drift by only 1.07-1.12x (`r4_misc.py`).
- **Verdict:** correct.
- **Fix:** optionally cite Amouri Ch. 9 and Alencar. Note that with Coutet's small Ea, a ±5 °C error matters little, but it does matter for a falsification test that uses Ea = 0.7 eV.

**C18. L582:** "Spatial temperature gradients, which can let another path overtake [ebrahimi2016date], are not modelled."
- Ebrahimi DATE Fig. 3 shows 344-362 K across paths, and Amouri Ch. 6 an 8-14 °C spread on Virtex-5. Both are high-power designs, compared with the paper's 0.4-1.7 K (S8).
- **Verdict:** correct.

**C19. L475:** "Under non-uniform stress a path that is not critical when new can become the aged worst path [ebrahimi2016date, lorenz2009]".
- Supported by lorenz2009 L286 (c880), Karapetyan (c5315) and Ebrahimi DATE.
- **Verdict:** correct.

**C20. Bibliography.**
- koppaetzky2016, iyer2024, drewes2024, miyake2019 and alencar2026 are in sources/ but not cited.
- firouzi2015, ebrahimi2020tc and yu2010 are in references.bib but not cited.
- **Fix:** cite where relevant: Iyer and Miyake at C14, Yu at C15, Drewes at Section 3, Ebrahimi TC at the LUT-pin limitation, Firouzi at guard bands. Otherwise remove them.

---

## 3. Missing results

1. **Ebrahimi as a fourth 28 nm amplitude point.** Its relative drift (≥2.8-3.7 % of P in 4-6 months) is the only published *path-level* hardware measurement on Artix-7. The paper says it cannot be compared (wrong, C7). It belongs in the inter-dataset spread, or should be excluded with stated reasons (unknown V, sensor resolution, Table I inconsistency).
2. **Ebrahimi Table I duty dependence.** Ebrahimi's Table I measures a same-node duty dependence (50 %/extreme = 0.76-0.91). This is weaker than Coutet's D(0.5)/D(0) = 0.69 and should be discussed as a competing duty law, since the paper's activity reduction (bound 4.23 % -> activity 3.53 %) depends on it.
3. **Drewes 2024 as an independent 16 nm check.** Sobas g(200 h, 60 °C, 0.85 V) is 0.069-0.071 % with r = 0.53. The predicted edge difference on a 10 ns route is 2(kappa-1)·r·g·10 ns = 10.5 / 14.2 / 16.8 ps for kappa = 2.41 / 2.90 / 3.25 (11.4-18.2 ps at 0.876 V). Drewes measured ±10-11 ps (L493). This agrees at the low-kappa end; the die temperature is unknown (oven air 60 °C). The paper has no external 16 nm check at all.
4. **Nogueira 2025 as an Artix-7 plausibility check.**
   - Coutet g(168 h, 115 °C, 1.3 V) is 0.80 % (DC0) / 1.11 % (DC1).
   - The measured slack loss of 119-163 ps after week 1 implies a 7.0-9.6 ns path (with the 1.53 edge factor) or 10.8-14.8 ns (g alone).
   - A 50-inverter chain on Artix-7 can be timed in Vivado (Section 4).
5. **Amouri thesis Ch. 5 (45 nm measured drift, signal-probability effect of 10-18 %, recovery)**: should be mentioned as prior measured FPGA design-level evidence. So should Huang et al. 2022 (28 nm 7-series, cited by Alencar), which is absent from the data-set list.
6. **Analysis voltage.**
   - Lorenz 2010 (L158-159, L244) and Lorenz 2009 (L53, L294-304) show that the delay sensitivity to dVth depends on the supply at which delay is evaluated.
   - The paper applies g, from RO frequency at the stress voltage, to Vivado slow-corner delays (lowest VCCINT).
   - This should be discussed: RO frequency drift at 1.0 V vs path delay at 0.95 V.

---

## 4. Simulation / analysis needs

| # | What | How | What it would change |
|---|---|---|---|
| A1 | S19 with the activity-model W, and 200-path reports for AES 28 nm | Vivado only (re-report `report_timing -max_paths 200`; re-run `r4_s19act.py`-style check) | Turns "2-45 endpoints, all reported" into a proof for the reported (activity) margin. Expected to change the AES margin by < 1 ps (S11 already shows identical random-workload margin), but removes the gap. |
| A2 | D bound from reported data-path delay rather than R + skew - s for LUTRAM endpoints | Analytic, on existing reports | Removes a ≈5 ps under-estimate in the bound; no change to margins expected. |
| A3 | Ebrahimi relative drift in the amplitude sampling | Analytic (done here: ≥1.8-3.5x Coutet) | If included as a fourth lab, the upper tail of the 28 nm band (7.9 %) would widen. If excluded, the paper must say why. |
| A4 | Nogueira 50-inverter chain on the Artix-7 of the Nexys 4 DDR (part number not stated in the source) | Vivado only (synthesise, route, report path delay at 85 °C / 1.0 V corner) | Converts the 119-163 ps week-1 loss into a fractional drift for direct comparison with Coutet at 115 °C/1.3 V. |
| A5 | Drewes route model | Analytic (done here) | Adds one external 16 nm consistency check; favours kappa near 2.4. |
| A6 | Analysis-voltage dependence of g | Analytic with Coutet gamma, or Vivado `set_operating_conditions -voltage` sweep | Bounds the error of applying stress-voltage RO drift to slow-corner delays; likely a few % of the margin. |
| A7 | Guard feasibility (C2) | Vivado only: repeat C2 with the guard at P_fresh x (1+guard) instead of over-constraining fmax designs | Separates "bias" from "infeasible constraint". |
| A8 | Prediction sensor resolution | Analytic | Sets a minimum path length / averaging for the falsification test. |

No hardware measurement is needed to fix the text. A1, A2, A4 and A7 can be done with Vivado alone. A3, A5, A6 and A8 are analytic.

---

## 5. Referee verdict

**Novelty.**
- The design-level flow is not new. Amouri 2012/2015 already uses timing reports + post-P&R signal probabilities + thermal + node ageing + path re-sorting by aged delay. Ebrahimi 2016/2020 adds measured Artix-7 fits, representative-path selection and six-month hardware validation. Duty-dependent edge-asymmetric element models were simulated by Srinivasan 2008 and Khaleghi 2019.
- Genuinely new:
  - (i) a measured voltage term and data-sheet supply;
  - (ii) the measured kappa edge asymmetry as the element law;
  - (iii) the inter-laboratory uncertainty budget;
  - (iv) the Vivado-side checks (path set, clock tree, activity).
- The closest-prior-work paragraph should acknowledge Ebrahimi's measured duty law, and the claim (ii) should be narrowed accordingly.

**Correctness.**
- The core margin computation is plausible.
- The Lorenz bound is applied correctly in form, but it is checked only for the bound model. For AES on 28 nm, completeness under the reported activity margin is not proven (103-113 candidates > 100 reported).
- The Ebrahimi paragraph contains a factual error (clock periods are stated) and the wrong comparison (absolute ns at different periods).
- "Order of magnitude" pessimism is overstated (factor 2.6-5).
- The "customary 10 % clock margin" is unsourced and conflates voltage and timing guard bands.

**Significance.** A measured-model margin for real Vivado designs, with an uncertainty budget, is useful to practitioners. However, the most direct path-level hardware data on the same part (Ebrahimi) points to an amplitude 1.8-3.5x above the paper's central model. Handling this honestly matters more than any Vivado-side refinement.

**Major issues.**
1. L388: rewrite the Ebrahimi comparison in relative terms (clock periods are in Table III). Report a ratio of ≥1.8-3.5 vs Coutet and decide whether it enters the amplitude band (C7, C8, M1).
2. S19/S19b: completeness is proven for v2_bound only. Extend it to the activity margin, or qualify it (C10, C11).
3. L146: the "order of magnitude" claim and the "(review R4)" citation (C2).
4. L114/L595: the 10 % clock margin claim (C14). Cite Lorenz 2010 and Miyake, and note the sharing with droop and jitter (Iyer, Firouzi).
5. Novelty (ii): acknowledge Ebrahimi Table I's measured duty dependence and prior simulated edge-asymmetric models (C5).

**Minor issues.**
- The C2 guard conclusion conflates infeasibility with bias (C13).
- The prediction's sensor resolution (C16).
- DATE 2016 is mis-cited for measurements (C4).
- FLAW is not a BTI model (C1).
- Karapetyan's first name (C3).
- Uncited sources (C20).
- The analysis-voltage dependence (M6).
- LUTRAM negative setup in the bound (C10).
- Yu 2010 as support for L533 (C15).
- Drewes as a free 16 nm check (M3).
