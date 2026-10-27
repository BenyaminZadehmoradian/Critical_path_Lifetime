# R10 - Independent referee report

Paper: "Activity-Aware End-of-Life Timing Margins of FPGA Paths" (paper/main.tex, 651 lines; main.pdf).
Reviewer role: independent referee (journal standard of IEEE TDMR / IEEE TCAD / ACM TRETS).
Evidence rule followed: every statement below rests on a quote with file:line or on a command whose output is given.
Not read: docs/review_2026-10-27/ and the other reports in docs/review_2026-10-28/.


Sources read for this report (line ranges): paper/main.tex 1-651 (complete); main.pdf pp. 9-15 rendered (Figs. 1-5);
sources/txt/coutet2020_thesis.txt 4833-4837, 5375-5600, 6150-6228, 6262-6305; sobas2023_mr_16nm-static-dynamic-bti.txt
120-130, 255-370; ebrahimi2020_tcad_representative-critical-paths.txt 260-385, 740-800 plus PDF p. 12 rendered (Table V);
li2022_sensors_7series-aging.txt 225-245, 370-400; slimani2017_mr_artix7-ageing.txt 225-245; gehrer2015_reconfig_ro-puf-aging-zynq.txt
200-290; lorenz2010_iccad_gate-macro-cell-aging.txt 376-392, 468-476; krishnan2010_iedm_product-drift-nbti.txt 1-100, 250-262;
azizi2015_patent-us8977998_eol-pessimism-removal.txt 1-60, 395-450; amd-ug903 9170-9195; babaei2026 (grep only).
Study CSVs checked: S13 (fig105_edges, fig99_duty, weights), S14 (kappa, drift), S15 (aggregate, margins, summary, duty_factor),
S16 (ratios, summary), S17 (profiles), S18 (inputs, band_summary, sobol_summary, check_vs_s15), S21 (clock_ageing), RUN6 (results*).
Scratch scripts were run inline (python3 -c / heredoc); the commands are reproduced where a number is mine.

## 1. Summary of the claims

The paper computes an end-of-life (EOL) setup margin m = (WNS - WNS_aged)/P (Eq. 4, main.tex:259-262) for routed
Vivado designs on xc7a35t (28 nm) and xczu3eg (16 nm). Each element of the 100 worst reported paths is aged by
Delta d_e = D(SP_e) F(f_e) a_L d_e (x r for routing) (Eq. 3, main.tex:252-257), where a_L converts the RO-mean drift g of
Coutet's (28 nm) or Sobas's (16 nm) power-law model into a logic coefficient, D(SP) is a duty factor (worst edge at duty
SP over the static RO mean), digitised from Coutet Fig. 105 (28 nm) or evaluated from Sobas and Marc's 2023 recovery-fraction
model (16 nm). Headline numbers (abstract, main.tex:110-114): for 20 y at 100 C the activity-independent bound is 4.2 %
(28 nm, 1.05 V) and 2.1 % (16 nm, 0.876 V); measured activity lowers these to 3.5 % and 1.0 % (18 % and 58 % removed);
the 90 % band is 1.9-7.9 % and 0.8-1.5 %; the drift amplitude carries 97 % / 69 % of the variance and all Vivado-side
choices < 2 %; the path set is complete, there are no half-cycle paths, the clock tree changes skew by <= 1 % of the
slack loss and creates no hold violation; "the customary 10 % clock margin covers the 95th percentile of every 28 nm
condition studied"; a single-board test is proposed as a falsifiable prediction.

Every headline number I re-derived from the study CSVs matches what the paper prints (Table 4 from
S15/aggregate.csv; budget from S18/band_summary.csv and sobol_summary.csv; Table 3 from S17/profiles.csv; clock table
from S21/clock_ageing.csv; inter-dataset ratios from S16/ratios.csv; g = 3.34 % from my own evaluation of Eq. 1 with
Coutet Table 27 parameters: DC0 -3.229 %, DC1 -1.704 %, g = 3.337 % at 1.05 V/100 C/175,200 h). The issues below are
therefore not transcription errors; they concern what the numbers mean.

## 2. Novelty against the related work the paper cites

The closest prior work is stated fairly in main.tex:148, and I verified the descriptions against the sources:

- Ebrahimi and Navabi (TCAD 2020): RO-fitted BTI/HCI models on Artix-7 with duty cycles "ranging from 10% to 90%"
  (ebrahimi2020_tcad...txt:268), node-by-node ageing of post-route paths with duty, activity and temperature
  (txt:423-442, 505), and a six-month hardware measurement of critical paths with on-chip sensors ("we have used the same
  benchmarks on Xilinx 7 series FPGA family (Artix7) for a period of six months", txt:762-764). Table V (PDF p. 12,
  rendered; image only, absent from the .txt) lists measured path-delay increases of 0.18-0.27 ns after four and six
  months, model errors 1.41-2.92 %. The paper's quote "0.18-0.27 ns ... after four to six months" (main.tex:388) is
  correct. The paper's "310-350 K" (main.tex:148) I could only partly verify: the text names 318 K and 348 K
  (txt:357-358); the five-temperature statement is at txt:299-300 without values in the extraction. Verdict on the
  positioning: correct, with that temperature range to be checked against the PDF. What the paper adds over Ebrahimi is (i) a voltage term, (ii) the
  per-edge duty law instead of a device-level duty term, (iii) the uncertainty budget, (iv) the Vivado checks.
- Azizi et al. (US 8,977,998): "A probability of the timing arc may be obtained and an aging effect for the timing arc
  may be calculated ... based on the probability" (azizi...txt:49-51 abstract), applied to clock and data arcs, with a
  range of static probabilities (txt:280-303). The paper's characterisation "removes end-of-life pessimism per timing arc
  using simulated signal probabilities" (main.tex:148) is correct; "undisclosed derate" is fair.
- Lorenz et al. (ICCAD 2010) Sec. C: "a path can only become the critical path if the worst-case aged path delay Dage of
  this path is greater than the path delay of the fresh (not aged) critical path D0" (lorenz2010...txt:472-476). The
  paper's use (main.tex:475) is correct.
- Krishnan et al. (IEDM 2010): "clock gating and half-cycle paths ... result in a multiplier > 1" (krishnan...txt:41-43)
  and "~1 for conventional" paths (txt:258). Correct use (main.tex:148, 486).

Assessment. The individual ingredients - power-law RO drift models with T and V terms (Coutet, Sobas), node-level
activity-aware ageing of routed FPGA paths (Ebrahimi; Amouri; Khaleghi), per-arc signal-probability derating (Azizi),
path-set pruning (Lorenz) and the half-cycle caveat (Krishnan) - are all prior art. The genuinely new elements are
(a) putting the duty dependence on the edge asymmetry rather than on the amount of ageing, based on Coutet Fig. 105, and
(b) the explicit statement that the inter-laboratory scatter of the 28 nm amplitude dominates the answer. Both are
useful, but (a) rests on one figure of one thesis (8 ROs on 2 devices per condition: "Autres: 8 RO / 2 DUT",
coutet2020_thesis.txt:5400-5401) at 10 % over-voltage, and (b) is, as Section 3.8(a) below shows, largely a restatement of
the chosen amplitude prior. The contribution is incremental for TCAD/TRETS; it is closer in kind to a careful
application/methodology note than to a new method.

A test the paper does not run, and which bears directly on novelty: does the element-level machinery change the answer
relative to the naive method a designer would use - scale every element by the RO-mean drift g? From S15/margins.csv
(first implementation of each design, random workload), with the critical arrival approximated by P - WNS:

    naive = g (P - WNS)/P ; g = 3.337 % (28 nm), 1.149 % (16 nm)
    28 nm  aes 3.22 vs v2-activity 3.49 | picorv32 2.94 vs 3.69 | sha256 3.38 vs 3.46 | blake2s 3.38 vs 3.70 | chacha 3.40 vs 4.34 | sha512 3.46 vs 3.61
    16 nm  aes 0.88 vs 1.07 | picorv32 0.86 vs 0.84 | sha256 1.06 vs 0.79 | blake2s 1.02 vs 0.93 | chacha 1.01 vs 1.19 | sha512 1.02 vs 0.82
    (python heredoc over studies/S15_element_model_v2/margins.csv; columns period_ns, wns_ns, margin_v2_activity)

The naive answer is within -22 % to +34 % of model v2 on every design, i.e. far inside the factor-4.8 amplitude band the
paper itself reports. The paper must show this comparison and state plainly that, at the present state of the drift
data, the activity-aware element model refines the answer by less than the amplitude uncertainty. Only the static
bound (kappa applied everywhere) differs materially from the naive value (4.2 vs 3.2 % at 28 nm; 2.1 vs 0.9 % at 16 nm).

## 3. Soundness of the method

### 3.1 Element model (Eq. 3) and the 28 nm duty factor
The algebra of a_L = g/[1 - f_RO(1 - r)] is correct: it is the logic coefficient that reproduces the RO-mean drift g for an
RO with routing share f_RO when routing ages r times as much as logic. The concerns are about D(SP).

(a) Transfer of D across stress conditions. D is read at 1.10 V, 115 C, 12,000 h (Coutet Fig. 105, "Tous les RO
présentés sont à 115°C", coutet2020_thesis.txt:5572) and applied unchanged at 1.05 V, 100 C, 175,200 h. The
normalisation is to the static DC0 RO mean of that figure (S13/weights.csv: "fig105 mean edge ... 0.00, 6.22"), and
D(1) = 7.68/6.22 = 1.235 is the DC1 worst edge relative to the DC0 mean. Whether DC1/DC0 is invariant is testable with
the paper's own drift model: I evaluated Eq. 1 with Table 26/27 parameters and get DC1/DC0 = 1.293/1.893 = 0.68 at
1.10 V/115 C/12,000 h but 1.704/3.229 = 0.53 at 1.05 V/100 C/20 y (python one-liner, section 1). The D table is therefore
not condition-invariant even under the paper's own model; the direction here is conservative for D(1), but the paper
should state the assumption and scale D(SP) with the model ratio or bound the error.

(b) The shape of D depends strongly on voltage. At 1.50 V the same figure gives D = 0.96, 0.95, 1.26, 1.89, 2.34 at
SP 0-1 (S15/duty_factor.csv rows 28nm_1.50V_115C), i.e. an improving rise edge under DC0 ("rise -9.60 ps, fall 25.43 ps",
S13/weights.csv) and the opposite ordering of SP. Coutet himself says the low- and high-voltage behaviour differ
("à haute tension plus le rapport cyclique ... est élevé, plus les dégradations sont importantes. Inversement, à basse
tension plus le rapport cyclique est faible, plus les dégradations sont importantes", thesis:5409-5411). With two
voltages only, the claim that at 1.05 V "duty-cycled stress changes which edge ages, not how much" (main.tex:593) is an
extrapolation from the 1.10 V point; it should be worded as such.

(c) Statistical basis. Fig. 98/99 state "Autres: 8 RO / 2 DUT" per duty (thesis:5400-5401). The DC0 rise drift that sets
kappa = 1.53 is 2.91 ps with interquartile 2.44-3.17 ps and fall 9.54 ps (9.28-10.07) (S13/fig105_edges.csv, 12,000 h
rows). Propagating these reading ranges gives kappa roughly 1.45-1.62 (my arithmetic on the q1/q3 columns); the paper
should give D(SP) with an interval and carry it into the budget instead of the binary 1.10 V/1.50 V "table" input.

(d) The "bound" is not a bound once the alternative table is admitted. S15/summary.csv: wl_a35t sha256.constant has
v2 bound 4.91 % but v2 activity (alt) 5.00 %; for the 1.50 V table the largest D is 2.337 against 1.534, so the bound
for that table would be about 1.52 times larger. Either drop the 1.50 V table as physically irrelevant at 1.05 V (my
preference, with the argument from (b)) or compute the bound per table.

### 3.2 The 16 nm duty factor and edge factor
(a) The Sobas-Marc recovery fraction RF0 = 1/(1 + B0 [alpha/(1 - alpha)]^beta0) with "B0 = 0.9287, B1 = 1.2369,
beta0 = 0.0934 and beta1 = 0.0191" (sobas2023_mr...txt:297-299, 362-363) was fitted to duties "0.1, 0.25, 0.5, 0.75 and
0.9" (txt:128). With exponents of 0.09 and 0.02, RF is nearly a step at alpha -> 0: D falls from 2.658 at SP = 0 to
1.397 at SP = 0.05 (S15/duty_factor.csv, rows 16nm_model). The paper then treats SP <= 0.05 as static (main.tex:268).
The 58 % activity reduction at 16 nm therefore depends on (i) an empirical form extrapolated below the lowest measured
duty and (ii) an arbitrary 0.05 threshold, at which D jumps by a factor 1.9. A sensitivity of the 16 nm activity margin
to the threshold (0.001, 0.01, 0.05, 0.10) is required; it is analysis only (the SAIF data are in the runs).

(b) The 16 nm edge factor is ill-conditioned and grows with time. S14/kappa.csv: at 2,000 h DC0 the worst edge is
+1.372 ps, the other edge -0.444 ps, the mean 0.464 ps, kappa = 2.957; the same per-edge power laws extrapolated to
175,320 h give kappa = 4.159 (DC0) and 3.333 (DC1) ("extrapolated (not used)"). The budget samples kappa in 2.41-3.25
(S18/inputs.csv), i.e. at 2,000-4,000 h, while the margin is computed at 20 y. Either justify why the 2,000-4,000 h
ratio holds at 20 y, or extend the kappa range to 4.2; with D scaled by kappa (S18 method) this would raise the 16 nm
bound by up to 4.16/2.90 = 1.43 and the 16 nm band accordingly. Analysis only.

### 3.3 Duty-factor normalisation and "worst edge everywhere"
Applying the worst edge to every element is conservative for setup and is stated as such (main.tex:270, 581). Two
remarks. First, Coutet explains that the degraded transition is the one returning to the stressed state ("la transition
des étages du RO sera plus longue pour retourner dans leur état stressé", thesis:5580-5582); for quasi-static nets this
could tighten the bound and should at least be discussed. Second, and more important, "worst edge everywhere" is not
conservative for hold. At 16 nm the non-degrading edge speeds up (S14/kappa.csv other_edge -0.444 to -0.633 ps;
Sobas: "we observe a decrease of the propagation time (improvement)", sobas2023_mr...txt:149). The S21 hold result
("the aged hold slack increases in every case", main.tex:515) was obtained with data elements slowed by the v2 bound
(main.tex:491). A hold check must age the data path with the improving edge and the capture clock with the degrading
edge. Until that is done, "no aged hold violation occurs" is unsupported for 16 nm. Analysis only (S21 already has 100
hold paths per case with expanded clock paths).

### 3.4 The margin definition (Eq. 4)
m = (WNS - WNS_aged)/P is the loss of worst slack in units of the period. It is not "the clock-period increase that keeps
every reported path timed" (main.tex:262) unless WNS = 0; with positive fresh slack the needed increase is
max(0, -WNS_aged)/P. More importantly, normalising by P lets the unused fresh slack enter the result. The two-pass flow
(P = 10 - WNS of the first pass, main.tex:301) did not produce tight closure on 16 nm: WNS/P is 0.230 (aes), 0.248
(picorv32), 0.081 (sha256), 0.11-0.12 (blake2s, chacha, sha512) (S15/margins.csv). Normalised by the fresh critical
arrival P - WNS, the 16 nm bound is 2.64-3.06 % instead of 2.01-2.78 %, and the 28 nm bound 4.38-4.95 % instead of
4.13-5.10 % (heredoc over margins.csv: 100*bound*P/(P-WNS)). Most of the between-design spread of the 16 nm bound
(2.03 vs 2.78) is slack, not ageing. Report the margin relative to the fresh critical delay, or re-implement the 16 nm
designs at a period with near-zero WNS (needs new Vivado runs).

### 3.5 What the "medians over 79/81 conditions" weight
The 79 (28 nm) and 81 (16 nm) conditions are dominated by replicates of three designs: five simulation lengths, five
seeds, functional vs timing simulation, mixed profiles and keep-alive variants of aes, picorv32 and sha256
(S15/summary.csv: e.g. aes appears as activity, wl_a35t aes.random, tim_a35t aes.func, simlen aes.len50-800, mix aes.random,
seed0-4, all with identical v2 bound 4.23). Only 9 implementations per node exist (my count of distinct
(design, period, WNS) in margins.csv). Taking one value per design (six designs, random workload, first implementation):

    bound   28 nm: 4.23 4.23 4.91 4.86 5.04 5.10 -> median 4.88 (paper: 4.23)
            16 nm: 2.14 2.03 2.78 2.66 2.68 2.72 -> median 2.67 (paper: 2.14)
    v2 act. 28 nm: median 3.65 (paper 3.53); 16 nm: median 0.885 (paper 1.00)
    share removed 16 nm: median 62 % (paper 58.5 %); 28 nm: 21 % (paper 17.5 %)

The headline bound medians are those of aes/picorv32 because those designs were re-run most often. Report per-design
values (a 6 x 3 table, design x workload) and summarise across designs, not across replicates. Analysis only.

### 3.6 Out-of-context implementation and implementation variability
All margins come from OOC runs with the clock on a port; S10 found the clock path is "one estimated 'net (fo=N, unset)'"
(S10/REPORT.md). The in-context check (S21) covers two designs. More relevant: the S10 re-implementations of the same
designs and the same random workload (runs 20261025T225130Z_activity_clock_a35t / 20261025T232843Z_activity_clock_zu3eg,
S15/margins.csv) changed the 16 nm v2-activity margin of aes from 1.07 % to 0.61 % and of picorv32 from 0.84 % to 1.33 %
(sha256 0.79 % both). That is -43 % / +59 % from implementation alone, larger than any workload effect the paper reports
at 16 nm except idle. This contradicts "every other input, including all Vivado-side choices, less than 2 %"
(main.tex:112) and the carry-over argument of main.tex:541 ("these comparisons, made with model v1, carry over to v2"):
the C1 implementation study was made with model v1, which has no activity dependence of the kind v2 has at 16 nm.
Required: repeat the C1 directive/seed sweep for model v2 activity on 16 nm (needs new Vivado and xsim runs, because the
SAIF must come from each routed netlist), or at least re-analyse the existing C1 checkpoints if SAIFs exist.

### 3.7 Output-net stress
A LUT is aged with the SP of its output net (main.tex:580). Its pass-transistor tree is driven by its inputs; Cook and
Goeders measured "34-50 %" differences depending on the stressed input (cited at main.tex:580). The bound is unaffected,
but the activity case is, and at 16 nm it carries the 58 %. Required sensitivity: for each LUT use min and max of D over
its input nets and output net. Needs only Vivado queries on the existing routed checkpoints (get_pins/get_nets of each
path cell) plus the existing SAIF; no new implementation.

### 3.8 Monte Carlo inputs and distributions
(a) The 28 nm band is the amplitude prior. With s log-uniform on [0.542, 2.618] (S18/inputs.csv), the 5/50/95 %
quantiles of s are 0.586, 1.191, 2.420. Multiplying by the central margin 3.526 % and by the median horizon factor
(15/20)^0.262 = 0.927 gives 1.92, 3.90, 7.91 % - the paper's 1.9 / 3.87 / 7.95 % (S18/band_summary.csv) to the second
digit (python one-liner). The Sobol index of 0.97 is then a consequence of a factor-4.8 range on one input against
ranges of a few per cent on the others; it is not a finding about the physics. The paper should say so and present the
band as "central value x amplitude range", which is simpler and more honest than a Monte Carlo.

(b) The amplitude range itself. Only two external points are inside the fitted range: Li et al. 2.03 (100 C, 1.1 V,
1,000 h) and Gehrer et al. 0.54 (85 C, 1.0 V, 2,880 h) (S16/ratios.csv, in_model_range = yes). The upper end 2.62 is
Slimani at 125 C (above the 115 C fit limit) with "voltage not stated (nominal 1.0 V assumed)" and a plate temperature
(S16/ratios.csv, Slimani row). Gehrer's value is a median "over all tested ROs" (gehrer...txt:242-243, caption of Fig. 5)
measured after "Apply normal conditions of 1.0V and 25 °C ambient ... Wait for the device to cool down" (txt:248-250),
i.e. after partial recovery, and the 85 C is an ambient chamber temperature (txt:205-207, 254). Li's 1.8 % is stated in
the subsection on the influence of stress frequency, covering "Dynamic stresses (50 Mhz, 100 Mhz, and 300 Mhz) and static
stresses (DC0 and DC1)" (li2022...txt:387-393), without saying which stress gave 1.8 %. Both ends of the in-range interval
are therefore biased in known directions (Gehrer low, Li possibly high with HCI). The paper uses 0.54-2.03 in the
prediction (main.tex:568) but 0.54-2.62 in the budget (main.tex:430); pick one and justify it.

(c) The prior is not centred on the model: its median 1.19 makes the MC median 3.9 % rather than the central 3.53 %.
The paper reports both without explaining the 10 % difference.

(d) The 16 nm amplitude range (0.88-1.49) is the spread of the same authors' refits of one campaign (S18/inputs.csv:
"ESREF 2025 HT long / thesis to HT short / thesis"), not an inter-laboratory spread. Comparing the 16 nm band (0.8-1.5 %)
with the 28 nm band (1.9-7.9 %) as if both were uncertainties of the same kind is misleading; the 16 nm band is
conditional on Sobas's devices and protocol being representative. Babaei et al. (cited, main.tex:144) report
"degradation rate reached 1.47% within just two weeks" on UltraScale+ (babaei2026...txt:27) under hotspot stress; the
paper should explain why no external 16 nm point is used.

(e) Temperature is fixed at 100 C (S18/REPORT.md:80), population spread is excluded, the duty-table "input" mixes two
discrete tables linearly ("an interpolation of a discrete choice", S18/REPORT.md:78-79), and all inputs are independent
although f_RO and r are both derived from the same Sobas data (S14). None of this changes the band much given (a), but
it should be listed.

(f) Population. The 1.31/1.63 factors (main.tex:460) follow correctly from sigma_ln a = n sigma = 0.262 x 0.80 = 0.21
(exp(1.2816 x 0.21) = 1.31, exp(2.326 x 0.21) = 1.63). But they are kept outside the budget, and then the conclusion
"the customary 10 % clock margin covers the 95th percentile of every 28 nm condition studied" (main.tex:114, 595)
ignores them: the largest P95 is 9.776 % (S18/band_summary.csv); times 1.31 it is 12.8 %, times 1.63 15.9 %. The sentence
holds only for the mean device and must be qualified or removed. The "customary 10 %" also needs a source; Coutet uses
10 % as a failure criterion on RO frequency drift, "Les concepteurs prennent habituellement une marge de 10%"
(thesis:6270-6271), which is a design-margin statement without a reference.

### 3.9 HCI, frequency factor, recovery
I reproduced the HCI order-of-magnitude check: with A_H = -2.7e-4, n_H = 0.46, E_a,H = -0.019 eV, alpha_H = 16 V at 70 C,
1.0 V, 1e8 toggles/s for 10 y, nu_HCI = 2.2e-3 % against BTI DC0 1.99 %, ratio 0.11 % (main.tex:230: "0.11 %"). Correct.
The frequency factor is measured at 1.5 V only (main.tex:579) and its removal changes the median by 0.13 points
(S15/aggregate.csv 3.526 vs 3.396); fine. The recovery paragraph is adequate.

## 4. Does the evidence support each headline number?

| Claim (main.tex line) | CSV check | Verdict |
|---|---|---|
| Bound 4.2 % (28 nm), 2.1 % (16 nm) (110-112) | S15/aggregate.csv v2_bound median 4.229 / 2.138 | Numbers correct, but replicate-weighted; per design 4.88 / 2.67 (Sec. 3.5); 16 nm includes 8-25 % unused slack (Sec. 3.4) |
| Activity 3.5 % / 1.0 %, removing 18 % / 58 % (112) | aggregate.csv 3.526 / 0.996; 17.5 / 58.5 % | Correct as computed; per design 3.65 / 0.885 %, 21 / 62 %; 16 nm value depends on the SP <= 0.05 threshold and on implementation (-43 % / +59 %, Sec. 3.6) - not robust as stated |
| v1 WP224 removed 33-90 % (112) | aggregate.csv v1_wp224 vs v1_static: 1 - 1.169/4.146 = 72 % median; RUN6/results_2.csv removed_share 0.718, 0.334, 0.90 | Correct for the three run-6 designs |
| 90 % band 1.9-7.9 % / 0.8-1.5 % (112) | S18/band_summary.csv 1.9 / 7.946; 0.802 / 1.462 | Correct, but analytically the amplitude prior (Sec. 3.8a); 16 nm band is not an inter-lab band (3.8d) |
| Largest P95 9.8 % / 4.1 % (112) | band_summary.csv 9.776 / 4.063 | Correct (mean device only) |
| Amplitude 97 % / 69 %, kappa 22 %, horizon 2-8 % (112) | sobol_summary.csv median_ST 0.972, 0.687, 0.221, 0.017/0.076 | Correct; trivially implied by the ranges |
| "every other input, including all Vivado-side choices, less than 2 %" (112) | sobol_summary.csv f_RO, r <= 0.003 median | Supported only for f_RO, r and the pin correction; placement/routing variability is not an input and is large at 16 nm (Sec. 3.6) - unsupported as worded |
| Inter-dataset 0.54-2.03 (in range), 0.54-2.62 (110) | S16/summary.csv 0.542-2.029; 0.542-2.618 | Correct; only two in-range external points, both biased (3.8b) |
| Duty: mean 0.85-0.94, worst edge 1.53 -> 1.04 (110) | S13/weights.csv 0.943, 0.848; 1.533, 1.042 | Correct |
| Aged worst slack moves <= 0.62 ps with 10 paths/endpoint (114, 479) | S19b/REPORT.md:32, 43 | Correct |
| Skew change <= 1 % of slack loss; no aged hold violation (114, 515) | S21/clock_ageing.csv, e.g. aes bufg a35t setup skew -2.51 ps vs slack loss 381 ps | Setup claim correct; hold claim unsupported at 16 nm because the improving edge was not applied to the data path (Sec. 3.3) |
| 10 y: 0.83; AEC 12,000 h at 87 C: 0.44 (114) | S17/profiles.csv 0.8293, 0.4403 | Correct |
| "10 % covers the 95th percentile of every 28 nm condition" (114, 595) | 9.776 < 10, but x1.31 = 12.8 | Holds for the mean device only; contradicts Sec. 7.4's own population factor |
| HCI 0.11 % of BTI (230) | my evaluation: 2.2e-3 % / 1.99 % | Correct |
| Prediction box: "slower edge should degrade 1.53 (DC0) or 1.24 (DC1) times the RO mean of the matching stress state" (568) | S13/weights.csv: DC1 worst/mean = 7.68/4.76 = 1.613; 1.235 is DC1 worst over the DC0 mean | Wrong: either "1.61 times the DC1 mean" or "1.24 times the DC0 mean" |
| Prediction numbers -0.70/-0.83/-1.00 % DC0, -0.36/-0.43/-0.52 % DC1; -0.70/-0.28 % at 85 C/1.0 V (568-571) | my evaluation of Eq. 1: 1,000 h DC0 -0.834, DC1 -0.435; 85 C/1.0 V DC0 -0.699, DC1 -0.277 | Correct |
| "Coutet's DC0 drifts near nominal voltage are close to the 0.42 % measurement noise (p. 165)" (578) | 0.42 % is stated at thesis:4835-4837 ("une précision relative de 0,42% sur les mesures de dérives"); p. 165 says "la plupart des mesures sont encore proches de la marge de bruit de mesure" (thesis:6219-6220) | Imprecise citation: give both locations |

Two further points on evidence:

- The DC0 model that sets g at 28 nm is the one its author describes as mostly in the noise: "Les dérives mesurées sont
  ici beaucoup plus faibles que pour le cas d'un stress DC1, ainsi la plupart des mesures sont encore proches de la marge
  de bruit de mesure" and "La différence entre les deux facteurs d'accélération est perceptible à basse tension (là où
  l'on est encore dans le bruit de mesure)" (thesis:6218-6223). At 1.05 V the envelope is DC0 (3.23 % vs 1.70 %). The
  alternative power-law voltage form of Table 27 gives 3.16 % instead of 3.23 % at 1.05 V/100 C/20 y (my evaluation;
  ratio 0.979), so the form does not matter; the noise does, and it is what the amplitude factor is meant to carry. The
  paper's limitation (main.tex:578) says this; the abstract should too.
- There is no validation of the path-level output against any measured path. The only published path-level hardware data
  on Artix-7 (Ebrahimi Table V: 0.18-0.27 ns after 4-6 months) are discussed as an "unresolved tension" (main.tex:388).
  That is honest, but it means the model is validated only at the RO level, where it is fitted. A referee for TDMR would
  ask for at least the following analysis: assume Ebrahimi's stress conditions were near those stated for their model fit
  ("T = 348 K ... and T = 318 K", ebrahimi2020...txt:357-358; no voltage term in their Eq. 5, txt:381) and compute what amplitude factor s their 0.18-0.27 ns implies for their path lengths; if
  the path lengths are unknown, say which range of path delays would make Table V consistent with s <= 2.6.

## 5. Presentation

- Form. The manuscript is a 28-page single-column technical report with a title page, table of contents, coloured
  boxes, "Source:" lines under every float and repository paths in the text (main.tex:82-104, 58, 136). None of this fits
  an IEEE/ACM journal template. Internal process language must go: "Seven independent reviews of the sources and of the
  code (docs/review_2026-10-27/) found ..." (main.tex:136), "(review R4)" (main.tex:146), "third revision, after the study
  programme S13-S21" (main.tex:100), "Corrections against the Earlier Version" (Appendix B, main.tex:630-641). A journal
  reader has not seen the earlier version; the v1-vs-v2 comparison (Table 4 rows 1-2, Fig. 2) belongs, if anywhere, in one
  paragraph as "a naive vendor weight would give ...".
- Length and what to cut. Target 12-14 two-column pages. Cut or move to supplementary material: Sec. 9.1 field data
  (Virtex-6, "a weak check ... it says nothing about 28 nm amplitudes", main.tex:524); Sec. 9.2-9.3 fresh spread and
  Vivado-vs-silicon per site (not used by any result); Sec. 10.1-10.2 implementation settings and guard bands (made with
  model v1, main.tex:541, 546); Fig. 3 (rho composition, superseded by element-wise Eq. 3 as the caption itself says,
  main.tex:292); the HCI paragraph can be two sentences; Appendix A and B.
- Structure. Merge Sec. 3 (parameters) and Sec. 4 (model) into one "Method" section with one notation table
  (g, a_L, kappa, D, F, f_RO, r, s). Notation clash: D denotes the duty factor in Eq. 3 and the data-path delay in the
  Lorenz bound (main.tex:475). Rename one.
- Missing items:
  1. A validation figure: model vs measurement at the level where the model is used. At minimum RO-level (Coutet Fig. 99
     self-check is in S16; plot it) and the Ebrahimi path-level comparison of Sec. 4.
  2. A comparison with the naive method (uniform g, and uniform kappa g) on the same designs (Sec. 2 of this report).
  3. Error bars: Table 4 and Fig. 2 give medians and ranges over replicates; give per-design values with the
     amplitude band and the D(SP) reading interval as error bars.
  4. A per-design table (6 designs x {bound, random, constant, idle} x 2 nodes) replacing the replicate-weighted medians.
  5. A figure of the SP histogram of path nets on 16 nm with the 0.05 threshold marked, since the 16 nm result depends
     on where that mass lies.
- Wording. "The Vivado side is checked rather than assumed" and "every Vivado-side quantity ... moves the margin by
  less than 1 % of its variance" (main.tex:114, 595) overstate what was tested (Sec. 3.6). "Falsifiable prediction"
  (Sec. 11) is fine, but the falsification interval -0.45 to -1.69 % at 1,000 h is close to Coutet's counter resolution
  of 0.42 % (thesis:4835-4837); specify the required measurement resolution and number of ROs/devices.

## 6. Venue

The physics content (duty acting on edge asymmetry; inter-laboratory amplitude scatter) is second-hand: it is a
re-analysis of digitised figures from two theses. The EDA content is a post-route annotation of Vivado path reports with
an empirical derate. IEEE TCAD would judge the method incremental relative to Ebrahimi and Navabi (TCAD 2020) and Azizi
et al. IEEE TDMR is the best fit: its readership values careful use of measured BTI data and uncertainty statements, and
the paper's honest negative result (the 0.1 vendor weight is unsupported; the amplitude dominates) is of practical
value there. ACM TRETS would fit a shortened version focused on the designer workflow (Sec. 10.3) if the Vivado checks
are made robust (Sec. 3.6). A conference paper (FPL, ICFPT, IRPS poster) would also be appropriate for the current amount
of new evidence.

## 7. Recommendation

**Major revision** (for IEEE TDMR). The numbers are traceable and correctly transcribed, the limitations are largely
admitted, and the main qualitative conclusion - at 28 nm activity buys little, and the drift amplitude dominates - is
supported. But several headline numbers are presented with more precision and generality than the evidence carries:
the bound and activity medians are replicate-weighted, the 16 nm margin includes unused slack and rests on a near-step
recovery law below its fitted duty range, the "Vivado-side < 2 %" claim is contradicted by the project's own
re-implementations, the hold conclusion is not conservative at 16 nm, the 10 % statement ignores the population
factor, and the Monte Carlo band is the amplitude prior restated. None of these needs hardware to fix.

### Required changes

1. Report margins per design (6 designs x workloads x nodes) and summarise across designs, not across replicate
   conditions; restate the abstract medians (bound 4.88/2.67 %, activity 3.65/0.89 %, removed 21/62 % on the current
   data). - analysis only
2. Normalise the margin by the fresh critical arrival (P - WNS, or the data-path delay of the worst path), or re-implement
   the 16 nm designs at a period giving WNS close to 0, and correct the sentence of main.tex:262 on what Eq. 4 means. -
   analysis only (normalisation) / needs new Vivado runs (tight 16 nm closure)
3. Add the naive-method comparison (uniform g and uniform kappa g) to Table 4 and discuss that the activity-aware result
   differs from the naive one by less than the amplitude band. - analysis only
4. 16 nm duty law: show the sensitivity of the 16 nm activity margin to the static threshold (SP <= 0.001, 0.01, 0.05,
   0.10) and state that the Sobas-Marc RF form is fitted at duties 0.1-0.9 only. - analysis only
5. 16 nm edge factor: justify applying kappa measured at 2,000-4,000 h at 20 y, or extend the budget range to the
   extrapolated 3.3-4.2 (S14/kappa.csv) and report the effect on bound and band. - analysis only
6. Hold check with the correct corner: data path aged with the improving edge (16 nm) or zero ageing (28 nm, 1.10 V
   table has no improving edge), capture clock with the degrading edge; restate the hold conclusion. - analysis only
   (S21 reports exist)
7. Implementation variability under model v2: quantify the spread of the activity-aware margin over placer/router
   directives or seeds for at least AES, picorv32 and SHA-256 on both parts, with a SAIF from each routed netlist;
   remove "every Vivado-side choice < 2 %" unless supported. - needs new Vivado and xsim runs
8. LUT stress: sensitivity of the activity margin to using the input-net SPs (min/max over the LUT inputs and output)
   instead of the output net. - needs Vivado queries on existing routed checkpoints (no re-implementation) plus existing
   SAIF
9. Monte Carlo: state that the band equals central value x amplitude-prior quantiles x horizon factor (my check:
   1.92/3.90/7.91 % vs printed 1.9/3.87/7.95 %); choose and justify one amplitude range (0.54-2.03 in range or 0.54-2.62
   overall) and use it consistently in Sec. 7, Sec. 10.3 and Sec. 11; discuss the known biases of the Gehrer (recovery
   after cool-down, ambient temperature, median of all stresses) and Li (stress type not stated in the 1.8 % sentence)
   points; explain the MC median 3.9 % vs central 3.53 %. - analysis only
10. Separate inter-laboratory from within-campaign uncertainty: label the 16 nm band as conditional on one campaign and
    say why Babaei et al. or other UltraScale+ data are not used. - analysis only
11. Duty table: give D(SP) with an interval from the digitisation quartiles; state that it is transferred from 1.10 V,
    115 C, 12,000 h and quantify the transfer with the model's DC1/DC0 ratio (0.68 at the figure's condition vs 0.53
    at the operating condition); drop the 1.50 V table or compute the bound per table (currently an "activity" value
    exceeds the "bound": sha256.constant 5.00 vs 4.91). - analysis only
12. Qualify "the customary 10 % clock margin covers the 95th percentile of every 28 nm condition" with the population
    factor (9.78 % x 1.31 = 12.8 %), and give a source for "customary". - analysis only
13. Fix the prediction box: DC1 worst edge is 1.61 times the DC1 RO mean (or 1.24 times the DC0 mean); give the edge
    ratio interval numerically; specify the measurement resolution needed. - analysis only
14. Validation: add a figure comparing the model with Coutet's own Fig. 99 points (S16 self-check) and a quantitative
    discussion of Ebrahimi Table V (what amplitude or what path lengths would reconcile it). - analysis only
    (a path-level hardware validation would need hardware; recommended, not required for TDMR)
15. Recast as a journal article: remove repository paths, review references, version history and Appendix B; cut
    Secs. 9 and 10.1-10.2 to supplementary material; one notation table; rename the Lorenz D. - analysis only
16. Minor: cite thesis p. of the 0.42 % resolution correctly (thesis:4835-4837) as well as p. 165; verify "310-350 K" for
    Ebrahimi against the PDF; state that the in-context runs on zu3eg used a non-dedicated IBUF-BUFG route in the main
    clock table caption, not only in the text. - analysis only
