# Audit of the idea from scratch (October 2026)

Scope: the whole chain of the paper (`paper/main.tex`), the code that produces its numbers
(`src/fpga_aging`, `params/`), the Vivado studies (runs 3-5) and the 46 papers of
`docs/LITERATURE_REVIEW_2026-10.md`. Every number below was recomputed from the parameter
files (section 7 lists the commands). No board is available: only Vivado/xsim studies are
proposed.

## 0. Verdict

The idea is sound and its structure is better than the closest prior work (Ebrahimi 2020,
Amouri 2012, Aguirre-Morales 2018/2021 apply assumed or single-condition models and set the
RO-to-path factor to 1 implicitly). Its weak point is not the method but **one input**: the
amplitude of the drift at nominal voltage. The headline margin (5.2 % at K = 1.56, 20 years,
100 °C, 1.05 V) is governed by the DC0 fit, whose voltage acceleration (gamma = 1.23 /V) is
four times below every other published value, and three independent 28 nm datasets scatter
by x0.55 to x2.6 around it. The headline must therefore become a band (about 1-13 %) with a
central value, and the sentence "all below the customary 10 %" must be restricted to the
central value. Everything else found is secondary and is listed in order of severity.

## 1. The chain and the status of each link

| Link | Statement in the paper | Status after audit |
|---|---|---|
| L1 | RO drift nu(t,T,V) = A e^{gV} e^{-Ea/kT} t^n, DC0/DC1 (Coutet Tables 26/27) | Transcription confirmed against Coutet 2023 Tables 4/5 (identical). Part XC7A15T. **Amplitude at 1.0-1.05 V weakly constrained (A1).** |
| L2 | exact mapping d(t) = d0/(1+nu) (Eq. 105) | Algebra correct; Coutet's own extension to any path (p.168). |
| L3 | path = K x RO, K = kappa rho | kappa from Fig. 105 at 1.10 V/115 °C only; rho from Vivado proxy + Sobas/Stott r. Bounded, not measured (A2). |
| L4 | static stress (DC0/DC1 envelope) = worst case for every node | True for the mechanism (Coutet 2023 Fig. 7). **Run 6: only 4-36 % of the nets of the 100 worst paths are quasi-static; the static model is an upper bound for these designs (A3).** |
| L5 | extrapolation 11,650 h -> 20 y with n = 0.262 | Cross-technology data: n(long) 0.17-0.27; factor 0.77-1.11 on the 20-y margin (A4). |
| L6 | slack = 0 criterion; worst-slack path fails first | Criterion correct; ranking robust in 41/42 run-4 cases under uniform stress (A6). |
| L7 | required margin g = K nu/(1-nu) | Correct; linear in amplitude, robust output. Add population factor (A8). |

## 2. Findings, ranked

### A1 (critical) The nominal-voltage amplitude is the least constrained input, and the DC0 voltage law is anomalous
- DC0 (Table 27): gamma = 1.231 /V, i.e. only x1.85 between 1.0 and 1.5 V; DC1: gamma = 4.804
  (x11); Sobas 16 nm: 2.96-3.16; Mahapatra 2014 (device level): field acceleration 4-6.3
  (oxide-field units). Coutet himself: DC0 drifts near nominal are "close to the 0.42 %
  measurement noise" (thesis p.165); Coutet 2023 p.6 quotes the literature NBTI range to
  interpret the fit, not a confidence interval. A fit dominated by high-voltage points with a
  flat slope **over-predicts** at nominal voltage if the true slope is steeper.
- What-if (anchor the DC0 amplitude at a well-measured voltage, change only gamma; 20 y,
  100 °C, 1.05 V, K = 1.56):

  | anchor | gamma 1.23 (fit) | gamma 2.96 (Sobas) | gamma 4.80 (DC1) |
  |---|---|---|---|
  | 1.5 V | 5.21 % | 2.35 % | 1.02 % |
  | 1.3 V | 5.21 % | 3.34 % | 2.09 % |
  | 1.1 V | 5.21 % | 4.76 % | 4.33 % |
  DC1 alone (its own fit): 2.70 %.
- Cross-laboratory check, same technology (section 7 of the literature review): Li 2022 x2.0
  (1.1 V, AC, part not stated), Slimani 2017 x1.0 at 35 °C / x2.6 at 125 °C (V not stated),
  Gehrer 2015 x0.55 at 85 °C/1.0 V. Lifetime scales as amplitude^(-3.8): x2.6 turns the
  illustrative 9.2 years (K = 1.56) into 0.24 years; margins scale linearly: 2.9-13.5 %.
- **Consequence.** The headline must be reported as: central 5.2 % (Coutet DC0 as published),
  band 1-13.5 % from (i) the voltage-law form and (ii) the cross-lab amplitude scatter, with
  the two effects named. "Below 10 %" holds for the central value and for the Sobas/DC1
  slopes, not at the pessimistic end. The time-to-failure in years should no longer be
  quoted without this band. Nothing in Vivado can reduce this; it needs a measurement at
  1.0-1.05 V (not available).

### A2 (major) K is bounded, not measured, and two classes of path are outside the bound
- kappa = 1.56 is read from Fig. 105 at 1.10 V and 115 °C; at 1.5 V it is 2.3-3.3 (one edge
  improves). Naouss 2015/2026 (65 nm) and Kiamehr 2011 agree that under static stress only
  one edge degrades, so kappa -> 2 is the physical static-stress limit and the envelope
  [1, 2] is adequate inside the data-sheet voltage range. Keep.
- Mahapatra 2014 Fig. 15b: circuit/RO drift ~1:1 for ordinary full-cycle paths but up to ~3x
  for half-cycle and clock paths. Sengupta 2017 Table II: xi_B 0.72-6.49 (ASIC, absolute
  coefficients). **Add an explicit scope statement: K <= 2.7 (kappa 2 x rho 1.34) covers
  full-cycle data paths between flip-flops; half-cycle, multicycle-exception and clock paths
  are out of scope.**
- Cook 2024 (thesis/FPL): internal LUT paths age 34-50 % differently depending on where the
  stress sits; Vivado puts critical nets on I3-I5 while Coutet's ROs used A1-A5. This is an
  unmodelled factor of order 1.3-1.5 inside "LUT degradation". State it as a limitation with
  Cook's number; it cannot be separated by Vivado.
- Routing: Wang 2015 (65 nm silicon) is prior art for r and gives measured BTI r = 0.47-0.80
  for 250-500 um wires but **HCI r = 1.1-1.7**: r < 1 is a BTI-regime statement. Cook
  thesis: long VLong12 wires degrade as much under DC0 as DC1 (1.1 %), so r may exceed the
  range for long-wire-dominated paths. Add both caveats.

- **Run 5 result** (`results_run5`, analysis `results/studies/20261017T134926Z_resources/`):
  - *Pin delay, 7 series.* Relative to A6, the LUT input pins add A1 +0.528, A2 +0.533,
    A3 +0.303, A4 +0.282, A5 +0.061 ns (Slow corner), booked **100 % as net delay** (the LUT
    arc stays 0.124 ns on every pin). This is the bias of the Vivado routing proxy: it puts
    the LUT input mux into "routing".
  - *Pin delay, 16 nm (ZU3EG).* A1..A5 = 105, 81, 61, 25, 17 ps at SlowMin (the corner Sobas
    used), booked mostly in the LUT arc (net share 0.03-0.17); correlation with Sobas 2023
    Table 3.3 (90, 77, 55, 48, 17 ps) **0.96** (Slow 0.93, Fast 0.92). The extraction
    reproduces an independent published measurement on the same device.
  - *Composition factor after moving the pin delay back to the LUT* (r = 0.47-0.67, dense
    placements, design medians of the 50 worst paths, 10 designs, CARRY4 arcs counted as
    logic as Vivado does; numbers from `results/studies/20261017T134926Z_resources/`
    after the UltraScale+/CARRY4 wrapped-line fix of the parser):

    | part / corner | chain | f_path (design medians) | rho before | rho corrected |
    |---|---|---|---|---|
    | xc7a35t Slow | Coutet packing (dual) | 0.44-0.83 (corr. 0.27-0.61) | 0.94-1.31 | **0.79-1.05** |
    | xc7a35t Slow | all styles | same | 0.84-1.43 | 0.77-1.45 |
    | xczu3eg Slow | Coutet packing (dual) | 0.61-0.78 (corr. 0.60-0.77) | 0.79-0.98 | 0.75-0.96 |
    | xczu3eg Slow | all styles | same | 0.71-1.18 | 0.66-1.19 |

    The lower end of the design range is set by the carry-chain designs (fpu_add 0.44,
    chacha 0.48, sha512 0.54, sha256 0.57, blake2s 0.57: all 50 worst paths contain CARRY4),
    the upper end by aes (0.83) and biriscv (0.79). On 28 nm the like-for-like value
    (Coutet's two-stages-per-LUT6 packing) moves from 0.94-1.31 to 0.79-1.05 once the pin
    delay is booked as LUT: the uncorrected proxy over-states rho by about 0.15-0.25. The
    paper's run-4 range (Coutet packing 0.91-1.25, three designs) is therefore conservative
    at the top and should be replaced by the run-5 range with the carry-chain caveat.

### A3 (major, testable with Vivado -> run 6) Static stress assumed for every node; HCI frequency assumed
- The margins use DC0/DC1 for every node of the path. A node that toggles ages less (Sobas
  16 nm: ~1/3; Coutet 2023 Fig. 7: 50 % duty sits near DC1; no 28 nm factor is published).
  Whether the nodes of real critical paths are static (signal probability near 0 or 1) has
  never been measured in this project; the HCI check uses an assumed continuous 100 MHz.
- **Run 6** (`run_activity.tcl`, prepared and tested against mocks): post-implementation
  functional simulation of picorv32 (hand-assembled firmware, no toolchain needed), aes and
  sha256 under their own testbenches in xsim, SAIF -> read_saif, static probability and
  signal rate of every net of the 100 worst paths, plus the whole-design histogram. Output:
  the share of critical-path nets that are quasi-static (DC regime applies as published) and
  the actual toggles per cycle (HCI with a measured f instead of 100 MHz). This does not
  change the published static model; it tells the reader how conservative it is for these
  designs and replaces an assumption by a measurement from the user's own tool.

### A4 (moderate) Extrapolation exponent
- Coutet n = 0.262 (fit to 11,650 h). Long-term silicon: Kobayashi 2023 (7 nm, 3,500 h) n
  0.21-0.25 late vs 0.29-0.35 early; Kishita 2025 (65 nm FDSOI, 7,200 h) n 0.24-0.27 late vs
  ~0.2 early; Lu & Jenkins 2013 (field, >500 d) 0.17 with unknown time zero; Mahapatra 2014:
  1/6 for interface traps, circuits higher through measurement delay; Sobas 2026 (16 nm):
  slope change at ~1,000 h, long-term 0.20-0.24.
- Effect on the 20-year margin when the fit is anchored at 11,650 h: n = 1/6 -> x0.77,
  0.21 -> x0.87, 0.30 -> x1.11. Smaller than A1; report it as the exponent band and cite the
  three long-term datasets (the direction of the short-term bias differs between them, so
  neither side is safe).

### A5 (moderate, testable with Vivado -> run 6) A second LUT arc-delay class the paper does not describe
- Run-4 reports: on the critical paths of the three designs 97 of 319 LUT arcs (30 %) are
  booked at 0.295-0.332 ns, the rest at 0.124 ns (15 at 0.150-0.152), **on every pin
  (I0-I5)**; the dual-packed (LUT6_2) oscillator chains show the same 0.326-0.332 ns class.
  The paper's sentence "the LUT cell delay is the same on every pin (0.124 ns)" is true for
  the LUT1/LUT6 chains and false for the design paths. Hypothesis: the class is the
  fractured LUT6 site (both 5LUT and 6LUT BELs used, as in Coutet's two-per-LUT6 ROs).
- Why it matters: f_path and f_RO are Vivado conventions, and this class moves 0.2 ns per
  arc between "logic" and the physical mux tree that ages. Run 6 records BEL, sibling-BEL
  usage and pin for every LUT on the paths; if the class is the fractured site, the run-5
  pin correction must be extended by a site-sharing term, and the sentence in Sec. 13.5
  rewritten.
- **Run 6 result: the fractured-LUT6 hypothesis is rejected.** Share of slow (> 0.28 ns) arcs on
  the 100 worst paths: aes 5.1 %, picorv32 39.4 %, sha256 45.9 %; of the slow arcs only 0 %,
  30 % and 15 % sit on a site with the sibling LUT used (fast arcs: 3 %, 17 %, 2 %). Also
  checked on the same reports and found not to explain the class: the logical pin (I0-I5)
  and the physical BEL pin (A1-A6, slow arcs on A2-A6), the LUT size (LUT2-LUT6 all present
  in both classes), the output fan-out (fan-out 1: 33 % slow; > 20: 13 %), a dedicated load
  (CARRY4 S or same-slice FF D, both classes) and the edge (1 of 51 groups edge-dependent, picorv32).
  Remaining hypothesis, not yet tested: the slice output used by the LUT (direct A/B/C/D
  output vs the xMUX output pin), which needs the site pin of each LUT output (first node of
  the net ROUTE); to be added to run 5. Until then the paper must describe the class as an
  observed Vivado booking of unknown origin, not as a pin effect. Run 5 (script resources-2)
  records the output site pin and first route node of every LUT on the design paths and
  tabulates the arc delay by direct / xMUX / intra-site output.
- **Run 5 result: no tested property explains the class.** 7 series, all LUT arcs on the
  reported paths of 10 designs (Slow, 7657 arcs): slow share direct 31 %, xMUX 21 %,
  intra-site 26 %; by edge f->f 13 %, f->r 21 %, r->f 39 %, r->r 31 %. Together with run 6
  (not the pin, BEL pin, LUT size, fan-out, dedicated load or sibling LUT) the ~0.30 ns class
  is a Vivado delay-model booking whose selector is not visible in the netlist properties we
  can read. The paper should describe it as such and quantify it (26-31 % of LUT arcs on
  critical paths, +0.17-0.23 ns each on 7 series Slow), not explain it. The quick run's
  "falling-input -> rising-output" association (picorv32 only) did not hold over 10 designs.


### A6 (minor, done) "Worst-slack path fails first" is nearly tautological under uniform stress
- Re-derived from run-4 `design_sweep.csv`: with per-path rho_i = 1 - f_i(1-r), the first
  path to reach zero slack is the worst-slack path in 41 of 42 design/condition groups for
  r = 0.47 and 0.67 (the exception, picorv32/place_timing, fails 11 % earlier on another
  path). Under uniform temperature and stress the result follows from the model; Ebrahimi
  2016, Lorenz 2009 and SENSIBle 2017 show reordering only under temperature or workload
  gradients (344-362 K in Ebrahimi). Gaskin 2020/Cook 2022: 4x spatial non-uniformity is
  possible on the same part. State the condition, cite these, and drop any wording that
  presents the observation as a finding.

### A7 (minor, done) Delay elements the RO model does not cover
- Flip-flop clock-to-Q is 16.5 % (median; 7-69 % range not needed) of d0 in picorv32, 8.7 %
  in sha256, 5.4 % in aes (run 4, slow corner); CARRY4 appears in 15-16 % of the picorv32
  and sha256 paths. Assuming they age like LUT logic (as the paper does implicitly) is the
  conservative choice; if they did not age, the margin would be at most 17 % lower. State it.
- Clock-network ageing: skew on all run-4 paths is <= 0.049 ns; a 3 % drift with K = 3 on
  the clock tree changes the skew by 0.004 ns = 0.08 % of d0. Negligible for setup on these
  single-clock designs; keep the "not modelled" note but quantify it.
- Edge dependence: Vivado books the same LUT arc delay for r and f transitions (0.124 r / f,
  0.30 r / f in the run-4 reports). The equal-nominal-edge assumption behind kappa is
  therefore consistent with the tool model; it cannot be tested further without silicon.

### A8 (minor, add) Population coverage
- Coutet's lognormal time-to-10 %-drift (Table 29, sigma = 0.80 in ln t) converts to an
  amplitude spread sigma_ln a = n sigma = 0.21. Covering 90 % of devices multiplies the
  required margin by 1.31; 99 % by 1.63. This is sourced, cheap, and the paper currently
  reports mean-device margins only.

### A9 (minor) HCI
- Negligible at 70 °C (ratio 0.1 %); fine. Replace the assumed 100 MHz by the run-6 signal
  rates once available. Keep the warning that the HCI fit is a trend (Coutet p.177).

### A10 Text corrections found by the literature check (all documented in LITERATURE_REVIEW)
- Amouri 2012: magnitude assumed (15 %/5 y), ISE flow on Virtex-6, 22 nm PTM used only for
  trend validation, no V dependence (not "assumed degradation from 22 nm PTM").
- Nogueira 2025: do not cite as ageing-induced failure at zero slack (the failure was
  induced by lowering V).
- Yu 2010: tool delay = 1.8x silicon (F_S 0.55); the "7.9 %" quoted via Cook is an
  estimation error, not a tool-silicon gap.
- Slimani recovery 56 %: via Gaskin 2020 p.170 (1.8 -> 0.8 % in 8 days), not TRETS.
- Coutet device: XC7A15T (MR 2023 p.1); ours is XC7A35T, same family and node.
- Related work must add Ebrahimi 2020 (closest), Aguirre-Morales 2018/2021, Sengupta 2017
  (K concept), Wang 2015 (r concept), Cook 2022/2024, Gaskin 2020, Babaei 2026, Lorenz
  2009/2010, Karapetyan 2015, FLAW/TDSC 2008, MAPLE.

## 3. Novelty after the full literature check
Prior art exists for every ingredient taken alone (measured FPGA RO models; aged STA of
FPGA paths with assumed models; RO-to-circuit ratio on ASICs; routing/LUT ratio on ASIC
silicon). No published work combines a measured same-technology V/T-resolved model with the
slack of a commercial-tool path, an explicit bounded K, validity ranges and a verifiable
parameter trail, and none reports the Vivado pin-delay booking. The contribution is
therefore the **composition and its honest error budget**, not any single element; the paper
should say so in those words. With A1 included, the honest conclusion is a margin band, which
is still a useful engineering output because vendors do not disclose their end-of-life
allowance.

## 4. What can and cannot be simulated

Can (Vivado/xsim only, prepared):
- Run 5 (`start_run.py resources --tier full`): pin-corrected rho on 11 designs, two parts,
  validation of the extraction against Sobas Table 3.3 at 16 nm. Resolves the proxy bias of
  the f shares (paper Sec. 13.4-13.5).
- Run 6 (`start_run.py activity --tier full`): A3 and A5 above.

Cannot (needs a board; stays a stated limitation):
- Drift amplitude and voltage law at 1.0-1.05 V (A1).
- kappa at nominal voltage; r at 28 nm; internal-LUT-path and pin dependence of ageing (A2).
- Dynamic-stress reduction factor at 28 nm (A3 gives only the exposure, not the factor).
- Long-term exponent on 28 nm beyond 11,650 h (A4); recovery.

## 5. Changes to make in the paper (checklist for the revision) - DONE 2026-10-17, second revision of paper/main.tex (all nine items; see docs/REFEREE_REVIEW_2026-10.md)
1. Executive summary and conclusion: margin band 1-13.5 % with central 5.2 %; name the two
   causes (DC0 voltage law; cross-lab amplitude scatter); restrict "below 10 %" to the
   central value; quote lifetimes in years only with the band.
2. New subsection after Sec. 10.1 (self-check): "Independent 28 nm datasets" with the
   Li/Slimani/Gehrer table and the gamma what-if table.
3. Sec. 11 (bounds): scope statement for K (full-cycle data paths), Mahapatra/Sengupta/Wang
   citations, Cook internal-path factor, HCI r > 1 caveat, long-wire caveat.
4. Sec. 13.4-13.5: rewrite the LUT-pin sentence (A5); add FF/CARRY/skew quantification (A7);
   state the uniform-stress condition for the path-ranking observation with the 41/42 test
   and the Ebrahimi/Lorenz/SENSIBle citations (A6).
5. Sec. 9 (margin): population factor 1.31/1.63 (A8); exponent band (A4) with Kobayashi,
   Kishita, Lu, Mahapatra, Sobas 2026.
6. Related work and gap paragraph: as in A10 and section 3.
7. Naouss section: 2026 model (Eq. 14, Table 3); example 15.3 ps / 4,270 h.
8. Recovery paragraph: Cook 2022 and Gaskin 2020 (none, 7-series, >=177 °C), Slimani (56 %,
   125 °C), Babaei (0.7-40 %, 16 nm), Dogan (0.26 %/week, 90 nm): no recovery assumed =
   conservative.
9. After runs 5 and 6: replace the proxy shares by pin-corrected ones, and add the activity
   exposure (share of static nodes, measured HCI f).

## 6. Papers
None required. Optional: Krishnan et al., IEDM 2010 (RO = 1/4 of drive-current shift;
half-cycle paths 3x) for the K scope statement.

## 7. Reproduction of the numbers in this audit
- `python3 scripts/audit_numbers.py` recomputes A1 (headline, what-if, amplitude band), A4,
  A6, A7 (FF share, skew) and A8 from `params/coutet2020_artix7_28nm.yaml` and
  `vivado/local_run/results_run4/design_sweep.csv` (FDRE Tcko 0.478 ns from the reports).
- LUT arc classes: `grep -oE "LUT[1-6] \(Prop_lut[1-6]_I[0-5]_O\) +[0-9.]+ +[0-9.]+ [rf]"` over
  `vivado/local_run/results_run4/reports/{picorv32,aes,sha256}_*_Slow.txt` and `ro_*_Slow.txt`
  (A5, A7 edge dependence).
