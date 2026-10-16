# Source verification record

Audit of every model parameter, bibliography entry and numerical claim in
`paper/main.tex` against the primary sources. Done 2026-10-15.

## How the sources were checked

| Source | Retrieved from | Checked by |
|---|---|---|
| Coutet 2020 PhD thesis | HAL tel-03352879 (full PDF) | text extraction + page lookup; SHA-256 in `sources/README.md` |
| Naouss 2016 PhD thesis | HAL tel-01412351 (full PDF) | same |
| Sobas 2023 PhD thesis | HAL tel-04400829 (full PDF) | same |
| Naouss & Marc, FPL 2016 | Crossref metadata only; full text not retrievable (HAL record has no file) | equations verified via the thesis, which contains the same model |
| Coutet, Marc, Clément, MR 2023 | Crossref metadata only | bibliographic data only |
| Sobas & Marc papers 2023, 2024, 2026 | Crossref metadata only | bibliographic data only |

Page numbers in this repository are **printed** thesis pages.
PDF page = printed + 20 (Coutet), + 17 (Naouss), + 19 (Sobas).

## Parameters — all verified against the PDF

| Quantity | Value | Location | Status |
|---|---|---|---|
| BTI drift DC1, exp form | A −0.06610, n 0.2645, Ea 0.1604 eV, γ 4.804 V⁻¹ | Coutet Table 26, p.163 | ✅ exact |
| BTI drift DC1, power form | A −6.733, n 0.2652, Ea 0.1621 eV, α 6.474 | Coutet Table 26, p.163 | ✅ added (was missing) |
| BTI drift DC0, exp form | A −0.5915, n 0.2620, Ea 0.08870 eV, γ 1.231 V⁻¹ | Coutet Table 27, p.165 | ✅ exact |
| BTI drift DC0, power form | A −2.005, n 0.2609, Ea 0.08916 eV, α 1.594 | Coutet Table 27, p.165 | ✅ added |
| Eq. 103 units | t in hours, V in volts, T in K | Coutet p.162 | ✅ |
| BTI fit range | Tj 55–115 °C, 1.0–1.5 V, buffer-chain RO, static stress | Coutet pp.162–164 | ✅ added |
| RO→delay mapping | Eq. 105 | Coutet p.167; path extension p.168 | ✅ |
| BTI statistics | μ0 3.449, σ 0.8021, Ea 0.8126 eV, γ 11.88 V⁻¹ (+90 % CI) | Coutet Table 29, p.172 | ✅ exact |
| HCI drift | A −2.7e−4, n 0.46, Ea −0.019 eV, α 16 V | Coutet Table 31, p.177 | ✅ exact |
| HCI statistics | μ0 6.4, σ 1.5, Ea −0.076 eV, α 19 V | Coutet Table 33, p.179 | ✅ exact (rounded in source) |
| HCI severe-corner lifetimes | 758 / 84,935 / 124,425 y, 1.83e−3 FIT | Coutet Table 35, p.181 | ✅ exact |
| Naouss fall | m 0.3, A 0.0492, B −0.1902, Kf 0.02 | Naouss thesis Eq. 4.8, p.64 | ✅ exact |
| Naouss rise | C 0.03787, D −0.2146, Kr 0.05 | Naouss thesis Eq. 4.11, p.66 | ✅ exact |
| Naouss conditions | Cyclone III 65 nm, 1.8 V, ≈316 K, 3000 h | Naouss thesis p.58 | ✅ |
| Zynq US+ BTI drift | Table 4.4 (4 columns) | Sobas p.157 | ✅ added, units verified |
| Zynq US+ Vnom | 0.85 V | Sobas p.138 | ✅ |
| Boltzmann constant | 8.617333262e−5 eV/K | CODATA 2018 (exact) | ✅ updated from 8.617330e−5 |

## Errors found and corrected

| # | Where | Was | Correct | Evidence |
|---|---|---|---|---|
| 1 | `references.bib`, naouss2016 | DOI 10.1109/FPL.2016.7577315 | **10.1109/FPL.2016.7577328** | Crossref: …315 is "Overcoming resource underutilization in spatial CNN accelerators" (Shen et al.); …328 is the Naouss paper. HAL hal-01661828 agrees. |
| 2 | `references.bib`, coutet2023 | M. Coutet, J.-M. Marc, L. Clément | **Julien Coutet, François Marc, Jean-Claude Clément** | Crossref record of 10.1016/j.microrel.2023.115007 |
| 3 | main.tex, device | "Artix-7 XC7A15T" | "Artix-7" (part number not stated) | the string XC7A15T does not occur in the thesis text; only "Artix7" (p.117) |
| 4 | main.tex, campaign | "192 ROs per FPGA", "up to ~12,000–16,000 h" | 96 or 192 ROs (p.120); 5,038 / 8,123 / 11,650 h per device (Tables 20–22); HCI drifts after >16,000 h (p.178) | thesis |
| 5 | main.tex, crossover | "≈1.29 V" | 1.284 V | computed, `tests/test_report_values.py` |
| 6 | main.tex, HCI time unit | "t must be in seconds" (stated as given) | unit not stated in source; seconds **inferred** and checked against the 0.7 % maximum observed drift | thesis p.178; test |
| 7 | main.tex, HCI validity | not mentioned | fitted for Tj < 60 °C; author: "trend, not usable as is" | thesis pp.176–177 |
| 8 | `paper/BUILD.txt` | manual sequence uses `bibtex` | the document uses `biblatex` with `backend=biber`; use `latexmk` or `biber` | main.tex line 18 |

## Related-work and vendor references (added later, all verified)

Crossref: Stott 2009 (10.1109/FPT.2009.5377640), Stott 2010 (10.1145/1723112.1723152),
Amouri & Tahoori 2012 (10.1109/FPL.2012.6339194), Slimani 2017 (10.1016/j.microrel.2017.07.006),
Li 2022 (10.3390/s22124439), Bender 2020 (10.1016/j.microrel.2020.113809),
Lanzieri review 2024 (10.1145/3695247), Khaleghi 2019 (10.1109/TVLSI.2018.2886326).
arXiv API: Lanzieri 2407.06643, 2412.15720. Google Patents: US 7,979,834; US 8,977,998;
US 12,216,150. Vendor documents read directly: Intel WP-01139 (end-of-life degradation
"captured and modeled in the delay databases"), AMD UG116 (7-series HTOL figures),
DS181 v1.27 (VCCINT and Tj ranges; no statement about time in the timing specifications).
Amouri thesis: KIT record 1000051435. Slimani 2017: abstract only (17 Artix-7 devices,
NBTI dominant); full text not accessible.

## Sources added for the bounds, field check and Amouri comparison

| Item | Value | Location | Status |
|---|---|---|---|
| RO period = mean of edges, under-estimates degradation | quote | Sobas thesis p.134 | ✅ read in PDF |
| Static stress: opposite edge improves (inverter) or unchanged (pass gate) | — | Sobas p.135 | ✅ |
| 28 nm: DC0 mainly fall, DC1 mainly rise; some edges improve at high V | — | Coutet pp.146–147 | ✅ |
| Only max(rise, fall) used | — | Amouri thesis p.36 | ✅ |
| Max degradation LUT ≈ 3.8 %, routing ≈ 1.8 % | ratio 0.474 | Sobas p.143 (the thesis swaps the words "dégradations"/"améliorations" in the two bullets; values read in context with Fig. 4.4/4.11) | ✅ |
| Mean degradation LUT 0.02, routing 0.01 | ratio 0.5 | Sobas p.151 | ✅ |
| Long-path RO ≈ 10 % vs classic RO ≈ 15 % (Stott 2010, Cyclone III) | ratio 0.667 | Sobas p.52 citing ref. [114] = Stott et al. FPGA 2010 | ✅ |
| 7-series LUT variable delay reported as net delay | — | UG906 v2022.2 p.236 | ✅ (page corrected by audit) |
| Per-stage rise/fall drift, 28 nm, 115 °C, 1.10 V and 1.50 V | read from figure | Coutet Fig. 105, p.147 | ✅ (found by audit) |
| report_timing -of_objects, -return_string | — | UG835 v2022.2, report_timing | ✅ |
| XFEL: 298 XC6VLX130T, 40 nm, same firmware, 7 years | — | arXiv:2412.15720 p.3 | ✅ |
| Shutdown pair −0.0496 % over 6 months | — | arXiv:2412.15720 p.4, Fig. 4 | ✅ |
| Continuous −0.064 % (first vs last 30 of 280 days) | — | arXiv:2412.15720 p.6 | ✅ |
| Median slope −42.33 Hz / 2 h | — | arXiv:2412.15720 p.7 | ✅ |
| In operation since 2017; winter shutdown 2023; 7 spare boards; mean 313 MHz, span 270–400 MHz | — | arXiv:2407.06643 p.5 | ✅ |
| Used vs unused 3–5 % | — | arXiv:2407.06643 p.6 | ✅ |
| Amouri LUT calibration 10 % in 3 y at SP 50 % | — | Amouri thesis p.32 | ✅ |
| Amouri case study 15 % in 5 y at SP = 1, Virtex-6, Table 7.1 10.05–14.67 % | — | pp.101, 103, 104 | ✅ |

## Second independent audit (bounds, field check, Amouri)

A separate agent re-checked about 45 new items against the PDFs and recomputed every
number. Corrections made:
1. Coutet **does** publish per-edge 28 nm data (Fig. 105, p.147); earlier text said it did
   not. Values read from the figure (±1 ps) give κ ≈ 1.54/1.58 at 1.10 V and 3.29/2.34 at
   1.50 V; κ = 1.56 is now the measured near-nominal value and κ = 2 the conservative one.
2. κ ∈ [1, 2] is now called the range used for the data-sheet voltage range, not a bound;
   the K envelope is not an absolute maximum.
3. K = κ·ρ assumes one κ for LUTs and routing (stated).
4. "only one edge degrades" → "mainly one edge".
5. Used-vs-unused gap: "upper bound" → "estimate of unknown bias"; field check reworded as
   weak ("not inconsistent with"; equal rates; disfavours only n ≲ 0.12); firmware change
   after the first shutdown noted.
6. UG906 page corrected to p.236.
7. Amouri comparison made like-for-like at K = 2 (his flow keeps the slower edge):
   3.3–3.9×, 15 % reached at 1.38–1.46 V; temperature not stated by Amouri.
8. "only published design-level estimator" → "closest prior work we found".
9. `TimingPath.slack_at_ns` now honours the delay factor.
10. Sobas p.151 means come from the duty-cycle model with recovery; the Stott 10/15 ratio
    is RO-level (stated).

Assumptions introduced (not from a source, stated in the paper): deployment month unknown,
so t1 = 6–7 y (shutdown pair) and 6–7.5 y (continuous); window centres 250 days apart;
f_RO of Coutet's ROs unknown, taken in [0, 1]; κ restricted to [1, 2] for the data-sheet
voltage range; κ read from a figure (±1 ps).

## Third independent audit (whole project, 2026-10-15)

A fresh reviewer agent, given the repository and the PDFs but not the earlier audits,
re-ran the tests and the LaTeX build, recomputed every headline number from the code, and
spot-checked ~45 page/table/equation citations against the sources. No parameter in
`params/*.yaml` disagreed with the PDFs; no number in the paper, README or SUMMARY
disagreed with `results/*.csv`. Sixteen wording/consistency findings, all fixed:

1. "connects a measured model to the timing report of an implemented design" → to the
   slack of a Vivado-exported / static-timing path (no bitstream was aged).
2. Coutet "reached −10 %" quote is on printed p.184, not p.183.
3. Appendix said Table 30 is reproduced "exact to the printed digits"; t50 is 0.06 % off.
4. HCI MTTF check: σ = 1.527 (inferred) vs 1.5 (Table 33) now both stated.
5. PUBLISHABILITY §3 still carried the pre-bounds headline (≤ 3.3 %) → updated.
6. SUMMARY device table was evaluated at the 2.986 % grid point → exactly 3.000 %.
7. tab:margin source line cited DS181 for the UltraScale+ rows → Sobas's fitted range.
8. "−30 to 120 °C" is the chamber range; junction range is −30 to 115 °C (p.119).
9. Sobas p.52 attributes the long-path RO to Stott FPGA 2010 *and* FPL 2010 → both cited.
10. Sobas Table 4.4 printed scale factors (×10², ×10³) noted as mutually inconsistent.
11. "K = 0.47" → 0.474 (733 y corresponds to k_min = 0.4737).
12. Table row "47.9 y" → 47.94 y (300.0 ps / 0.0 ps hold only at 47.94).
13. BUILD.txt figure list was missing two figures.
14. Title date "June 2026" → October 2026.
15. "model consistent with the data at the edge of its range" softened: the single −10 %
    extreme is under-predicted by 12 % relative (≈ 3 fit residuals).
16. DC0 fit "weakly constrained near nominal voltage" (p.165) now carried into Limitations,
    since it governs every headline number.
Also: stale "UG906 p.235" in `scripts/lifetime_from_vivado.py` and `vivado/export_timing_paths.tcl`
→ p.236; two `\texorpdfstring` fixes for hyperref.

### Newly read source: Sobas & Marc 2026 (DOI 10.1016/j.microrel.2026.116048)
The entry was in the bibliography from Crossref metadata but had not been read. Downloaded
the CC-BY copy from HAL (hal-05596876), read in full. Its Tables 1–4 and findings are now in
`params/sobas2023_zynqusp_16nm.yaml` (`sobas2026_long_window`, reference only) with a test
(`test_sobas2026_long_window_vs_thesis_fit`) showing the thesis 8,000 h fit sits between the
1,000 h and 20,000 h fits (−1.70 / −1.14 / −0.94 % at 100 °C, 0.90 V, 20 y). Recomputing
its Table 2 from its Table 1 gives 0.37/0.74 % vs printed 0.44/0.89 %: explained by the
printed precision of Ea (±0.005 eV ≙ ×1.19 at 338 K); stated in the yaml, not hidden.

### New related work added (Crossref-verified)
- Sengupta & Sapatnekar, ASP-DAC 2014, pp. 430–435, DOI 10.1109/ASPDAC.2014.6742929.
- Cook & Goeders, FPL 2024, pp. 178–186, DOI 10.1109/FPL64840.2024.00033.
- Stott, Wong & Cheung, FPL 2010, pp. 428–433, DOI 10.1109/FPL.2010.88.

## Vivado static-timing runs (2026-10-15)

Run on the user's machine (Vivado 2025.2.1, xc7a35tcpg236-1); scripts in `vivado/local_run/`.
- Run 1: fixed sites did not exist on xc7a35t → silent fallback to free placement; random
  logic mesh degenerate; LUT/FDRE classified as OTHER. Kept in `results_run1/` with NOTE.md,
  not used.
- Run 2: stopped at once ("No open project": `get_sites` before a design was open). The test
  mock answered without an open design and missed it; the mock now rejects such calls and
  reproduces the failure on the old script.
- Run 3: all 84 stage placements of the 9 fixed-placement chains applied (`run_info.txt`,
  `placed_stages` column); no ERROR. Vivado warnings (vivado_run.log): 240× no
  HD.PARTPIN_LOCS and 12× no HD.CLK_SRC (out-of-context port and clock-skew estimates, not
  register-to-register data paths), 200× unloaded picorv32 ports, 90× unused sequential
  element removed (picorv32), 16× unreachable case items, 8× constant-driven ports, 14×
  "router estimated timing not met" (12 RO chains at the deliberately unmeetable 1 ns clock,
  2 SHA-256 passes), 2× Netlist 29-101, 1× Constraints 18-8777. None affects data-path
  delays. Per-stage delays were read from the full reports; the linear fit of totals agrees
  within 0.031. Numbers pinned in `params/path_mapping_factors.yaml` and tests.
- Fourth audit of this section (independent agent) found 13 wording/consistency issues, all
  fixed: Coutet's RO packing IS documented (Fig. 111 p.154: two stages per LUT6, mixed
  pins); the free placement is the densest and now included (ρ 0.85–1.19, margin 4.4–6.2 %);
  the 150 pooled paths are three cones, so the design medians are the sample; the Vivado
  proxy bias is directional (upward), now quantified with δ = 0.05 ns per LUT.
- Run 4 (sensitivity sweep, 2026-10-16, ~8 h): 150 RO and 84 design runs, 0 ERROR lines,
  `done`. Warning inventory (vivado_sweep.log): 3446× Route 35-198 and 86× Route 35-197 /
  180× Timing 38-242 (out-of-context port/clock constraints, as in run 3); 2800× Synth 8-7129,
  1260× Synth 8-6014, 224× Synth 8-151, 112× Synth 8-3917 (unused ports / removed registers /
  case items / constant ports in the vendored designs); 253× DRC 23-814 (OOC); 173× Route
  35-328 and 2× CRITICAL Route 35-39 (timing not met: RO chains at 1 ns and the designs listed
  in the summary); 32× Netlist 29-101; 192× Timing 38-434 "all corners disabled" — transient,
  issued once per switch to the Fast corner while `select_corner` disables Slow before enabling
  Fast (192 = 150 + 42 Fast reads); every Fast report contains the full path. 6× Place 46-18:
  `SpreadLogic_high` is mapped by Vivado 2025.2.1 to `SSI_SpreadLogic_high`, so the condition
  "place_spread" ran with that directive (its results differ from base, so it took effect).
- Run-4 analysis checks: the run-3 baseline is reproduced (design medians identical; LUT1
  column f_RO 0.709 vs 0.704 with N = 8, 16 instead of 4–16); the industrial grade gives
  identical delays to commercial in every run; the LUT cell delay is identical on A1/A3/A6, the
  pin difference appears as net. Numbers pinned in `vivado_sta_run4` and
  `tests/test_run4_sweep.py` (6 tests). The analyze_sweep baseline was first taken as the
  alphabetically first part (xc7a100t); fixed to the first part in run_info (xc7a35t-1).

## Problems found in the sources themselves

1. **Published MTTF values are inconsistent with Eq. (112).** Coutet Table 30 and
   Table 35 give MTTF = t50·e^(σ/4) (to within 0.1 %), not t50·e^(σ²/2) as Eq. (112)
   states. With Eq. (112) the BTI MTTF at 100 °C, 1.05 V is **1,789 y** (published
   1,586 y) and the HCI MTTF at the severe corner is ≈ **272,500 y** (published
   124,425 y). The quantiles are consistent: t10, t1, t0.1 reproduce to the printed digits, t50 to 0.06 % (1297.2 vs 1298 y).
2. **HCI statistical model (Eq. 116) cannot be reproduced.** The units of t·f are not
   stated, and Table 35 is not obtained from the rounded Table 33 values under any
   combination of Hz/MHz/GHz and s/h/years. It is not used quantitatively.
3. **Eq. (111) mismatch is acknowledged by the author.** Drift parameters give
   0.6 eV / 18 V⁻¹, Table 29 gives 0.8126 eV / 11.88 V⁻¹; the author explains the
   difference (p.172).
4. **Sobas p.143 word swap.** The two bullets comparing LUT and routing say
   "amplitude maximum des améliorations … 3.8 % / 1.8 %" and "… des dégradations … 0.1 % / 1.5 %";
   from the headings of the bullets and Figs. 4.4/4.11 the words are swapped: degradations are
   3.8 % / 1.8 %, improvements 0.1 % / 1.5 %.
5. **Naouss HCI terms** (X, Y, q; pp.69–71): the axis of Fig. 4.15 is not consistent
   with f in Hz and T in hours, so the unit of f·T is ambiguous. Recorded, not used.

## Independent audit

A separate agent, without access to this work, re-checked about 150 values, pages and
claims against the PDFs. It found five citation details, all corrected:
the Coutet stress-temperature list (−35 °C appears only in the p.121 summary; tables give −30 °C),
the HCI lower temperature bound (−30 °C, Table 32), the exactness of t50 in Table 30,
the Sobas equation pages (4.12 on p.150, 4.13–4.15 on p.151), and the Sobas test duration
(nearly 10,000 h with results analysed for 8,000 h, pp.89–90; p.129 says more than 10,000 h).

## Corrections to my earlier chat analysis

- The negative short-time values of the Naouss model are **not only** a fitting artefact:
  the author observed that duty cycles near 0 or 1 slightly improve one edge (p.72).
- The Eq. (111) mismatch was already explained by the author (p.172).

## What cannot be verified and therefore is not used

- Any confidence interval or covariance for the drift parameters (none published) —
  no Monte Carlo over drift parameters is run.
- An AC/duty-cycle derating for Artix-7 (none published) — the DC models are kept as
  worst cases.
- Vivado timing inputs — the example path is the report's illustrative input.
