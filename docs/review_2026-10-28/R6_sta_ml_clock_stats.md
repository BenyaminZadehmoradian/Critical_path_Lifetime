# R6 review: STA/ML ageing, clock-tree ageing, statistics of the uncertainty budget, field data

Reviewer R6. Paper: `paper/main.tex` (652 lines). Brief: `docs/review_2026-10-28/BRIEF.md`.
All 25 assigned sources in `sources/txt/` were read line by line. Quotes are given as `file:line`
(file names abbreviated to their first token, e.g. `arasu2014:238` = `sources/txt/arasu2014_isqed_asymmetric-clock-aging.txt:238`).
Computations I ran are given with the command or script; scratch scripts are in
`/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/r6/` (`collect.py`, `sobol_check.py`, `conv.py`, `alt.py`, log `alt.log`).
Repository code was imported read-only; nothing in the repository was modified.

---

## 1. Sources: relevant facts

**arasu2014 (ISQED, asymmetric clock ageing).** Gated clock segments see static stress: a gated-low output gives "DCL stress due to which the falling edge degrades", gated-high gives DCH and the rising edge shifts (arasu2014:10–15); AC degradation "is approximately half compared to DC Stress" (arasu2014:27–29). "The non-uniform aging of launch and capture clock segments not only could violate the setup timing but also could result in gross hold violations" (arasu2014:12–13). For hold, "the T0 minimum delay ... is used which is the worst case delay for hold check" (arasu2014:236–240). For same-edge paths "it is sufficient to consider only the divergent portion of the clock tree" (arasu2014:290–295); half-cycle paths must be traced "all the way back to the first clock gate" (arasu2014:296–302). Δskew for hold is calculated "using the earliest launch and latest capture which is the pessimistic case" (arasu2014:305–313), with a 5% guardband (arasu2014:348–349). Table 3 gives normalised skew per stress combination (e.g. DCH/DCH 0.0, AC/DCH ±0.5, DCL/DCH ±1.0; arasu2014:263–295). 45 nm, n = 0.16 (arasu2014:174); AA-model errors 8.2% (AC) and 12.8% (DC) (arasu2014:421–422).

**ramadan2024 (Access, asymmetric clock tree).** ASIC flow in which nets are "unaffected by BTI" (ramadan2024:202–203), so the asymmetry comes from the cell/net mix of launch and capture (ramadan2024:199–219, Eqs. 4–9 at 263–298). "Even in cases where δL = δC ... a reduction in both types of slack" is still possible (ramadan2024:320–323). Hold violations cannot be fixed by frequency (ramadan2024:114–116, 439–441). 28 nm, 10-year lifetime, SPICE derates (ramadan2024:362–365); aged hold WNS of −1 to −1.2 ps (ramadan2024:423–425, 463). Mitigation: keep a slow free-running clock during gating (ramadan2024:572–584).

**ramadan2025 (VLSI-SoC, mission profiles).** Mission-profile tables (ramadan2025:38–51); effective temperature from an Arrhenius-weighted average of the profile, Eqs. 1–5 (ramadan2025:121–178), giving "Teff = 57.3 °C and Teff = 73 °C" (ramadan2025:181). Accuracy of the Teff substitution: about 93% for frequency (ramadan2025:30, 297), 87% for Vth (ramadan2025:141), 99% for Idsat (ramadan2025:210). Degradation under the profiles is "45–60% lower than that observed at the maximum operating" temperature (ramadan2025:221). Compares with "conventional 10% aging" margin (ramadan2025:242).

**grossi2019 (JETTA, BTI in clock deskew).** 32 nm HSPICE R–D model (grossi2019:91–97), n = 1/6; deskew buffers degrade 28.29% vs 30.4% over 5 years (grossi2019:134–139); maximum ΔdACDB 6 ps at 5 years (grossi2019:175); Table 1 at 100 °C up to 9.1/10.3 ps (grossi2019:161); model errors 0.07–4.7% (grossi2019:260–262). Shows that differential clock ageing is a few ps per branch even in an ASIC deskew structure.

**lanzieri2024_dsd (XFEL propagation delay).** 298 XC6VLX130T, speed grade −2, in operation since 2017, winter shutdown 2023 (lanzieri2024_dsd:284–296); 100 ROs, 500 ms windows (lanzieri2024_dsd:300–304); the never-deployed reference is 7 unused boards (lanzieri2024_dsd:320–323); deployed vs unused gap 3–5% (lanzieri2024_dsd:399–401); slower devices correlate with radiation dose (lanzieri2024_dsd:454–472); prognosis MAPE 3.02% (lanzieri2024_dsd:467).

**lanzieri2024_arxiv (switching-frequency prognosis).** Virtex-6 is 40 nm (lanzieri2024_arxiv:177–184); firmware changed between shutdown campaigns (lanzieri2024_arxiv:266–268); shutdown-to-shutdown shift −0.0496% (lanzieri2024_arxiv:273–276); all devices below zero (lanzieri2024_arxiv:284–286); continuous campaign 280 days, 8 ROs, 2 h sampling (lanzieri2024_arxiv:184–192), shift −0.064% (lanzieri2024_arxiv:437); a replacement device shows −11.24% (lanzieri2024_arxiv:330–332); DDR3 hotspots (lanzieri2024_arxiv:322–329).

**lanzieri2025_csur (survey of ageing detection).** Manufacturers "cannot know beforehand what functionality will be synthesized ... hindering the implementation of precautionary measures ... (e.g., guard-bands)", moving the issue to application developers (lanzieri2025_csur:571–575). Restates the XFEL result and the radiation correlation (lanzieri2025_csur:613–618) and Sobas and Marc's 16 nm finding that BTI dominates and static-stress reliability is better than 28 nm (lanzieri2025_csur:620–627). "A downside of ROs is that they measure delays of the FPGA resources that form the ring and not of the synthesized circuits" (lanzieri2025_csur:673–675). Recovery: "some evidence indicates the possibility of a 100% recovery [99], whereas other studies propose ... permanent and reversible" components (lanzieri2025_csur:211–214); "continuous stress (DC) is much more severe than non-continuous (AC)" (lanzieri2025_csur:216–217). Stott et al.: "LUTs [degraded] stronger than interconnects" (lanzieri2025_csur:824–825).

**liu2017 (TR, model uncertainty in ADT).** BMA weights proportional to the integrated likelihood of each candidate model (liu2017:393–418); BMA presumes the true model is among the candidates (liu2017:84–88); the adjustment-factor method is the alternative (liu2017:93–100); model uncertainty matters most at extreme quantiles and BMA gives "the highest coverage probability at each quantile" (liu2017:22–26; Table II; liu2017:736–742).

**yu2012 (TR, BMA for ALT).** Lifetime is obtained "via extrapolation in two directions: in time, and in stress levels" (yu2012:13, 136–140); "ignoring model uncertainty can result in over-confidence" (yu2012:15, 127–133); the problem grows for extreme quantiles (yu2012:450–459) and for the acceleration relation (yu2012:506–515).

**acharya2025 (TDMR, DaaS ageing STA).** ΔVth = αKt^n with K = M/α + C (acharya2025:212–248); Vdd and T dominate (acharya2025:210–218); 2.5% error, STM 28 nm (acharya2025:39–42); H-tree skew analysis (acharya2025:343–346).

**ye2024 (TCAD, TS-GNN ageing STA).** Nangate 45 nm, stress VDD 1.1–1.4 V, RelXpert labels (ye2024:370–389); worst over input states (ye2024:394–398); 10-year critical-path delay increase 31.21% and 28.24% (ye2024:605–606).

**zhang2026 (MR, ATAN-GNN ageing STA).** ">10%" path delay variations (zhang2026:54); simulation only (zhang2026:252); top-10 critical path overlap 83–97%, maximum-delay path identical (zhang2026:432–436); 1.1 V extrapolation (zhang2026:439–442).

**ghavami2021 (FPL, MAPLE).** 22 nm PTM, VTR 8, MOSRA (ghavami2021:299–306); switch and connection blocks modelled (ghavami2021:114–117); error < 0.7% vs SPICE (ghavami2021:43–45); signal probability as input (ghavami2021:67, 75–77); 10 years at 50 °C (ghavami2021:377–379). No silicon comparison.

**klemme2021 (TCSI, ML reliability libraries).** 14 nm, calibrated to Intel data; Monte-Carlo variation makes another path critical (klemme2021:543–547); 80 °C → 40 mV vs 125 °C → 60 mV gives 6.7% (klemme2021:486, 489–509); 3σ guardband 8.5% (klemme2021:554–556); a fixed-percentile guardband is insufficient at low Vdd (klemme2021:558–564).

**klemme2022a (TCSI, scalable ML ageing).** ΔVth vs duty rises strongly near 100% (klemme2022a:27–29, Fig. 1); workload-aware guardband is 70–82% of worst case (klemme2022a:499–501), "up to 30%" saved (klemme2022a:35, 809); unseen-circuit error > 1% (klemme2022a:766–767).

**klemme2022b (TCSI, ML ageing libraries).** Guardbands 83.59% and 76.16% of worst case (klemme2022b:797–799; Fig. 1 at 94–97).

**karimi2016 (DFT, ML NBTI prognosis).** Critical-path set = paths whose 20% degradation could fail (karimi2016:90–95); 45 nm MOSRA, 25–75 °C, 8 years (karimi2016:125–157); errors ~2.5% (Table I); process calibration factor sf (karimi2016:101–115).

**guo2014 (DAC, accelerated self-healing).** 40 nm FPGA, 75-LUT RO; AC degradation ≈ half of DC at 110 °C/1.2 V over 24 h (guo2014:304–312); recovery at 110 °C/0 V reaches 90% in 1/4 of the time (guo2014:16–18).

**guo2016 (ASP-DAC, proactive rejuvenation).** Reversible and irreversible components, the irreversible part accumulates (guo2016:193–209); natural recovery at 27 °C is slower (guo2016:192–200); RO ~20 MHz (guo2016:147–148); "margins ... more than 20%" (guo2016:265–267).

**vijayan2018 (TCAD, runtime stress → delay).** SP from SAIF (vijayan2018:244–259); SP at gate inputs → ΔVth (vijayan2018:257–266); flip-flop SP correlation > 0.9 (vijayan2018:113–117); a 1 ps sensor needs 44 days at 3 years (vijayan2018:200–207); Nangate 45 nm (vijayan2018:541–542).

**narwariya2025 (TCAD, GPR IC age).** GPR gives predictive uncertainty (narwariya2025:89–90); MOSRA 0–100 °C, 0.80–1.05 V, 20 years (narwariya2025:237–247); not validated on silicon (narwariya2025:526–528).

**hernandez-martinez2022 (TETC, SVR RUL).** 22 nm GF, 0.9 V; simulated 20-year RO degradation 28.03–45.38% (13-stage) and 30.96–47.42% (21-stage) at 25–100 °C (Table 1, hernandez-martinez2022:180–186); process variation not included (hernandez-martinez2022:583–586); ±5 °C sensor disturbance (hernandez-martinez2022:564–582).

**mottaghi2020 (TR, ageing mitigation).** Routing MUX pass transistors gated by configuration SRAM are statically stressed regardless of the data (mottaghi2020:392–402); data-dependent recovery is "negligible when transition rate > 1/s" (mottaghi2020:377–379); temperature-aware vs constant-temperature ~1.6% in Vth (mottaghi2020:289–300); 45 nm; flipping every 1 h gives < 3% (mottaghi2020:643–647).

**cao2014 (TCAD, cross-layer reliability).** R–D n ≈ 0.16 (cao2014:165–166); trapping/detrapping log law (cao2014:199–206); extrapolation errors amplify (cao2014:117–124); duty dependence changes rapidly near α = 0 or 1 (cao2014:490–494); "Traditional methods ... are still based on dc circuit analysis, which results in overly pessimistic lifetime prediction" (cao2014:577–579). SyRA updates a fresh STA report with gate shifts (cao2014:577–591); a clock tree is named as a case where the Vth–α interaction may need finite time steps (cao2014:602–606). The critical instant is "the end of clock gating, when both the logic path and the clock tree have no switching activity, but still experience static stress" (cao2014:660–663). "Since the clock tree is symmetrical ... both branches degrade at the same rate. Thus, the clock signals tick at the same moment even after the degradation" (cao2014:697–700). Input pattern changes the distribution of setup violations widely (cao2014:722–726).

**chen2024 (TODAES, Wages).** Analog, 5 nm PLLs; worst ΔVth over 10 stimuli is the industrial label (chen2024:96–97, 212–214, 571–590); a single stimulus underestimates the worst case (chen2024:148–151); the ML model is trained on underestimated labels and corrected by neighbour sampling (chen2024:328–344). MAE in mV and R² only (chen2024:777–779; Tables 3–4: Wages R² 0.854/0.879). Relevance to the paper: only as an example that a worst case over a finite stimulus set is itself an estimate.

---

## 2. Claim check

### 2.1 Uncertainty budget (S18)

**Claim A (main.tex:419).** "first-order indices by the Saltelli estimator~\cite{saltelli2010}, total indices by the Jansen estimator~\cite{jansen1999}" with "4,096 base samples".
Code: `scripts/s18_uncertainty_budget.py` uses `np.mean(fB * (fAB - fA)) / var` and `0.5 * np.mean((fA - fAB) ** 2) / var`, `var = np.var(np.r_[fA, fB])`, pseudo-random sampling, seed 20261027.
Computation: `sobol_check.py` (scratch) re-ran the S18 collection (160 conditions via `collect.py`) and reproduced S18 exactly: 28 nm median P5/P50/P95 1.9/3.867/7.946, max P95 9.776; 16 nm 0.802/1.08/1.462, max 4.063. `conv.py` compared N = 4096 (bootstrap 95% CI, 1000 resamples) with N = 131072:

| condition | index | N=4096 [95% CI] | N=131072 |
|---|---|---|---|
| picorv32.len200, 7s | S1 s_data | 0.917 [0.815, 1.025] | 0.942 |
| picorv32.len200, 7s | ST s_data | 0.949 [0.913, 0.981] | 0.955 |
| aes.random, 7s | S1 s_data | 1.059 [0.958, 1.167] | 0.965 |
| aes.keep1024, usp | S1 s_data | 0.807 [0.598, 1.015]; S18 printed 0.36 | 0.685 |
| aes.keep1024, usp | ST s_data | 0.682 [0.652, 0.707] | — |
| sha512.random, usp | S1 s_data | 0.501 [0.306, 0.718] | 0.667 |

Verdict: **correct** (estimators implemented as published; median total indices converge), **imprecise** for the first-order values: per-condition S1 of s_data ranges 0.833–1.093 (28 nm) and 0.36–1.041 (16 nm), S1 sums 0.874–1.111 and 0.655–1.381, and the max ST of 1.023 are sampling noise of the uncentred estimator at N = 4096. Fix: report ST (Jansen) only or use a centred S1 (`mean(fB*(fAB-fA))` with fA, fB centred gave 0.679 and 0.697 for the two 16 nm cases above), raise N to ≥ 32768 or use Sobol' quasi-random points, and print bootstrap intervals in `sobol_summary.csv`.

**Claim B (main.tex:430, Table inputs).** "Amplitude factor $s$ (log-uniform) & 0.54--2.62".
Source basis: the endpoints are the minimum and maximum of six external ratios in `studies/S16_interdataset_28nm/ratios.csv` (Gehrer 0.542/0.718, Slimani 0.928/2.618, Li 2.029/2.03). Liu 2017 and Yu 2012 treat model uncertainty by weighting candidate models by their likelihood (liu2017:393–418) and warn that ignoring it "can result in over-confidence" (yu2012:15) and that it matters most at extreme quantiles (liu2017:22–26). A log-uniform between the extremes is neither a likelihood weighting nor a fitted distribution.
Computation (`alt.py`, N = 4096, 28 nm medians of P5/P50/P95 over conditions, max P95):

| s distribution | P5 | P50 | P95 | max P95 |
|---|---|---|---|---|
| log-uniform 0.54–2.62 (S18) | 1.89 | 3.89 | 7.94 | 9.79 |
| uniform 0.54–2.62 | 2.09 | 5.14 | 8.36 | 10.28 |
| lognormal fitted to the 6 ratios (μ = 0.2266, σ = 0.6497) | 1.38 | 4.09 | 11.88 | 14.75 |
| empirical, 6 ratios, equal weight | 1.70 | 4.12 | 8.92 | 10.98 |
| log-uniform 0.54–2.03 (Slimani 125 °C excluded) | 1.86 | 3.42 | 6.25 | 7.70 |

Verdict: **imprecise**. The Sobol ranking is robust (s_data ST 0.958–0.989 in every variant), but the P95 band is not: it moves from 6.25% to 11.88%. Fix: state that the band is conditional on the log-uniform choice, report at least the lognormal and empirical alternatives, and either weight the data sets (BMA-style, liu2017:393–418) or justify equal density between extremes.

**Claim C (main.tex:114 and 595).** "The customary 10% clock margin covers the 95th percentile of every 28~nm condition studied."
The paper itself says the population factor "is not part of the Monte Carlo above, which describes the mean device; it applies on top" (main.tex:460). Computation: `python3 -c "print(9.776*1.31, 7.946*1.31)"` gives 12.81 and 10.41: with the 90%-of-devices factor the largest P95 is 12.8% and the median P95 is 10.4%. Under the fitted lognormal (above) the median P95 is 11.88% even for the mean device. Ramadan 2025 uses 10% only as a "conventional" baseline (ramadan2025:242), not as a validated level.
Verdict: **wrong as stated** (true only for the mean device and the log-uniform choice). Fix: "covers the 95th percentile of the mean device under a log-uniform amplitude prior; with 90% population coverage (×1.31) the median P95 is 10.4% and the largest 12.8%."

**Claim D (main.tex:431–433).** Duty table "1.10 V -- 1.50 V" and frequency factor "off -- on" sampled as inputs. Code: `w_duty`, `w_freq` ~ U(0,1), mixing the two tables linearly.
Computation (`alt.py`): replacing the weights by Bernoulli(0.5) choices gives 1.88/3.87/7.99, max P95 9.77; ST of the duty table rises from 0.010 to 0.030.
Verdict: **imprecise** (a linear blend of two tables is an interpolation, not a choice; the index is underestimated ×3), but the conclusion "below 0.05" holds. Fix: sample the discrete alternative as a Bernoulli (or categorical) variable and say so.

**Claim E (main.tex:441, table note).** "Temperature is fixed at the design condition, 100 °C."
Computation (`alt.py`, Arrhenius with the S17 activation energies): T ~ U(85,100) °C gives 28 nm 1.78/3.63/7.48 (ST_T 0.007) and 16 nm 0.64/0.90/1.28 (ST_T 0.250, larger than κ 0.170; s_data drops to 0.523); T ~ U(55,100) °C gives 16 nm ST_T 0.775.
Verdict: **correct** as a definition (fixing T at the maximum is conservative for the band), but the 16 nm keybox "Amplitude 0.69, edge factor 0.22" (main.tex:451) is conditional on it. Fix: add one sentence that, if the junction temperature is uncertain, temperature becomes the dominant 16 nm input (ST 0.25 for 85–100 °C).

**Claim F (main.tex:454).** "Inputs with a total index below 0.05 can be fixed anywhere in their range without changing the result."
Verdict: **imprecise**. ST < 0.05 means a small share of variance, not "without changing the result"; the time exponent (not in the MC) has ST 0.049 when sampled U[1/6, 0.30] (`alt.py`) and moves the median P95 from 7.94 to 7.52. Fix: "... changes the variance by less than 5%".

**Claim G (main.tex:460–462).** Population factors 1.31/1.63 and time-exponent factors 0.77/0.87/1.11.
Computation: `exp(1.2816*0.21) = 1.309`, `exp(2.3263*0.21) = 1.630`; `(175200/11650)^(n'-0.262)` for n' = 1/6, 0.21, 0.30 gives 0.772, 0.868, 1.109. Verdict: **correct** arithmetic. Yu 2012 notes that extrapolation "in time" and to extreme quantiles are the two over-confident directions (yu2012:136–140); both are kept outside the MC here. Fix (minor): sample n' in the MC (ST 0.049, above) or say explicitly that the band excludes it.

### 2.2 Clock tree (S21)

**Claim H (main.tex:491).** "Clock elements were aged at duty 0.5 and their own toggle rate ... elements common to the launch and capture clock paths were removed, as Vivado's clock pessimism removal does."
Sources: only the divergent portion matters for same-edge paths (arasu2014:290–295); a symmetric tree degrades both branches equally (cao2014:697–700); a free-running clock is AC stress (arasu2014:27–29).
Code (`scripts/s21_incontext_clock.py:84–92`): common elements are found by `C._key(e)`, i.e. by net name or cell pin. Inspection of `results/studies/20261027T133615Z_incontext/reports/clk_hold_aes.bufgce.xc7a35tcpg236-1.txt`: launch leaf `u_dut/core/dec_block/CLK` 0.556 ns and capture leaf `u_dut/CLK` 0.826 ns are the same physical global net (fo = 2990) under two hierarchical names, so they are aged differentially; in `20261027T113555Z_incontext/.../clk_hold_aes.bufgce.txt` both leaves are named `u_dut/core/keymem/CLK` (1.162 vs 1.314 ns) and are cancelled, so the zu3eg hold skew change is 0.0 with 0 aged elements (`studies/S21_incontext_clock/clock_ageing.csv`). The decision depends on naming, not on topology. Size of the error: 0.00862 × 0.762 × 0.152 ns = 1.0 ps (16 nm routing coefficient × D(0.5) × leaf difference; `python3 -c "print(1e3*0.00862*0.762*0.152)"`).
Verdict: duty 0.5 for a free-running clock **correct**; common-element removal **imprecise** (implementation keyed on names; the leaf branches beyond the BUFG output are divergent although they share a net name). Fix: define the common part as the elements up to the last common pin (the divergence point CPR uses) and age everything after it, including the per-sink part of the leaf net.

**Claim I (main.tex:515).** "the aged hold slack \emph{increases} in every case (by 4--14~ps), because the data path ages more than the skew changes. No aged hold violation occurs".
Source: for hold, "the T0 minimum delay ... is used which is the worst case delay for hold check" (arasu2014:236–240), and Δskew uses earliest launch and latest capture (arasu2014:305–313). Code: aged hold = `slack + da + db - dc`, i.e. the data path is aged at the v2 bound, which helps hold. The 4–14 ps range reproduces from Table `tab:clock` (0.058→0.071, ..., 0.033→0.037).
Verdict: **wrong reasoning, correct conclusion**. The increase is a convention artifact: with a fresh data path, aged hold = fresh − (Δ_C − Δ_A), i.e. hold slack decreases by the skew change (about 6 ps on a35t BUFGCE v2, 0 on zu3eg per clock_ageing.csv); fresh WHS is 25–58 ps, so no violation follows for the studied single-domain cases. Fix: age data paths at zero (T0) for hold, as Arasu does, and state the hold result as "reduced by at most N ps, no violation".

**Claim J (main.tex:515).** "The largest skew change is 0.7% (28~nm) and 1.0% (16~nm) of the loss of setup slack".
Computation from the table (`python3`): 2.5/381 = 0.66%, 1.5/379 = 0.40%, 2.7/569 = 0.47%, 1.2/594 = 0.20% (a35t); 0.6/143 = 0.42%, 1.3/128 = 1.02%, 1.0/170 = 0.59%, 1.3/172 = 0.76% (zu3eg). Verdict: **correct**. But the skew change is computed with the same D on both sides, which is not a bound: Arasu's S3A uses best and worst edge movement per segment (arasu2014:305–313). Fix: add "with equal duty on both branches".

**Claim K (main.tex:515, 584).** "Arasu et al. report larger asymmetric clock ageing in ASICs with long clock-gated periods~\cite{arasu2014}; here the gate enable is a port, and the ageing of a long-gated clock is not modelled."
Source: arasu2014:12–13 (gross hold violations), Table 3 (arasu2014:263–295): DCH/DCH and DCL/DCL give 0 normalised skew; AC vs DC gives ±0.5; DCL vs DCH ±1.0. Cao 2014 names the end of clock gating as the critical instant (cao2014:660–663). Ramadan 2024 shows hold violations from asymmetric clock ageing that frequency cannot fix (ramadan2024:114–116) and proposes a free-running slow clock during gating (ramadan2024:572–584).
Analysis (analytic, my computation with the S15 constants; command below): a single gated domain stressed DC on both branches has ~0 differential skew to first order (Arasu row DCx/DCx). The real worst case is a free-running BUFG domain and a long-disabled BUFGCE domain from the same IBUF with cross-domain paths. Per ns of divergent clock routing, hold slack is reduced by a_R·(D(0) − D(0.5)·F) = 11.5 ps/ns (28 nm) and 16.4 ps/ns (16 nm); with an unaged launch side, a_R·D(0) = 33.5 ps/ns and 22.9 ps/ns. For 1.6 ns of divergent delay this is 18 ps (28 nm) and 26 ps (16 nm); for 3.9 ns (a35t IBUF-to-leaf insertion after the IBUF: net 2.273 + BUFGCTRL 0.096 + leaf 1.574 ns in the setup report) 45 ps and 64 ps. Fresh hold slacks in Table `tab:clock` are 25–58 ps. This is an upper estimate (D(0) is the worst static edge; Arasu shows that which edge degrades depends on the gated level, arasu2014:10–15).
```
cd scripts && python3 -c "
import s15_element_model_v2 as M
x28,y28=M.duty28(M.P['f28']['duty_table']['condition']); d28,_=M.make_dfun(x28,y28)
x16,y16,_=M.duty16(); d16,_=M.make_dfun(x16,y16)
for fam,d,g,fro,r,ff in [('7s',d28,M.P['f28']['g_delay'],M.P['f28']['f_RO'],M.P['f28']['r'],M.ffac28),
                         ('usp',d16,M.P['f16']['g_delay'],M.P['f16']['f_RO'],M.P['f16']['r'],lambda f,v:1.0)]:
  aL=g/(1-fro*(1-r)); aR=r*aL; ac=d(0.5)*ff(200.0,0.5)          # 10 ns clock -> 200 Mt/s
  for div in (1.0,1.6,3.9): print(fam,div,1e3*aR*(d(0.0)-ac)*div,1e3*aR*d(0.0)*div)"
# 7s: aL 0.03835 aR 0.02186 D(.5)F 1.010 D(0) 1.534 -> 11.5/33.5, 18.3/53.6, 44.7/130.7 ps
# usp: aL 0.01627 aR 0.00862 D(.5) 0.762 D(0) 2.658 -> 16.4/22.9, 26.2/36.7, 63.8/89.4 ps
```
Verdict: the limitation is stated (**correct**), but "No aged hold violation occurs, with or without the gated buffer" (main.tex:515) and "no aged hold violation" (main.tex:114, 623) are **imprecise**: the gated buffer was never held disabled, so the result says nothing about gated clocks. Fix: restrict to "with an enabled BUFGCE" and run the mixed-domain case (Section 4).

### 2.3 Mission profiles (S17)

**Claim L (main.tex:393–415).** Horizon ratios (AMD 0.83, AEC 0.44/0.37, ZVEI 0.49/0.77) by equivalent-time superposition.
Code (`scripts/s17_horizon_profiles.py`): t_eq = Σ t_i·(AF_i/AF_ref)^(1/n); the docstring says it "assumes the rate depends on the degradation reached, not on the history (no recovery between bins), which is conservative for BTI". Ramadan 2025 replaces a profile by Teff from an Arrhenius average (ramadan2025:121–178) with 93% (frequency) to 99% (Idsat) accuracy (ramadan2025:30, 210) and finds degradation 45–60% below the maximum-temperature value (ramadan2025:221). For a power law with T-independent n, the two are equivalent if the time-domain Arrhenius weight is used (AF in time = AF_delay^(1/n)). Computation: `0.5**0.26 = 0.835` reproduces "halving the horizon removes only 17%" and AMD 0.83. Other rows not recomputed.
Verdict: **correct**; Ramadan 2025 is an uncited precedent with a silicon/simulation check of the same superposition. Fix: cite ramadan2025 and its 87–99% accuracy, and note that recovery during low-temperature bins (guo2016:192–200; lanzieri2025_csur:211–214) makes the ratios conservative.

### 2.4 XFEL field data

**Claim M (main.tex:144).** "Lanzieri et al.\ published field data of 298 Virtex-6 devices". Source: lanzieri2024_dsd:284–296 (298 XC6VLX130T). Verdict: **correct**.

**Claim N (main.tex:524).** "Recomputed from those files, the shift between two shutdowns six months apart is $-0.0496\%$ ...; every one of 285 devices is slower in the second campaign. With $n=0.24$--0.265, the published increments imply a cumulative drift of 2.2--3.0\% after six to seven years, of the same order as the 3--5\% gap the authors report between deployed and never-deployed boards (a gap of unknown bias)."
Computation: `python3 -I scripts/analyze_xfel.py external/data`: 28,500 ROs on 285 devices; median −0.04964%, mean −0.05396%; RO p5/p95 −0.139/+0.013%; 90.1% of ROs and 100% of devices slower; device median −0.0491%; repeat SD 0.0151%. Continuous file 2024-01-20 → 2024-10-28 (281 d, 300 devices, 2352 ROs): median −0.0705% (paper/source −0.064% uses EWMA, lanzieri2024_arxiv:437), mean −0.2525%, 97.9% slower. The shutdown files contain only `id_number, host, device_number, counts` (no temperature or voltage).
Sources: published −0.0496% (lanzieri2024_arxiv:273–276) and all devices below zero (lanzieri2024_arxiv:284–286); gap 3–5% (lanzieri2024_dsd:399–401) relative to 7 unused boards (lanzieri2024_dsd:320–323); firmware changed between campaigns (lanzieri2024_arxiv:266–268); dose correlation (lanzieri2024_dsd:454–472; lanzieri2025_csur:616–618).
Verdict: numbers **correct**; the interpretation is **imprecise**. Caveats missing: (i) no die temperature or voltage in the released data, so a winter/summer difference cannot be excluded; (ii) firmware changed between the two shutdowns; (iii) the gap is confounded with total ionising dose, which itself slows PMOS (lanzieri2025_csur:269–273); (iv) the 2.2–3.0% depends on the assumed start of stress t1 (cumulative ≈ (t1/Δt)/n × increment); (v) BTI recovery during the shutdown (guo2014:16–18; guo2016:192–200). Fix: add these five caveats in one sentence; the paper's own "weak check" wording is appropriate.

### 2.5 Design-level and simulation statements

**Claim O (main.tex:146).** "MAPLE~\cite{ghavami2021} estimate the ageing of mapped designs from device or SPICE models with an assumed amplitude".
Source: MAPLE uses 22 nm PTM with MOSRA (ghavami2021:299–306), validated only against SPICE (< 0.7%, ghavami2021:43–45), 10 years at 50 °C (ghavami2021:377–379). Verdict: **imprecise**: the amplitude is not "assumed" but taken from an uncalibrated predictive model; MAPLE is an architecture-exploration framework (bib title). Fix: "from predictive (PTM/MOSRA) models not calibrated to silicon".

**Claim P (main.tex:146).** "Simulation-based estimates are an order of magnitude or more more pessimistic than measured FPGA drift (review R4)."
Verdict: **unsupported** as written (an internal review is cited). My sources give the numbers: simulated 20-year RO degradation 28.03–47.42% (22 nm, 25–100 °C; hernandez-martinez2022:180–186), 10-year critical-path increase 31.21%/28.24% (45 nm, 1.1–1.4 V; ye2024:605–606), against the paper's 28 nm margin of 1.9–7.9%; the ratio is 4–25, so "an order of magnitude" holds only for part of the range. Cao 2014 attributes such pessimism to DC analysis ignoring recovery (cao2014:577–579). Fix: replace "(review R4)" by these citations with nodes and conditions, and say "4 to 25 times".

**Claim Q (main.tex:114, 120).** "absence of half-cycle and gated paths" / "no design has half-cycle or gated-clock paths". My sources (arasu2014:296–302) agree that half-cycle paths need the full path to the first gate, so the exclusion is the right scope decision. Verdict: **correct**, scope stated in main.tex:486.

---

## 3. Missing items

1. **Ramadan 2024 and 2025, Grossi 2019, Cao 2014 are not cited.** Ramadan 2024 is the closest ASIC treatment of the cell/net asymmetry of launch and capture (ramadan2024:199–219), which is exactly the FPGA situation where nets do age; Ramadan 2025 is a direct precedent for S17 (Section 2.3); Cao 2014 states the clock-gating critical instant (cao2014:660–663) and the symmetric-branch argument the paper relies on (cao2014:697–700).
2. **ML/GNN ageing-aware STA is absent from the related work** (ye2024, zhang2026, klemme2021/2022a/2022b, acharya2025, vijayan2018, karimi2016, narwariya2025, chen2024). These are all simulation-labelled (e.g. zhang2026:252; narwariya2025:526–528) and ASIC; one sentence suffices, but two results bear on the paper: Klemme reports workload-aware guardbands of 70–82% (klemme2022a:499–501) and 76–84% (klemme2022b:797–799) of the worst case, the ASIC analogue of the paper's 0.69–0.89 duty ratio (main.tex:245); Zhang reports that the maximum-delay path is unchanged by ageing (zhang2026:432–436), consistent with the Lorenz-bound result.
3. **Configuration-SRAM static stress in routing.** Mottaghi notes that routing pass transistors are DC-stressed by the configuration bit regardless of data (mottaghi2020:392–402). The paper applies D(SP) of the data to routing elements with ratio r. The RO data used for r presumably include this, but the paper should say why a data-duty factor applies to routing.
4. **RO-to-design transfer.** "ROs ... measure delays of the FPGA resources that form the ring and not of the synthesized circuits" (lanzieri2025_csur:673–675). The paper's Vivado-correlation study (main.tex:533) partly answers this for fresh delay; for drift it is not addressed in text I was given.
5. **Recovery.** BTI recovery (guo2014:16–18; guo2016:193–209; lanzieri2025_csur:211–214) is treated only implicitly via the duty table. One sentence is needed for the XFEL shutdown comparison and for S17's low-temperature bins.
6. **Model-uncertainty treatment** (liu2017, yu2012) should be cited in the budget section, with the reason for not using BMA (there is one candidate model and the six ratios are data-set scatter, not alternative models; the paper could say so).
7. **Bootstrap intervals for Sobol indices** and the estimator's sampling error are not reported.

---

## 4. Simulation and analysis needs

1. **Mixed-domain gated clock (Vivado + analytic; needed).** Implement in context on both parts: one IBUF driving a BUFG (free-running) and a BUFGCE (enable held 0 for the mission, modelled as SP 0 or 1 on its output), with register-to-register paths between the domains in both directions; report hold with full clock paths. Age the free-running side at D(0.5)·F and the gated side at D(0)/D(1), data paths fresh for hold. Vivado alone suffices (no xsim needed; SP is set, not simulated). What it would change: my analytic estimate (Section 2.2, Claim K) is 18–64 ps of hold loss against fresh WHS of 25–58 ps, so the claim "no aged hold violation with a gated buffer" may become "hold fix required for cross-domain paths to a long-gated clock". If gated clocks are out of scope, the paper should say so in the abstract instead.
2. **S21 re-analysis without new Vivado runs (analytic; needed).** (a) hold with data paths at T0 (Claim I); (b) common/divergent split by divergence pin rather than net name (Claim H); (c) best/worst duty per branch as a bound (Claim J). Expected effect: hold slack decreases by a few ps instead of increasing; conclusion "no violation" for single-domain designs unchanged.
3. **S18 statistics (analytic; needed, cheap).** Larger N or Sobol' sequences, centred S1, bootstrap CIs; report the band under at least the lognormal and empirical amplitude distributions; Bernoulli sampling for the duty-table and frequency-factor choices; optional T and n' as inputs. Expected effect: rankings unchanged; the 28 nm P95 range becomes 6.3–11.9% depending on the prior, and the "10% covers P95" sentence must change (Claim C).
4. **S17 (nothing needed).** The superposition is sound; only the Ramadan 2025 citation and a recovery caveat.
5. **XFEL (nothing needed).** No further computation can remove the confounders (no temperature/voltage in the data); add caveats only.

---

## 5. Referee verdict

**Novelty.** Moderate. Applying a measured, voltage- and duty-resolved drift model to Vivado's own element delays, and attributing the margin band by Sobol indices, is new for FPGAs. The ASIC literature in my set (ramadan2024, arasu2014, klemme2022a/b, cao2014) already contains activity-aware guardbands and asymmetric clock analysis; the paper should cite it and position itself as the FPGA, silicon-calibrated counterpart.

**Correctness.** The Sobol estimators are implemented as published and the results reproduce exactly; the total-index conclusions (amplitude dominates on 28 nm) are robust to every alternative I tried. The S17 superposition is correct. Two statements are not supported as written: "the customary 10% margin covers the 95th percentile of every 28 nm condition" (false once the paper's own ×1.31 population factor or a fitted amplitude distribution is used) and "aged hold slack increases" (an artefact of ageing data paths for hold). The common-element removal in S21 depends on net names.

**Significance.** For practitioners, the main messages (amplitude uncertainty dominates; Vivado-side details do not matter; the clock tree of a free-running design is harmless) are useful and, for single-domain designs, supported. The gated-clock case, where the literature (arasu2014:12–13; ramadan2024:114–116) predicts the largest risk, is untested.

**Major issues.**
1. Claim C: restate the 10% sentence (abstract and conclusion) conditionally, or include the population factor.
2. Claim B: the P95 band depends on the amplitude prior (6.3–11.9% median P95); report this sensitivity.
3. Claim I/K: correct the hold convention (data fresh) and either run the mixed BUFG/disabled-BUFGCE case or remove "with or without the gated buffer".

**Minor issues.**
1. Report Sobol CIs; drop or centre S1; mention that S1 > 1 and ST 1.023 are sampling error.
2. Sample discrete alternatives as Bernoulli (duty-table ST 0.030 vs 0.010).
3. Replace the "(review R4)" citation by sources (hernandez-martinez2022:180–186; ye2024:605–606) and "4–25 times".
4. Rephrase MAPLE as "uncalibrated predictive models".
5. Fix common-element detection by divergence pin (≈1 ps effect).
6. Cite ramadan2025 for S17, ramadan2024/cao2014/grossi2019 for the clock section, liu2017/yu2012 for the budget.
7. Add the XFEL caveats (no T/V, firmware change, dose confound, t1 choice, recovery).
8. State that 16 nm Sobol ranking assumes fixed 100 °C (ST_T 0.25 for 85–100 °C).
