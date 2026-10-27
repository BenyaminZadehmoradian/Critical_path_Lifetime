# R9: Audit of code and numbers in paper/main.tex

Reviewer R9, 2026-10-27/28. My angle is narrower than the other reviewers'. I did not review the literature. I checked three things:

- every number in `paper/main.tex` against the study CSVs, `params/` and `src/fpga_aging`;
- that the code implements Eqs. (1)-(5) as the paper writes them;
- that the results can be reproduced.

I did not read `docs/review_2026-10-27/`.

**How I worked.** All re-runs were done in a scratch copy of the repository, `<scratch>/r9/repo`, where `<scratch>` = `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad`. Nothing in the repository was written except this file. The Vivado run directories that S15 used are in `<scratch>/s15/runs`, the same files that `studies/S15_element_model_v2/study.json` lists. The registry and the plan are in `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/`. My own independent code is in `<scratch>/r9/`:

- `g.py`: drift and prediction numbers;
- `margin.py`: Eqs. (4)-(5) for one condition, written without importing any project code;
- `bound.py`: the same with every D and F at their maximum;
- `band.py`: my own Monte Carlo of the S18 band.

---

## 1. The audited material (per file: what it does and what I found)

**`src/fpga_aging/models.py`, `params.py`, `path.py`, `constants.py`**

- `BTIDrift.drift_percent` = A·e^{γV}·e^{−Ea/(k_B T)}·t^n, with t in h and T in K. This is paper Eq. (1).
- `relative_delay_increase` = −ν/(1+ν), with ν = drift/100. This is paper Eq. (2).
- `bti_envelope_drift` takes the most negative of DC0 and DC1. This is the "envelope".
- k_B = 8.617333262e-5 eV/K. `HOURS_PER_YEAR` = 8760.
- No unit errors. The parameters agree with paper Table 1 and with the yaml files:
  - `params/coutet2020_artix7_28nm.yaml` lines 51-54 and 67-70;
  - `params/sobas2023_zynqusp_16nm.yaml` lines 215-226.

**`params/element_model_v2.yaml`**

- `f28.g_delay` = 0.0334. My recomputation gives 0.033372, so the stored value is rounded 0.08 % high.
- `f16.g_delay` = 0.011491. It comes from S14, which uses 8,766 h per year (`scripts/s14_usp_parameters.py:29`). The paper and S17/S18 use 8,760 h (Table 2 note). The effect on g is 0.02 %, which is negligible, but the year length is inconsistent.
- The 16 nm duty-model constants (lines 313-321) agree with Sobas & Marc MR 2023, Table 2:
  - RO B column: A*** 46.7 / 39.2 / −2.2 / −3.3 ×10⁻⁶, τ0 146 / 148 / 143 / 148 ps;
  - RO ALL column: b 0.312 / 0.392, Ea 0.366 / 0.451, γ 4.12 / 5.96;
  - B0 0.9287, B1 1.2369, β0 0.0934, β1 0.0191 (p. 6).
  I checked these on the rendered pages 5-6 of `sources/sobas2023_mr_16nm-static-dynamic-bti.pdf`.

**`scripts/digitise.py`, `scripts/s13_coutet_dynamic.py`**

- Re-run in the scratch copy: every S13 CSV is byte-identical.
- The calibration residual is at most 0.1277 axis units (`calibration.csv`). The paper says "at most 0.13", which is correct.
- In `weights.csv` the ratios are defined as follows:
  - "worst edge" is divided by the worst static edge over DC0 and DC1;
  - "mean edge" is divided by the larger static mean, which is the DC0 mean (6.22 ps at 1.10 V).
  The paper says "DC0", which is correct at 1.10 V.
- The 1.50 V table is normalised to the DC1 mean (26.46 ps). There the DC0 rise edge *improves* (−9.60 ps).
- The Fig. 103 row at 115 °C rests on only three gridlines.

**`scripts/s14_usp_parameters.py`**

- Re-run: every CSV is byte-identical.
- Its "a_L" in `mapping.csv` includes κ (a_L = κg/(1−f(1−r))). Paper Eq. (4) defines a_L without κ. Same symbol, different quantity.
- κ is the worst edge divided by the mean of both edges, where the improving edge counts as negative. The paper uses the same definition.

**`scripts/s15_element_model_v2.py` (the core)**

- Re-run against the same 22 run directories, registry and plan: all seven CSVs are byte-identical.
- Element ageing: `ageing_v2` lines 146-169 implement Eq. (4) as written.
  - Logic: D·F·a_L·d.
  - Routing: D·F·r·a_L·(d − pin), plus D·F·a_L·pin. On 7 series the pin delay of the next LUT is booked to logic.
  - a_L = g/(1 − f_RO(1 − r)). This reproduces g exactly for an oscillator with routing share f_RO.
- Cells take the SP of their *output* net. This is stated in the paper.
- Setup sign: aged slack = s − Σ Δd_e. This is correct for setup.
- The margin is (WNS − min aged slack)/P. This is Eq. (5).
- `duty28` normalises the worst edge by max(mean DC0, mean DC1). This is the static RO mean that g describes.
- `duty16`:
  - normalises in the same way at α = 0 and α = 1;
  - follows MR 2023 Eqs. (3) and (7)-(10) exactly (rendered pp. 3, 5, 6). The acceleration term is exp(γ(V − 0.85))·exp(Ea/k(1/298 − 1/T)).
- `ffac28`:
  - stress frequency = toggle rate/2;
  - quasi-static nets get F = 1;
  - a net without SAIF data gets F at 50 MHz (1.0376, conservative);
  - log-linear interpolation above 50 MHz.
- `make_dfun`: |SP − 0 or 1| ≤ 0.05 counts as static. A net without SAIF data gets max D (conservative).
- I found no silent fallback that is not conservative.
- I checked that `ageing_v2` with D = 1.56 (or 0.156 for non-static nets) and F = 1 reproduces `analyze_aged.path_ageing` for all 300 paths of run 6. The largest difference is 3.3e-16 ns.
- `select_runs` (lines 230-249) takes:
  - registry rows with use = yes or partial, and
  - every plan row with status "complete" (`use.setdefault`).
  A run marked "no" in the registry is therefore *not* vetoed if the plan calls it complete. No such case exists today: the "no" runs are all 2026-10-17/22 and are not in `PLAN_20261025T081610Z.md`. It is still a latent selection bug.
- The "partial" scope (`tim_a35t`: aes and picorv32) is applied correctly. It also drops `sha256.func`.

**`vivado/local_run/analyze_aged.py`, `analyze_activity.py`, `analyze_resources.py`**

- `elements()` starts at the first `(Prop_…)` cell and stops at "arrival time". It therefore excludes:
  - the out-of-context clock path, which is booked as `net (fo=…, unset)`;
  - the setup arc (`Setup_fdce_C_D`).
  I checked this on `des_aes_Slow.txt` path 0.
- `R.unwrap` joins CARRY4 arcs whose delay is printed on the next line. When my own first parser lacked this step, SHA-256 came out at 2.41 % instead of 3.46 %, so the step is necessary and correct.
- SAIF: SP = T1/(T0+T1) (TX ignored). Rate = TC/duration in Mt/s. TIMESCALE is handled. Escaped Verilog names (`\name\ `) are normalised.
- `PIN_7S_SLOW` (0.528/0.533/0.303/0.282/0.061 ns) is hard-coded here and not in `params/`. It agrees with the paper, Sec. 3.3.
- The v1 constants are hard-coded (`G['usp']` = 0.01234 at 0.90 V; F_RO 0.45). This is correct for "v1 (earlier)".

**`scripts/s16_interdataset_28nm.py`**

- Correct evaluation of the DC0 and DC1 models at each data set's own conditions.
- The source quotes are embedded in `DATA`.
- Only **two** external points lie inside the fitted range: Li at 100 °C (2.029) and Gehrer at 85 °C (0.542). The other four are outside (`ratios.csv`).

**`scripts/s17_horizon_profiles.py`**

- Equivalent-time superposition (line 49) is correct for a power law.
- The margins are scaled linearly with g (line 104). This is exact at 28 nm, where D does not depend on t, V or T. It is **not exact at 16 nm**: `duty16` evaluates D at 20 y, 100 °C, 0.876 V, and the degradation and improvement exponents differ (0.312 vs 0.392). So the 16 nm margins for 10 y, 11.4 y, AEC and ZVEI are approximate.

**`scripts/s18_uncertainty_budget.py`**

- The closed form (lines 139-153) is S15's model with the per-path sums factored out. `check_vs_s15.csv` gives a ratio of 0.9993-1.0000 over 160 conditions.
- The estimators match the cited formulas:
  - S1 = mean(f_B·(f_{A_B^j} − f_A))/V (Saltelli 2010);
  - ST = mean((f_A − f_{A_B^j})²)/(2V) (Jansen).
- The input ranges are hard-coded copies (lines 39-57) of S16, S14 and docstring values; they are not read from those files. They agree with the files today.
- The 28 nm duty-table and frequency choices are blended bilinearly (stated).
- 16 nm: κ scales the *whole* D table by κ/D_max (line 149), including the D < 1 part.
- The D16 table is not re-evaluated when V or the horizon is sampled.

**`scripts/s19_path_completeness.py`**

- The bound s − a_max(R + skew_max − s) and the tail test are coded correctly.
- **But W (the aged WNS that a candidate must undercut) is taken from the v2 *bound* and v1 static margins only** (line 80). It is not taken from the v2 *activity* margin, which is the headline. See finding F1.

**`scripts/s19b_nworst.py`**

- Splitting the reports, the rank logic and the "not exhausted" test are correct.
- It ages paths at the v2 bound **without the 7-series LUT-pin split** (empty bel-pin dict, line 86). Its aged slacks are therefore not the S15 model: AES W is −0.0207 ns here against −0.072 ns in S19.

**`scripts/s20_clock_edges.py`**

- The lexical scan is correct for these designs. It reports 0 falling clock edges, 0 clock buffers with enable, and 0 endpoints with requirement ≠ period over 18 implementations.
- The negedge regex only recognises clock names containing "clk" or "clock" (stated as lexical).

**`scripts/s21_incontext_clock.py`**

- The signs are correct:
  - setup: s − dA − dB + dC;
  - hold: s + dA + dB − dC.
- Common clock elements are removed.
- **For hold, data elements are aged at the v2 bound with the worst edge** (lines 92-95). That is the conservative choice for setup and the anti-conservative choice for hold. See finding F5.

---

## 2. Claim check: every number of main.tex

Verdicts: **OK** = reproduced; **R** = rounding or wording problem; **W** = wrong; **U** = unsupported or untraceable.

### Title page, abstract, keybox

| Claim (main.tex line) | Source / my computation | Verdict |
|---|---|---|
| "40 studies" (l. 97, 602) | `studies/INDEX.csv`: 40 rows | OK |
| 0.85-0.94 mean drift at 1.1 V; worst edge 1.53 → 1.04 (l. 110) | S13 `weights.csv`: 0.848, 0.943; 1.533, 1.042 | OK |
| 16 nm: 0.876 V, f_RO 0.61-0.64, κ 2.4-3.2 (l. 110) | S14 `kappa.csv` 2.406-3.245 | OK (3.245 is printed as 3.25 elsewhere) |
| Inter-dataset 0.54-2.03 in range; "0.54-2.62 with two points just outside" (l. 110) | S16 `ratios.csv`: **four** points outside (Slimani 125 °C and 35 °C, Li 25 °C, Gehrer 125 °C). The 25 °C point is 30 K below the range, not "just outside". | **W**. Fix: "with the four points outside the fitted range (25-35 °C and 125 °C)". |
| Bound 4.2 % (79), 2.1 % (81); activity 3.5 %, 1.0 % (l. 112) | `aggregate.csv` 4.229 / 2.138 / 3.526 / 0.996. I reproduced them independently: AES / SHA-256 / picorv32 run 6 activity 3.4893 / 3.4599 / 3.6905 % and bound 4.2294 / 4.9121 / 4.2273 %, identical to `margins.csv` to 4 digits. | OK numerically. But see F2: the medians are weighted by repetition. |
| Removed 18 % (4-30 %) and 58 % (0-72 %) (l. 112) | 17.5 (3.6-29.6), 58.5 (0-71.8) | OK |
| "earlier version … removed 33-90 % on 28 nm" (l. 112) | From `margins.csv`, v1: 0-90 % over all 79 conditions; 20.7-90 % without the idle ones; 33 % is picorv32 *random*. The v2 range (4-30 %) includes idle conditions; the v1 range does not. | **R**. Use the same condition set for both (e.g. v1 0-90 % vs v2 4-30 %, or both without idle). |
| Band 1.9-7.9 % and 0.8-1.5 %; largest P95 9.8 % and 4.1 % (l. 112) | `band_summary.csv` 1.90 / 7.946 / 9.776; 0.802 / 1.462 / 4.063 | OK |
| Variance shares 97 %, 69 %, 22 %, horizon 2-8 %, others < 2 % (l. 112) | `sobol_summary.csv` median ST 0.972, 0.687, 0.221, 0.017 / 0.076. 16 nm supply 0.015. These are total indices, not variance shares (for 16 nm they sum to 1.003). | R: write "total Sobol index" |
| Aged worst slack moves by ≤ 0.62 ps (l. 114) | `S19b/nworst.csv` 0.62 ps, picorv32 a35t | OK |
| Skew change ≤ 1 % of setup loss; no aged hold violation (l. 114) | `clock_ageing.csv`: 2.51/381 = 0.66 %; 1.33/128 = 1.04 % | OK numerically; the hold conclusion is weak (F5) |
| 10 y: 0.83; 12,000 h at 87 °C: 0.44 (l. 114) | My computation 0.8293, 0.4403 (`g.py`) | OK |
| "10 % clock margin covers the 95th percentile of every 28 nm condition" (l. 114, 595) | Max P95 9.776 %. This is the mean device: with the paper's own population factor 1.31 (Sec. 6.4) it becomes 12.8 %. | R: say "for the mean device" |
| Keybox: 4 %, 3.5 %, up to 8 %; 2.1 %, 1.0 %, 1.5 % (l. 125) | As above (8 % = median P95) | OK |

### Sections 3-4

| Claim | Source / computation | Verdict |
|---|---|---|
| Table 1 parameters (l. 180-184) | yaml files, as in Sec. 1 above | OK |
| Table 2, all 16 g values (l. 201-208) | `g.py`: 1.77/2.12, 2.46/2.96, 2.60/3.13, 2.77/**3.34**; 0.27/0.33, 0.67/0.80, 0.89/1.06, 0.96/**1.15** | OK |
| 0.90 V overstated g by 7 % (l. 190) | 1.2346/1.1491 = 1.074 | OK |
| Long-window 1.01 %, short-window 1.72 % vs 1.15 %; ESREF reproduced within 2-9 % (l. 214) | S14 `drift.csv` 1.0135, 1.7165; `checks.csv` ratios 0.913-0.983 | OK |
| κ 1.53 / 1.61; 2.41-3.25, median 2.90 (l. 222) | S13; S14 `kappa.csv` median (2.839 + 2.957)/2 = 2.898 | OK |
| r: 0.47, 0.50, 0.67, 0.53 (l. 224) | `path_mapping_factors.yaml` l. 39-45; S14 | OK |
| HCI 0.11 % at 100 MHz and 0.15 % at 175 Mt/s (l. 230) | My computation 0.113 % and 0.146 % (70 °C, 1.0 V, 10 y, t in s) | OK |
| "the most active critical-path net measured in this work … 175 Mt/s" (l. 230) | C11 `REPORT.md` l. 32-37: zu3eg timing simulation AES max 317 Mt/s, SHA-256 9,391 Mt/s; picorv32 16 nm functional median 149, max 230 Mt/s | **W**. 175 Mt/s is the 28 nm maximum only. At 317 Mt/s HCI is 0.19 % of BTI (scaling ∝ f^0.46); the conclusion still holds. |
| Fig. 99/103/105 findings 1-3 (l. 242-244) | S13 `weights.csv` | OK |
| "nets of the critical paths toggle at 5-30 Mt/s" (l. 244) | Run 6 `activity_table.csv`: medians 10.08-32.39, max 102.96 | **R**: inconsistent with l. 323 ("10-32 … 102"); 102.96 should round to 103 |
| Fig. 99 self-check 0.94-1.28 (l. 248, 386) | S16 `summary.csv` 0.941-1.276 | OK |
| D table 1.534/1.150/1.064/1.363/1.235; F 1.038/0.771/0.553 (l. 266) | `duty_factor.csv`; `freq_factor_28nm.csv` | OK |
| 16 nm D(0) = 2.66, < 1 for SP 0.3-0.95 (l. 267) | `duty_factor.csv` 2.6584; 0.9976 at 0.30; 0.9347 at 0.95 | OK |
| SAIF match ≥ 90 % in every condition (l. 268) | min `saif_matched_share` 0.912 | OK |
| "Model v2 reproduces model v1 exactly … 129 conditions" (l. 282) | `v1_reproduction.csv`: 129 rows, maximum difference 0.00. That file compares the *v1 code* (`path_ageing`) with the logs. I separately checked `ageing_v2` against v1: difference ≤ 3e-16 ns. | OK in substance; the cited file does not test what the sentence claims |
| Pin delays 0.528 … 0.061, 0.124 ns; 16 nm 105/81/61/25/17 vs Sobas 90/77/55/48/17 (l. 287) | `analyze_aged.py` l. 90. The 16 nm values were not re-traced by me. | Partly checked |
| Table 3 (l. 315-317) | Run 6 `activity_table.csv`, `SUMMARY_activity.md` l. 19-21 | OK |
| F off → 3.40 % (l. 323) | `aggregate.csv` 3.396 | OK |

### Sections 5-6

| Claim | Source / computation | Verdict |
|---|---|---|
| Table 4, all 28 cells (l. 341-347) | `aggregate.csv` (all within print rounding; 16 nm v1 1.235 → "1.24") | OK |
| "within 2 % of the earlier static result" (l. 361) | 4.229/4.146 = 1.020 (= 1.534 × 1.0376/1.56) | OK (at the limit) |
| Factor 1.64-2.21 (l. 363) | S14 `mapping.csv` 1.64-2.212. It includes the supply change, not only κ and f_RO. | R (wording) |
| Workloads: 0.55 (SHA-512 3.61/4.16), 0.43 (BLAKE2s), idle within 0.4, picorv32 16 nm 1.28/2.03, AES mix 3.78/3.67/3.50, keep-alive 3.62/1.44 (l. 365) | `summary.csv` | OK |
| Path-net static share 0.99-1.00 (S4) (l. 365) | S4 `REPORT.md` l. 41 | OK |
| Length ≤ 0.02, seeds ≤ 0.04, timing simulation ≤ 0.08 (l. 367) | `summary.csv` (SHA-256 len 3.46-3.48; seeds 3.46-3.50; zu3eg AES 1.07 vs 0.99) | OK |
| Vectorless "AES 0.47 against 0.08, SHA-256 0.15 against 0.005" (l. 367) | The study record `studies/S7S8_vectorless_power/results_2.csv` and the run's `vectorless_table.csv` contain **0 matched path nets and empty shares**. The numbers appear only in `docs/STUDY_PLAN_2026-10-24.md` l. 194 ("analyze_power.py fixed 2026-10-26"). "0.08" for AES also conflicts with Table 3 (22.3 % quasi-static). | **U**. Re-run the fixed analyze_power.py into a study record. |
| S16 ratios: Gehrer 0.54, Li 2.03, Slimani 2.62 (l. 386) | `ratios.csv`; my own Li computation: model 0.8873 %, ratio 2.0287 | OK (in-range n = 2, see F4) |
| Ebrahimi comparison 0.38-0.59 ns (S21) (l. 388) | Setup loss in `clock_ageing.csv`: 0.379-0.594 ns (v2 bound, not activity) | OK |
| Table 5 (l. 405-409) | `profiles.csv` | OK (16 nm rows approximate, see S17 in Sec. 1) |
| "halving removes only 17 %" (l. 415) | 0.829 | OK |
| Closed form within factor 1.0007; 4,096 base samples (l. 419) | `check_vs_s15.csv` 0.9993; N = 4096 | OK |
| Table 6 inputs (l. 430-437) | `inputs.csv` | OK |
| Budget keybox (l. 452-454) | `sobol_summary.csv` | OK, except: (a) "duty table 0.01": the median is 0.010 but the largest ST is 0.091, which is above the 0.05 "can be fixed" threshold; (b) "Every Vivado-side quantity … (f_RO, r, **the pin correction**)": the pin correction is not an input of S18 (**U**), and r is a silicon quantity (Sobas, Stott), not a Vivado-side one. |
| Population 0.21, 1.31, 1.63 (l. 460) | 0.262 × 0.8021 = 0.210; e^{1.2816·0.21} = 1.309; e^{2.3263·0.21} = 1.630 | OK |
| Exponent factors 0.77/0.87/1.11, factor 15 (l. 462) | (175200/11650)^(n' − 0.262) = 0.772, 0.868, 1.109 | OK |

### Sections 7-11

| Claim | Source / computation | Verdict |
|---|---|---|
| "every endpoint whose worst path can pass this bound is among the 100 reported paths (2-45 …)" (l. 478) | S19 `summary.csv` 2-45, 18/18. True **for W of the v2 bound only**. With W from the v2 *activity* margin (my recomputation from `design_paths.csv` and `completeness.csv` a_max), 19 of the 79 28 nm conditions (all AES) have 103-113 candidate endpoints, beyond the 100 reported paths. | **W/U** (F1) |
| 2,984 paths; five of six without a worse further path; 54 endpoints (45 AES) (l. 479-480) | `nworst.csv` | OK. But "ageing all of them with the same model" omits that S19b drops the LUT-pin split (R). |
| S20 (l. 486) | `rtl_scan.csv`, `timing_scan.csv` (18 implementations, 0/0) | OK |
| Table 7 and its text (l. 502-515) | `clock_ageing.csv` (hold +4.3 … +14.1 ps); 3-6 / 0-2 elements not re-traced | OK numerically |
| Field: −0.0496 %, 2.2-3.0 % (l. 524) | `results/field_consistency_xfel.csv`, **not a study record**. It omits the "continuous_linear_slope" row, which gives 1.4-1.9 %. | R/U |
| Fresh spread 3.6-3.7 %, 1.12, 0.9-1.2 %, +0.3 % (l. 529) | `results/fraunhofer_xc7a35t_spread.csv` (also not a study record) | OK numerically |
| Ulm r = 0.96, 0.61-0.83, median 0.75, factor 1.95 (l. 533) | C5 `REPORT.md` l. 33 (0.964, 1.953); C8 l. 29 (0.608-0.834, 0.747) | OK |
| C7: 2.0 %, p = 0.001, +3.3 %, p = 0.012, ten of eleven (l. 546) | C7 `REPORT.md` l. 41-42 | OK |
| ρ = 0.58-1.06, 16 parts (l. 541) | C3 table rows 0.581 … 1.063 | OK (part count not re-counted) |
| C1 "0.06 percentage points" (l. 541) | Not found in C1 by my search | U (not verified) |
| Prediction box: −0.70/−0.83/−1.00 and −0.36/−0.43/−0.52 %; band −0.45 to −1.69 and −0.24 to −0.88 % (l. 568) | `g.py`: −0.696/−0.834/−1.000; −0.362/−0.435/−0.522; 0.54 × 0.834 = 0.450, 2.03 × 0.834 = 1.693; 0.54 × 0.435 = 0.235 (prints as −0.23, not −0.24) | OK / R |
| "slower edge should degrade 1.53 (DC0) or **1.24 (DC1)** times the RO mean of the matching stress state" (l. 568) | DC1 worst edge / DC1 mean = 7.68/4.76 = **1.61** (S13; paper l. 222). 1.235 is DC1 worst / **DC0** mean. | **W**. Fix: "1.61 (DC1)" or "1.24 times the DC0 mean". |
| 85 °C / 1.00 V: −0.70 % and −0.28 % (l. 571) | −0.699, −0.277 | OK |
| "Every number … comes from a study record" (l. 602) | Secs. 7.1-7.2 come from `results/*.csv`; S7 vectorless comes from a plan document | **W** |
| "221 tests" (l. 646) | 221 passed (Sec. 4 below) | OK |

### Independent recomputations (step 3)

1. **g at 100 °C / 1.05 V / 20 y (28 nm): 3.3372 %.** DC0 ν = −3.2294 %, DC1 −1.7038 %, so g = 3.2294/(100 − 3.2294) = 3.337 %.
   **g at 100 °C / 0.876 V / 20 y (16 nm): 1.1489 %** with 8,760 h per year, against 1.1491 % in S14 with 8,766 h.
2. **a_L.** 28 nm: 0.0334/(1 − 0.30 × 0.43) = 0.038347. 16 nm: 0.011491/(1 − 0.625 × 0.47) = 0.016270.
3. **Margin of run 6 (`20261017T125327Z_activity`, aes)**, computed with my own report parser, SAIF parser and Eq. (4)-(5):

   | Case | AES | SHA-256 | picorv32 |
   |---|---|---|---|
   | v2 activity | 3.4893 % | 3.4599 % | 3.6905 % |
   | v2 bound | 4.2294 % | 4.9121 % | 4.2273 % |

   All values equal `margins.csv`. SAIF match is 100 %.
4. **S18 band for run 6 AES**, my own Monte Carlo with 400,000 samples: P5/P50/P95 = 1.737/3.563/7.410 %. S18 gives 1.735/3.524/7.302 %. The sampling interval of S18's 8,192 samples (my bootstrap, 2.5-97.5 %) is P50 3.50-3.63 and P95 7.34-7.48. S18's P50 lies inside; its P95 (7.302) is just below, about 1.5 % low. The Monte Carlo error of the printed percentiles is therefore about ±1-2 %, which the paper does not state. My first-order index for the amplitude is 0.973, against S1 0.953 and ST 0.987 in S18.
5. **S16 ratio, Li 2022 at 100 °C** (1.1 V, 1,000 h): model DC0 0.8873 %, DC1 0.5525 %; ratio 1.8/0.8873 = **2.029**. Same as S16.

---

## 3. Missing: findings the paper does not state

**F1. The completeness proof does not cover the headline (activity) margin.**
- S19 tests candidates against W of the v2 *bound* (`s19_path_completeness.py:80`).
- Under the activity model the aged WNS is higher, so the candidate set is larger. AES on xc7a35t then has 103-113 candidate endpoints, beyond the 100 reported paths (19 conditions).
- The 1,000-path `kpaths_a35t` run gives exactly the same v2 activity margin for AES random (0.034893). The result is therefore supported empirically for the random workload.
- It is not proven for the other AES workloads (constant, timing simulation with 113 candidates, mixed profiles, seeds), nor for further paths per endpoint: S19b covers only the 50 worst endpoints, and only at the bound.

**F2. The headline medians are weighted by how often a design was reused.**
- The 79 conditions on 28 nm contain AES 29 times, SHA-256 27 times, picorv32 14 times, and BLAKE2s, ChaCha and SHA-512 3 times each. The same holds on 16 nm.
- Many rows are identical repeats: `power`, `kpaths` and `seed0` are copies of run 6.
- Medians on the six designs under the random workload:
  - 28 nm: activity **3.65 %**, bound **4.89 %** (vs 3.53 / 4.23);
  - 16 nm: activity 0.88 %, bound 2.67 % (vs 1.00 / 2.14).
- After removing duplicated rows (52 distinct conditions per node):
  - 28 nm: bound 4.57 %, activity 3.62 %;
  - 16 nm: bound 2.43 %, activity 0.99 %.
- The numbers "4.2 %" and "2.1 %" in the abstract, keybox and conclusions are therefore not robust to the choice of conditions. Either report per design, or use one row per distinct design-workload condition.

**F3. The 16 nm κ range in S18 is the 2,000-4,000 h value, applied to a 20-year margin.**
- S14 itself extrapolates κ to 4.16 (DC0) and 3.33 (DC1) at 20 y (`kappa.csv`, rows "not used").
- The duty model at 20 y gives D(0) = 2.66.
- The 16 nm band (0.8-1.5 %) and the 22 % κ share depend on this choice. The 16 nm amplitude range (0.88-1.49) is also one laboratory's refits, whereas the 28 nm range spans laboratories. The narrow 16 nm band is partly built into the inputs.

**F4. The in-range amplitude spread rests on n = 2.**
- The paper's in-range band 0.54-2.03 is Gehrer at 85 °C and Li at 100 °C (`S16/summary.csv`: n = 2).
- The falsification criterion in Sec. 9 uses exactly these two points.

**F5. The hold check is not conservative.**
- S21 ages hold data paths with the worst edge at the v2 bound, so the data path slows down as much as possible, which *increases* hold slack.
- For hold the relevant direction is the fastest edge. At 16 nm that edge *improves* under static stress: S14 `kappa.csv` gives −0.39 to −0.63 ps at 4,000 h.
- The finding "the aged hold slack increases in every case (by 4-14 ps)" is therefore an artefact of the setup-side choice. A hold check should use D = min (or the improving edge) for data and the worst edge for the capture clock.

**F6. 16 nm D is discontinuous at the quasi-static threshold.**
- D(SP ≤ 0.05) = 2.66, but D(0.051) ≈ 1.40 (`duty_factor.csv`).
- The 16 nm activity margin is therefore sensitive to `SP_STATIC` = 0.05. No sensitivity is reported.

**F7. Smaller items.**
- Same symbol a_L, different definition (S14 includes κ).
- Inconsistent year length (8,760 vs 8,766 h).
- Hard-coded copies of ranges and constants in S18, S19 and analyze_aged instead of reading params or studies.
- Latent `select_runs` veto bug (Sec. 1).
- Eq. (5) is the *loss* of WNS. "Keeps every reported path timed" holds only if fresh WNS ≥ 0; for SHA-256 on 28 nm fresh WNS is −0.166 ns.

---

## 4. Simulation and analysis needs

1. **Completeness for the activity margin (F1).** Re-run `s19_path_completeness.py` with W from `margin_v2_activity`. For the conditions with more than 100 candidates, either run the activity driver with `-max_paths 200` and the SAIF of each workload, or extend `run_nworst.tcl` to all candidate endpoints and age with the SAIF.
   - Feasible with Vivado and xsim only, no board.
   - Expected effect: very likely none, given that kpaths reproduces 0.034893; but it turns an empirical check into a proof.
2. **Re-weighting (F2).** Recompute the aggregates per distinct implementation and workload, and per design. This is analysis only, from the existing `margins.csv`. It changes the headline medians by up to +0.66 percentage points (28 nm bound).
3. **Hold (F5).** Re-run `s21_incontext_clock.py` with D_min (16 nm: the improving edge) on the data path and the worst edge on the capture clock. This is analytic, on the existing reports. It may reduce the 4-14 ps hold gain, but is unlikely to create a violation.
4. **16 nm κ(t) and SP threshold (F3, F6).** Rerun S18 with a κ range that includes the 20-year extrapolation, and rerun S15 with `SP_STATIC` of 0.02 and 0.10. Analytic only. Expected effect: wider 16 nm band and a quantified threshold sensitivity.
5. **S7 vectorless.** Rerun the fixed `analyze_power.py` into a study record. Vivado only, on the existing checkpoints.
6. **S17 at 16 nm.** Re-evaluate D16 at each horizon and profile instead of scaling linearly. Analytic. Small effect.
7. **Monte Carlo error.** Raise N (e.g. 16,384) or report bootstrap intervals of P5/P95. Analytic.

Nothing more is needed for: Table 1, Table 2, Table 4, Table 5 (28 nm), the 28 nm duty and frequency tables, and the S16 ratios. The code reproduces them exactly.

---

## 5. Test suite (step 4)

I ran `python3 -m pytest -q -p no:cacheprovider` in the scratch copy, which includes `.git` and `results/`: **221 passed in 21.7 s.** Without `.git` and `results/` in the copy, 10 tests fail: the provenance tests need them.

**What the tests cover:**
- Transcription of the source parameters (Coutet Table 30 quantiles, Sobas Table 4.4 amplitudes, ESREF long window, Naouss coefficients).
- The physics helpers (closed-form vs numeric lifetime, Eq. 105 round trip, envelope, validity warnings).
- Report-value checks of older documents.
- The Vivado Tcl drivers under tclsh with mocked Vivado commands (activity, nworst, incontext, lutarc and others).
- Parsers (`test_digitise` on a synthetic image, SAIF and report parsing).
- Three S15 tests: the recovery fraction at 50 % duty, the 16 nm static edges within 0.15 ps of the Fig. 6 reading, and the duty-factor endpoints.
- `test_studies.py`: every study output still has its recorded SHA-256 and INDEX lists every record.

**What they do not cover:**
- The numerical correctness of `ageing_v2` and Eq. (5) on a hand-computed path (my independent check above is the first).
- `ffac28` interpolation and boundaries.
- `select_runs`.
- The S16, S17 and S18 computations, including the Sobol estimators against an analytic test function.
- The S19 bound and the S19b/S21 analyses on real data.
- Any check that the numbers printed in `main.tex` equal the CSVs.

`test_studies.py` checks integrity (hashes), not correctness: a wrong but unchanged CSV passes.

---

## 6. Referee verdict from the code and number angle

**Correctness.** The code is clean and reproducible. S13, S14 and S15 re-run to byte-identical CSVs. My independent implementation reproduces the per-condition margins to four digits. Eqs. (1)-(5) are implemented as written, with no unit or sign errors on the setup side. About 95 % of the numbers I traced are correct to their printed rounding.

**Major issues:**
- **F1:** the completeness claim is proven for the bound margin, not for the activity margin.
- **F2:** the headline medians depend on the repetition of AES, SHA-256 and picorv32 across studies.
- **F5:** the hold conclusion uses the setup-conservative edge.
- **F3:** the 16 nm κ range does not reflect the 20-year horizon.

**Minor issues:**
- Two wrong statements: "two points just outside" and the DC1 ratio "1.24" in the prediction box.
- The 175 Mt/s "most active net" claim.
- The untraceable S7 vectorless numbers.
- The "pin correction" listed as a Sobol input that is not one.
- The inconsistent v1/v2 removal ranges.
- Numbers taken from `results/` rather than study records, contrary to App. A.
- 5-30 vs 10-32 Mt/s; rounding of −0.24 and 102.

**Significance.** The method is sound, and the main structural finding (on 28 nm, duty-cycled stress acts on the edge asymmetry, so activity removes about 4-30 %) is robust to everything I checked. After F1-F5 are fixed, the numbers can be trusted at the precision printed.
