# Review of 2026-10-31: new literature and audit of S22-S28

Date: 2026-10-31. Model: claude-opus-5-5 (configured session model; Claude Code, Anthropic). Two independent
agents: (A) literature sweep for papers not in `sources/INDEX.md` (web, Firecrawl, Consensus; Scite unavailable);
(B) code-and-number audit of S22-S28 and of the paper text against the CSVs, re-running the repository functions
in a scratch directory (scripts in `audit_scripts/`). Main-session checks are marked [verified].

## A. New literature (not in sources/)

| # | Paper | Bears on | Access | Priority |
|---|---|---|---|---|
| 1 | Cohen & Bender, Micromachines 17(11) 1219 (2026), 10.3390/mi17111219: 240 ROs on Zynq UltraScale+ (Ultra96), 5 V/T conditions, 220 h; Table 1 ln(time to 10 %) per region 17.875-18.816; Weibull shape 1.96-3.07; Ea 0.516 eV | second 16 nm laboratory; spatial (region) spread; population | open, read in full | high |
| 2 | Parihar, Ramey, Hicks, Mahapatra (Intel), IRPS 2026, 10.1109/IRPS61424.2026.11499292: recovery credit "should not be universally assumed" | duty/recovery credit of the activity model | abstract only | high |
| 3 | Igarashi et al. (Renesas), ESSCIRC 2015, 10.1109/ESSCIRC.2015.7313841: 16 nm FinFET, AC-HCI "almost half" of ageing | HCI-negligible assumption at 16 nm | abstract only | high |
| 4 | Igarashi et al., IEICE Trans. E104-A(11) 1536 (2021), 10.1587/transfun.2020KEP0017: sigma(dVth) proportional to sqrt(mean) at 28/16/7 nm | population factor form | abstract only | high |
| 5 | Kishita et al., IEICE Trans. (2026), 10.1587/transfun.2026vlp0003: 65 nm, 840 ROs, 300 days, power law holds (n 0.274), dispersion +43 % | time exponent, population | tech report open | medium |
| 6 | Bender & Bernstein, Sensors 21(7) 2285 (2021), 10.3390/s21072285: n = 0.25; 16 nm frequency-driven self-heating | n; activity -> Tj | open | medium |
| 7 | Mukhopadhyay et al. (Intel), IRPS 2023, 10.1109/IRPS48203.2023.10117914: FinFET RO ageing under arbitrary stress near use conditions | duty law, extrapolation | abstract only | medium |
| 8 | Sun et al., IEEE TED 70(3) 2023, 10.1109/TED.2023.3239587: off-state degradation, up to 25 % of RO ageing (7 nm, simulated) | static-bias mechanism | abstract only | medium |
| 9 | Taka et al., ACM TRETS 14(3) 13 (2021), 10.1145/3458843: 16 nm FPGA process variability 7.8 % intra-die | fresh-delay variability | abstract only | low |

No vendor document quantifying an ageing guard band was found (AMD, Intel/Altera, Lattice, Microchip). Full
agent report: conversation of 2026-10-31.

## B. Audit of S22-S28

1. **S27 implementation factor is wrong [verified].** The pooled factor (margin / design median, all designs of a
   part) multiplies the reference implementation, which is itself the S28 Default implementation (S28
   reference_vs_spread.csv: picorv32 zu3eg 1.116 vs 1.117). The spread is counted twice for picorv32 and given to
   sha256/blake2s/sha512, whose own spread is below 8 %. Per-design sampling (audit s27alt.py): 16 nm running
   P5/P50/P95 0.93/1.61/2.23 % (S27: 0.87/1.44/2.05), largest P95 3.88 % (2.50), x population about 5.0 % (3.25);
   total index of the implementation factor 0.02 median, 0.54-0.56 in aes and picorv32. The paper's "placement and
   routing 28 %" is an artefact.
2. **kappa range in S27 starts at a short-time value** (2.41, 2,000-4,000 h) while the horizon is 10-20 y; at
   10 y S24 gives 2.99-3.76. With both fixes: 1.03/1.68/2.24 %, largest P95 3.94 %.
3. **'tight' did not reach |WNS| < 2 % of P [verified]:** zu3eg ends at 2.8-9.4 % after 4 passes (aes 0.318/4.191 =
   7.6 %); the paper and S28 text say otherwise. P - WNS is the critical delay of an implementation, not the
   shortest period the design meets (Default meets 10-23 % shorter periods).
4. **S23 Coutet 1.0 V evidence not separable from digitisation error:** the DC0 90 degC fitting-series points also
   come out at 0.31-0.61 of the model. Ebrahimi lower bounds enter as point values, not censored.
5. **Voltage-slope sentence wrong [verified]:** at 4.9 /V the factor at 1.05 V is 0.95, not 0.79-1.14; the slope rests
   on two 115 degC points (90 degC pairs: 5.39, -4.73, -2.57).
6. **Threshold sensitivity at 16 nm hidden behind a median:** S25 range -8.2 to +31.6 % (aes at 0.10).
7. **Idle implementation factor set to 1 without a measurement.**
8. **Headline running-workload margins use the Default implementation;** design medians are 3.82 % / 1.22 %.
9. Text errors: r by stress state up to 7.0/9.9 %; 103-113 candidate endpoints; hold CPPR error up to 10.4 ps;
   11.3 % is running workloads only (idle 12.4 %); 62 implementations with activity margin; 50 us simulations (not
   200 us); timing simulation 0.089 pp; Sobol shares are total indices; S22 activity_range degenerate.
10. S28 statistics are thin (n = 5 per Spearman; deterministic directives; Explore = Default on zu3eg).
11. Sound: S28 numbers reproduce; S28 path completeness holds (one implementation could rise 3.95 -> 4.08 %); the
    implementation spread is the same under the per-resource duty model and any threshold 0-0.10; 50-800 us
    simulation length changes the margin by <= 0.002 pp; Sobol estimators and dedup are correct.

## C. Proposed new studies

See the reply of 2026-10-31 (S29-S34, Vivado runs V1-V3). None is started before the user agrees.
