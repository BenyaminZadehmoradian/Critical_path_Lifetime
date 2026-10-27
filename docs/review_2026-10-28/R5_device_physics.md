# R5 - Device physics review (BTI, duty, time exponent, population)

Reviewer R5. Scope: the 33 assigned sources in `sources/txt/` and every sentence of `paper/main.tex` (651 lines, read in full) that cites them or relies on them. Special focus areas (a) to (e) from the task are addressed in section 2 and summarised in section 5. I did not read `docs/review_2026-10-27/`.

Conventions: `file:line` refers to `sources/txt/<file>.txt` unless a path is given. `main:N` is `paper/main.tex` line N. "Fig. read" marks a value I read visually from a figure that I rendered from the PDF page (scratch PNGs under `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/r5/`). Those values have a reading uncertainty of about ±0.03.

## Computations used in this report

All of them were run with `python3`:

```python
from math import exp, log
from statistics import NormalDist as N
z = N().inv_cdf
for n in (0.2620, 0.2645):                      # Coutet DC0/DC1 exponents (main.tex)
    s = n*0.80                                  # sigma_lnA = n * sigma_lnt
    print(n, s, exp(z(.9)*s), exp(z(.95)*s), exp(z(.99)*s))
# -> 0.262: s=0.2096, P90 1.308, P95 1.412, P99 1.628 ; 0.2645: 0.2116, 1.312, 1.416, 1.636
r = 175200/11650                                # 20 y / record = 15.04
for n1 in (1/6, .174, .21, .23, .25, .30, .33, .366, .37):
    print(n1, r**(n1-0.262), 0.5**n1)
# multipliers: 1/6 0.772, 0.174 0.788, 0.21 0.869, 0.23 0.917, 0.25 0.968, 0.30 1.108,
#              0.33 1.202, 0.366 1.326, 0.37 1.340 ; 0.5**0.262 = 0.834 (removes 16.6%)
print(1.064/1.534, 1.150/1.534, 1.363/1.534)    # D(SP)/D(0): 0.694, 0.750, 0.889
print((2-1.534)/1.534)                          # static best/worst edge: 0.304
for sn in (0.03, 0.05, 0.06):                   # spread of n between devices
    st = (0.2096**2 + (log(r)*sn)**2)**.5
    print(sn, log(r)*sn, st, exp(z(.99)*st))
# s_n=0.03: total sigma 0.225, P99 1.69 ; 0.05: 0.250, 1.79 ; 0.06: 0.265, 1.85
```

---

## 1. Source facts (one paragraph per source)

**krishnan2010 (TI, 65 nm product, IEDM).**
- Abstract: clock gating and half-cycle paths are "much more sensitive to NBTI ... with a 1% transistor drift leading to as much as 3% circuit drift in some cases" (krishnan2010:12-17).
- An RO with an enable pin can be held in DC stress ("DC stress on half the transistors") or AC stress. "Surprisingly, ROs subject to these two different stresses degrade identically for a range of voltages (Fig. 1)" (L22-27).
- The reason is accounting. RO degradation ≈ ½ of DC transistor degradation. DC on ½ of the PMOS gives ½·½ = ¼. AC transistor degradation is ≈ ½ of DC [7], which also gives ≈ ¼ (L27-33).
- "However, a skew arises during DC stress of ½ the xtr where only one of the two edge propagations ... degrades (Fig. 3)." For conventional paths the multiplier "ranges from 0 to 1, different from that of an RO (~½)" (L33-41).
- Half-cycle path: "1% degradation at the transistor level leads to 3.2% degradation at the circuit level"; "Experimental data for circuit degradation vs. RO degradation (Fig. 8) confirms the higher multiplier for half-cycle paths" (L62-73, left column). Fig. 8 (rendered, kri-3.png) shows ≈1:1 for the conventional path.
- For clock gating Krishnan shows a mechanism: "potential for a difference in clock frequencies of the two clocks" (L17-20). He gives no separately measured multiplier for it.
- Guardband: "the sigma reduces monotonically with stress time (heteroskedasticity) ... we can model it to predict an End-of-life (EOL) sigma and use the (lower) predicted value to estimate the guard band" (L62-73, right column).

**reisinger2010 (Infineon, IIRW).**
- 50% AC reduces degradation by about 2×, and only about 10% of that comes from the shorter stress time (L44-47).
- The ΔVT-vs-duty curve is "roughly flat part between 10% and 90% and a sharp increase above 90%". "This increase significantly depends on the measuring delay. For our measurements the measurement delay has been 1μs" (L284-295).
- "the AC- to DC-degradation ratio is almost independent of the stress time ... does not change significantly with the stress voltage ... NBTI degradation is reduced to 30-40% compared to DC stress, as shown in Figs. 7 and 8" (L405-416).
- An RO sees 50% BTI duty, and the circuit Δf is explained by device AC ΔVT at 50% (L145-158).
- Q&A gives n ≈ 0.15 (L455).

**mahapatra2014 (IRPS, NBTI universality).**
- n ≈ 1/6 for ΔNIT under DC and AC with ultrafast measurement. Hole trapping lowers the early n (L39-44, Figs. 1, 3).
- "slightly higher n for circuits ... because of higher measurement delay" (L246-253).
- Variance of ΔVT ∝ t^{1/12}, i.e. σ ∝ √mean (L436-438).
- "RO frequency degradation is ~ ¼ of transistor drive shift for both static and dynamic stress [10]"; "~1:1 correlation for conventional and up to ~3x larger degradation for half cycle path" (mahapatra2014:517-531).
- Product: "n~0.15-0.2 (depending on measurement speed and stress to measurement time ratio)". Fig. 16: "logic Fmax shows slightly higher slope due to delay" (L519-537).
- Fig. 9 shows a universal duty dependence; Fig. 10 shows frequency independence up to GHz.

**sengupta2014 (ASP-DAC, 45 nm PTM simulation, no silicon).**
- BTI depends on duty and is independent of frequency (L28-29).
- The ROSC period is "(2l + 1)(dr + df)" (L189-196). The ROSC signal probability is 0.5.
- The CUT bound uses "SPs, ξ1 = 0.95 and ξ2 = 0.95, corresponding to NBTI and PBTI, respectively, at every gate ... either NBTI- or PBTI-based degradation is propagated, and our assignment of ξ1 and ξ2 correctly captures the worst-case delay" (L218-225).
- The degradation ratio D = kCUT/kROSC is pre-computed and independent of T and V (Table I: D 1.51-12.78). n = 1/6.
- A clock-skew margin is assumed (L111-113).

**sengupta2017 (TCAD, simulation).**
- BTI is frequency-independent above 1 Hz (L154-155). α = 1−SP (L166-170).
- RO SP is 0.5 with activity factor 1; the worst-case SP is 1 (L338-340).
- Realistic SP distributions are bimodal with peaks near 0.1 and 0.9 (L682-690).
- The worst-case-SP bound is on average 8.78% pessimistic (L759-764).
- Degradation ratios are independent of V and T. There is no silicon validation (L700).

**sutaria2015_irps (28 nm HKMG, duty-cycle shift).**
- Static inverter chain: "alternating DC NBTI and PBTI stress ... aging due to PBTI and NBTI is accumulated at the edge from high-to-low transition. This change of a single edge shifts duty cycle". Under toggling, "both edges are impacted by AC BTI stress. Such a behavior helps anneal previous shift ... convergence to 50%" (sutaria2015_irps:311-323).
- CHC affects both edges equally (L194).
- Fig. 6 (rendered, sut-4.png, Fig. read): ΔVth-AC/ΔVth-DC at 50% duty is ≈0.35 for NBTI and ≈0.25 for PBTI. NBTI is ≈0.29 at 25% and ≈0.45 at 75%.

**sutaria2015_tdmr ("Accelerated Aging in Analog and Digital Circuits With Feedback", sutaria2015_tdmr:1-6).**
- "Feedback" here means bias feedback and runaway in analog and DVS circuits (title, abstract). It does not mean the RO loop.
- 28 nm HK-MG: PBTI n ∼ 0.23 and extracted CHC n ∼ 0.35. The combined slope rises to 0.25 (L198-209).
- No statement in this source bears on mapping RO drift to open-loop paths.

**sutaria2014_tdmr (65 nm, statistics, short vs long term).**
- "long-term reliability prediction from short-term stress measurement becomes dramatically challenging" (L17-18).
- It compares short stress (<20 ks) with direct 200 ks measurement (L25-26). A power law fitted on the short data over-predicts at 200 ks. n from short data is higher and tends to ≈0.16 for long stress (Fig. 7, L306-311).
- σ²/μ is constant in time, so σ/μ falls (L448-450).

**sutaria2014_dac (45/65 nm, random stress waveforms).**
- RD and TD models are validated "at 45nm and 65nm, at both device and circuit levels" under random and DVS waveforms (L30-33).
- The process decides power-law vs log behaviour.
- No duty-to-edge or exponent value is used by main.tex.

**sutaria2020 (Intel 22FFL, reconfigurable RO).**
- FO2 RO frequency tracks the slower device; at high load the RO shift is "roughly average of P and N degradation" (L112-130).
- Time exponents: Ndeg ≈0.11 (L163), NBTI ≈0.18 (L170), settings 0.27 (L226), regular RO ≈0.12 (L262).

**velamala2012_irps / velamala2012_cicc / velamala2012_dac / velamala2013_ted / velamala2013_irps / velamala2013_tdmr (ASU/TI, 65 nm).**
- Device time exponents vary widely: n = 0.13, 0.21, 0.33 for three devices (velamala2012_irps:42-56; velamala2012_cicc:26-31). The mean is 0.162 with σ/μ = 37% (velamala2012_irps:220-222).
- A log(t) trapping/detrapping model is proposed as the alternative to t^n (velamala2012_cicc:26-28).
- "σ²/μ is independent on the stress time or voltage" (velamala2013_ted:388-389, 404-406), so σ/μ shrinks with time.
- Device σ/μ is 22% vs ≈5% for an 11-stage RO (velamala2012_dac:433-435). Static stress shifts only the rising edges of Inv1/3/5 (L456-459).
- Degradation is most sensitive to duty near α = 0 and 1 (velamala2013_irps:438-444; velamala2013_tdmr:349-353).
- Static stress: "The delay accumulates only at the rising edge and falling edge is unaffected ... dynamic operation ... both rising and falling edges shift, leading to symmetric aging. However, static stress in the standby mode leads to larger delay shift with respect to one particular edge, critical for timing analysis". "Previous works assume that NBTI effect is averaged out ... resulting in inaccurate prediction" (velamala2013_tdmr:104-121).
- A symmetric clock tree gives no hold violation (L360-363). The frequency dependence decreases below 1 MHz and is unchanged above (L493-498).

**kerber2020 (GF 14 nm FinFET, TDMR).**
- "the static stress mode leads to a ∼10% lower time evolution while the magnitude of the degradation is ∼1.5 to 2x higher compared to the dynamic stress ... consistent with the NBTI and PBTI recovery phenomenon and the effective stress time being 1/2 for the dynamic stress mode where every stage is stressed" (kerber2020:357-365).
- Sense duration changes the static time slope (L355-363, Fig. 11).
- RO frequency "from 100 MHz to 4 GHz has negligible impact" (L353).
- Fresh RO σ/μ = 3.3% (L260, L291). Ea = 0.17 eV (L420). RO drift correlates with product Fmax (L16).

**chang2024 (HiSilicon FinFET, wafer-level RO).**
- "at VSTR of 2V, the frequency degradation in static mode is 1.85 times of that in dynamic mode. The time slope of Δf is 0.23 for static aging and 0.27 for dynamic aging" (chang2024:120-126).
- Shortening the measurement delay from 40.88 s to 0.092 s lowers the slope from 0.32 to 0.26, saturating below 0.488 s (L66-84).
- Static stress loads only half the PMOS (L153-158). Recovery is 28.3% vs 11.4% (L147-150).

**diaz-fortuny2023 (imec, 28 nm HKMG and 16 nm FinFET odometers).**
- 28 nm RO static and dynamic maps are similar except at high V and t (L103-118). Dynamic shows HCD above 2.1 V and 100 s.
- 16 nm static n ≈0.13 (INV) and 0.15 (NAND); dynamic HCD n 0.33 and 0.25 (L440-452).
- The first recovery point is 100 µs after stress (L98). Anneal recovers the degradation (L37-38, L102).

**diaz-fortuny2024 (imec, 28 nm HKMG, 51-stage 1.8 GHz RO).**
- "using regular-RO-based monitors reveals similar degradation levels for both static and dynamic operation, which indicates that BTI is also dominant in the latter" (diaz-fortuny2024:1271-1273).
- The centre of the map shows less dynamic degradation (AC BTI). Dynamic is ≈10% higher at ≥2.1 V and >100 s (L2174-2188).

**ramey2014 (Intel 22 nm tri-gate).**
- "no permanent damage occurs" (ramey2014:19).
- Recovery is normalised by the t_rec:t_stress ratio (L96, L123, L181).
- The recovery activation energy is "~1.6X higher than the activation energy found for degradation" (L232).

**kobayashi2023 (7 nm FinFET, 125 °C, 0.75 V nominal, to 1.25e7 s).**
- "the time exponents n before 1e6 s are bigger than those after 1e6 s. After 1e6 s, the time exponents n of all NBTI-ROs are around 0.25 (1/4) which is inconsistent with the value of 1/6 in [1] ... n becomes larger due to larger delay associated with measurements ... the ROs oscillate for 400 µs at the measurement phase" (kobayashi2023:362-374).
- Fig. 10 labels give n = 0.25, 0.24, 0.23 late and 0.35, 0.29, 0.29 "until 10^5 s" (L295-305).
- A PMOS that turns off faster can speed an RO edge (L249-253, Table I).

**kishita2025 (65 nm FDSOI, 840 ROs, 125 °C, 1.2 V, 300 days).**
- The long-term exponent is "approximately 1/4, compared to 1/5 [short-term, same structure] and 1/6 as proposed" (kishita2025:69-71).
- The distribution broadens after 1e6 s (RTN), with kurtosis falling to −1.2.

**lu2013 (IBM z196 45 nm SOI, field monitor >500 days).**
- Fitting the field data without t0 gives n = 0.42. With unknown time-zero, Δf = B(t'+t0)^n − Bt0^n gives "The exponent is 0.174 in this fit".
- The authors add: "the fit parameters obtained from Fig. 10 are not used for such predictions: the high interdependency of the parameters of Eq. (3) can results in many good fits with quite different fit parameters" (lu2013:401-428).

**bernstein2025 (Micromachines, power-law plotting tutorial; 28 nm Xilinx FPGA RO, 140 °C).**
- The log-log fit gives "y = 1.73 × 10−4 t^0.647" (bernstein2025:309-310).
- The linearised fit gives "m = 2.733" (L344), i.e. n = 1/2.733 = 0.366. TTF is "192 years" (L368) vs about 2 years from the naive fit.

**bernstein2026_micromachines (16 nm FinFET FPGA MTOL).**
- Same-die ROs show "true power–law exponents of n = 0.19, 0.26, and 0.36, respectively" (bernstein2026_micromachines:180).
- n depends on T. The effective Ea falls from 0.49 to 0.08 eV.

**bernstein2026_mr (non-constant n).**
- "the apparent slope exceeds the true time exponent n at early times and approaches n only when t ≫ t₀" (Eq. 21; bernstein2026_mr:286-296).
- "the time exponent n decreases with increasing gate stress" (L410-414).
- "When the time exponent n decreases with increasing stress, extrapolation from accelerated conditions to lower operating voltages can lead to systematic overestimation of lifetime" (L468-472).

**sato2014 (Kyushu, Altera Cyclone IV 60 nm, 85 °C 8 h/day, power off 16 h/day).**
- Degradation of a LUT RO depends on which selector transistors are on during sleep. The conventional RO_7 lost 0.213%, the best RO_4 0.156% and the worst 0.236% (sato2014:490-501).
- Regression: Deg = 0.155 + 0.064·OscSel + 0.018·OscLoc + 0.003·DegPSel + 0.011·DegNSel (L553-554). The sleep value of the oscillation pin dominates, and other-pin selectors contribute less (L557-560, L517-522).
- "degradation recovers somewhat but not all during the powered-off times" (L498-500).
- NMOS-related degradation indicates PBTI (L458-465).

**lai2014 (UCLA/ARM, BTI-Gater).**
- Both NBTI and PBTI give the same type of clock-path delay change, set by the time spent in each state (lai2014:86-93).
- A gated clock branch becomes faster than the ungated branch (L191-197).
- Skew is up to 17 ps with a TD model and about 10 ps with others (L431-434, L468-469). It can hurt setup or hold depending on flip-flop location (L246-256).
- About 10% lifetime delay degradation for a clock buffer chain at 100% duty (L380-381). The models have no recovery (L376-377).

**wang2015 (UMN, 65 nm interconnect odometer).**
- "BTI is at best weakly dependent on the frequency" (L167).
- BTI falls with wire length because a longer transition time reduces the effective stress duty: "6.2× longer transition time ... 9.6% reduction in the effective stress duty cycle" for 0 to 1000 µm (L163-170). The dependence on wire length is weaker at lower frequency (L193-199).
- An interconnect-dominated path is less sensitive: a 30% Vt shift gives 12% frequency degradation with 1000 µm vs 15% without (L295-301, sensitivity factor α).
- The measurement interrupt is <3 µs (L587).

**su2018 (Intel 22FFL).**
- BTI lifetime is defined as 10% drive loss at 50% FOM activity; devices meet 10 years (su2018:155-158).
- It reports no RO-to-path data used by main.tex.

**guo2026 (55 nm ROPUF, Microelectronics Reliability).**
- Ea extraction for ROPUF reliability; it criticises a fixed 0.5 eV (guo2026:49-52).
- It is not relevant to the duty or exponent claims.

**hsu2018 (14 nm FinFET, IIRW, RO-based lifetime for BEOL TDDB/EM/SIV).**
- The text extraction is font-shifted. I decoded it with a +29 code-point shift (scratch `hsu_decoded.txt`); digits are lost.
- Content: matching RO lifetime to circuit lifetime for hard-breakdown mechanisms using a stress probability S (decoded L12-34, L60, L86).
- It is peripheral to BTI drift and is not cited by main.tex.

---

## 2. Claim check

### C1. main:148, Sengupta and Sapatnekar
Quote: "For ASICs, Sengupta and Sapatnekar map RO drift to circuit delay through a pre-computed ratio~\cite{sengupta2014,sengupta2017}".
- Source: D = kCUT/kROSC with the CUT simulated at worst-case SP and the ROSC at SP 0.5 (sengupta2014:189-196, 218-225). It is simulation-only (sengupta2017:700).
- Verdict: **correct**, but **imprecise** by omission.
- Fix: add "computed in simulation (45 nm PTM), with the CUT at worst-case signal probability". This also shows that the per-element worst-edge convention of main:270 has an ASIC precedent (sengupta2014:218-225).

### C2. main:148, Krishnan
Quote: "Krishnan et al.\ report that product drift follows RO drift for full-cycle paths but is amplified for half-cycle and gated-clock paths".
- Source: krishnan2010:12-17 ("clock gating, half-cycle paths ... 1% transistor drift leading to as much as 3% circuit drift"); Fig. 8 shows ≈1:1 for conventional paths (also mahapatra2014:529-531).
- Verdict: **correct** for half-cycle paths. For gated clocks Krishnan gives a mechanism (krishnan2010:17-20) without a measured multiplier.
- Fix: "... amplified for half-cycle paths (3.2× in simulation, confirmed on silicon) and, by the same edge asymmetry, for gated clocks".

### C3. main:486, Krishnan half-cycle and gated clocks
Quote: "Krishnan et al.\ show that half-cycle paths and gated clocks turn the asymmetric ageing of the two clock edges into a pulse-width loss, with a larger multiplier than for full-cycle paths".
- Source: the pulse-width mechanism and the 3.2× figure are for the half-cycle path (krishnan2010:62-73). For clock gating the source states a frequency difference between gated (DC) and active (AC) clocks (L17-20), not a pulse-width loss.
- Verdict: **imprecise**.
- Fix: "Krishnan et al. show that a half-cycle path turns the asymmetric ageing of the clock edges into a pulse-width loss (1% transistor drift → 3.2% circuit drift), and that a gated clock ages differently from an active one, which creates skew". Optionally add Lai et al. (lai2014:191-197, 431-434: gated branch faster, skew up to 17 ps, setup or hold) as the gated-clock quantification. The S20 scope check that follows is adequate.

### C4. main:110, main:243, main:248 and main:593, the central duty argument
Quotes:
- main:110: "under duty-cycled stress the mean RO drift stays close to the static drift (0.85--0.94 at 1.1~V) while the worst edge falls from 1.53 to 1.04 times the RO mean".
- main:248: "The measured duty therefore belongs on the edge factor."
- main:593: "on 28~nm, duty-cycled stress changes which edge ages, not how much the RO ages".

The Coutet numbers themselves are R1's scope. Here I check whether the physics is consistent with my sources.

**Mean ≈ static.**
- Supported in mechanism and on 65 nm and 28 nm HKMG: krishnan2010:22-33 (identical static and AC RO degradation, explained by ½·½ = ½·½); mahapatra2014:517-520 ("~¼ ... for both static and dynamic stress"); diaz-fortuny2024:1271-1273 ("similar degradation levels for both static and dynamic operation", 28 nm HKMG).
- None of these is cited in sec. duty. They are the independent support the section lacks.

**Not universal.**
- FinFET ROs show static ≈1.5-2× dynamic (kerber2020:357-365, 14 nm) and 1.85× (chang2024:120-126).
- This agrees with the paper's own 16 nm treatment (D < 1 between SP 0.3 and 0.95, main:262), but main:593 phrases the 28 nm result as if it described BTI generally.

**Edge asymmetry collapses under toggling.**
- Supported: sutaria2015_irps:311-323 (28 nm HKMG, static chain accumulates NBTI and PBTI on one edge, AC converges to 50%); velamala2013_tdmr:104-121; krishnan2010:33-41.

**Verdict:** **correct for 28 nm and consistent with the literature**, but **unsupported by citation** in the text. Two refinements:
1. The ratio is node-dependent.
2. With the "duty on the edge factor" model, D(0.5)/D(0) = 0.694 (computed above), and this is a single-oscillator, single-condition result (main:579).

**Fix:** after item 1 add "This agrees with 65 nm and 28 nm HKMG reports that static and ringing ROs degrade alike [krishnan2010, mahapatra2014, diaz-fortuny2024], explained by half the transistors at DC against all at AC. On 14/16 nm FinFET static RO stress degrades 1.5-2× more than ringing [kerber2020, chang2024], which is why the 16 nm D falls below 1."

### C5. main:270 and main:581, worst edge per element
Quote: "Every element is aged with the worst edge, because static timing does not tell which edge an element sees on the critical transition; this is conservative."

Focus (a): is the RO-to-path mapping consistent with Sutaria and Sengupta?
- In a static, non-toggling chain the degradation accumulates on one propagated edge (velamala2013_tdmr:104-121; sutaria2015_irps:311-317; krishnan2010:33-35). A per-element worst edge therefore reproduces the worst case of a path that is consistently static and whose critical transition is the slow edge.
- It is an upper bound when the polarity alternates along the path. Krishnan's conventional-path multiplier "ranges from 0 to 1" relative to device drift vs ~½ for the RO (krishnan2010:38-41).
- Sengupta uses the same worst-case convention and states that it "correctly captures the worst-case delay" (sengupta2014:218-225). sengupta2017:759-764 measures its average pessimism at 8.78% in simulation.
- Sutaria TDMR 2015 is about bias feedback in analog and DVS circuits (sutaria2015_tdmr:1-6, 198-209) and does not address RO-loop-to-open-loop mapping. Sutaria IRPS 2015 is the relevant Sutaria paper and supports the edge picture.

One caveat with physical content. main:239 states that Coutet stressed the ROs with a 25 Hz square wave, so the "RO" stress is an open-loop driven chain, not a ringing loop. Because the per-edge data come from an open-loop chain, the mapping to an open-loop path is more direct than the "RO (feedback loop)" framing suggests. The text should say so explicitly, because Krishnan's, Kerber's and Chang's "dynamic" means ringing.

Verdict: **correct and conservative**. Fix: cite sengupta2014 and velamala2013_tdmr for the convention, and add the open-loop remark above.

### C6. main:245, device-level AC/DC vs RO stage (focus d)
Quote: "Device-level measurements give lower ratios (about 0.3--0.4 for 50\% duty in Reisinger et al.~\cite{reisinger2010}) because they measure one transistor, which recovers, while an RO stage contains the transistors of both edges."
- Reisinger: "NBTI degradation is reduced to 30-40% compared to DC stress" (reisinger2010:414-416). The number is **correct**.
- The explanation does not follow from the sources. In Krishnan's accounting (krishnan2010:27-35), static RO stress loads half the transistors at DC and only one edge degrades. The static worst edge then carries the full ½·DC while the AC edge carries ½·(AC/DC)·DC, so the RO worst-edge AC/static ratio equals the device AC/DC ratio (≈0.5 in Krishnan, 0.3-0.4 in Reisinger, ≈0.35 NBTI and ≈0.25 PBTI at 50% in sutaria2015_irps Fig. 6, Fig. read, 28 nm HKMG).
- "Both edges in a stage" explains why the **mean** stays ≈ static (item 1). It does not explain why the **worst edge** keeps 0.69 rather than ≈0.3-0.5.
- In Coutet's data the static worst edge is only 1.53× the mean, not 2×: the static best/worst ratio is 0.30 (computed above), so the non-stressed edge also ages. Two candidate explanations rest on my sources, and neither is tested in the paper:
  1. Partial static asymmetry inside LUT stages. Selector transistors other than the switching pin are stressed in the holding state (sato2014:553-560 regression, PMOS and NMOS selectors).
  2. Measurement delay. The AC/DC ratio "significantly depends on the measuring delay" (reisinger2010:293-295). A slow readout lets DC recover more and raises the apparent AC/DC ratio (kerber2020:357-363 static slope vs sense duration; chang2024:66-84).
- Verdict: **unsupported** (mechanism). Fix: replace the causal clause with "Device-level AC/DC ratios are lower (0.3-0.4 at 50% duty [reisinger2010]; ≈0.35 NBTI and ≈0.25 PBTI at 28 nm HKMG [sutaria2015_irps]). With static stress confined to one edge the worst-edge ratio of an RO would equal the device ratio [krishnan2010]. Coutet's higher 0.69 indicates that both edges age under static stress (static worst edge 1.53, not 2, times the mean) and may include recovery during the slow readout [reisinger2010]. The difference is not resolved here."

### C7. main:323, frequency independence and F
Quote: "... in the range where Coutet's Fig.~103 shows no frequency reduction; switching $F$ off changes the median 28~nm margin from 3.53\% to 3.40\%".
- Toggle rates of 10-32 Mt/s fall in the frequency-independent regime of every source: mahapatra2014 Fig. 10, kerber2020:353 (100 MHz-4 GHz negligible), sengupta2017:154-155, wang2015:167.
- Verdict: **correct**.
- Note: Coutet's 400-800 MHz reduction (main:244) contradicts kerber2020:353 at face value. A sourced physical mechanism exists: the transition time becomes a larger share of the period and reduces the effective BTI duty, more strongly on long RC nets (wang2015:163-170, 193-199). Cite it if F < 1 is kept as an alternative.
- Side remark: "switching F off changes 3.53 to 3.40" means a margin *decrease* when F = 1, which implies F > 1 (1.038 at 50 MHz) is applied. The direction is fine; the wording "off" is ambiguous; say "setting F = 1".

### C8. main:415, horizon
Quote: "Because $g\propto t^{0.26}$, halving the horizon removes only 17\% of the drift".
- Computed 1 − 0.5^0.262 = 16.6%: **correct**.
- Across the cited exponent range (1/6-0.30) it is 11-19%. Fix: optionally add "(11-19% for n = 1/6-0.30)".

### C9. main:460, population factor (focus e)
Quote: "Coutet's lognormal time-to-10\%-drift distribution ($\sigma=0.80$ in $\ln t$, Table~29) converts through the power law to a spread of the amplitude of $\sigma_{\ln a}=n\sigma=0.21$; covering 90\% of devices multiplies the margin by 1.31 and 99\% by 1.63."
- Arithmetic **correct** (computed: 1.308/1.628 at n = 0.262; P95 = 1.412). The conversion σ_lnA = n·σ_lnt is exact only if all devices share the same n.
- Assumptions that are not stated and conflict with my sources:
  1. **Single n.** Device and RO exponents scatter: n = 0.13/0.21/0.33 and σ/μ = 37% (velamala2012_irps:42-56, 220-222); same-die ROs 0.19/0.26/0.36 (bernstein2026_micromachines:180). Part of the σ in ln t then comes from n. With a 15× extrapolation an n spread s_n adds ln(15.04)·s_n to σ_lnA. For s_n = 0.03-0.06 the P99 factor becomes 1.69-1.85 instead of 1.63 (computed). The paper's factor could therefore be low. Neither direction is established, because Coutet's Table 29 σ is not decomposed.
  2. **Time-invariant σ.** σ/μ shrinks with time in krishnan2010:62-73 (right), velamala2013_ted:388-389, 404-406, sutaria2014_tdmr:448-450 and mahapatra2014:436-438. kishita2025 reports broadening after 1e6 s (RTN). Krishnan recommends using the lower EOL σ.
  3. **Unit of the population.** The σ is of an RO population. Velamala shows that a device σ/μ of 22% falls to ≈5% for an 11-stage RO (velamala2012_dac:433-435). A path of different length averages differently.
  4. **Extrapolated distribution.** A 10% drift is far beyond the measured drift (main:568 predicts −0.83% at 1,000 h), so σ_lnt itself is extrapolated.
- Verdict: **imprecise** (correct arithmetic, unsourced model).
- Fix: state the single-n and constant-σ assumptions, and cite Krishnan's heteroskedasticity (σ falls) and the n scatter (Velamala, Bernstein) as opposing corrections. Report P95 = 1.41 as well.

### C10. main:462, time-exponent range and extrapolation (focus c)
Quote: "With the fit anchored at the end of the measured record, a time exponent of 1/6, 0.21 or 0.30 instead of 0.26 (the range of long-term RO data on other nodes~\cite{kobayashi2023,kishita2025,lu2013,mahapatra2014,sobas2026mr}) multiplies the 20-year margin by 0.77, 0.87 and 1.11."
- Arithmetic **correct** (0.772, 0.869, 1.108).
- Source support, by end of the range:
  - **1/6:** mahapatra2014 gives n ≈ 1/6 from ultrafast device measurement (L39-44, 246-253) and 0.15-0.2 for products (L537). That is not "long-term RO data".
  - **lu2013:** n = 0.174 comes with the authors' caveat that the fit is not used for prediction because "many good fits" exist (lu2013:424-428). It is long-term field RO data, but it does not determine n.
  - **0.21-0.25:** kobayashi2023 gives ≈0.25 (labels 0.23-0.25) after 1e6 s (L362-374, 295-305). kishita2025 gives ≈1/4 (L69-71).
  - **0.30:** no assigned source gives 0.30 as long-term RO data. Kobayashi's 0.29-0.35 are early-time values ("until 10^5 s"). Values above 0.30 exist and are not cited: 0.366 on a 28 nm Xilinx FPGA RO after linearisation (bernstein2025:309-310, 344) and 0.36 on 16 nm FPGA ROs (bernstein2026_micromachines:180), with multiplier 1.33 (computed). sobas2026mr is outside my scope.
- Physics that bears on the direction:
  - n rises with measurement delay (kobayashi2023:368-372; chang2024:66-84; mahapatra2014:537). Slow FPGA RO readout therefore tends to raise n, but the same slow readout is in Coutet's fit.
  - Early-time apparent slopes exceed n (bernstein2026_mr:286-296; sutaria2014_tdmr Fig. 7).
  - n decreases with stress voltage, so at use voltage n is higher and lifetime is overestimated (bernstein2026_mr:410-414, 468-472). This favours the upper end, since 20-year use is at 1.05 V and some calibration data are at elevated V.
  - Anchoring at the end of the record is the right choice given baseline effects (bernstein2026_mr:286-296).
  - The log(t) alternative (velamala2012_cicc:26-28; sutaria2014_tdmr) gives a still flatter extrapolation and is not discussed.
- Verdict: **imprecise / partly unsupported** at the upper end.
- Fix: "a time exponent from 1/6 (device-level, ultrafast measurement [mahapatra2014]) through 0.21-0.25 (long-term RO data at 7 nm and 65 nm FDSOI [kobayashi2023, kishita2025]) to 0.37 (28 nm and 16 nm FPGA RO data [bernstein2025, bernstein2026_micromachines]) multiplies the 20-year margin by 0.77 to 1.34". Drop lu2013 as a source of a value or quote it with its caveat.

### C11. main:464, recovery
Quote: "Ignoring recovery is conservative for the static bound; for duty-cycled stress it is already contained in the measured duty data."
- The cited FPGA sources are not mine.
- From my set: recovery is complete under bake (ramey2014:19), scales with t_rec:t_stress (L123), and its Ea is ≈1.6× that of degradation (L232). Recovery during power-off is "somewhat but not all" on Cyclone IV (sato2014:498-500).
- Verdict: **correct** (conservative).
- Missing point: power-off periods in the mission profile would reduce the margin, and the conservative statement covers this.

### C12. main:557, workflow multiplier
Quote: "multiply by 1.31 (90\% of devices) or 1.63 (99\%) for population coverage".
- Same as C9. **Imprecise.** Fix: add "assuming one time exponent for all devices".

### C13. main:568, prediction box
Quote: "For the static path the slower edge should degrade 1.53 (DC0) or 1.24 (DC1) times the RO mean".
- This is consistent with the per-edge data. The physics in velamala2013_tdmr:104-121 and sutaria2015_irps:311-317 predicts the edge that accumulates.
- Suggestion: add an RO readout delay specification. The AC/DC and duty ratios depend on it (reisinger2010:293-295; chang2024:66-84), and the board test is the place to settle C6.
- Verdict: **correct**; add the readout-delay item.

---

## 3. Missing results (in my sources, relevant, not used)

1. **Independent support for "RO mean ≈ static".** krishnan2010:22-33, mahapatra2014:517-520 and diaz-fortuny2024:1271-1273 (28 nm HKMG). This is the strongest external backing of item 1 in sec. duty, and it is absent.
2. **FinFET contrast.** Static RO ≈1.5-2× dynamic (kerber2020:357-365) and 1.85× (chang2024:120-126). These are the device-physics reason that 16 nm D < 1, and they support the 16 nm duty model. kobayashi2023:249-253 (a PMOS that turns off faster speeds an edge) is a candidate mechanism for the "improving edge" (main:593).
3. **Same-edge NBTI+PBTI accumulation in HKMG.** sutaria2015_irps:311-317 explains why the static asymmetry is large at 28 nm HKMG, where PBTI is non-negligible.
4. **Device AC/DC at 28 nm HKMG.** sutaria2015_irps Fig. 6 (≈0.35 NBTI and ≈0.25 PBTI at 50%, Fig. read) is a same-technology-class number for C6, better than Reisinger's.
5. **Krishnan's guardband method.** Heteroskedastic σ, EOL σ, re-ordering and granularity (krishnan2010:62-73) bear directly on C9.
6. **Time-exponent data above 0.30** (bernstein2025:309-344; bernstein2026_micromachines:180) and the voltage dependence of n (bernstein2026_mr:410-414, 468-472).
7. **Exponent scatter between devices and ROs** (velamala2012_irps:42-56, 220-222; bernstein2026_micromachines:180) for C9.
8. **Mechanism for high-frequency F < 1:** transition-time fraction (wang2015:163-170, 193-199). The routing-share sensitivity factor (wang2015:295-301) supports a routing ratio r < 1.
9. **LUT side-input stress.** In a LUT the static values of non-switching pins also decide which selector transistors are stressed (sato2014:553-560, 517-522). Model v2 uses the SP of the path net only. Per Sato's regression this second-order effect is smaller than the effect of the switching pin (0.064 vs 0.003-0.011 per selector).
10. **Gated-clock skew quantification** (lai2014:191-197, 431-434, 246-256), for main:486 and main:515.
11. **log(t) model** as an alternative extrapolation (velamala2012_cicc:26-28; velamala2013_ted; sutaria2014_tdmr).

---

## 4. Simulation and analysis needs

| # | What exactly | Tool | What it would change |
|---|---|---|---|
| A1 | Re-run the exponent sensitivity of the 20-year margin with n = 1/6, 0.21, 0.25, 0.30, 0.37, anchored at 11,650 h, plus a log(t) variant fitted to the same record. | Analytical only (python on the existing fit) | Upper multiplier 1.11 → about 1.34. The band of main:462 widens upward. No Vivado run is needed: the multiplier applies uniformly to every element because g is a common factor (main:415 "The ratios apply uniformly"). |
| A2 | Population factor with an n spread: Monte Carlo over (A, n) jointly, constrained to reproduce σ_lnt = 0.80 at the 10% criterion, with s_n from 0 to 0.06. Also a variant with σ/μ shrinking as in Krishnan/Velamala (σ² ∝ μ). | Analytical only | P99 factor plausibly 1.4-1.85 instead of 1.63. Shows whether the 1.31/1.63 numbers are robust. No Vivado. |
| A3 | Tighten the worst-edge bound: for each critical path, propagate the edge polarity through LUT INIT functions and net SP (from the existing SAIF) and apply D_rise or D_fall per element instead of the worst edge. This needs the per-edge (not only worst-edge) Coutet table. | Vivado/xsim alone suffices (routed netlists, INIT strings, SAIF already exist) | Quantifies the conservatism of main:270/581. Krishnan's 0-1 range and Sengupta's 8.78% suggest a reduction of several percent to tens of percent of the 28 nm activity-aware margin. The bound itself does not change. |
| A4 | Side-input check: for the critical LUTs, record the SP of the non-critical pins and flag LUTs whose side inputs are static, as a sensitivity on D. | Vivado/xsim alone suffices | Second-order (sato2014 regression). Probably < 10% on D. It would answer an obvious referee question. |
| A5 | Resolve C6 (0.69 vs ≈0.35-0.5): board measurement of DC0 and 50%-duty ROs with two readout delays (fast and the Coutet-like slow readout). | Hardware; not Vivado | Decides whether the 28 nm duty table contains readout recovery. If it does, D(0.5)/D(0) falls toward ≈0.5 and the activity benefit grows: the bound stays, the activity-aware margin falls. Only the wording fix (C6) is needed for the paper as is. |

Nothing is needed for C1-C3, C7, C8, C11 and C13 beyond wording changes.

---

## 5. Referee verdict

**Novelty.** Placing measured duty dependence on the edge asymmetry, rather than on the mean drift, is a sound and useful reformulation for FPGA STA. It is consistent with established circuit physics: static stress gives one-edge accumulation and ringing gives symmetric ageing (Velamala, Sutaria, Krishnan). The ASIC precedent of a pre-computed RO-to-circuit ratio with worst-case SP per gate (Sengupta) is cited. The combination with a vendor timing flow, per-node constants and measured per-edge data is new relative to my sources.

**Correctness.** All the arithmetic I checked is correct: population factors, exponent multipliers, horizon ratio and D ratios. The physics is correct for 28 nm in its main claim, with these qualifications:
1. The explanation of why device-level AC/DC ratios are lower (main:245) does not follow from the cited source and is contradicted by Krishnan's own accounting.
2. The exponent range is not sourced at its upper end, and the lower end comes from device-level ultrafast data rather than long-term RO data.
3. The population factor rests on a single n and a time-invariant σ, which the sources contradict in both directions.

**Significance.** Moderate to high for FPGA practitioners. The bound-vs-activity difference at 28 nm (4.2% vs 3.5%) is robust to the issues raised. The 20-year values carry an extrapolation uncertainty that is under-stated at the high end (×1.11 stated vs ×1.34 from n = 0.37 FPGA data).

**Major issues**
1. C6: replace the "one transistor recovers vs both edges" explanation. Report that, in the Krishnan picture, the RO worst-edge ratio should equal the device ratio (≈0.3-0.5, ≈0.35 at 28 nm HKMG per Sutaria). State the 0.69 gap as unresolved, with partial static asymmetry and readout delay as candidates.
2. C10: re-source the exponent range. Include 0.36-0.37 FPGA data (Bernstein 2025, 2026), separate device-level 1/6 from long-term RO 0.21-0.25, quote Lu's caveat, and mention that n rises at lower stress voltage.
3. C9/C12: state the single-n and constant-σ assumptions of the 1.31/1.63 factors. Cite the opposing evidence (σ shrinking: Krishnan, Velamala, Sutaria, Mahapatra; n scatter: Velamala, Bernstein). Ideally add analysis A2.
4. C4: cite the independent support for "RO mean ≈ static" at 65 nm and 28 nm HKMG (Krishnan, Mahapatra, Diaz-Fortuny 2024) and the FinFET counter-evidence (Kerber, Chang). Restrict main:593 to 28 nm planar HKMG.

**Minor issues**
- C3 (main:486): the pulse-width mechanism applies to half-cycle paths; the gated-clock effect is skew. Add Lai 2014.
- C1: say that Sengupta's ratio is from simulation, and cite it as precedent for the worst-edge convention (main:270).
- C5: state explicitly that Coutet's duty stress is an open-loop driven chain (25 Hz square wave), which makes the open-loop mapping direct.
- C7: "switching F off" → "setting F = 1". Cite Wang 2015 for the transition-time mechanism if the 400-800 MHz F is kept.
- C8: give the 11-19% range for the horizon statement.
- C13: specify the RO readout delay in the prediction experiment.
- Sutaria TDMR 2015 (feedback = bias runaway) has no bearing on RO-to-path mapping. Not citing it is correct.

Recommendation: **minor revision**. Major issues 1-4 are wording and sourcing changes plus two short analytical sensitivity runs (A1, A2). None of them overturns the central result.
