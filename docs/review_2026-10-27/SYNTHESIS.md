# Synthesis of the deep review of 2026-10-27 (no implementation)

Seven independent reviews: R1 FPGA 28 nm and older (31 sources), R2 16 nm FinFET (21), R3 device
physics and RO-to-circuit (29), R4 design-level STA / clock / mitigation / ML (44), R5 vendor
documents, standards and patents (28 + claim audit), R6 released code and data (159 entries),
R7 independent audit of code, results, paper and direction. Key claims below were re-checked in the
source text by the main session (marked [checked]).

## 1. What is sound
- Static model chain: Coutet values transcribed correctly; exact inverse of Coutet Eq. 105 correct;
  g = 3.34 % reproduced (R1, R7). DC0 envelope is the right choice near nominal (R1).
- Measured same-node drift rather than simulated ageing: simulation-based estimates are 10x or more
  more pessimistic than measured FPGA drift (R4).
- "Idle returns to the static bound": supported (Amouri unused CLBs, Cook: unused LUTs at INIT 0 age
  as DC0, Velamala/JEP122H: powered idle is full static stress) (R1, R3, R4).
- Ignoring recovery is conservative and should stay (R1, R2, R3).

## 2. Central scientific finding: the activity model is wrong in value and in structure
- Value: the WP224 weight 0.1 has no support. WP224 p.2 [checked]: "Static stress shifts the voltage
  threshold roughly ten times more than does dynamic stress [Ref 3]" - a general PMOS statement from a
  2002 reference, no node or duty. JEP122H: DC/AC relation "not established". Measured: Coutet
  Fig. 99 (1.1 V, 25 Hz) RO drift at 25-75 % duty about equal to DC0; Fig. 105 worst edge at 50 %
  duty about 0.65-0.7 of DC0; Fig. 103 (1.5 V only) no reduction until above ~100 MHz; path nets
  toggle at ~5-16 MHz. Device level 28 nm: 0.35 at 50 % duty, 0.52 at 0.9, 0.65 at 0.95 (Sutaria 2015
  Fig. 6, data of Subirats IRPS 2014); Reisinger 0.25-0.43; FPGA/ASIC design papers 0.27-0.88 (R1, R3, R4, R7).
- Structure: under duty-cycled stress the mean drift barely changes, the edge asymmetry does: the
  weight belongs on kappa (towards 1.0-1.1 at 50 % duty), not on kappa*g (R1, R7). Binary threshold
  0.05/0.95 is not physical: continuous weight in max(SP, 1-SP) (R3). RO-level vs element-level ratios
  differ by kappa (R3). LUT stress follows its inputs, not its output net (R3).
- Consequence: activity removes roughly 10-50 % of the static margin at 28 nm, not 33-90 %; the static
  bound is close to the realistic value. The paper's activity headline reverses.

## 3. Is the static bound itself conservative? Not certainly
- Coutet sits at the low end of independent 28 nm data: Slimani x1.4-2.5, Li x2.0, Gehrer x0.55-0.7 (R1).
- Ebrahimi & Navabi TCAD 2020 (Artix-7, measured paths, 6 months): at least 3.4-3.7 % of the period,
  versus Coutet 3.34 % in 20 years (R4). Must be addressed (measurement artefact or model low).
- Bernstein 2017 (28 nm Zynq) supports a DC1-like voltage law (R1, earlier A-review).
- Horizon: AMD WP517 states a 10-year lifetime at 100 degC [cited by R5]; Altera 11.4 y; AEC/ZVEI 15 y
  with ~12,000 operating hours. 20 y continuous is x1.18-1.20 the 10-y drift.

## 4. Factual errors to correct
1. 16 nm supply: DS925 Table 2 VCCINT max 0.876 V for -1I [checked]; 0.90 V used (g ~7 % too high).
2. 16 nm f_RO 0.45 vs Sobas thesis Fig. 3.27: 0.61-0.64 (R2).
3. 16 nm kappa: Sobas data give 2.4-3.0, not 1.56 (R2; to be cross-checked against Babaei 2026).
4. 16 nm long-window DC0 fit (ESREF 2025) is 14 % lower than the thesis at equal supply (R2).
5. Sobas Table 3.3 LUT-pin delays are Vivado Slow-Min, not silicon (R2): paper wording wrong.
6. Duong US 7,979,834 is about simultaneous-switching push-out/pull-in, not ageing [checked]; remove
   from main.tex l.165, l.743.
7. set_operating_conditions does not affect timing (UG903) [checked]: the -grade runs measured nothing.
8. UG116 table numbers wrong (14/16 are ESD/latch-up; HTOL in 22/35/37 of v10.21); versions of
   UG906/UG835/DS181 in the bib do not match the files; UG905 obsolete (R5).
9. Method-map citations unsupported: DELAY_SLOW_MAX_RISE not in UG912; ALLOW_COMBINATORIAL_LOOPS in no
   cited guide; reset_path not in UG835 and called inside catch{} (R5).
10. Two aged margins for the same netlist (4.75 % vs 4.15 % for aes, raw vs pin-corrected) (R7).
11. Silent fallbacks: nets missing from the SAIF count as static; non-"routed" nets dropped; constants
    hard-coded instead of read from params/ (R7).
12. PUBLISHABILITY.md novelty statement outdated: Ebrahimi 2020 TCAD and the Altera patent Azizi
    US 8,977,998 (per-arc EOL derate scaled by simulated static probability) overlap (R4, R5). The
    paper itself already names Ebrahimi as closest prior work (main.tex l.163).
13. Paper recovery paragraph (l.846), cook2022 double citation, YAML 11,650 h vs >16,000 h, Naouss 2016
    credited but unused, Vivado outputs called "measurements", XFEL/Fraunhofer presented as support (R1, R7).
14. Audit tool blind spots: run_lutctx.tcl and run_activity.tcl after l.385 not audited; unknown words
    dropped silently (R5).

## 5. Where the effort went vs where the uncertainty is
Vivado-side studies (rho, tool settings, LUT classes, clock, self-heating, families) move the margin by
about +-15 %. The dominant uncertainties are the drift amplitude across 28 nm datasets and the voltage
law (x0.5-2.5), the activity weight and its structure, and at 16 nm supply/kappa/f_RO. The 0.30 ns LUT
class does not affect the margin (R5: not explained by DS181; TILO_2 is the F7MUX path) (R5, R7).

## 6. Released code and data (R6)
None gives a parameter we lack. Same-node data: confidential or "on request" (Sobas MR 2026, Diaz-
Fortuny 2024, Guo 2026). Useful: Fraunhofer fpga-ro-data (217 XC7A35T), Ulm OPARU + ro-pr-fw, ManAge
Ageing.py (per-edge method, no data), XFEL figshare.

## 7. ML
No: every ML accuracy in the set is against the authors' own simulator; BMA needs data we do not have
(R4, C-review). Statistical UQ (Monte Carlo / Sobol over sourced parameter ranges) yes.

## 8. Recommended direction (to be decided by the owner)
One paper on a same-node, activity-aware uncertainty budget for end-of-life path margins:
(1) extract Coutet Figs. 98-105 (duty, frequency, per-edge) into params; (2) rebuild the element
model (weight on kappa, continuous duty law, LUT input-based stress); (3) correct the 16 nm constants;
(4) one margin method; (5) Monte Carlo/Sobol budget as the central figure, with the inter-dataset
spread (Coutet vs Slimani/Li/Gehrer, Ebrahimi) as an explicit term; (6) cut side studies to an
appendix; stop further Vivado sensitivity runs and the 0.30 ns work. Cheap additions: Lorenz 2010
path-completeness bound for S11; in-context clock run only for gated clocks.
