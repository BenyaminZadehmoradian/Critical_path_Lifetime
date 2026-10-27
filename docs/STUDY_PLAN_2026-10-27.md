# Study plan of 2026-10-27 (after the deep review)

Basis: `docs/review_2026-10-27/SYNTHESIS.md` and reviews R1-R7. Each study lives in
`studies/<ID>_<slug>/` with `REPORT.md` (dates, implementing Claude model, code commit, sources,
method, results, limitations), its results as CSV, and `study.json` (input and output SHA-256).
`studies/INDEX.csv` lists every study, new and retroactive. Library: `src/fpga_aging/studyrec.py`.

| ID | Study | Question | Kind | Depends on |
|---|---|---|---|---|
| S13 | Coutet 28 nm dynamic-stress data | What do Coutet Figs. 98-105 give for drift vs duty, stress frequency, and per edge? | digitisation of the thesis figures | - |
| S14 | 16 nm parameter re-derivation | g at the data-sheet VCCINT max (0.876 V), f_RO of the Sobas ROs, kappa at 16 nm, long-window DC0 | analysis of Sobas, DS925, ESREF 2025 | - |
| S15 | Element model v2 (activity) | Margin with the weight on kappa, a continuous duty law, toggle-frequency term, one margin method, match guards | re-analysis of all SAIF studies | S13, S14 |
| S16 | Inter-dataset drift amplitude at 28 nm | How far apart are Coutet, Slimani, Li, Gehrer, Bernstein, Ebrahimi at our conditions? | analysis of published data | S13 |
| S17 | Lifetime horizon and mission profiles | Margin for 10 y (AMD WP517), 11.4 y (Altera AN 950), 15 y / 12,000 h (AEC-Q100), ZVEI profile, 20 y | analysis | S14 |
| S18 | Uncertainty budget (Monte Carlo + Sobol) | Which assumption dominates the end-of-life margin, and what is its band? | analysis | S13-S17 |
| S19 | Path completeness (Lorenz 2010 bound) | Does the reported path set provably contain the aged worst path? | analysis of existing reports | S15 |
| S20 | Clock-edge and gated-clock paths | Do the designs have falling-edge or pulse-width-dependent paths (Krishnan 2010)? | analysis of existing reports | - |
| S21 | In-context clock tree (S10b) | Aged skew/hold with a routed BUFG tree and a gated clock | Vivado | S15 |

Kept from the plan of 2026-10-24: S1 (lutgrid) stays defined; the reviews rank it low (the 0.30 ns class
does not change the margin), so it runs last if at all.

Corrections that are not studies (factual errors listed in SYNTHESIS.md section 4) are made in the
parameter files, code and documents together with the study that needs them, and each report lists
the corrections it depends on.

## Status (2026-10-27)

| ID | status | record |
|---|---|---|
| S13 | complete | studies/S13_coutet_dynamic_stress |
| S14 | complete | studies/S14_usp_parameters |
| S15 | complete | studies/S15_element_model_v2 |
| S16 | complete | studies/S16_interdataset_28nm |
| S17 | complete | studies/S17_horizon_profiles |
| S18 | complete | studies/S18_uncertainty_budget |
| S19 | complete | studies/S19_path_completeness |
| S19b | complete: run 20261027T153721Z_nworst; further paths shift the aged worst slack by <= 0.62 ps | studies/S19b_nworst |
| S20 | complete | studies/S20_clock_edges |
| S21 | complete: runs 20261027T113555Z (zu3eg, incontext-1) and 20261027T133615Z (a35t, incontext-2); skew change <= 1 % of setup-slack loss, no aged hold violation | studies/S21_incontext_clock |

Retroactive records of the earlier studies (RUN1-6, C1-C11, LUTARC1, LUTCTX1, S1-S12): scripts/retro_records.py,
studies/<ID>_*/; every record is listed in studies/INDEX.csv and checked by tests/test_studies.py.
