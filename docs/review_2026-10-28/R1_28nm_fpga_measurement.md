# R1 – 28 nm FPGA ageing measurements: review of paper/main.tex (27 Oct 2026 revision)

Reviewer R1. Scope: the measured 28 nm (7-series) RO ageing data behind the paper. Sources read in full, line by line:
`sources/txt/coutet2020_thesis.txt` (all 7800 lines, including the Flash chapter, which does not bear on the paper),
`coutet2023_mr_28nm-bti-hci.txt`, `slimani2017_mr_artix7-ageing.txt`, `li2022_sensors_7series-aging.txt`,
`gehrer2015_reconfig_ro-puf-aging-zynq.txt`, `bernstein2017_mr_mtol-28nm.txt`, `sangani2023_irps_mobility-bti-ro-28nm.txt`,
`sangani2023_tdmr_ro-bti-28nm.txt`, `hesselbarth2018_host_ro-puf-28nm.txt`, `herkle2019_host_ro-puf-zynq.txt`,
`dogan2014_dft_recycled-fpga-aging.txt`, `zick2014_fpl_lut-burn-in.txt`, `cook2022_icfpt_cloning-ro-puf.txt`.
Also read: `paper/main.tex` (all 651 lines), `studies/S13_*` (REPORT and all CSV), `studies/S15_*/duty_factor.csv`,
`freq_factor_28nm.csv`, `studies/S16_*` (REPORT, ratios.csv, summary.csv), `studies/S18_*/inputs.csv`,
`params/element_model_v2.yaml`.

Figures that exist only as images were rendered from the PDFs and looked at (thesis PDF page = printed page + 20):
thesis Figs 99 (PDF p.162), 103 (p.165), 105 (p.167), 117 (p.184), 118 (p.186), Tables 26/27/29 (pp.183/185/192);
Slimani Figs 6–9 (PDF pp.4–5); Li Figs 5–6 (p.9); Gehrer Figs 5–7 (pp.4–5); Sangani IRPS Fig. 6 (p.4); Sangani TDMR
Figs 10–11 (pp.5–6); Bernstein Figs 8, 10 (pp.7–8). Independent digitisations were made with small scripts
(`/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/scripts/dig99.py`, `dig103.py`, `dig105.py`,
`dig118.py`, `model.py`); calibrations are given in Appendix A so the numbers can be redone.

---

## 1. Per-source facts relevant to this work

**Coutet 2020 thesis.** Artix-7 28 nm HKMG (`:4609-4611`); 45 DUTs in three benches: HOT V1 (5,038 h), HOT V2 (8,123 h),
COLD (11,650 h) per Tables 20–22 (`:4668-4698`; sum of DUT counts = 45), while text and figures show 12,000–16,000 h
(`:5314-5316`, `:6960`; Fig. 103 axis to 16,000 h). Vnom = 1 V, stress 1.0–1.5 V, Tj −30…115 °C (`:4663-4666`).
RO frequency ≈200 MHz, measurement noise ≤850 kHz = 0.42 % (`:4835-4837`). Every hour the RO is closed for measurement
(`:4774-4779`); MR 2023 gives 96 s per hour (`coutet2023:90`), i.e. "DC" stress contains ≈2.7 % oscillation.
Duty dependence reverses with voltage: "à haute tension plus le rapport cyclique ... est élevé, plus les dégradations sont
importantes. Inversement, à basse tension plus le rapport cyclique est faible, plus les dégradations sont importantes"
(`:5409-5412`); "Pour les basses tensions ... le signal de stress DC0 génère plus de dégradation que le signal DC1"
(`:6187-6194`). Per-edge delays are derived from frequency and measured output duty with Eq. 98, which assumes all stages
equal (`:5164-5173`); the author later calls the duty-cycle measurement imprecise ("l'imprécision du circuit de mesure du
rapport cyclique ... nous n'allons pas poursuivre avec cette méthode", `:5954-5956`; drift of that circuit at high
overvoltage `:5936-5940`, `:5219-5225`). Drift models Eq. 103, Tables 26 (DC1: A −0.06610, n 0.2645, Ea 0.1604 eV,
γ 4.804 V⁻¹) and 27 (DC0: −0.5915, 0.2620, 0.08870 eV, 1.231 V⁻¹) (`:6144-6151`, `:6208-6215`; values confirmed on the
rendered PDF p.185). DC0 data "sont encore proches de la marge de bruit" (`:6219-6220`); fit "pertinente sur la gamme
(de Tj = 55°C à 115°C)" (`:6172-6173`). Statistical model: lognormal over 432 ROs on 39 FPGAs, DC1-stressed buffer-type
ROs only, per-RO power-law extrapolation to 10 %, censored above 300,000 h or if R² < 0.95 (`:6317-6346`); σ = 0.8021,
γ_STAT 11.88 V⁻¹, Ea_STAT 0.81 eV (Table 29, `:6442-6451`). Path statement Eq. 105 assumes identical stages and equal
rise/fall (`:6276-6303`). HCI: Eq. 115, Table 31 (−2.7×10⁻⁴, n 0.46, Ea −0.019 eV, α 16 V), "plus la tendance des
dérives qu'un modèle utilisable tel quel" (`:6647-6649`), data <60 °C (`:6605`); max HCI drift <0.7 % after 16,000 h at
−30 °C, 1.5 V, 800 MHz (`:6005-6007`). Drift summation for combined mechanisms Eqs 118–119 (`:6834-6838`).
Figures (my digitisation, Appendix A): Fig. 99 at 12,000 h, 90 °C, 1.1 V: DC0 1.76 %, 50 % 1.62 %, 75 % 1.48 %, DC1 1.21 %
(S13: 1.80/1.70/1.53/1.19); Fig. 105, 115 °C, 1.10 V, 12,000 h: rise/fall DC0 3.05/9.68 ps, 25 % 5.97/7.29, 50 % 6.76/5.97,
DC1 7.82/1.99 ps (S13: 2.91/9.54, 5.56/7.15, 6.62/6.09, 7.68/1.84); the 75 % rise trace is almost entirely hidden under
the DC1 trace, only its upper edge is visible. Fig. 103, 1.5 V, 12,000 h, ratio to 25 Hz: 50 MHz 1.03–1.08 at all T;
400/800 MHz 0.85/0.61 (90 °C) and 0.65/0.48 (115 °C). **Fig. 118 (DC0 fit) shows the 1.0 V data below the 1.0 V model
line in all three panels**: my medians of the 1.0 V points divided by the model are 0.58–0.66 at 55 °C (1,000–8,000 h),
0.62–0.94 at 90 °C, 0.69–0.58 at 115 °C before, ≈0.65–0.78 after correcting a −11 % calibration offset found on the
visible model line at 115 °C (Appendix A).

**Coutet, Marc, Clément 2023 (MR 146).** Same campaign: XC7A15T, 45 FPGA, 192 ROs each, "up to 16 months (12,000 h)"
(`:31-34`, `:61-63`); oxide 2.9 nm, gate length 32 nm (`:63-64`); precision 0.4 % near 200 MHz (`:120-124`); stress 3504 s
+ 96 s measurement per hour (`:90`, `:140`). "near nominal operating voltage ... worst degradation was at 0 % of duty cycle
(DC0)" (`:307-309`). On recovery: "This can be a sign of recovery in 25 % to 75 % stress duty cycle, and of no recovery in
DC1 and DC0. However, in our test, even in DC stress, there are some AC stress during measurement phase, and thus some
recoveries ... we are not able to numerically model the recovery phenomenon" (`:302-312`). Table 4/5 identical to thesis;
Table 2: three FPGAs at Vnom at each of 55/90/115 °C (`:270`). Functional tests error-free after 12,000 h (`:273-276`).

**Slimani 2017 (MR 76-77).** 17 Artix-7 FPGAs on Basys3 (part number not printed; `:116-118`), 10 CUTs per test
(`:120-124`), plate temperatures 0/35/125 °C (`:125-128`); voltage not stated. Text: "1.8% of the degradation at 125 °C
versa 0.3% at 35 °C" (`:237-239`), called "an average degradation" in the conclusion (`:415-416`). Figures (rendered):
Fig. 9 DC0 power-law panels end at ≈−0.45 % (35 °C) and ≈−1.6 % (125 °C) at 312 h; Fig. 7 DC0 distribution peaks
≈0.5 % (35 °C) and ≈1.55 % (125 °C); DC0 > DC1 at all temperatures (`:227-232`); recovery after power-off: Fig. 8 at 125 °C
DC0 ≈1.65 % → ≈0.9 % after 192 h ("recap192"), other stresses ≈1.55 % → ≈0.75–0.8 %; "fast recovery within the first few
hours" (`:322-327`). Time exponent 0.25 (`:319-321`).

**Li 2022 (Sensors).** 24 "XILINX 7-series FPGAs (28 nm)", part not named (`:22`); stress 1.1 V (Table 1, `:239-247`),
which the paper itself calls the no-damage limit (`:231-233`); chamber 50–300 °C (`:364-367`); temperature-correction
coefficients λ, with λ = 0.0000 at 100 °C (`:315-334`). "After 1000 h ... 1.8% at a working temperature of 100 °C and
0.9% at ... 25 °C" (`:391-393`). Fig. 5 (rendered): at 1,000 h DC0 ≈1.75 % (100 °C) and ≈0.9 % (25 °C); DC1, DC0 and all
AC stresses lie within ≈0.1 % of each other; ≈0.6 % (25 °C) and ≈0.85 % (100 °C) already at the first point, 100 h.
The 25/100 °C ratio of 2 corresponds to Ea = 0.089 eV (computed: ln2 / (1/kT₂₉₈ − 1/kT₃₇₃)).

**Gehrer 2015 (ReConFig).** Four XC7Z020 (`:201`). Low V/T: elevated ambient only (nominal 1.0 V), Tj 85 °C (`:205-208`);
high V/T: 125 °C, 1.1 V (`:228-231`). Cycle: 6 h stress, then 1.0 V, 25 °C ambient, blank design, cool down, measure
(`:244-252`). "frequency under high V/T stress dropped to around 99% after 4 months, whereas the low V/T ... to 99.5%"
(`:285-286`, `:259-260`); Fig. 5 is the "median value over all tested ROs" (`:242-243`) over five stress types including
'no' stress and 300 MHz (`:171-172`, `:273-274`). ROs: NAND + 1/3/5 inverters in one CLB, >600 MHz (`:121-139`, `:260-262`).
The stress design is a different bitstream (LUT SRAM all 0/1 etc., `:206-210`) from the measured PUF. Fig. 5 (rendered):
end values 0.990–0.991 (high) and 0.9948–0.9955 (low); all curves start with value 1.000 at ≈day 7.

**Bernstein, Bensoussan, Bender 2017 (MR 68).** Zynq-7000 on Zybo, "HKMG ... HPL process ... optimized for 1.0 V"
(`:107-113`); ROs of 3–4001 inverters, continuously oscillating during stress (`:124-142`); 100–200 h tests (`:143`).
BTI decay ∝ t^¼ (`:342-344`) but FIT from a √t slope: α = Δf/(f₀√t), TTF = (10 %/α)², FIT = 10⁹(10α)² (Eqs 4–7,
`:261-276`). 28 nm: no HCI up to 1.6 V (`:66-67`, `:386-388`); BTI Ea 0.52 eV, γ 17.2 V⁻¹ on FIT (Table 1, `:433-437`;
Fig. 8a points at 1.0, 1.3, 1.4, 1.5, 1.6 V). Fig. 10 (rendered, read by pixel): 1.0 V, 100 °C → ≈300 FIT.

**Sangani et al. 2023 (IRPS) and (TDMR 23(3)).** Commercial 28 nm bulk planar CMOS, not an FPGA; nominal Vdd 0.9 V
(`tdmr:106`), stress 1.4–2.4 V = "1.5×–2× Vdd" (`tdmr:153`, `tdmr:276-277`), 25 °C, 60 ms–3,000 s (`tdmr:153-155`),
51-stage RO at ≈2 GHz (`tdmr:111-121`). Static vs dynamic RO stress: dynamic = oscillating, "each transistor is BTI
stressed for only half the time" (`tdmr:259-263`). Fig. 10 (rendered), 3,000 s: static 1.45/3.3/6.8/12.5 % and dynamic
1.6/3.9/7.8/14 % at 1.4/1.6/1.8/2.0 V. Time exponent β_acc 0.155 → 0.12 between 1.4 and 2.0 V (static), rising again
above 2 V (Fig. 11, `tdmr:280-287`). RO drift shows little device-to-device variability (`tdmr:437-445`).
NBTI-induced mobility degradation needed to reproduce RO data (`irps:347-350`).

**Hesselbarth 2018 (HOST).** 217 XC7A35T on Basys3, 6592 3-stage ROs, ≈456 MHz (`:52-56`, Table II); normalised
σ over FPGAs 4.75–4.89 %, over ROs 0.97–1.09 %, over repetitions 0.013 % (Table II, `:299-311`); 50 devices at 5–55 °C
ambient, non-monotonic f(T) (rises below 35 °C, plateau ≈45 °C, `:465-469`); μθ 17.3–29.1 kHz/°C (Table V).

**Herkle 2019 (HOST).** 20 XC7Z010-1CLG400C (Zybo), 3800 ROs, room temperature (`:227-229`); group-normalised within-die
pattern ±1.23 % (`:329-333`); Vivado estimated delays wrong for two slice groups: "We found no explanation for why the
routing algorithms of Vivado over-estimated these groups delay in such a large quantity" (`:280-286`). No ageing.

**Dogan 2014 (DFT).** Spartan-3E 90 nm, 3 h at 125 °C, 1.8 V (nominal 1.2 V): 1.12–1.49 % per FPGA, mean 1.283 %
(Table II, `:346-349`, `:414-415`); 0.257 % recovery after one idle week (`:131`); second ageing cycle 3.5× slower
(`:139-141`). Not 28 nm.

**Zick 2014 (FPL).** Kintex-7, "TSMC 28HPL high-K metal gate" (`:215-217`); LUT SRAM-driver transistors statically
biased by configuration contents; 922 h at 319/358/≈388 K (`:271-273`); bias-1 vs bias-0 paths differ by 0.1 ps after
280 h on ≈167 ps paths (`:289-294`, Fig. 5); delays "largely stabilized" after power-off (`:295-298`).

**Cook et al. 2022 (ICFPT).** Arty A7-35T Artix-7; VCCINT raised "from the nominal 0.95 V to 1.05 V" (`:394-403`);
short-circuit heating (Gaskin: ≥177 °C, 5.1 % after 36 days, `:216-220`); oscillating ROs at ≈500 MHz age 3.18–4.84 %,
disabled (static) ROs 5.00–7.92 %, shorted fabric 5.34–6.73 % over 19 days (`:433-437`); "no significant recovery"
in 5 days of workloads (`:465-466`). Ratio oscillating/static: 0.62 (mid-points), range 0.40–0.97 (computed).

---

## 2. Claim check (sentences of main.tex that use my sources)

| # | main.tex | Claim (quoted/abridged) | Source | Verdict | Fix |
|---|---|---|---|---|---|
| 1 | 132 | "HCI is measured to be two to three orders of magnitude smaller at ordinary operating conditions [coutet2020]" | Thesis gives HCI <0.7 % at −30 °C/1.5 V/800 MHz (`:6005-6007`) and "négligeable pour une utilisation usuelle" (`:6914-6915`); the ratio is the paper's own calculation (line 230). | imprecise | "HCI computed with Coutet's model is ≈10⁻³ of BTI (Sec. 2.3)". |
| 2 | 144 | "Coutet extracted the only 28 nm drift model with separate time, temperature and voltage acceleration, from 45 Artix-7 devices and up to 11,650 h" | 45 devices: correct (Tables 20–22; MR Table 2). Duration: MR says 12,000 h (`coutet2023:31`); tables say 5,038/8,123/11,650 h by bench; hot-condition data in Figs 99/105 reach ≈12,400 h. "only": Bernstein 2017 gives Ea and γ for 28 nm BTI (Table 1). | imprecise / wrong ("only") | "...the only 28 nm FPGA drift model with time, T and V acceleration fitted to drift amplitudes (Bernstein 2017 gives FIT-based Ea, γ)"; give the bench durations. |
| 3 | 144 | Slimani 17, Gehrer four Zynq for 120 days, Li 24 devices | `slimani:117-118`, `gehrer:201,241`, `li:22` | correct | – |
| 4 | 160–168, Tab. 1 | Eq. 103, Tables 26–27, pp.163–165, fitted range 55–115 °C, 1.0–1.5 V; "which Coutet extends to any path of the system (p. 168)" | Values confirmed (PDF p.185); range `:6172-6173`; p.168 (`:6300-6303`) assumes identical stages and equal rise/fall. | correct (add assumption) | Add "assuming identical stages and equal rise/fall times", which the edge model then relaxes. |
| 5 | 222 | κ = 1.53 (DC0), 1.61 (DC1) from Fig. 105 | Reproduced: 1.52 and 1.60 (Appendix A). But per-edge values rest on the duty-cycle counter that the author calls imprecise (`:5936-5940`, `:5954-5956`) and on Eq. 98's equal-stage averaging (`:5164-5173`). | correct value, unqualified | State reading uncertainty (±0.5 ps on 6–10 ps ⇒ κ ≈ 1.53 ± 0.15) and the author's caveat on the duty measurement. |
| 6 | 230 | HCI model Eq. 115, Table 31, "trend", fitted <60 °C, pp.176–177; Eqs 118–119 | `:6614-6649`, `:6605`, `:6834-6838` | correct | – |
| 7 | 239 | Figs 99/105: 9-stage buffer RO, 25 Hz, duty 0–100 %, 12,000 h; Fig. 103: 50 % duty 25 Hz–800 MHz | Annex B (`:7626-7706`), `:5378-5379`, `:5499-5503`; DC0/DC1 are 0 Hz. "DC" includes 96 s/h oscillation (`coutet2023:90,140`). | correct | Mention the 2.7 % oscillation in "static" stress. |
| 8 | 242 | "The mean drift barely depends on the duty. At 1.1 V and 90 °C, 50 % and 75 % drift 0.94 and 0.85 times the larger static drift; at 1.3–1.5 V 0.68–1.15" | Numbers reproduced (mine 0.92/0.84). But at the same point DC1 is 0.66 of DC0 and the duty-cycled ROs lie monotonically between them (Fig. 99; thesis `:5409-5412`). | imprecise | "At 1.1 V the duty-cycled RO mean lies between DC1 (0.66) and DC0, at 0.85–0.94 of DC0." |
| 9 | 243 | Fig. 105 mean ratios 1.02/1.02/0.98; worst-edge ratios 0.75/0.69/0.89; κ list | Reproduced within ±0.4 ps except 75 % rise, which is occluded by the DC1 trace (visible upper edge only ⇒ 8.48 ps is an upper estimate; ≥7.8 ps). | correct, 75 % point uncertain | D(0.75) = 1.23–1.36, not 1.363. |
| 10 | 244 | 50 MHz 1.03–1.08 × 25 Hz at all T; 800 MHz 0.60/0.48; −30 °C increase | Reproduced (1.04–1.08; 0.61/0.48). Fig. 103 is at 1.5 V only. | correct | – |
| 11 | 245 | "duty-cycled stress at 28 nm keeps 0.69–0.89 of the ageing" | Fig. 105 at 1.1 V/115 °C only. Cook ICFPT (same part family, Artix-7 35T): oscillating ROs at ≈500 MHz age 0.40–0.97 (mid 0.62) of static ROs (`cook:433-437`). | imprecise | Qualify "at ≤50 MHz toggle and 1.1 V"; cite Cook as high-frequency counterpoint. |
| 12 | 248 | "Coutet's own self-check supports the static fit ...: Fig. 99 static references at 12,000 h are 0.94–1.28 times the fitted model (S16)" | True for 1.1–1.5 V. Fig. 118 shows the 1.0 V DC0 data below the 1.0 V model line in all panels (my medians 0.58–0.78×; Appendix A). | imprecise (selective) | Add the 1.0 V points: own-data ratio is ≈0.6–1.28, lowest nearest nominal voltage. |
| 13 | 266, Fig. 3 | D(SP) = 1.534/1.150/1.064/1.363/1.235; 1.50 V alternative; F = 1.038/0.771/0.553 | Reproduced (Appendix A). Normaliser (DC0 mean) is consistent with g, which is DC0-dominated at 1.05 V (computed DC1/DC0 = 0.53). | correct | Note 75 % uncertainty (item 9). |
| 14 | 323 | "in the range where Coutet's Fig. 103 shows no frequency reduction" | Fig. 103 is 1.5 V only. | correct (add 1.5 V) | – |
| 15 | 383 | Slimani p.170 "1.8 % at 125 °C, 0.3 % at 35 °C, 312 h, voltage not stated, 1.0 V assumed" | Text values are called "average degradation" (`slimani:415-416`); DC0 curve in Fig. 9 ends at ≈1.6 % and ≈0.45 % at 312 h ⇒ ratios 2.36 and 1.39 instead of 2.62 and 0.93 (computed). | imprecise | Use Fig. 9 DC0 values; drop the text values. |
| 16 | 383 | Li p.8 "1.8 % and 0.9 % at 1.1 V, 1,000 h" | `li:391-393`; Fig. 5: these are the DC0 curves; all stresses within 0.1 %. Part not named; "working temperature" not defined as Tj. | correct | Add "part not named; most of the drift occurs before the first 100 h point". |
| 17 | 383 | Gehrer p.4 "(medians of all oscillators and stress types, 2,880 h)" | Correct, but measured at 25 °C after a cool-down every 6 h with a blank design (`gehrer:244-252`), i.e. with recovery; curves start at value 1.000 at ≈day 7 (Fig. 5). | imprecise | State the recovery bias; if the first week preceded the reference, a t^0.26 law hides 48 % of the drift (computed 1−(7/117)^0.262 = 0.52 remaining). |
| 18 | 386 | "Inside the fitted range the external data sets drift 0.54 (Gehrer) to 2.03 (Li) ... 0.54–2.62. ... scatter between laboratories ... larger than the misfit of the model to its own data" | Re-derived: 0.542, 2.029, 2.618 (model.py). With item 12, Coutet's own nominal-voltage data spread (0.6–1.28) is comparable to the lower external points. | partly wrong | Rephrase; see Sec. 4 item 1. |
| 19 | 430 (Tab. 7), 557 | "Amplitude factor s (log-uniform) 0.54–2.62"; "Report the band: the 28 nm amplitude factor 0.54–2.62" | Upper end is Slimani 125 °C: outside T range, voltage unknown, text value inconsistent with its own Fig. 9 (2.36). Lower end Gehrer: recovery-biased median over all stress types. Log-uniform between two extremes is an assumption, not sourced. | unsupported (as a distribution) | See Sec. 4 item 1. |
| 20 | 460 | "Coutet's lognormal time-to-10%-drift distribution (σ = 0.80 in ln t, Table 29) ... σ_ln a = nσ = 0.21; 90 % of devices ×1.31, 99 % ×1.63" | Arithmetic reproduced (1.309, 1.630). Population is 432 ROs on 39 FPGAs, DC1 stress only, extrapolated TTFs (`:6337-6346`). | imprecise | "90 % of ROs (DC1-stressed, extrapolated TTF)"; σ mixes within- and between-die spread. |
| 21 | 462 | "The 20-year margin extrapolates an 11,650 h fit by a factor of 15"; factors 0.77/0.87/1.11 | Factors reproduced (0.772/0.869/1.108). Duration: see item 2. | correct (duration imprecise) | – |
| 22 | 464 | "Slimani et al. observed 1.8 % recovering to 0.8 % in eight days at 125 °C (as quoted by Gaskin)" | Slimani Fig. 8: DC0 ≈1.65 → ≈0.9 %, others ≈1.55 → 0.75–0.8 % after 192 h, devices powered off (`slimani:322-327`). | imprecise | Cite Slimani Fig. 8 directly, say "powered off". |
| 23 | 464 | "Coutet observed recovery at 25–75 % duty and none under static stress [coutet2023], p. 5" | Source: "can be a sign of recovery ... However, even in DC stress, there are some AC stress ... and thus some recoveries ... not able to numerically model" (`coutet2023:302-312`). | wrong (overstated) | "Coutet interprets the position of the 50 % curve as a possible sign of recovery and notes that DC stress also includes recovery periods." |
| 24 | 464 | "Cook et al. found no recovery larger than 0.029 % over 30 days [cook2022]" | Bib key is the TRETS paper (not in my set). ICFPT (my set) reports "no significant recovery" over 5 days (`cook:465-466`). | not checkable here | – |
| 25 | 529 | Hesselbarth: "die-to-die σ of the device mean 3.6–3.7 % ... 95/5 % 1.12 ... within-die 0.9–1.2 % ... +0.3 % between 5 and 55 °C" | Within-die 0.97–1.09 % (Table II) consistent; source prints σ over FPGAs ≈4.8 % for 217 devices (per-RO, Table II), not 3.6–3.7 %; temperature: non-linear (`hess:465-469`); μθ 17–29 kHz/°C × 50 K / 456 MHz = 0.19–0.32 % (computed). | imprecise | Quote the source's 4.8 % alongside the recomputed device-mean value and say how it was derived. |
| 26 | 533 | Herkle/Ulm: "19 Zybo boards"; "Vivado places the systematic within-die variation correctly" | HOST paper: Mi = 20 chips (`herkle:227-229`). Herkle found Vivado over-estimates the delay of two slice groups (`herkle:280-286`). | imprecise | Reconcile 19/20 (dataset vs paper); add Herkle's group-level mismatch. |
| 27 | 568 | "the slower edge should degrade 1.53 (DC0) or 1.24 (DC1) times the RO mean of the matching stress state" | DC1 worst/DC1 mean = 7.68/4.76 = 1.61 (S13 weights.csv; mine 1.60). 1.235 is DC1 worst edge / **DC0** mean. | wrong | "1.61 (DC1)" or "1.24 times the DC0 RO mean". |
| 28 | 568, 571 | Predicted −0.70/−0.83/−1.00 % (DC0) and −0.36/−0.43/−0.52 % (DC1) at 500/1,000/2,000 h; 85 °C/1.0 V 1,000 h −0.70/−0.28 % | Reproduced (model.py). The 0.4 % noise (`coutet2023:122`) is comparable to the 500 h DC1 value. | correct | Require a resolution ≪0.1 %. |
| 29 | 578 | "Coutet's DC0 drifts near nominal voltage are close to the 0.42 % measurement noise (p. 165)" | p.165 says close to the noise (`:6219-6220`); 0.42 % is p.123 (`:4835-4837`). | correct (page) | pp.123, 165. |
| 30 | 579 | "28 nm duty table is one oscillator type at 115 °C and 1.10 V ... 12,000 h; frequency table 1.5 V only" | Correct. | correct | – |
| 31 | 580 | "Cells are stressed like their output net" (limitation) | Zick: SRAM-driver transistors are stressed by LUT contents, measurable after days (`zick:284-298`); Gehrer's stress uses SRAM contents (`gehrer:206-210`). | correct limitation | Add Zick/Gehrer as evidence that configuration bits are a further stress source. |

---

## 3. Special-focus findings

### (a) Coutet Figs 99, 103, 105 and the duty table

* **Digitisation.** I re-digitised the three original images with independent calibrations (Appendix A). Fig. 99:
  agreement with `fig99_duty.csv` within 0.08 percentage points at 12,000 h (e.g. 90 °C/1.1 V DC0 1.76 vs 1.80, 1.5 V DC1
  6.43 vs 6.45). Fig. 103: within 0.09 points at all 16 points. Fig. 105 at 1.10 V: within 0.4 ps except the 75 % rise,
  which is occluded by the later-drawn DC1 trace; S13's 8.48 ps is the visible upper edge and therefore an upper
  estimate. Hidden-series handling in S13 is honest (no interpolation).
* **Table.** `duty_factor.csv` (1.5338, 1.1495, 1.0643, 1.3633, 1.2347; 1.50 V row) equals S13 weights divided by the
  DC0 mean edge 6.22 ps; `element_model_v2.yaml` reads it from S13 as stated. Mine: 1.52, 1.15, 1.06, ≥1.23 (occluded),
  1.23. Reading uncertainty ±0.5 ps on 6–10 ps gives about ±0.1–0.15 on each D.
* **Cross-check Fig. 105 vs Fig. 99 (computed).** With Eq. 98 the RO period equals 20 × mean edge for N = 9, so
  Δf/f ≈ 20·Δτ_mean/P. Calibrating P on DC1 at 115 °C/1.1 V (4.76 ps ↔ 1.601 %) gives 2.14 % (50 %) and 2.05 % (75 %),
  against 2.22 % and 1.98 % read from Fig. 99: the two figures are mutually consistent at 1.1 V, and imply DC0 ≈2.09 %
  at 115 °C/1.1 V (hidden in Fig. 99).
* **Is "duty acts on the edge factor, not the mean" supported?** At 1.1 V/115 °C, yes: the mean edge at 25/50/75 % is
  0.98–1.02 of DC0 while the worst edge drops to 0.69–0.89 (Fig. 105). At 1.1 V/90 °C, only partly: the RO mean is
  monotone in duty between DC0 and DC1 (1.80/1.70/1.53/1.19 %), 15 % below DC0 at 75 % (Fig. 99; text `:5409-5412`).
  At 1.3 V the duty-cycled ROs drift *more* than either static stress (1.09–1.15×), at 1.5 V less (0.68–0.90×). So the
  statement holds as "duty changes the RO mean by at most ≈15 % at 1.1 V, while the edge asymmetry collapses". Two
  qualifications the paper does not state: (i) the per-edge split depends on the duty-cycle counter, which the author
  himself calls imprecise (`:5954-5956`); (ii) at 1.05 V the DC1/DC0 model ratio is 0.53 (computed) vs ≈0.66–0.77 at 1.1 V,
  so D(1) at nominal voltage is likely lower than the 1.10 V table; the 1.50 V "alternative" moves away from nominal,
  not towards it.
* **Independent support.** Sangani TDMR Fig. 10: dynamic (oscillating, 50 %) RO drift is 1.1–1.2× static at 3,000 s,
  i.e. RO-level AC stress does not reduce the mean (with HCI admixture). Li Fig. 5: DC0, DC1 and all AC stresses within
  0.1 %. Counter-evidence at high frequency: Cook ICFPT oscillating ROs (≈500 MHz) age 0.40–0.97 of static ones at
  ≥177 °C — consistent with Fig. 103's reduction at 400–800 MHz, irrelevant at the 5–30 Mt/s path rates.

### (b) Inter-dataset ratios (S16) and the S18 range

Re-derivation (Coutet DC0 model at each dataset's T, V, t; `model.py`): all S16 model values and ratios reproduced.
Comparability problems per point:

| Point | S16 ratio | My value from the source figure | Main non-comparabilities |
|---|---|---|---|
| Slimani 125 °C | 2.62 (in S18 as upper bound) | 2.36 (Fig. 9 DC0 ≈1.62 % at 312 h) | plate T > 115 °C, V not stated, text value is an "average", 10 CUT means, time 312 h ≪ fit window |
| Slimani 35 °C | 0.93 | 1.39 (Fig. 9 DC0 ≈0.45 %) | T < 55 °C |
| Li 100 °C | 2.03 | 1.97 (Fig. 5 DC0 ≈1.75 %) | part unknown, 1.1 V abs-max, temperature-corrected on-line measurement, ≈half of drift in first 100 h |
| Li 25 °C | 2.03 | same | T < 55 °C, "working temperature" undefined |
| Gehrer 85 °C | 0.54 (S18 lower bound) | 0.52 (Fig. 5) | median over all stress types incl. 'no' stress and 300 MHz; measured cold after cool-down (recovery); separate stress bitstream; 1-CLB ROs >600 MHz; possible 7-day reference offset |
| Gehrer 125 °C | 0.72 | 0.68 | T > 115 °C, same biases |
| Coutet own, 1.0 V (not in S16) | – | ≈0.6–0.8 (Fig. 118) | same lab/part/model; closest to the 1.05 V operating point; near noise |
| Bernstein 2017, 1.0 V/100 °C (not in S16) | – | 0.14 over the test window; 0.75 under its own √t extrapolation to 20 y | FIT-based, √t TTF convention, oscillating ROs, 100–200 h |

Bernstein numbers (computed): Fig. 10 read 297 FIT at 1.0 V/100 °C ⇒ α = √(FIT/10⁹)/10 = 5.45×10⁻⁵ h^-½ ⇒ 0.067 % at
150 h vs Coutet DC0 0.477 % (ratio 0.14), and 2.28 % at 20 y (√t) vs 3.04 % (ratio 0.75).

Conclusions on (b): the points are not comparable in stress mode (DC0 curve vs median of all stresses vs oscillating),
time (312 h–2,880 h vs a 20-year use; Li and Gehrer show most drift in the first days, i.e. a different n),
temperature (four of six outside 55–115 °C), voltage (one unknown, one at abs-max) and RO type (9-LUT chains vs
1-CLB ≥450 MHz ROs). The log-uniform 0.54–2.62 is therefore **not justified as a sourced distribution**: its upper end is
an out-of-range text value contradicted by the same paper's DC0 figure, its lower end is a recovery-biased median, and
the two datasets closest to the target (Coutet's own 1.0 V data, Bernstein's same-family Zynq-7000 data) both lie at or
below the lower end and are omitted. The 97 % Sobol share of the amplitude is a direct consequence of this choice.

### (c) What Bernstein 2017 and Sangani imply for the 28 nm amplitude and voltage law at nominal voltage

* Voltage law. Coutet's DC0 γ = 1.231 V⁻¹ makes 1.00 vs 1.05 V differ by 6 % (S18: V index <0.01). Other 28 nm data are
  much steeper: Bernstein γ_FIT = 17.2 V⁻¹ ⇒ drift-amplitude γ = 8.6 V⁻¹ under its own α ∝ √FIT, or 4.3 V⁻¹ if the
  observed t^¼ law is used (n·γ_FIT); Sangani static RO drift at 3,000 s gives γ = ln(3.3/1.45)/0.2 = 4.1 V⁻¹ (1.4–1.6 V),
  3.6 and 3.0 V⁻¹ at higher V (computed from TDMR Fig. 10), increasing towards lower V; Coutet's own data give a local
  γ ≈ 1.23 + ln(1.14/0.7)/0.1 ≈ 6 V⁻¹ between 1.0 V (Fig. 118, ≈0.7× model) and 1.1 V (Fig. 99, 1.14× model). All three
  point to γ ≈ 3–9 V⁻¹ near nominal, i.e. a 16–36 % change between 1.00 and 1.05 V instead of 6 %.
* Amplitude. Under a steeper law anchored at 1.1 V, the DC0 amplitude at 1.05 V is ≈0.8–0.9 of Coutet's model
  (interpolating 1.14 and ≈0.7 in log), and Bernstein's 1.0 V data imply a much smaller drift over its test window.
  None of these sources supports an amplitude factor above 1 at nominal voltage; the paper's band is centred at 1.19
  (geometric mean of 0.54 and 2.62).
* Time law. Sangani's β_acc = 0.12–0.155 (seconds–hour, overvoltage) and Bernstein's t^¼ differ from Coutet's 0.262;
  Sangani shows β depends on stress voltage, so n fitted at overvoltage is not guaranteed at nominal. The paper's
  n-range 1/6–0.30 covers this; it should cite these sources for it.
* Caveat: Sangani is not an FPGA process (0.9 V nominal bulk CMOS, 25 °C, ≤1 h); Bernstein's FIT method is internally
  inconsistent (t^¼ observed, √t used). They bound the law, they do not replace Coutet's amplitude.

---

## 4. Missing results the paper should use or answer

1. Coutet Fig. 118: 1.0 V DC0 data below the model (≈0.6–0.8×) — the nearest-to-nominal data of the reference set.
2. Bernstein 2017 (in the repository, not cited): 28 nm Zynq-7000 BTI Ea 0.52 eV, γ 17.2 V⁻¹ (FIT), "no HCI ... up to
   1.6 V", amplitude at 1.0 V far below Coutet's model over 100–200 h.
3. Sangani TDMR/IRPS: RO-level dynamic ≈ static drift (supports the edge-not-mean structure); voltage-dependent time
   exponent; γ ≈ 3–4 V⁻¹.
4. Cook ICFPT: high-frequency (≈500 MHz) oscillation reduces Artix-7 ageing to ≈0.6 of static at high T — the same-part
   counterpart of Fig. 103.
5. Coutet's own caveat on the per-edge (duty-cycle) measurement (`:5936-5940`, `:5954-5956`) and the 96 s/h AC content of
   "DC" stress.
6. Zick: LUT SRAM-driver transistors on the same 28HPL process are stressed by configuration bits at nominal operation
   (sub-ps after days) — an element-stress source the model ignores.
7. Slimani Fig. 8 and Dogan: substantial recovery when powered off (≈45 % in 8 days; 0.257 % in a week); Dogan's second
   cycle 3.5× slower — relevant to "no recovery is modelled" for intermittently powered systems.
8. Thesis duration inconsistency (Tables 20–22 vs 12,000–16,000 h in figures and MR): state which records the fit used.

---

## 5. Simulation/analysis needs

All items are analytic (Python on existing study data); none needs Vivado or xsim, and none needs a board.

1. **Redo S16/S18 amplitude term.** Add Coutet Fig. 118 1.0 V points (digitise all three panels with proper
   calibration), replace Slimani text values by Fig. 9 DC0 values, flag Gehrer's recovery/offset bias, add Bernstein as
   a bounded point; derive the distribution from in-range, stress-matched points (e.g. lognormal on own-data ratios with
   external points as a sensitivity case) instead of log-uniform between extremes. Changes: centre of the band moves
   down (likely below 1), the 1.9–7.9 % band and the 97 % share change; the "10 % margin covers P95" statement must be
   recomputed.
2. **Voltage-law sensitivity.** Sample γ_DC0 in [1.23, ≈6] V⁻¹ anchored at 1.1 V (or at the fit centre) and V in
   [1.00, 1.05]. Changes the V Sobol index from <0.01 to non-negligible and lowers the median at 1.00–1.05 V.
3. **Duty table uncertainty.** Add ±0.1–0.15 per D point, D(0.75) ∈ [1.23, 1.36], and a 1.05 V variant using the
   DC1/DC0 model ratio (0.53) for D(1). Expected effect small (S18 already gives the duty table 1 %); confirm.
4. **Text fixes only:** prediction box DC1 factor (1.24 → 1.61 or "of the DC0 mean"); recovery sentences (items 22–23);
   population factor "of ROs, DC1"; durations; Herkle 19/20 and Vivado group mismatch; Hesselbarth 4.8 %.
Nothing else is needed from my angle; the Vivado-side checks are outside my sources.

---

## 6. Referee verdict (28 nm measurement angle)

**Novelty.** Using Coutet's per-edge and duty data to put the activity dependence on the edge factor is new and an
improvement over the WP224 weight; the 28 nm amplitude comparison across laboratories is a useful idea.
**Correctness.** The digitisation (S13) is accurate and reproducible; model transcriptions and derived numbers (Table 2,
prediction, population factor, time-exponent factors) reproduce exactly. The weak point is the amplitude: the
inter-dataset ratios compare non-comparable quantities, the sampled range is bounded by questionable extremes, and the
two sources closest to the operating point (Coutet's own 1.0 V data, Bernstein) are omitted — both indicate a lower,
more voltage-sensitive amplitude at nominal.
**Significance.** The conclusion "duty acts on the edge factor; activity removes 4–30 % on 28 nm" is supported at
1.1 V and is robust to my re-reading. The quantitative band (1.9–7.9 %, P95 ≤ 9.8 %) and the attribution of 97 % of the
variance to inter-laboratory scatter are not yet supported.

Major issues: (M1) amplitude distribution 0.54–2.62 unsupported (Sec. 3b); (M2) omission of Coutet Fig. 118 1.0 V data
and of Bernstein/Sangani voltage laws, so the V term is likely under-weighted (Sec. 3c); (M3) recovery statements
misquote Coutet 2023 (item 23).
Minor issues: prediction-box DC1 factor (item 27); "only" 28 nm model (item 2); durations; per-edge measurement caveat;
75 % duty point occluded; population factor wording; Slimani recovery numbers; Hesselbarth/Herkle details.

---

## Appendix A – digitisation calibrations and computations

Images extracted with `pdfimages -png -f N -l N sources/coutet2020_thesis.pdf` (native 1038×723, 1012×732, 1045×729 px).
Colours were classified to the nearest legend colour (distance <90, chroma >45); value = median of series pixels within
±300 h.
* Fig. 99: gridlines detected at y = 108 + 29.0·d (90 °C row) and 387 + 29.06·d (115 °C row), d in %; x = x0 + t·67.75/4000
  with x0 = 122.25/347.5/573.0 px for the 1.1/1.3/1.5 V columns. Legend RGB: 0 (38,162,236), 0.25 (65,197,114),
  0.50 (240,80,80), 0.75 (245,214,71), 1.00 (177,160,226).
* Fig. 105: y = 311.5 − 3.771·ps (1.10 V) and 613.5 − 3.786·ps (1.50 V); x = 86.0 (rise) or 460.0 (fall) + 0.02825·t.
  Legend: 0 blue, 0.25 red, 0.50 yellow, 0.75 purple, 1.00 green (note: differs from Fig. 99).
* Fig. 103: per-row linear y fits on gridlines (−30 °C: 110 px = 0 %, 218.5 = −1.6 %; 55 °C: 281.5 = −1 %, 371.5 = −3 %;
  90 °C: 400 = −1 %, 513.5 = −6 %; 115 °C: 565 = −2.5 %, 659 = −7.5 %); x = 139 + t·(559.5/14000).
* Fig. 118 (log axes, PDF image 900×833): 239 px per decade, 1 % at y = 217 (upper panels) and 590 (115 °C panel);
  x = 161 (or 570.5 for 90 °C) + 138·log10(t/100 h). 1.0 V points: salmon (248,118,109). Model line pixels at 40–60 h
  within ±5 px of prediction (55, 90 °C); at 115 °C the visible model line at 8,000–10,000 h reads 0.89× the prediction,
  used as a correction.
* Bernstein Fig. 10 (rendered at 150 dpi): decades at y = 1099…1466 (40.8 px/decade, 1,000 FIT at 1180), 100 °C at
  x = 778; green (1.0 V) at y = 1201.5 ⇒ 297 FIT.
* Model values: ν = A·e^{γV}·e^{−Ea/kT}·t^n with Table 26/27 parameters, k = 8.617333×10⁻⁵ eV/K; g = ν/(1−ν).
  Reproduced Table 2 (e.g. 3.34 % at 100 °C/1.05 V/20 y), S16 model column, prediction box, population factors
  (exp(1.2816·0.262·0.8021) = 1.309; exp(2.3263·0.2102) = 1.630), Gehrer offset factor 1−(7/117)^0.262 = 0.52.
