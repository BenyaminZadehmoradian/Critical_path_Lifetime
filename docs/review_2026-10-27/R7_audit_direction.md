# R7 — Line-by-line audit and direction review (2026-10-27)

Reviewer role: independent senior reviewer (reliability physics + FPGA CAD). I formed my own view and did not read the other reviewers' reports of 2026-10-27.
Scope: `params/*.yaml`, `src/fpga_aging/`, `scripts/` (lifetime / margin path), `vivado/local_run/analyze_{aged,activity,power,clock,lutarc,lutctx}.py`, `run_activity.tcl`, `run_lutarc.tcl`, `tests/`, `docs/STUDY_PLAN_2026-10-24.md`, `docs/IDEA_AUDIT_2026-10.md`, `docs/VERIFICATION.md`, `docs/PUBLISHABILITY.md`, `results/`, `paper/main.tex`.
Everything I recomputed was read-only. The scripts are in the session scratchpad: `chk_aged.py`, `chk_cellw.py` and `chk_dc.py`, run on the archived `vivado/local_run/results_run6`. The full test suite passes: 173 tests, run with `-p no:cacheprovider`. The repository is unchanged apart from this file.

Labels used: **[S]** = what the source states; **[C]** = what I computed; **[J]** = my judgement.

---

## 0. Bottom line

1. **The arithmetic of the static chain is correct.** I re-derived it independently:
   - the exact inverse of Eq. 105;
   - K-scaling;
   - g = 3.337 % (28 nm, 20 y, 100 °C, 1.05 V, DC0_exp) and 1.234 % (16 nm at 0.90 V);
   - κ = max/mean from the Fig. 105 readings;
   - ρ bounds (0.851 / 1.194 / 0.969);
   - illustrative lifetimes (731 / 47.9 / 9.15 / 3.6 / 0.21 y);
   - population factors;
   - the Eq. 111 conversion (γ ≈ 3.14 V⁻¹, Ea ≈ 0.215 eV);
   - the Naouss 2026 Eq. 14 mapping against Table 3;
   - the sign tests.

   I found no sign error or unit error in the core chain.
2. **The activity-aware result rests on a weight that the project's own primary 28 nm source contradicts.** This is the most important finding and it is fixable without a board. Coutet's thesis Figs. 99, 103 and 105 contain 28 nm duty-cycle, stress-frequency and per-edge data **for duty cycles 0.25/0.50/0.75**; the project has read only the DC0/DC1 curves. Those data give:
   - a dynamic weight of about **0.9–1.0** on the RO mean;
   - about **0.7** on the worst edge;

   against WP224's 0.1. With a Coutet-consistent weight, measured activity removes **~10–30 %** of the static margin, not "33–90 %" (28 nm) or "78–90 %" (16 nm, where WP224 is equally out-of-node).
3. **The Vivado effort (ρ, families, directives, the 0.30 ns class) has narrowed the smallest uncertainty in the budget.** The dominant ones are the nominal-voltage amplitude / voltage law (×0.55–2) and the dynamic weight. The paper is a 1450-line technical report with about 15 tangential studies. As it stands it is not a journal paper.

---

## (a) Errors and bugs

Severity: H = changes a headline claim; M = changes a number or makes the paper inconsistent; L = robustness or hygiene.

| # | File:line | Finding | Impact | Sev. |
|---|---|---|---|---|
| A1 | `analyze_aged.py:49,82` (W_DYN 0.1, `wp224`); every activity table in the paper (main.tex:124, 1072, 1130, Tab. c9) | **The dynamic-stress weight 0.1 (WP224, 90 nm Vth statement) is contradicted by same-node, same-family data.** See the detail below this table. | "Activity removes 33–90 % / 78–90 %" is not supported. With w = 0.9: aes 4.15→3.78 %, picorv32 4.14→3.99 %, sha256 4.82→4.33 % (9–10 % removed). With w = 0.7: 3.06 / 3.68 / 3.37 % (11–30 % removed) [C, chk_aged.py on results_run6]. The "static = upper bound" statement survives only through the edge factor, not through the RO-mean drift. | **H** |
| A2 | `analyze_aged.py:162-186` (`path_ageing`), docstring l.13-15 | **The weight multiplies κ·g, so the model conflates two effects.** Under AC stress the mean drift barely changes (Fig. 99) while the edge asymmetry disappears (Fig. 105: κ_AC ≈ 1.0–1.1). Physically, w should act on κ: κ(SP) = 1.56 for quasi-static nodes and → ~1.05 for SP ≈ 0.5. The mean-drift factor should be ≈ 1. | The S2 "band" (wp224 / sobas / naouss_worst) mixes out-of-node weights on the wrong factor. A same-node formulation is available (see (d)). | **H** |
| A3 | `analyze_aged.py:27,97` (G usp = 0.01234 at **0.90 V**); `analyze_power.py:34`; main.tex:768, 943-944, 1079; README:76 | **The 16 nm "maximum supply" is wrong for the target part.** DS925 v1.30 Table 2 [S]: PL VCCINT is 0.825 / 0.850 / **0.876 V** for every grade except -3E. 0.90 V is the -3E nominal, and the target is xczu3eg-sbva484-**1-i**. | g = 1.149 % at 0.876 V instead of 1.234 % [C]. Every 16 nm margin is overstated by 7 %. The direction is conservative, but it breaks the project's "data-sheet limit" rule. | M |
| A4 | Paper, Sec. campaign (main.tex:1079) vs Sec. activity / Tab. c9 | **Two different "static aged margins" for the same netlist.** The campaign uses the Vivado routing proxy; analyze_aged uses the pin correction with f_RO = 0.30. AES on xc7a35t (same WNS 0.347 ns, P = 9.896 ns): **4.75 %** in impl_a35t `base` vs **4.15 %** in run 6. | A 14 % disagreement inside one paper, not explained in the tables. A reviewer will attack it. Use one method everywhere (pin-corrected). | M |
| A5 | `analyze_aged.py:56-57,71-72,86-88` | **Naouss 2026 parameters are hard-coded**, not in `params/`, which violates the project's own rule. The normalisation divides by the DC0 value (6.117 ps), so a quasi-static net at SP ≥ 0.95 gets weight 4.62/6.12 = **0.755** in `naouss_worst`, while the binary models give it 1. The tests (`test_weight_models_s2`) check the code against numbers computed by the same code, not against a published value. | The S2 Naouss columns are not like-for-like with the other models. The 65 nm / 1.8 V / 25 Hz shape is applied to the 28 nm worst edge. | L–M |
| A6 | `analyze_aged.py:27-29,47-48,90,97-98` | **Physics constants are duplicated as literals** (KAPPA, R_MID, G, F_RO, PIN_7S_SLOW) instead of loaded from `params/*.yaml`. PIN_7S_SLOW is the -1 table; it is applied to every 7-series part and grade, although run 4 gives A1 = 0.43 ns (-2) and 0.39 ns (-3). | A3 is a direct consequence. Results for other grades or families use the -1 pin table. | L |
| A7 | `analyze_aged.py:76,105,158-159,174,178` | **Silent fallbacks with asymmetric direction:** <ul><li>A net without a SAIF value gets weight 1 **and** is counted in "static share" (`static(None)` is True), with no counter or warning.</li><li>An unknown BEL pin → no pin move.</li><li>`NET_NAMED` requires `routed`, so an `unset` or estimated net is **dropped from ageing entirely** (optimistic).</li></ul> | I verified on run 6 that 2630/2630 net elements match the SAIF and 1895/1895 LUT inputs have a BEL pin, so the published numbers are **not** affected [C]. A future netlist or name change would silently push results to the static bound, or drop nets. Add counters and fail loudly. | L |
| A8 | `analyze_aged.py:181-185` | **A cell takes the weight of its output net.** For a LUT, the stressed pass-gates are driven by the inputs. | Tested: weighting by the input net changes margins by ≤ 0.22 pp (picorv32 wp224 2.76 → 2.98 %) [C, chk_cellw.py]. A minor assumption; state it. | L |
| A9 | `analyze_aged.py:162-186` | **The static-0 / static-1 value is known from the SAIF but not used.** Every quasi-static net gets the DC0 envelope, although DC1/DC0 = 0.528 at 1.05 V [C]. | No effect on run 6: the aged-worst paths have no SP ≥ 0.95 nets [C, chk_dc.py]. It is a free, sourced refinement for other designs. | L |
| A10 | `analyze_power.py:37-42` | **`g_envelope` diverges from analyze_aged and skips range checks.** It takes the max over exp + pow forms (analyze_aged uses exp only) and does no validity check. Tj ≈ 26–51 °C at 25/50 °C ambient lies outside Coutet's 55–115 °C fit (the Sobas range is 25–115 °C). | The g(Tj)/g(100 °C) ratios at low ambient are extrapolations. S8 is not used for any claim, so the impact is small. | L |
| A11 | main.tex:1154; `analyze_activity.py:166` | **HCI frequency unit.** Coutet Eq. 115 uses the stress-signal frequency (Hz); the SAIF rate is in transitions/s. 175 Mt/s is ≈ 87.5 MHz, not 175 MHz. | The ratio becomes (0.875)^0.46 ≈ 0.94, not 1.29. Conservative and negligible, but the unit is wrong. | L |
| A12 | `bounds.py:65` (`k_central = kmax = 2`); `estimate_lifetime.py:31` (default K = 2); `lifetime_from_vivado.py:50-51` (K = 1 and 2 only) | **The tool defaults do not match the paper's central K = 1.56.** | A user of the scripts gets a different "central" value from the paper. | L |
| A13 | `analysis.py:51-53` (`factor_exponent`) | **The exponent sensitivity is anchored at t = 1 h.** The paper itself (Sec. exponent, Tab. sens) says this anchoring is misleading (×1.86 vs ×1.19) and uses the 11,650 h anchoring from `audit_numbers.py`. | The library function gives the version the paper rejects. | L |
| A14 | Part choice (all Artix-7 runs) | **Commercial part evaluated at 100 °C.** xc7a35tcpg236-1 is commercial (Tj 0–85 °C, DS181), but 100 °C is used as "data-sheet limit". Vivado delays do not depend on grade (C1), so only the wording is affected. | Say "extended/industrial grade". | L |
| A15 | main.tex:97, 103 (title page) | **Title-page claims are not supported.** <ul><li>"Primary model attribution: Naouss and Marc (2016), Eqs. (6),(9)" — the FPL paper was never retrieved (params header) and the model is used in no result.</li><li>"Target family: Artix-7 … Virtex-7 … Zynq-7000" — the calibration is XC7A15T only.</li></ul> | Overstatement on the first page. | M |

**Detail for A1.** Three same-family sources contradict the 0.1 weight:

- **Coutet thesis Fig. 99** (PDF p.162; my reading, ±0.2 %):
  - At 1.10 V and 115 °C, after 12,000 h, the RO-mean drift at 25 Hz stress for duty cycles 0.25/0.50/0.75 is −2.1 to −2.4 %, equal to or beyond DC0 (≈ −2.3 %). DC1 is ≈ −1.6 %.
  - At 1.30 V, the AC curves lie between DC0 and DC1.
- **Coutet thesis Fig. 103** (PDF p.165; 1.5 V, 115 °C): the 50 MHz curve is indistinguishable from 25 Hz (≈ −7.4 %). The drift falls only at 400 MHz (≈ −4.6 %) and 800 MHz (≈ −3.2 %). The text says the reduction "appears mainly above 100 MHz".
- **Coutet 2023 MR p.5:** 50 % duty is "closer to DC1", not near zero.

The measured path-net rates are 10–32 Mt/s median, i.e. a stress frequency of 5–16 MHz, far below 100 MHz.

---

## (b) Unsupported or overstated claims

| Where | Claim | Problem / what the data support |
|---|---|---|
| Abstract (iii), main.tex:124, 1072, 1377 | "only 4–36 % of nets are quasi-static, **so** the static-stress model is an upper bound … (removes 33–90 %)" | **The logic is incomplete.** The fraction of toggling nets says nothing about how much they age. At 28 nm and near-nominal voltage, Coutet Fig. 99 shows 25–75 % duty ageing the RO mean as much as DC0. Fig. 105 shows worst-edge ageing at 50 % duty of ≈ 7 ps vs 10 ps under DC0. So: <ul><li>the bound is tight to within ~30 %, not ×3–×10;</li><li>main.tex:1072 "on 28 nm has no published factor" is wrong — the data are published as figures and have not been extracted.</li></ul> |
| main.tex:1130, Tab. c9, STUDY_PLAN S3/S4/S5 | Activity / mix / keep-alive "removes x %" (WP224) | Every removal number is computed with an out-of-node weight on the wrong factor (A1, A2). Recompute with the same-node formulation before quoting any of them. The **qualitative** idle result does not depend on the weight: idle returns to the static bound, and input-toggling does not reach internal paths. Keep that result. |
| main.tex:1072 | "a path ages by its most stressed nodes" | Path delay increase is a **sum** over elements, so this sentence is wrong physics. |
| Abstract and contributions, main.tex:124, 130 | "Four **measurements** with the designer's own Vivado tools" | They are tool outputs, i.e. vendor models, not measurements. A reliability reviewer will object. Say "tool extractions". |
| Abstract (ii), Sec. run5 | Pin extraction "recovers the pin hierarchy … that Sobas measured on silicon" | Five points (r = 0.94, one outlier; and Sobas fitted Vivado delays as well as measurements, Fig. 3.26). Present it as a consistency check — the body says so; the abstract oversells. A further caveat: DS181 Table 27 [S] gives TILO ("An–Dn LUT address to A") ≤ 0.13 ns for -1. The vendor's own data sheet therefore does not attribute the 0.5 ns A1 pin delay to the LUT. Classifying it as "LUT logic that ages like a LUT" rests on UG906's one-line statement and on Sobas's regression definition of "LUT". Say so. |
| Abstract (iv), main.tex:1206ff | XFEL raw data "reproduce the published increments to four digits … support the method" | This reproduces Lanzieri's own analysis. It is a 40 nm, amplitude-free, time-only check, and its own spread (factor 1.6 between estimators) is larger than the exponent effect it tests. It does not support the method. |
| Abstract (v), Sec. spread | Fresh die-to-die spread ±6 % "about the size of the margin" | True but tangential: process spread is covered by the speed grade. Not a support of the method. |
| Abstract (vi), C10 | The 0.30 ns LUT class is "measured and bounded" | It is a curiosity of Vivado's model with **no effect on the margin**: both classes are booked as LUT logic and aged with the same coefficient. DS181 Table 27 lists **TILO_2 = 0.36 ns (-1) / 0.30 (-2) / 0.27 (-3), "LUT address to AMUX/CMUX"** [S], numerically the same class. The STUDY_PLAN lists DS181 as "still needed", but it is in `sources/txt/`. Do not spend abstract space or further runs on it. |
| Tab. crosslab / band 2.7–10.4 % | "cross-laboratory scatter ×0.55–×2.0" | The three points are not the same quantity: <ul><li>Li: part not stated, AC+DC, 1.1 V;</li><li>Slimani: V not stated;</li><li>Gehrer: two points, with T and V confounded.</li></ul> These are levels read by eye from figures. The band is defensible as a scenario range, not as a statistical scatter, and it should not be called "independent data constrain the rest". |
| Sec. bounds, κ | "For a path held at a static value … the factor applies to the whole path" | κ = max/mean is a **per-stage** asymmetry under uniform DC stress. In a real path: <ul><li>held values differ between nets;</li><li>LUT functions may invert;</li><li>the slow edges of successive stages do not all fall on the same path transition.</li></ul> So the path-level κ is ≤ the stage κ. 1.56 is an upper value for application paths, not a central one. State it, and note it makes the static bound more conservative. |
| Sec. margin | "These values are upper bounds for the mechanism they describe" | Same issue as row 1: they are close to an estimate for toggling logic at 28 nm, not a loose bound. |
| C1, abstract | "no directive moves the median aged margin by more than 0.06 pp" | Expected by construction: margin ≈ gK(1 − slack/P), and K varies little with directives. Report it as a sanity check, not a finding. |
| C7, abstract | Flat guard "shortens the aged period in every design (p = 0.001)" | The arithmetic is correct (2·2⁻¹¹). But five of eleven 28 nm designs do not close even fresh, and the effect (2 %) is below the placer scatter (3.5 %). The practical message ("check on the routed design") is fine; the statistical framing invites attack. |
| PUBLISHABILITY §3 | "MTTF erratum … Table 30/35" | Correct (I confirmed t50·e^{σ/4} with the tests). It is a two-sentence note to the author, not a contribution of this paper. |

---

## (c) Untested critical properties

The tests are strong on **source reproduction**:

- Coutet Table 30 quantiles;
- Sobas Table 4.4 a(V,T) in both columns;
- the HCI time unit;
- the Eq. 111 statements;
- Naouss Eq. 4.5.

They are strong on **plumbing** (mocked Tcl drivers, SAIF parsing, escaping, provenance, registry). They are weak on the **physics of the aged-STA layer**, which carries the paper's activity and campaign claims:

1. **Conservation identity of `path_ageing`.** For a fully static path, aged delay = κ·g·Σ[(1−f_RO(1−r))⁻¹(d_L + r·d_R)] = κ·g·ρ_path·d. The docstring claims it (l.15); only `a_logic` is tested (`test_aged_on_run6`). Also untested: that the pin move conserves the total delay.
2. **Monotonicity in w.** The margin should be non-decreasing in w for every model and between w = 0.1 and 1. Only partial orderings are tested.
3. **Matching coverage.** No test asserts that report nets ⊂ SAIF nets, or fails when the share of unmatched nets is > 0 (A7). That is the silent-fallback risk.
4. **Equivalence of the two aged-margin methods** (proxy in analyze_impl vs pin-corrected in analyze_aged) on the same netlist (A4). No test, and they disagree by 14 %.
5. **A test that pins weight models to published values.** `naouss_shift` is tested against the project's own computed numbers. Nothing pins WP224 / Sobas / Naouss weights to a source value, or checks normalisation against the static case (A5).
6. **Range checks in the analysis layer.** `analyze_power.g_envelope` and `analyze_aged.G` never call `ValidityRange.check`. The validity machinery of `src/` is bypassed by the Vivado-side code.
7. **The supply-voltage limit per part** (A3). A table of data-sheet VCCINT max by part and grade would have caught 0.90 V.
8. **The clock-tree path** (`analyze_clock`). Only a synthetic report is tested. With the out-of-context flow the real clock path is never routed, so the hold/skew result is untested on real data, as the paper admits.
9. **Robustness of the ranking** (worst fresh path = aged worst path) under non-uniform weights. S11 covers it empirically on 6 cases; there is no property test.

---

## (d) Direction: assessment and recommended focus

### What the project actually has

- A correct, traceable static chain: margin = g(V,T,t) × κ × ρ.
- A per-element aged-STA layer on real Vivado paths, with the SAIF activity of the same netlist.
- A very large number of side studies (families, directives, guard bands, Ulm per-site, Fraunhofer spread, XFEL, LUT class, self-heating, vectorless, glitches, the Naouss 2016 per-LUT model, HCI statistics, MTTF erratum).

### Uncertainty budget [C/J]

Factor on the 28 nm 20-year margin, central value 5.2 %:

| Input | Range of factor | Can Vivado reduce it? | Same-node data available? |
|---|---|---|---|
| Amplitude at 1.0–1.05 V and DC0 voltage law | ×0.52–×2.0 (2.7–10.4 %) | no | no (only a board, or Coutet raw data) |
| Dynamic-stress weight (activity) | ×0.1–×1.0 as used now; **×0.65–×1.0 with Coutet Figs. 99/103/105** | no | **yes: not yet extracted** |
| Edge factor κ (static) | ×0.64–×1.28 | no | Fig. 105 (DC and AC duty) |
| Population (90/99 %) | ×1.31 / ×1.63 | no | Coutet Table 29 |
| Exponent / extrapolation | ×0.77–×1.11 | no | partly (Sobas 2026 at 16 nm) |
| Composition ρ | ×0.79–×1.05 | **yes, done** | — |
| Tool settings / directives | ±0.06 pp median | **yes, done** | — |

The Vivado programme has worked on the bottom two rows. The single weakest link of the paper, as written, is the **dynamic weight (WP224 0.1)**: it drives every activity number and every mitigation and mixed-profile result, and it is contradicted by the same-node source. The weakest link that cannot be fixed is the **nominal-voltage amplitude**.

### Is the current path right?

The chain RO model → path mapping → Vivado slack → activity weights is the right **structure**. Continuing to add Vivado sensitivity studies is the wrong **use of effort**: each new study narrows a factor already known to ±15 % while the ±2× terms stay open. The paper reads as a lab notebook. A reviewer in MR or TDMR will see:

- elementary arithmetic on someone else's model;
- 20 tool studies of second-order factors;
- no new physical data.

### Recommended focus (one paper)

**"How much end-of-life timing margin does measured BTI require on 28 nm FPGA paths? A same-node, activity-aware uncertainty budget from published silicon data and vendor STA."**

1. **Core: an activity-aware margin with same-node weights.** Digitise Coutet thesis Figs. 98–99 (duty × V × T), 102–103 (stress frequency) and 105 (per-edge for all five duty cycles, 1.10 and 1.50 V). From them, build:
   - a 28 nm law for the RO-mean drift vs duty (≈ flat near nominal);
   - a law for κ vs duty (≈ 1.56 at DC, ≈ 1.0–1.1 at 25–75 %);
   - a law for the frequency roll-off (none below 100 MHz at 1.5 V).

   Apply them per element with the SAIF. This replaces WP224, Sobas 1/3 and Naouss by data from the same device family and laboratory as the drift model. It is the one genuinely new quantitative result the project can produce without a board.

   Expected outcome [J]: activity reduces the 28 nm margin by ≤ ~30 %. The static result is close to the realistic value, not a loose bound. That is a clear, useful and somewhat counter-intuitive message for designers who assume "toggling logic doesn't age".
2. **The uncertainty decomposition as the main figure.** Use a proper propagation: Monte Carlo over the sourced ranges, with stated distributions, plus a Sobol or tornado ranking. Show that amplitude/voltage law dominates, then κ / activity, and that tool settings and ρ are negligible. That ranking tells the community where to measure next. The falsifiable prediction then follows naturally; keep it.
3. **A methodological pitfall for anyone using Vivado for ageing**, kept short:
   - the 7-series LUT pin delay booked as net (A1 +0.53 ns), with its effect on ρ;
   - UltraScale+ books it in the arc.

   One paragraph and one table.
4. **The practical guard-band message**, kept short:
   - idle returns to the static bound;
   - input toggling does not help;
   - only keep-alive helps;
   - a flat clock uncertainty is not a guarantee, so check the aged slack on the routed design.

### Drop from the paper

Archive these in the repository or report instead:

- the Naouss 2016 per-LUT model sections and numerical example (Secs. 4–5);
- HCI statistics;
- the MTTF erratum (send to the author);
- the XFEL field check;
- the Fraunhofer fresh spread;
- the Ulm per-site / barycentric study (C5, C8);
- the 0.30 ns LUT class (C10, lutarc, lutctx; one footnote: "matches DS181 TILO_2, no effect on the margin");
- self-heating (S8);
- the families table (C3) reduced to one sentence;
- the directive campaign (C1) reduced to one sentence;
- the 16 nm device reduced to a short comparison column (it has the same weight problem, plus A3).

Target length: 10–12 pages.

### Add

- The Coutet figure extraction above (digitised data published with the paper).
- Recomputation of every activity number with the same-node law.
- One aged-margin method throughout (pin-corrected).
- The 16 nm supply corrected to 0.876 V.
- Monte Carlo propagation.
- Optional and high value: ask the IMS Bordeaux authors (Coutet / Marc / Sobas) for the raw RO records of the 1.1 V groups, and for the ISE placement of the ROs (f_RO). This is data, not a board, and it would close the two widest bars.

### Venue

- **Microelectronics Reliability:** best fit for the recommended focus — reliability modelling, uncertainty budget, same-node data reuse, honest bounds.
- **IEEE TDMR:** unlikely without new device data.
- **FPL / FPT:** a 4–6 page "aging-aware STA in Vivado with activity: what the tool books and what matters" paper is viable as a second, short paper. Do not merge the two.

---

## (e) Prioritised action list

| # | Action | Why | Effort |
|---|---|---|---|
| 1 | Digitise Coutet thesis Figs. 99, 103, 105 (all duty curves, both voltages, 90/115 °C); put the values in `params/coutet2020_artix7_28nm.yaml` with page and figure references and reading precision. | Replaces the out-of-node weight (A1). Turns "dominant uncertainty" into a sourced 28 nm result. | 1–2 days |
| 2 | Re-formulate `path_ageing`: mean-drift weight w_mean(SP, f) ≈ 1 below 100 MHz, and κ(SP) from Fig. 105. Use the static-0 / static-1 value (DC0 vs DC1, A9). Recompute run 6, C4, C9, S3, S4, S5 and rewrite every "x % removed" claim. | A1, A2 | 1 day + reruns of analysis only (SAIFs exist) |
| 3 | Fix the 16 nm VCCINT to 0.876 V (DS925 Table 2) everywhere; load g, κ, r, f_RO and the pin table from `params/`, not literals. | A3, A6 | hours |
| 4 | One aged-margin method (pin-corrected) for the campaign and activity sections; add a test that both give the same number on one netlist. | A4 | hours–1 day |
| 5 | Add counters and hard failures for unmatched SAIF nets, unknown BEL pins and non-`routed` nets in analyze_aged / analyze_clock. Add a conservation test and a monotonicity test. | A7, (c)1–3 | hours |
| 6 | Monte Carlo / Sobol uncertainty propagation over the sourced ranges; make it the central figure. | Direction | 1–2 days |
| 7 | Rewrite the abstract and contributions: <ul><li>"tool extractions", not "measurements";</li><li>remove the title-page Naouss attribution and the all-7-series target claim;</li><li>remove the 0.30 ns class, XFEL, Fraunhofer and LUT-class items;</li><li>state that κ = 1.56 is an upper per-stage value for application paths.</li></ul> | (b) | 1 day |
| 8 | Cut the paper to the recommended structure; move the side studies to an appendix or technical report. | Direction | 2–3 days |
| 9 | Minor fixes: <ul><li>HCI frequency unit (A11);</li><li>tool defaults K = 1.56 (A12);</li><li>`factor_exponent` anchoring (A13);</li><li>grade wording at 100 °C (A14);</li><li>Naouss constants into `params/` (A5).</li></ul> | Hygiene | hours |
| 10 | Optional: request raw 1.1 V data and the RO placements from IMS Bordeaux. | Would narrow the amplitude band and f_RO | email |

Stop now:

- further Vivado sensitivity runs (S1 lutgrid, more families, more directives);
- S10b in-context clock (clock ageing was already shown to be negligible for setup on these designs);
- further 0.30 ns class work.
