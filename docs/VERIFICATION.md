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
4. **Naouss HCI terms** (X, Y, q; pp.69–71): the axis of Fig. 4.15 is not consistent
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
