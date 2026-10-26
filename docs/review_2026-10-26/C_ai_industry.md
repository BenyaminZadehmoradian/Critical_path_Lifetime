# C. AI/ML for the lifetime estimate, and industrial reliability data (review of 2026-10-26)

Scope: (1) would AI/ML make the FPGA critical-path lifetime / required-margin estimate genuinely
stronger, given that there is no board and no new silicon data; (2) what reliability data vendors,
standards bodies and field studies publish, and how the project can use it.

Read first: `docs/PUBLISHABILITY.md`, `docs/STUDY_PLAN_2026-10-24.md` (S2/S3/S5/S6 results),
`docs/OFFICIAL_METHOD_MAP.md`, `docs/LITERATURE_REVIEW_2026-10.md`, `params/*.yaml`.

**Search method and its limits.** Scite was unavailable (the MCP server returned "paid plan
required"). Consensus returned one result page before it was rate-limited. Most of the search ran on
Exa web search, the Crossref API and the OpenAlex API (for abstracts and open-access links).
Every DOI below was resolved on Crossref on 2026-10-26. Every vendor/standards URL was fetched on
the same day: by curl (HTTP 200 and file type checked) or, where the site blocks scripts
(jedec.org, docs.amd.com HTML), through the Exa page fetcher. Where only the abstract was read,
the entry says so. In those cases, accuracy and data-size figures are the abstract's own, and
"n.s." means not stated in the part read. No number in this file is estimated. Lines marked
**(our computation)** are arithmetic on sourced numbers, and the formula is given.

---

## 0. Summary

**ML verdict (short).**

1. The dominant uncertainty, the dynamic-stress weight (activity reduction 7-90 %), is an
   epistemic, model-form uncertainty. No data in this project could teach a model which weight
   is right, because there is no measured aged path. ML cannot reduce it. Fitting any learner to it
   would be circular.
2. The real gain is **statistical uncertainty quantification, not ML**. That means forward Monte
   Carlo / Latin-hypercube propagation of the sourced parameter ranges (kappa, r, n, Ea, amplitude
   band, time horizon), with Sobol sensitivity indices. The four weight models are kept as separate,
   named scenarios with an envelope, not averaged. All of this runs on the existing outputs of
   `analyze_aged.py` and needs no new Vivado run. It turns "a band" into "which input dominates the
   band, per design". This is the first thing a reliability reviewer would ask for.
3. A **Bayesian re-fit of published measurements** (Coutet/Sobas tables, Lanzieri's open raw RO
   data, the cross-lab 28 nm points) is the only route to a defensible interval on the drift
   amplitude. `PUBLISHABILITY.md` §4 says such an interval does not exist today. This is
   statistics, and it is only as good as the tabulated data.
4. ML is defensible here only as a **surrogate of our own deterministic pipeline**:
   (a) a cross-design predictor of the static margin and of the activity reduction from cheap
   netlist/SAIF features; (b) an interpretable classifier for the 0.30 ns LUT-arc class on the S1
   grid. The ground truth is Vivado + xsim output, not silicon, and the paper must say so.
   (a) needs at least 50 designs: 11 are far too few for anything beyond linear regression.
5. Do **not** headline "AI". Do not train anything to "predict lifetime". Do not extrapolate
   20 years with a data-driven time-series model: the best field ML (Lanzieri 2024) forecasts
   60 days ahead. Each of these is an easy reviewer attack.

**Top industrial sources.** Details are in Part 2.

| Source | What it gives the project |
|---|---|
| AMD WP517 v1.0 (2019) | "Extended grade ... 0 °C to 100 °C continuous operation over a **ten-year lifetime**". Excursion lifetime fractions: 1 % = 876 h, so lifetime = 87,600 h. This is the vendor's lifetime horizon, half of the project's 20 years. |
| AMD UG116 v10.21 (2026-09-23) | HTOL at Tj ≥ 125 °C, VDD max, 1000 h. 28 nm: 432 × XC7Z020, 1,002,204 equivalent device-hours, 0 fails, 12 FIT. 16 nm: 324 devices (180 × XCZU3EG), 1,112,470 h, 11 FIT. Ea 0.7 eV, 60 % CL, FIT at 55 °C. We reproduced 11.8 FIT. |
| AMD WP224 / WP256 | ~3 % fabric slow-down over life (static worst case, 90 nm). Static ≈ 10× dynamic ΔVth. "At least ten years" (WP224). "< 0.1 % wear-out ... after more than twenty years at maximum junction temperature" (WP256). |
| Altera 2025 Reliability Monitoring Report RR69 (2026-02-15) | Useful life 100,000 h, < 200 FIT at Tj 70 °C, "wear-out mechanisms are outside of the useful life". HTOL at 1.1-1.2 × Vcc, 125 °C. **Failure = not meeting data-sheet specifications** on the production test program. Cyclone V/Arria V 28 nm: 2,456,058 device-hours, 0 fails, 12.0 FIT. |
| Altera AN 950 (2026-02-03) | Stratix 10 / Agilex 7 lifetime basis: 100,000 h at Tj ≤ 100 °C (excursions 5,000 h at 100-105 °C), "minimum of 11.4 years". |
| Altera WP-01139 | End-of-life degradation (EM, NBTI, HCI) "captured and modeled in the delay databases". Guard bands are added to the timing models. |
| JEDEC JEP122H (Sep 2016) | NBTI power law. Eaa −0.01 to +0.15 eV, gate-voltage exponent 3-4, time exponent n 0.15-0.25. A DC lifetime is "a figure of merit". The AC/DC relation is "not established ... expected to be frequency independent, but duty cycle dependent". |
| AEC-Q100 Rev J (2023-08-11) | Example mission profile: 15 years, 12,000 h operating, average Tj 87 °C. Equivalent to 1,393 h HTOL at 125 °C (0.7 eV). Post-HTOL drift analysis "to confirm a proper selection of guard bands". |
| ZVEI Robustness Validation Handbook, 3rd ed. (2015) | Binned Tj mission profile (Table F1): 1000 h @ 48 °C, 1600 h @ 71 °C, 6500 h @ 108 °C, 890 h @ 150 °C. Vehicle profile (Table 5.1): 15 years, 12,000 h engine-on. |
| Lanzieri et al. 2024 (XFEL) + figshare data | The only large field data set (298 Virtex-6). Already used. Raw data are CC BY and could feed the Bayesian re-fit. |

**Documents the user must download (blocked here, paid, or registration):** see §2.9.

---

# Part 1: AI/ML for ageing estimation

## 1.1 What exists (2016-2026)

### A. ML surrogates of ageing-aware timing (ASIC; teacher = SPICE + physics-based ageing model)

| Paper (verified DOI) | Input data | What is learned | Accuracy (as reported) | Data size | Code |
|---|---|---|---|---|---|
| Klemme, Amrouch et al., "Machine Learning for On-the-Fly Reliability-Aware Cell Library Characterization", IEEE TCAS-I 68(6), 2021, 10.1109/TCSI.2021.3069664 | SPICE characterisation of cells under chosen ΔVth | cell-library tables (delay, power, constraints) as a function of ΔVth | R² > 99 % for most tables, ~95 % for timing constraints. STA path delay error < ±0.5 % | SPICE sample count n.s. in abstract | stated public: opensource.mlcad.org (abstract) |
| Klemme et al., "Efficient Learning Strategies for ML-Based Characterization of Aging-Aware Cell Libraries", TCAS-I 2022, 10.1109/TCSI.2022.3201431 | same | same, with active learning | up to 77 % less training data at the same target accuracy | — | n.s. |
| Klemme et al., "Scalable ML to Estimate the Impact of Aging on Circuits Under Workload Dependency", TCAS-I 2022, 10.1109/TCSI.2022.3147587 | workload (switching activity) + SPICE ageing | workload-specific ageing-aware cell libraries | R² 95.28 %. Guardband error < 0.1 % on average. **Guardband up to 30 % smaller than worst case** when the workload is considered. < 1 % error for unknown workloads | n.s. | n.s. |
| Genssler, Amrouch et al., "Modeling and Predicting Transistor Aging Under Workload Dependency Using ML", TCAS-I 2023, 10.1109/TCSI.2023.3289325 (arXiv 2207.04134) | full switching activity per transistor, physics-based (confidential) ageing model | per-transistor ΔVth including recovery | mean relative error 1.7 %, up to 20× speed-up. Trained on one circuit, applied to another | n.s. | n.s. |
| Alrahis, Knechtel, Klemme, Amrouch, Sinanoglu, "GNN4REL", IEEE TCAD 41(11) 2022, 10.1109/TCAD.2022.3197521 (arXiv 2208.02868) | gate-level netlist graph. Labels from STA with degradation-aware libraries (14 nm FinFET model calibrated to industrial measurements) | per-path delay degradation (ageing and process variation) | MAE down to 0.01 percentage points | 1000 timing paths per design (repo). EPFL, ITC-99, RISC-V | **yes**: github.com/lilasrahis/GNN4REL (netlist-to-graph, labels, PNA model) |
| Ye, Ren, ..., Ji, "Fast Aging-Aware Timing Analysis Framework With Temporal-Spatial GNN", IEEE TCAD 2024, 10.1109/TCAD.2023.3346298 | netlist graph + workload | aged path timing | not read (title and DOI only) | — | — |
| Bu et al., "Multi-View Graph Learning for Path-Level Aging-Aware Timing Prediction", Electronics 13(17) 3479, 2024, 10.3390/electronics13173479 (OA) | path timing features + workload (NBTI) | aged path delay | MAPE 3.96 % | n.s. | n.s. |
| Mohamed et al., "Graph Attention Networks to Identify the Impact of Transistor Degradation on Circuit Reliability", TCAS-I 2024, 10.1109/TCSI.2024.3397460 | transistor-level cell graphs | classification of "susceptible" transistors | n.s. in abstract | — | — |
| Karimi et al., "Prognosis of NBTI aging using a machine learning scheme", IEEE DFT 2016, 10.1109/DFT.2016.7684060 | operating conditions (workload, time, temperature) from simulation. Corner models for process calibration | non-linear regression of critical-path delay vs conditions | "accurately predict" (abstract). ISCAS'89 benchmarks | — | — |
| Vijayan et al., "Fine-Grained Aging-Induced Delay Prediction Based on the Monitoring of Run-Time Stress", IEEE TCAD 2018, 10.1109/TCAD.2016.2620903 | run-time stress monitors | path delay prediction | not read (title only) | — | — |
| Zhang et al., "ATAN: A hybrid GNN framework for accelerating aging-aware timing analysis", Microelectron. Reliab. 2026, 10.1016/j.microrel.2026.116319 | — | — | not read (Crossref record only, issue dated 2026-11) | — | — |

**Pattern.** Every paper in group A measures accuracy against its own teacher: the SPICE +
ageing model, or STA with ageing libraries. The ML is a *speed-up* and *IP-hiding* device
(the foundry can ship a model without its physics parameters). None improves the physics or adds
information. Their accuracy figures say how well the network copies the simulator, not how well
ageing is predicted. The one reusable *physical* message is Klemme 2022: workload-aware
guardbands are up to 30 % smaller than worst case. This agrees with our activity reduction and is
a good related-work citation for S2/S3.

### B. FPGA-specific ML

| Paper | Input data | What is learned | Accuracy | Data size | Code |
|---|---|---|---|---|---|
| Ghavami et al., "MAPLE: A ML based Aging-Aware FPGA Architecture Exploration Framework", FPL 2021, 10.1109/FPL53798.2021.00070 | transistor-level SPICE of FPGA blocks (LUT, DSP...) under ageing factors (22 nm PTM, per `LITERATURE_REVIEW` §1) | one DNN per block type: delay degradation vs ageing factors, inside VTR 8 | error < 0.7 %, 10⁴-10⁷× faster than SPICE | n.s. | n.s. (abstract) |
| Li, Huang, Wang, Wang, Luo, "Implementation of Aging Mechanism Analysis and Prediction for XILINX 7-Series FPGAs with a 28-nm Process", Sensors 22(12) 4439, 2022, 10.3390/s22124439 (OA) | **measured** RO frequencies, 24 7-series FPGAs, accelerated stress (DC0/DC1/AC), XADC temperature | four ML regressors (XGBoost best) on the drift-vs-time trend | "minimum prediction error rate 0.292 %" | 24 devices, accelerated to "10+ years" equivalent | n.s. |
| Lanzieri et al., "Studying the Degradation of Propagation Delay on FPGAs at the European XFEL", arXiv 2407.06643 (2024) | measured RO counts, die temperature, VCCINT, radiation dose. 298 Virtex-6 | regressors estimating RO frequency from history and environment | MAPE 3.02 %, R² 0.608 | 298 devices × 100 ROs × 100 repeats (shutdown) | data: figshare 10.6084/m9.figshare.29950100.v1 (CC BY) |
| Lanzieri et al., "Switching Frequency as FPGA Monitor: Studying Degradation and Ageing Prognosis at Large Scale", arXiv 2412.15720 (2024) | 8 ROs per device, every 2 h for 280 days, in operation | time-series forecasting (linear regression, theta, and others) | relative error ~0.002 % at a 60-day horizon, back-tested over 100 days. The median drift over 280 days was 0.064 % | ~2,380 ROs × 280 days | data on figshare (see bib `lanzieri2025data`) |
| Arvin et al., "Aging Prediction of ICs Using Ring Oscillators and ML", IEEE PAINE 2021, 10.1109/PAINE54418.2021.9707703 | RO frequencies on an FPGA | LSTM forecast. Prediction error used to flag a hardware trojan | n.s. | — | — |
| Recycled-FPGA detection: Alam et al., IEEE TVLSI 2019, 10.1109/TVLSI.2019.2933278. Ahmed et al., IEEE TCAD 2021, 10.1109/TCAD.2020.3023684. Isaka et al., JJAP 2022, 10.35848/1347-4065/ac5107. Hagihara et al., ACM TODAES 2026, 10.1145/3765907 | measured exhaustive LUT-path RO frequencies on commercial FPGAs (Spartan-3A/6 for Alam; 50 FPGAs for Ahmed; 25 for Isaka) | fresh vs aged classification (one-class SVM, k-means, GPR + autoencoder) | e.g. Ahmed: aged after 48 h accelerated ageing detected with no misclassification. Hagihara: 100 % with 3-10 % training data | 25-50 devices | n.s. |

**Pattern.** FPGA ML with *silicon* labels exists (Li 2022, Lanzieri, recycled-FPGA work). It
predicts **RO frequency** over horizons of days to months, or classifies fresh vs aged. None maps
to path slack, and none validates a multi-year extrapolation. Li 2022's "10+ years" is an
accelerated-test equivalent, not a validated forecast. This group is the closest prior art for a
"data-driven FPGA ageing" claim. It shows the limit: the data must exist, and our project has none
of its own.

### C. RUL / age estimation from on-chip sensors (teacher = SPICE ageing simulation)

| Paper | Input | Learned | Accuracy | Data | Code |
|---|---|---|---|---|---|
| Hernández Martínez et al., "Online RUL Prediction Using Support Vector Regression", IEEE TETC 10(3) 2022, 10.1109/TETC.2021.3106252 | RO frequency + temperature sensor. Cadence simulations, 22 nm, 0.7-0.9 V, 0-100 °C | SVR mapping (f, T, V) → remaining useful life | 90 % of cases within ±0.2 years (13-stage RO, 0.9 V) | simulated 20 years of ageing | n.s. |
| Alnuayri et al., "On-Chip Age Estimation Using ML", IEEE Access 2025, 10.1109/ACCESS.2025.3565913 (OA) | 13/51-stage RO f and discharge time, GF 22 nm ageing model, process variation | SVR age estimate | RMSE 0.091-0.667 (32-240 days) | simulated 12 years, 20-100 °C | n.s. |
| Narwariya et al., "Noninvasive Methodology for the Age Estimation of ICs Using GPR", IEEE TCAD 2025, 10.1109/TCAD.2024.3499893 | HSPICE 32 nm PTM RO, 0-100 °C, 0.80-1.05 V | Gaussian-process age estimate | 85-99 % "accuracy within a month", depending on sampling | simulated | n.s. |

**Pattern.** These are *inverse* problems: sensor reading → age. All are trained and tested on
simulation. They are relevant only if the project later adds an on-chip monitor, and then only
with silicon training data.

### D. Physics-informed ML and statistical UQ for degradation

| Paper | What it does | Relevance |
|---|---|---|
| Lee et al., "Physics-informed machine learning model for bias temperature instability", AIP Advances 11, 025111 (2021), 10.1063/5.0040100 (OA) | ANN + Gaussian-mixture capture/emission-energy map, with physical theory as prior. Predicts BTI ΔVth under stress/recovery | device-level BTI. Needs ΔVth(t) measurements on transistors, which do not exist for commercial FPGAs |
| Liu, Li, Zio, Kang, Jiang, "Model Uncertainty in Accelerated Degradation Testing Analysis", IEEE Trans. Reliab. 66(3) 2017, 10.1109/TR.2017.2696341 | **Bayesian model averaging** over degradation-model forms (Wiener, gamma, inverse Gaussian). "Degradation model uncertainty has significant effects on the p-quantile lifetime at the use conditions, especially for extreme quantiles" | the right *statistical* framework for our model-form spread (DC0/DC1, exp/pow forms; weight models), **if** data are available to weight the forms |
| Yu & Chang, "Applying Bayesian Model Averaging for Quantile Estimation in Accelerated Life Tests", IEEE Trans. Reliab. 2012, 10.1109/TR.2012.2182814 | BMA over lognormal/Weibull for CMOS IC accelerated-life data. Single-model ML and Bayes are "over-confident" for extreme quantiles | supports reporting model-form envelopes instead of one model |
| Ren et al., "An Online RUL Prediction Method With Adaptive Degradation Model Calibration", IEEE Sensors J. 2023, 10.1109/JSEN.2023.3322135 | Bayesian online updating of a degradation model from in-service data | needs in-service data (a monitor) |

### E. ML already inside the vendor tool

- AMD **WP532** v1.0 (2021-10-26), "ML-based Routing Congestion and Delay Estimation in Vivado
  ML Edition", https://docs.amd.com/v/u/en-US/wp532-mlcae-mlde. An XGBoost delay estimator for
  *yet-to-be-routed* nets: the share of driver-load pairs within 5 % error went from 67.90 % to
  98.15 % (Table 3, Versal). It was trained on "tens of millions of driver-to-load pairs" with an
  80/20 split. **Relevance:** it steers placement and routing. Our margins use post-route
  per-element delays, so the ML estimator does not enter our numbers directly. It does make the
  routing outcome, and with it ρ, tool-version dependent. This is a reason to keep the Vivado
  version (2025.2.1) pinned in every manifest, which the project already does.
- Martin, Grewal, Areibi, "A ML Approach to Predict Timing Delays During FPGA Placement",
  IPDPSW 2021, 10.1109/IPDPSW52791.2021.00026 (OA repository copy): net-delay prediction, > 94 %
  accuracy. Academic analogue of WP532.

## 1.2 What is uncertain in *this* project, and what kind of uncertainty it is

| Input | Current treatment | Kind | Learnable from our data? |
|---|---|---|---|
| dynamic-stress weight (WP224 0.1; Sobas 1/3; Naouss worst/mean) | four named models, margin band (S2) | **model-form, epistemic** | **no**: needs measured aged paths under known duty |
| κ (edge factor) 1.56 (1.0-2) | envelope | parameter, epistemic (one published figure) | no |
| r (routing/LUT) 0.47-0.67 | envelope | parameter, epistemic | no |
| ρ (net share) | measured by Vivado (runs 3-5) | tool output, deterministic | it is already our own data |
| amplitude A (cross-lab ×0.5-2.6), Ea (0.089 vs 0.17-0.21 eV), n (band) | sensitivity cases | parameter, partly aleatoric (device scatter), partly epistemic | only from published measurements (Bayesian re-fit, §1.4 E4) |
| SAIF static probability | xsim. S6 seed/length spread ≤ 0.09 pp | aleatoric (workload), small | already quantified |
| time horizon (10 y vendor vs 20 y used) | 20 y | specification choice | not a statistical quantity (see Part 2) |

The table shows why ML is the wrong tool for the headline uncertainty. ML learns a mapping from
labelled examples. For the weight model, κ and r, no label exists anywhere in the project. A learner
trained on our own model's output would reproduce the model, assumptions included. That is
circular, and a reviewer at Microelectronics Reliability / TDMR / ESREF will see it immediately.

**ML vs statistical UQ, as used in this report.**
- *Statistical UQ* propagates stated input distributions or ranges through a known model. Monte
  Carlo, Latin hypercube, Sobol indices and interval/envelope analysis need no training data, only
  justified ranges. All our ranges are already sourced.
- *Bayesian calibration* (statistics) infers parameter distributions from **measurements**, using
  the physics model as likelihood. It needs data, but works with few points.
- *ML* (regression/classification with flexible learners: GBM, NN, GNN, GP used as a black box)
  learns a mapping from many labelled examples. It is useful only when labels are plentiful and
  the mapping is expensive or unknown.

## 1.3 Where ML adds real value without silicon, and where it is a weakness

**Adds value (honestly framed):**

1. **Not needed as a surrogate for the ageing-parameter UQ.** The aged margin is computed by
   post-processing (`analyze_aged.py`) of fixed Vivado per-element delays and SAIF probabilities.
   Changing κ, r, n, Ea or the weight model needs **no Vivado re-run**. Each Monte Carlo sample is
   arithmetic on stored CSVs, so millions of samples are cheap and no surrogate is required. Saying
   this in the paper pre-empts "why no ML surrogate?".
2. **Cross-design generalisation (a real, modest contribution).** Which design features predict
   (i) the static-bound margin and (ii) the share removed by activity? S3 already shows a
   striking contrast: sha256 leaves the quasi-static band with 10 % activity, aes needs most of the
   time. A small, interpretable model (linear/GBM with SHAP, or plain partial-correlation analysis)
   over many designs would turn this into a rule a designer can use without running xsim. The
   label is our own pipeline's output (deterministic), so the claim is "predicts the method's
   answer", not "predicts silicon".
3. **Class discovery for the 0.30 ns LUT arc (S1).** The question is which physical property
   (LOCK_PINS, column, clock region, route end node, pin) selects the 0.30 ns class. With the
   ~800-LUT S1 grid, an interpretable classifier (decision tree / logistic regression, with
   cross-validated accuracy and permutation importance) is a clean way to find the rule. Plain
   contingency tables with Fisher exact tests may suffice, and should be tried first. The labels
   are Vivado's reported delays, so the result explains a tool behaviour, not ageing.
4. **Vectorless-activity correction (S7).** Vivado's vectorless static probability differs from
   the SAIF by a median of 0.03-0.06 and over-populates the quasi-static band. A regression from
   vectorless SP (plus net type and fan-out) to SAIF SP, trained on the simulated designs, could
   let a designer without a testbench approximate the activity-aware margin. Labels are xsim
   output (our own simulation), so this is defensible as a pipeline surrogate, and needs the same
   ≥ 50-design corpus as point 2.

**Weakness a reviewer will attack:**

- training any model to output "lifetime" or "margin" from the ageing parameters (circular);
- quoting ML accuracy (R², MAPE) as if it were ageing accuracy, when the teacher is our own model;
- a flexible learner (GNN, DNN) on 11 designs (overfitting; no held-out family);
- learned or averaged weights over the four dynamic-stress models (Bayesian model averaging needs
  a likelihood from data; with none, the weights are a hidden prior choice);
- a data-driven 20-year extrapolation: no FPGA ML paper validates beyond months (Lanzieri: 60 days);
- "AI" in the title. The contribution is the measured-model-to-slack mapping and its bounds.

## 1.4 Concrete experiments that would be defensible

| ID | Experiment | Data needed | Vivado runs | Validation | Output for the paper |
|---|---|---|---|---|---|
| **E1 (do first)** | Forward UQ + global sensitivity of the 20-y margin, per design and node | existing run-6/act6/mix outputs. Ranges from `params/path_mapping_factors.yaml`, IDEA_AUDIT (n band, Ea cases, amplitude ×0.5-2.6), S2 weight models | **0** | (i) Latin hypercube, 10⁴-10⁵ samples per weight model. Uniform on each sourced range; also log-uniform for the amplitude factor, reported as a prior sensitivity. (ii) Sobol first-order and total indices (Saltelli estimator) and convergence check by doubling N. (iii) Weight model as a discrete scenario: one distribution per model plus the envelope, **no averaging**. (iv) Report min/max envelope next to quantiles, so the result does not hinge on the uniform-prior choice | a "which input dominates" table per design/node. Expected to show weight-model dominance for sha256 and κ/amplitude dominance for the static bound, which the run must confirm |
| **E2** | Horizon and mission-profile scenarios (Part 2) | AEC-Q100 A7.1, ZVEI Table F1, WP517 10 y, AN 950 100,000 h | 0 | equivalent-time formula (§2.6) and its no-recovery assumption stated. Bins outside the model validity (> 115 °C) flagged | a margin per scenario (10 y / 100 °C; 20 y / 100 °C; AEC 12,000 h / 87 °C) |
| **E3** | Bayesian re-fit of the drift model on **published** data | Coutet thesis/MR 2023 per-condition drift tables (if the per-condition values are tabulated: check), Sobas Table 4.4 and MR 2026, Lanzieri figshare raw data, cross-lab 28 nm points (Li 2022, Slimani 2017, Gehrer 2015) with their stated conditions | 0 | hierarchical model: `log drift = log A + lab effect + γV − Ea/kT + n log t`, weakly informative priors, posterior predictive checks. Leave-one-lab-out prediction of each lab's points. Use tables only. If figures must be digitised, propagate a digitisation error and label it | a posterior predictive interval for the 20-y drift at 100 °C / 1.05 V. This is the first defensible interval and replaces the hand-made ×0.5-2.6 band. Statistics, not ML |
| **E4** | Cross-design predictor of margin and activity reduction | ≥ 50 designs (ideally 100) from public RTL (the secworks cores and other designs already in `vivado/local_run/designs/`, plus open benchmark corpora), each with a testbench producing a SAIF | per design: 2 parts × 3 workloads (idle / mixed / random), 1 seed (S6: seed spread ≤ 0.09 pp) → **≈ 300-600 implementations + xsim runs**. Wall time per unit is in `events.jsonl` (run-4 log units show `wall_s` from ~190 s to ~3,400 s). Budget from those, not from this report | (i) baselines first: linear regression on 2-3 features (quasi-static share of path nets, carry share, logic levels). (ii) GBM only if it beats the baseline on **leave-one-design-family-out** CV (crypto / CPU / DSP-like / misc). (iii) Split-conformal prediction intervals, with coverage checked on held-out families. (iv) Report SHAP or permutation importance. (v) Freeze the feature list before looking at test families | a designer-level rule ("designs with X % quasi-static path nets keep ≥ Y % of the static bound"), with a stated domain of validity |
| **E5** | 0.30 ns LUT-arc rule | S1 grid (~800 LUT6, lock / unlock alternating) plus ROUTE end nodes | 1 grid run per part (planned) | contingency tables + Fisher exact test, then a depth-limited decision tree. 5-fold CV accuracy and the tree rule reported. A rule is accepted only if it is confirmed on a second, independently placed grid | a mechanism statement (or a negative result) for the reviewer question on the 0.30 ns class |

E1-E3 strengthen the reliability claim directly and need no new runs. E4/E5 are optional
secondary contributions. None of them replaces the board experiment in `PUBLISHABILITY.md` §6.

---

# Part 2: Industrial reliability data

## 2.1 AMD / Xilinx

**UG116 Device Reliability Report, revision 10.21, 2026-09-23** (HTML, open):
https://docs.amd.com/r/en-US/ug116 . The PDF URL in `paper/references.bib`
(`www.amd.com/content/dam/xilinx/support/documents/user_guides/ug116.pdf`) now returns **HTTP 404**.
Update the bib entry to the docs.amd.com URL and revision 10.21.

- Failure Rate Summary (Table 1, rev 10.21): device hours at Tj = 125 °C and FIT per node:
  28 nm 1,002,204 h, 12 FIT; 16 nm 1,112,470 h, 11 FIT; 7 nm 1,019,927 h, 12 FIT. "FIT is
  calculated based on 0.7 eV ..., 60 % C.L. and Tj of 55 °C."
- HTOL page: "conducted under the conditions of Tj = 125 °C temperature, maximum VDD and either
  dynamic or static operation". Table 14 (28 nm): XC7Z020, 10 lots, 0 fails, 432 devices, 778,000
  actual h at Tj ≥ 125 °C, 1,002,204 equivalent h, 12 FIT. Table 16 (16 nm): XCZU3EG 4 lots, 180
  devices, 360,000 h (695,294 equivalent); XCZU9EG 3 lots, 144 devices; total 324 devices,
  1,112,470 h, 11 FIT. These family tables were served as rev 10.20. The rev-10.21 summary table
  has identical 28/16 nm totals.
- Product qualification (rev 10.21, Table 1): HTOL Tj ≥ 125 °C, VDD max, 1000 h, 3 lots × 77,
  acceptance 200 FIT (Phase I) / 50 FIT (Phase II).
- **(our computation)** Arrhenius AF(0.7 eV, 125 → 55 °C) = 77.6. χ²(60 %, 2 dof)/2 / (77.6 ×
  1,002,204 h) × 10⁹ = 11.8 FIT, which reproduces the stated 12 FIT. The FIT is therefore a
  zero-failure statistical bound with a generic Ea. It says nothing about parametric drift.
- The pages read do not state UG116's failure criterion (functional vs data-sheet timing).
  **Use:** an anchor that HTOL is 1000 h at 125 °C and VDD max, and a sanity check against our
  model at HTOL conditions (`RELATED_CODE_REVIEW` §2.4: 0.94-1.20 %, about a third of the 20-y
  margin). Do not use FIT for drift.

**WP517 v1.0 (2019-10-23), "Extending the Thermal Solution by Utilizing Excursion Temperatures"**
(PDF, open, verified): https://docs.amd.com/api/khub/documents/pUQpqfNo~RGjqjtCMDLTGg/content
- "Standard Extended grade devices can maintain 0 °C to 100 °C continuous operation over a
  ten-year lifetime. Similarly, Industrial grade ... –40 °C to 100 °C continuous operation over a
  ten-year lifetime." The excursion devices "still meet their full lifetime specification of ten
  years operation".
- Table 1: UltraScale+ (Virtex/Kintex/Zynq/RFSoC) -2LE excursion 100-110 °C for 1 % of lifetime
  (876 h). RFSoC -2LI 5 % (4,380 h). Versal -2E/-1I/-2I 3 % (2,628 h). Virtex US+ HBM 4.1 %
  (3,591 h). 876 h = 1 % implies a lifetime of 87,600 h = 10 years.
- **Use (important):** the vendor's lifetime basis for these families is **10 years continuous at
  Tj ≤ 100 °C**. The project's headline is a 20-year margin. Both horizons should be reported.
  **(our computation)** For t^n drift, margin(10 y) = margin(20 y) × 0.5^n = ×0.834 (28 nm,
  n = 0.262) and ×0.840 (16 nm, n = 0.251). The table lists UltraScale+ and Versal, not 7-series,
  so for Artix-7 the 10-year figure is an inference by family and must be labelled.

**WP224 v1.1 (2005-11-21)** (PDF, verified): https://docs.amd.com/api/khub/documents/P2rhD74kG7kgfYnEL0Ab1w/content
- "Typically, these conditions must allow for at least ten years of operation at the highest
  voltage and the highest temperature." "Static stress shifts the voltage threshold roughly ten
  times more than does dynamic stress." "The fabric speed decreases by about 3 % over the lifetime
  of the part under the worst case static condition. Speed binning margins were increased to
  guarantee specifications at end-of-life" (Virtex-4, 90 nm, simulation).

**WP256 v1.2 (2011)** (PDF, verified): https://docs.amd.com/api/khub/documents/DToZUTR83uueXjPfqVwYVg/content
- "designing the circuits to function within the range of threshold shifts that are expected to
  occur over 20 years of operation". "Xilinx technology is designed for a less than 0.1 % wear-out
  expectation per device after more than twenty years at maximum junction temperature."
- **Conflict to state in the paper:** WP224/WP517 say ten years, WP256 says twenty years. The
  public data sheets do not resolve it. Report both horizons (E2).

**DS925 (Zynq UltraScale+ data sheet), v1.23 (2023-02-28)**: Tj operating range E 0-100 °C,
I −40-100 °C, Q −40-125 °C, M −55-125 °C. Absolute maximum Tj 125 °C. **Use:** Q/M grades
reach 125 °C, which is outside both drift models' validity (Coutet 55-115 °C, Sobas 25-115 °C).
The paper should restrict its claims to E/I grades or flag extrapolation.

**WP532** (ML in Vivado): see §1.1 E.

## 2.2 Altera (formerly Intel PSG)

**2025 Reliability Monitoring Report, RR69, last updated 2026-02-15** (PDF, open, verified,
33 pages): https://docs.altera.com/api/khub/documents/4Qfw4WxouRJJWe6i7VMDLw/content
(landing page https://docs.altera.com/v/u/docs/763939/current). The bib entry `altera2025rel`
is correct.
- "long-term failure rate ... < 200 FIT at 70 °C use condition (Junction Temperature)". "Product
  needs to meet lifetime goal of 100,000 h of useful life". "The wear-out mechanisms are outside of
  the useful life of the product."
- Life test: Tj 125 °C at "a maximum of 1.1 or 1.2 Vcc". Dynamic life test "with a real clocked
  configuration" for Cyclone III/IV/V, Arria V/10, Stratix III-10, Agilex (static for Stratix II /
  Cyclone II). Cyclone V at 1.2 × Vcc (1.10 V nominal); Arria V at 1.15 × Vcc.
- "Each device is tested using production test equipment to data sheet specifications ... **A
  device is considered a failure if it does not pass data sheet specifications.**" Unlike UG116,
  this states that the HTOL criterion includes parametric (timing) specifications.
- FIT via JESD85, χ² at 60 % CL, Ea 0.7 eV (JEP122 formulas), equivalent hours at 70 °C. The lot
  tables give separate equivalent hours for "dielectric", "via voiding" and "interlayer"
  mechanisms. The mechanism/Ea table ("Table IV") is referenced in the text but is not printed in
  this edition (checked).
- Table V: Cyclone V/Arria V 28 nm LP 2,456,058 device-hours, 0 fails, 12.0 FIT. Stratix V 28 nm
  HP 975,326 h, 0 fails, 33.3 FIT. Stratix 10 14 nm 2,066,000 h, 16.9 FIT. Agilex 10 nm
  1,062,000 h, 1 fail, 72.2 FIT.
- **Use:** a second vendor anchor. A dynamic, clocked HTOL at 1.2 × Vcc that is checked against
  data-sheet timing passes. Like UG116, it is 1000 h and cannot cover a 10-20 year BTI drift by
  itself.

**AN 950 (2026-02-03), Temperature Excursions for Stratix 10 and Agilex 7 F/I-Series**:
https://docs.altera.com/r/docs/713583/current/an-950-temperature-excursions-for-stratix-10-and-agilextm-7-f-series/i-series-device-families/temperature-excursion-allowances-and-limitations
- Lifetime basis 100,000 h: up to 5,000 h at 100-105 °C (95,000 h at ≤ 100 °C) or 4,100 h at
  100-110 °C. "device lifetime still achieves a minimum of 11.4 years". **Use:** a second vendor
  horizon (~11.4 years / 100,000 h at Tj ≤ 100 °C), consistent with AMD's ten years.

**WP-01139 "Guaranteeing Silicon Performance with FPGA Timing Models"**: the Altera-hosted PDF is
open and verified (https://docs.altera.com/api/khub/documents/_2JC8Z_nUD0Nlca1Ih8SnA/content).
The Intel cdrdv2 URL returned HTTP 403 to a script.
- "aspects of the FPGAs degrade with time. This degradation causes the transistors ... to slow
  down due to end-of-life effects such as electromigration, negative bias temperature
  instability, and hot carrier injection. This type of variation is captured and modeled in the
  delay databases." "Guard bands are added to the preliminary models to account for ... on-die
  variation, electromigration, and end-of-life deterioration." No magnitude is given. The bib
  `intelwp01139` lacks a URL: add the Altera one.

## 2.3 Lattice, Microchip

- **Lattice**: quarterly "Lattice Products Reliability Report". The official answer-record page
  (https://www.latticesemi.com/en/Support/AnswerDatabase/1/5/4/1545) points to it. Only a Q1 2016
  copy was found, on a third-party site (doc 73-107566, no 28 nm FD-SOI Nexus data). A current
  report was not retrievable here. **Must be obtained by the user** (Lattice website, likely login).
- **Microchip (PolarFire, SmartFusion2, IGLOO2)**: the official page
  (https://www.microchip.com/en-us/products/fpgas-and-plds/reliability) says the report (HTOL,
  TC, HAST, NVCE, PCHTDR) is "available upon request under a non-disclosure agreement". Brochure
  figures (e.g. "PolarFire 3.5 W, 59.8 °C, 24.2 FIT") are marketing and not usable.
- Neither vendor publishes delay-drift or guardband numbers in the material found.

## 2.4 JEDEC

jedec.org blocks scripted access. The titles, revisions and prices below are from jedec.org
pages seen through the search index on 2026-10-26.

| Document | Latest seen | Access | What it gives | Use |
|---|---|---|---|---|
| **JEP122H** Failure Mechanisms and Models for Semiconductor Devices | Sep 2016 | PDF indexed at jedec.org/sites/default/files/docs/JEP122H.pdf (free download, registration likely required) | NBTI: `Δp = A0·exp(Eaa/kT)·VG^γ·t^n` or the exp(βVG) form. **Eaa −0.01 to +0.15 eV, γ 3-4, n 0.15-0.25** (measured ranges). "The estimated DC lifetime should be considered a figure of merit". "A general relation between DC and AC NBTI is not established yet. It is expected to be frequency independent, but duty cycle dependent". HCI: N 2-4, Eaa +0.1 to +0.4 eV | **Sanity check:** Coutet DC0 Ea 0.0887 eV is inside the range, and n = 0.262 is just above 0.25. Sobas Ea 0.275 eV is above 0.15 (FinFET/HKMG, outside the SiO₂-era data JEP122 summarises). The "duty cycle dependent, not established" statement supports treating the dynamic weight as model-form uncertainty |
| **JESD47N** Stress-Test-Driven Qualification of ICs | Aug 2026 | **paid** (US$92 non-member, per the JEDEC page) | baseline qualification test set. The HTOL conditions as applied by AMD are in UG116 (above) | cite only through UG116/AEC-Q100 unless purchased |
| JESD85 Methods for Calculating Failure Rates in FITs | n.s. | JEDEC (registration) | the χ² FIT method used by Altera/AMD | method reference only |
| JESD94B Application Specific Qualification Using Knowledge Based Test Methodology | Oct 2015, reaffirmed Jan 2021 | JEDEC (registration) | mission-profile-based qualification (referenced by AEC-Q100 Rev J §2.3) | mission-profile framing |
| JEP001-2A / JEP001-3B.01 Foundry Process Qualification Guidelines (device level / technology qualification vehicles) | Sep 2018 / Aug 2026 | JEDEC (registration or paid) | where transistor-level BTI/HCI qualification is specified | background; no FPGA numbers |
| JEP148C Reliability Qualification ... Based on Physics of Failure Risk and Opportunity Assessment | Nov 2025 | JEDEC | PoF risk assessment | background |
| JESD22-A108G Temperature, Bias, and Operating Life | Nov 2022 | JEDEC (registration) | the HTOL test method (cited by Altera and AEC-Q100) | background |

## 2.5 Automotive: AEC-Q100 and robustness validation

**AEC-Q100 Rev J, 2023-08-11** (PDF, open, verified):
http://aecouncil.com/Documents/AEC_Q100_Rev_J_Base_Document.pdf
- Grades by ambient: 0: −40 to +150 °C; 1: −40 to +125 °C; 2: −40 to +105 °C; 3: −40 to +85 °C.
  HTOL (B1, JESD22-A108): 77 parts × 3 lots, 0 fails, 1000 h at the grade Ta (150/125/105/85 °C).
  Tj may be used instead (with 0.7 eV or a justified Ea).
- HTOL note 5: "a drift analysis on the key performance and reliability related electrical
  parameters after HTOL should be performed to confirm a proper selection of guard bands to meet
  the data sheet specification" (refers to AEC-Q100-009). This is the automotive standard's own
  acknowledgement that parametric drift and guard bands are separate from pass/fail.
- Appendix 7, Table A7.1 (example, "for reference only"): tu = **12,000 h** average operating time
  over **15 years**, Tu = **87 °C** average junction temperature → HTOL tt = 1,393 h at 125 °C
  (Arrhenius, 0.7 eV; "actual values depend on failure mechanism and range from −0.2 to 1.4 eV").
  Thermal cycling: 54,750 cycles, ΔTu 76 °C. Humidity: 131,400 h on/off time, 74 % RH, 32 °C.
- References SAE J1879, SAE J1211 and the ZVEI handbook for mission-profile methods.

**ZVEI Handbook for Robustness Validation of Semiconductor Devices in Automotive Applications,
3rd ed., May 2015** (PDF, open, free reproduction with acknowledgement, verified):
https://www.zvei.org/fileadmin/user_upload/Presse_und_Medien/Publikationen/2015/mai/Handbook_for_Robustness_Validation_of_Semiconductor_Devices_in_Automotive_Applications__3rd_edition_/Robustness-Validation-Semiconductor-2015.pdf
- Table 5.1 (example OEM vehicle profile): 15 years (131,400 h), 600,000 km, engine-on 12,000 h,
  engine-off 3,000 h, non-operating 116,400 h, 50 k on/off cycles (> 300 k with start-stop).
- Appendix F, Table F1 (binned Tj mission profile): 1000 h @ 48 °C (10 %), 1600 h @ 71 °C (16 %),
  6500 h @ 108 °C (65 %), 890 h @ 150 °C (9 %). Example FM1 "transistor degradation (Vt-shift)"
  with a presumed Ea of 0.42 eV.
- Knowledge-matrix excerpt in the handbook (items numbered 75-77 and 93: HCI, NBTI, PBTI) lists
  them as Vth/ID/gm-shift mechanisms, with no numeric model parameters.

## 2.6 How to use the mission profiles (E2)

For a drift `d = A(T,V)·t^n` with no recovery, a piecewise-constant profile accumulates like an
equivalent time at a reference temperature:
`t_eq = Σ t_i · (A(T_i)/A(T_ref))^(1/n)`, with `A ∝ exp(−Ea/kT)`. Then
`d/d_ref = (t_eq/t_ref)^n`. Recovery (Slimani; Babaei) would make this conservative. Cook/Gaskin
report no recovery on 7-series (`LITERATURE_REVIEW` §2).

**(our computation)** Drift relative to the project's reference (20 years = 175,200 h continuous,
Tj 100 °C, same voltage), using `params/` DC0_exp fits (28 nm: n 0.2620, Ea 0.0887 eV; 16 nm:
n 0.251, Ea 0.275 eV):

| Profile | 28 nm drift ratio | 16 nm drift ratio | Validity note |
|---|---|---|---|
| WP517 horizon: 10 years continuous @ 100 °C | 0.834 | 0.840 | vendor lifetime basis (US+/Versal) |
| AEC-Q100 A7.1: 12,000 h @ 87 °C | 0.448 | 0.375 | 87 °C inside both models' range |
| ZVEI F1 without the 150 °C bin (9,100 h) | 0.459 | 0.524 | inside range |
| ZVEI F1 complete (9,990 h) | 0.496 | 0.774 | 150 °C bin outside validity (> 115 °C) and above Artix-7 operating Tj. The 16 nm value shows how a hot bin dominates when Ea is larger |

To first order the required margin scales with the drift amplitude (`PUBLISHABILITY` §3). For
example, the 28 nm static bound of 4.15-4.82 % (S2 table) would become roughly 1.9-2.2 % under
the AEC example profile. This must be recomputed in `analyze_aged.py`, not taken from this ratio.
Voltage is held at the reference value. Automotive Q-grade parts would need their own V and Tj.

## 2.7 Field and long-term data

| Source | Numbers | Access | Use |
|---|---|---|---|
| Lanzieri et al. 2024, arXiv 2407.06643 and 2412.15720. Data on figshare 10.6084/m9.figshare.29950100.v1 and .29949176.v1 | 298 Virtex-6 XC6VLX130T-2 (40 nm), in operation since 2017 (7 years) at the European XFEL. Shutdowns 6 months apart: median −0.0496 %, max ~0.25 %. Continuous: median 0.064 % over 280 days (8 RO per device, every 2 h). Operating devices slower than stored ones; radiation dose correlates with drift | open (CC BY) | already used (field consistency). Candidate input for E3 (time exponent with unknown t₀, device-to-device scatter) |
| Sobas & Marc, MR 179:116048 (2026), 10.1016/j.microrel.2026.116048 | 20,000 h, 9 Zynq US+ FPGAs × 567 RO. A 1000-h fit over-predicts long-term drift | paywalled (already read by the project) | already used. Key input for E3 (16 nm) |
| Lu & Jenkins, IRPS 2013 (IBM z196 field) | in `LITERATURE_REVIEW` §8 | — | already used |
| Kishita/Kobayashi IRPS 2023/2025 | lab, ultra-long-term t^n | — | already used |
| CERN / space / avionics FPGA **delay-drift** field data sets | none found in this search (searched 2026-10-26). The CERN/space FPGA literature found is about radiation effects | — | state "no public field delay-drift data beyond XFEL found". This is not proof of absence |

## 2.8 Reliability-prediction handbooks

- **FIDES Guide 2022 Edition A** (English since 2023-07-19): https://www.fides-reliability.org/en/node/612
  (download after registration, accounts validated manually). FIDES predicts **constant failure
  rates**. "The wear out period is also excluded from FIDES ... it is essential to check during
  system design that this is the case." **Use:** only its mission-profile construction guidance.
  It gives no drift or ageing numbers for FPGAs.
- IEC 61709, SN 29500, MIL-HDBK-217F: also constant-failure-rate frameworks. Not opened or
  verified here, and not usable for timing drift.
- SAE J1211 / J1879, ISO 26262-11 (semiconductor guidance, mission profiles): paid. Not opened.

## 2.9 Documents the user must download (blocked here, paid, NDA, or registration)

1. **UG116 rev 10.21 as PDF**: the old amd.com PDF URL is dead (404). The HTML is open, but take
   the PDF from the "Download PDF" link on docs.amd.com/r/en-US/ug116 for the archive (`sources/`).
2. **JEP122H** (jedec.org, free with registration): needed to quote §5.2/§5.3 ranges with page
   numbers.
3. **JESD47N** (Aug 2026, paid, US$92 non-member). Only if the paper cites JESD47 directly.
4. JESD85, JESD94B, JESD22-A108G, JEP001-2A (jedec.org, registration). Optional.
5. **Lattice** current Products Reliability Report (Lattice website/login).
6. **Microchip** FPGA and SoC Reliability Report (on request, NDA).
7. **FIDES Guide 2022 A** (registration, manual approval). Optional.
8. SAE J1211 / J1879, ISO 26262-11, IEC 61709 (paid). Optional.
9. Paywalled ML papers to read in full before citing beyond the abstract: Klemme TCSI 2021/2022
   ×2, Genssler TCSI 2023 (arXiv 2207.04134 is open), MAPLE FPL 2021, Ye TCAD 2024, Karimi
   DFT 2016, Vijayan TCAD 2018, Hernández Martínez TETC 2022, Narwariya TCAD 2025, Liu et al.
   TR 2017, Yu & Chang TR 2012, Zhang MR 2026 (ATAN). Open: GNN4REL (arXiv 2208.02868 + GitHub),
   Li Sensors 2022, Bu Electronics 2024, Lee AIP Advances 2021, Alnuayri IEEE Access 2025,
   Lanzieri arXiv ×2, Hagihara TODAES 2026, Martin IPDPSW 2021 (repository copy).

## 2.10 Edits suggested for the repository (not made: read-only review)

- `paper/references.bib`: `ug116` → URL https://docs.amd.com/r/en-US/ug116, revision 10.21
  (2026-09-23). The 28/16 nm numbers are unchanged. `intelwp01139` → add the Altera URL. Add
  `xilinxwp517` (ten-year lifetime), `alteraan950` (100,000 h, 11.4 y), `jep122h`, `aecq100j`,
  `zvei2015rv`.
- `docs/OFFICIAL_METHOD_MAP.md` §2, vendor anchors: add the WP517 ten-year horizon and the
  WP224/WP256 conflict (10 vs 20 years).
- Paper: report the margin at 10 years (vendor basis) next to 20 years. Add one mission-profile
  case (AEC-Q100 A7.1). Cite JEP122H's "duty cycle dependent, not established" for the
  dynamic-weight band. Cite Klemme 2022 (30 % workload guardband reduction, ASIC) as related
  evidence for S2/S3.
