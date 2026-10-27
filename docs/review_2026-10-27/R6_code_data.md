# R6. Code, data, firmware and supplementary material released with the sources (review of 2026-10-27)

Scope: every entry of `sources/INDEX.md` (153 rows), the three theses (Coutet 2020, Naouss 2016, Sobas 2023)
and the three patents that are in `sources/` but not in the index: 159 documents in total. Builds on
`docs/CODE_AND_DATA.md` (2026-10-17), `docs/RELATED_CODE_REVIEW_2026-10.md` and
`docs/review_2026-10-26/B_code.md`. Results from those reviews are not repeated here except where this pass
updates or corrects them (§3). Related repositories that do not belong to a listed source (Gerabaldi,
OpenSTA, prjxray/prjuray, PROCEED-LT and others) are covered in B_code and are left out of this report.

## 0. Method

* (a) Full-text search of all 153 `sources/txt/*.txt` with `grep -a` (one file, `babaei2026_tches_...txt`,
  is classed as binary by grep and was searched with `-a`). Patterns: github, gitlab, zenodo, figshare,
  10.5281, osf.io, bitbucket, sourceforge, supplementar*, "data availability", "open source",
  "publicly available", "made available", "available at/on/from", "upon/on request", hal, arxiv, http, www.
  IEEE/Elsevier footer lines were removed. Every hit was read in context. Every "Data availability"
  statement is quoted with its line number in `sources/txt/` (l. = line).
* Six index entries have **no PDF in `sources/`** (`emre2012`, `jedec2025_jesd88g`, `mohanty2017`,
  `sobas2022_..._hal`, `xu2013`, `xu2014`). They could not be text-searched. INDEX marks them as not
  relevant or as duplicates.
* (b) Web search (Exa) for every measurement or FPGA paper not covered by the earlier passes: about 25
  queries (first author + title keywords + github/code/data, plus group pages). I also queried the HAL API
  for annex files of the three theses, Sobas ESREF 2025 and Bernstein 2017, the TCHES article page and the
  IACR artifact index for Babaei 2026, the Zenodo API, and the figshare API.
* (c) Verification: `git ls-remote` for every repository named here. Shallow clones into
  `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/repos/<name>` (ro-pr-fw,
  fpga-ro-data, ManAge, Tunable-TDC, short_circuit_aging). Downloaded code was read and **not executed**.
  The GitHub org-listing API is closed to this session (HTTP 403 "sessions are bound to their configured
  repositories"), so I could not enumerate repositories per organisation.
* "none" in the table means: no statement in the full text and, where marked, nothing found by the web
  search. It does not prove that nothing exists.

## 1. Summary

* **Works whose authors released code or data (stated in the paper or released by the same authors): 8 distinct works in 9 table rows, out of 159 documents.**
  These are Cook TRETS 2022 (+ preprint) and the Cook 2024 PhD thesis (short_circuit_aging);
  Hesselbarth HOST 2018 (Fraunhofer fpga-ro-data + S3 archive); Herkle HOST 2019 (ro-pr-fw + OPARU);
  Lanzieri DSD 2024 and arXiv 2024 (figshare; the release is not cited in the papers); Babaei FCCM 2024
  (ManAge); Klemme TCSI 2021 (opensource.mlcad.org, stated but unreachable).
* Linked through the paper but not the paper's own release: 6. Drewes ASPLOS 2024 uses the open-source
  KastnerRG/Tunable-TDC. Babaei FPL 2022 and Babaei TCHES 2026 are implemented in ManAge. Gaskin FPL 2020
  shares its method with short_circuit_aging. Cook ICFPT 2022, Ramadan 2024, Iyer 2024 and Klemme 2022a/b
  use only third-party benchmark designs.
* Data-availability statements that **refuse** data: Coutet MR 2023, Sobas MR 2022, Sobas MR 2023, Sobas
  Micromachines 2024, Naouss MR 2026 and Zhang MR 2026 ("confidential" or "no permission"). **On request**:
  Sobas MR 2026, Guo MR 2026, Diaz-Fortuny Micromachines 2024. So all three same-node model sources (LIRMM:
  Coutet, Sobas, Naouss) are closed, but two of them (Sobas 2026, and Guo 2026, which also cites Coutet)
  offer data "on request".
* **None of the released code or data gives a parameter we lack** (dynamic-stress weight,
  duty/frequency dependence, routing-vs-LUT ratio, per-edge data at 28 or 16 nm). The released data sets
  are fresh-silicon RO populations (28 nm XC7A35T, XC7Z010) and field-aged 40 nm Virtex-6 RO counts.
  The released tools are stressor/characterisation flows that need a board.

## 2. Table of all sources

Legend: **bold** = released code/data. "n/a" = vendor document, standard or patent (no code expected).
"not web-searched" = device-physics, ASIC or statistics paper with no statement in the full text; I gave
priority to measurement and FPGA papers for the web search, as the brief asks.

| # | Source (sources/<file>.pdf) | Code/data released |
|---|---|---|
| 1 | `acharya2025_tdmr_daas-aging-sta` | none (no statement in full text; web search: none found) |
| 2 | `aec2023_q100-revj` | n/a (vendor/standard document) |
| 3 | `aguirre-morales2018_mr_fpga-long-term-reliability` | none (no statement in full text; web search: none found) |
| 4 | `aguirre-morales2021_mr_statistical-reliability` | none (no statement in full text; web search: none found) |
| 5 | `alencar2026_sbcci_burn-in-thermal-fpga` | none (no statement in full text; web search: none found) |
| 6 | `altera-an950-2026.02.03_temperature-excursions` | n/a (vendor/standard document) |
| 7 | `altera-rr69-2025_reliability-monitoring-report` | n/a (vendor/standard document) |
| 8 | `amd-ds181-v1.27.1_artix7-datasheet` | n/a (vendor/standard document) |
| 9 | `amd-ds923-v1.20_virtexusp-datasheet` | n/a (vendor/standard document) |
| 10 | `amd-ds925-v1.30_zynqusp-datasheet` | n/a (vendor/standard document) |
| 11 | `amd-ug116-v10.21_device-reliability-report` | n/a (vendor/standard document) |
| 12 | `amd-ug474-v1.9_7series-clb` | n/a (vendor/standard document) |
| 13 | `amd-ug835-v2026.1_vivado-tcl` | n/a (vendor/standard document) |
| 14 | `amd-ug900-v2026.1_logic-simulation` | n/a (vendor/standard document) |
| 15 | `amd-ug901-v2026.1_synthesis` | n/a (vendor/standard document) |
| 16 | `amd-ug903-v2026.1_constraints` | n/a (vendor/standard document) |
| 17 | `amd-ug904-v2026.1_implementation` | n/a (vendor/standard document) |
| 18 | `amd-ug905-v2023.2_hierarchical-design` | n/a (vendor/standard document) |
| 19 | `amd-ug906-v2026.1_design-analysis` | n/a (vendor/standard document) |
| 20 | `amd-ug907-v2026.1_power` | n/a (vendor/standard document) |
| 21 | `amd-ug912-v2026.1_properties` | n/a (vendor/standard document) |
| 22 | `amd-wp517-v1.0_excursion-temperatures` | n/a (vendor/standard document) |
| 23 | `amd-wp532-v1.0_ml-routing-delay-estimation` | n/a (vendor white paper; the model is inside Vivado) |
| 24 | `amouri2012_fpl_high-level-aging-estimation` | none (no statement in full text; web search: none found) |
| 25 | `amouri2012_fpt_routing-aging` | none (no statement in full text; web search: none found) |
| 26 | `amouri2014_fpl_aging-effects-experimental` | none (no statement in full text; web search: none found) |
| 27 | `amouri2015_phd-kit_fpga-degradation` | none (no statement in full text; web search: none found) |
| 28 | `amouri2015_phdforum_overview` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 29 | `arasu2014_isqed_asymmetric-clock-aging` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 30 | `babaei2022_fpl_clock-phase-shifting` | none stated; the phase-shift method is implemented in ManAge (`experiment/clock_manager.py:34`) |
| 31 | `babaei2024_fccm_manage` | **github.com/FPGA-Research-Manchester/ManAge** @7858997 (Apache-2.0); URL not in paper text |
| 32 | `babaei2026_tches_hotspot-aging-ultrascale` | none stated, no TCHES artifact; ManAge has the stress/recovery driver `Ageing_Experiment/Ageing.py` but no data |
| 33 | `bender2020_mr_finfet-fpga-mtol` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 34 | `bender2023_irps_finfet-variation-bti` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 35 | `bernstein2017_mr_mtol-28nm` | none (HAL hal-01622781 holds only the PDF) |
| 36 | `bernstein2025_micromachines_power-law-plotting` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 37 | `bernstein2026_micromachines_bti-hidden-order` | none: "No new data were created" (txt l.641) |
| 38 | `bernstein2026_mr_nonconstant-n-bti` | none: "No data was used" (txt l.736-738) |
| 39 | `cao2014_tcad_cross-layer-reliability` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 40 | `chang2024_icsict_wafer-level-ro-finfet` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 41 | `chen2024_todaes_wages-analog-aging` | none (web: no repository) |
| 42 | `cho2024_patent-us20240137016_adaptive-clock-gating-duty` | n/a (patent) |
| 43 | `cook2022_icfpt_cloning-ro-puf` | none of own; workload = third-party github.com/progranism/Open-Source-FPGA-Bitcoin-Miner (txt l.508; HEAD fd76bc9) |
| 44 | `cook2022_trets_nonuniform-aging-short-circuits` | **github.com/byuccl/short_circuit_aging** (stated in paper, txt l.414) @977da82, MIT |
| 45 | `cook2022_trets_nonuniform-aging-short-circuits_preprint` | **same repo** (stated, txt l.508) |
| 46 | `cook2024_fpl_lut-routing-aging-28nm` | none (RapidWright named, no code/data link; web: none) |
| 47 | `cook2024_phd-byu_intra-die-variation` | **same repo** (stated, txt l.2295-2296); no FPL-2024 stressor code, no data |
| 48 | `coutet2023_mr_28nm-bti-hci` | none: "The data that has been used is confidential." (txt l.568-571) |
| 49 | `diaz-fortuny2023_irps_odometer-dynamic-stress` | none (no statement in full text; web search: none found) |
| 50 | `diaz-fortuny2024_micromachines_ro-reliability` | on request: "Data can be provided upon request." (txt l.3219) |
| 51 | `dogan2014_dft_recycled-fpga-aging` | none (no statement in full text; web search: none found) |
| 52 | `drewes2024_asplos_pentimento` | none of own; uses open-source sensor [18] **github.com/KastnerRG/Tunable-TDC** @790efd8 (no licence; its Zenodo DOI 10.5281/zenodo.7338328 was deleted by Zenodo) |
| 53 | `ebrahimi2016_date_path-selection-sensors` | none (no statement in full text; web search: none found) |
| 54 | `ebrahimi2020_tc_lut-input-reordering` | none (no statement in full text; web search: none found) |
| 55 | `ebrahimi2020_tcad_representative-critical-paths` | none (no statement in full text; web search: none found) |
| 56 | `emre2012_sips_stt-ram-reliability` | not checked: PDF not in sources/ (INDEX lists it as not relevant or duplicate) |
| 57 | `firouzi2015_todaes_representative-critical-path` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 58 | `gaskin2020_fpl_accelerated-aging-short-circuits` | none stated (txt names RapidWright only); group repo short_circuit_aging covers the method |
| 59 | `gehrer2015_reconfig_ro-puf-aging-zynq` | none (no statement in full text; web search: none found) |
| 60 | `ghaderi2017_tc_sensible` | none (no statement in full text; web search: none found) |
| 61 | `ghavami2021_fpl_maple` | none; built on COFFE/VTR (third-party tools) |
| 62 | `grossi2019_jetta_bti-clock-deskew` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 63 | `guo2014_dac_accelerated-self-healing` | none (no statement in full text; web search: none found) |
| 64 | `guo2016_aspdac_proactive-rejuvenation` | none (no statement in full text; web search: none found) |
| 65 | `guo2026_mr_ropuf-ea-gamma` | on request (txt l.504-507) |
| 66 | `herkle2019_host_ro-puf-zynq` | **data+framework** promised on uni-ulm page (txt l.680-686); OPARU 10.18725/OPARU-14107 (CC BY 4.0); **github.com/IFM-Ulm/ro-pr-fw** @b091f03 (GPL-3.0) |
| 67 | `hernandez-martinez2022_tetc_svr-rul` | none (author manuscript in Liverpool/Pisa repositories, paper only) |
| 68 | `hesselbarth2018_host_ro-puf-28nm` | **data**: science.robert-hesselbarth.de/2018fpga-ro-data (stated §VI, txt l.574) -> now S3 aisecresearchdata; **github.com/Fraunhofer-AISEC/fpga-ro-data** @f7ce26a |
| 69 | `hsu2018_iirw_ro-lifetime-finfet` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 70 | `intel-wp01139_fpga-timing-models` | n/a (vendor/standard document) |
| 71 | `iyer2024_icfpt_versal-timing-margin` | none of own; workloads github.com/preusser/q27, mih0/FPGA Mining AWS (refs [27],[28]) |
| 72 | `jedec2016_jep122h_failure-mechanisms` | n/a (vendor/standard document) |
| 73 | `jedec2025_jesd88g_dictionary` | not checked: PDF not in sources/ (INDEX lists it as not relevant or duplicate) |
| 74 | `karapetyan2015_vlsidat_aging-aware-sta` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 75 | `karimi2016_dft_ml-nbti-prognosis` | none; uses open Nangate 45 nm library (third party) |
| 76 | `kerber2020_tdmr_ro-reliability` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 77 | `khaleghi2019_tvlsi_routing-aging` | none; built on VTR 7.0 / COFFE (txt l.101, 614) |
| 78 | `khaleghi2020_icfpt_routing-operating-conditions` | none; built on COFFE + PTM |
| 79 | `kiamehr2011_fpt_lut-nbti-pbti` | none (no statement in full text; web search: none found) |
| 80 | `kishita2025_irps_ultra-long-bti-distribution` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 81 | `klemme2021_tcsi_ml-reliability-libraries` | stated: opensource.mlcad.org (abstract, txt l.36-37) - **unreachable** (proxy: connection failed, 2026-10-27) |
| 82 | `klemme2022a_tcsi_scalable-ml-aging` | none of own; benchmark github.com/pulp-platform/regression_tests (third party) |
| 83 | `klemme2022b_tcsi_ml-aging-libraries` | none of own; same third-party PULP benchmark |
| 84 | `kobayashi2023_irps_7nm-ultra-long-bti` | none (no statement in full text; web search: none found) |
| 85 | `koppaetzky2016_date_rt-level-aging-timing` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 86 | `krishnan2010_iedm_product-drift-nbti` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 87 | `lai2014_jetcas_bti-gater` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 88 | `lanzieri2024_arxiv_switching-frequency-prognosis` | not stated in paper; same figshare sets; forecasting code not public |
| 89 | `lanzieri2024_dsd_xfel-propagation-delay` | not stated in paper; later **figshare 10.6084/m9.figshare.29950100.v1 / 29949176.v1** (CC BY 4.0); firmware not public |
| 90 | `lanzieri2025_csur_ageing-detection-review` | none (review) |
| 91 | `leong2013_fpl_local-aging-sensors` | none (no statement in full text; web search: none found) |
| 92 | `li2022_sensors_7series-aging` | none (no data-availability statement; PMC9227486 has no supplement) |
| 93 | `liu2017_tr_model-uncertainty-adt` | none (re-analyses published ADT data, [21] Table IV-V) |
| 94 | `lorenz2009_iolts_aging-timing-nbti-hci` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 95 | `lorenz2010_iccad_gate-macro-cell-aging` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 96 | `lu2013_irps_ibm-field-bti-monitor` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 97 | `mahapatra2014_irps_nbti-universality` | none (no statement in full text; web search: none found) |
| 98 | `miyake2019_prdc_in-field-delay-test` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 99 | `mohanty2017_tvlsi_rtn-random-seed` | not checked: PDF not in sources/ (INDEX lists it as not relevant or duplicate) |
| 100 | `mottaghi2020_tr_aging-mitigation` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 101 | `naouss2015_mr_low-cost-test-bench` | none (no statement in full text; web search: none found) |
| 102 | `naouss2016_fpl_lut-nbti` | none (no statement in full text; web search: none found) |
| 103 | `naouss2016_mr_lut-hci` | none (no statement in full text; web search: none found) |
| 104 | `naouss2026_mr_duty-cycle-bti-lut` | none: "confidential" (txt l.726-729) |
| 105 | `narwariya2025_tcad_gpr-ic-age` | none (no statement in full text; web search: none found) |
| 106 | `nogueira2025_sbcci_auto-tuning-aging-sensor` | none (no statement in full text; web search: none found) |
| 107 | `ramadan2024_access_asymmetric-clock-tree` | none of own; workload github.com/jbush001/NyuziProcessor (third party, txt l.402) |
| 108 | `ramadan2025_vlsisoc_mission-profile-aging` | none of own; workload CV32E40P (third party) |
| 109 | `ramey2014_irps_bti-recovery-22nm` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 110 | `reisinger2010_iirw_bti-recovery` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 111 | `sangani2023_irps_mobility-bti-ro-28nm` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 112 | `sangani2023_tdmr_ro-bti-28nm` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 113 | `sato2014_prdc_nbti-tolerant-ro` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 114 | `sengupta2014_aspdac_ro-circuit-aging` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 115 | `sengupta2017_tcad_ro-sensor-circuit-aging` | none (no statement in full text; web search: none found) |
| 116 | `slimani2017_mr_artix7-ageing` | none (no statement in full text; web search: none found) |
| 117 | `sobas2022_mr_16nm-test-bench` | none: "The authors do not have permission to share data." (txt l.327-329) |
| 118 | `sobas2022_mr_16nm-test-bench_hal` | not checked: PDF not in sources/ (INDEX lists it as not relevant or duplicate) |
| 119 | `sobas2023_mr_16nm-static-dynamic-bti` | none: "confidential" (txt l.400-402) |
| 120 | `sobas2024_micromachines_16nm-model` | none: "Data are contained within the article. For reasons of confidentiality..." (txt l.1551) |
| 121 | `sobas2025_esref_20000h-hal` | none (HAL record hal-05323090 holds only the PDF) |
| 122 | `sobas2026_mr_20000h-extrapolation` | on request: "Data will be made available on request." (txt l.385-387) |
| 123 | `srinivasan2006_dac_flaw` | none |
| 124 | `srinivasan2008_tdsc_fpga-lifetime` | none; uses JBits/VPR (txt l.359, 568) |
| 125 | `stott2009_fpt_lut-degradation` | none (no statement in full text; web search: none found) |
| 126 | `stott2010_fpga_degradation-measurement-modelling` | none (no statement in full text; web search: none found) |
| 127 | `stott2010_fpl_degradation-mitigation` | none (no statement in full text; web search: none found) |
| 128 | `su2018_irps_intel-22ffl-reliability` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 129 | `sutaria2014_dac_bti-random-stress-waveforms` | none (no statement in full text; web search: none found) |
| 130 | `sutaria2014_tdmr_aging-statistics-td` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 131 | `sutaria2015_irps_duty-cycle-shift-28nm` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 132 | `sutaria2015_tdmr_accelerated-aging-feedback` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 133 | `sutaria2020_irps_reconfigurable-aging-circuits` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 134 | `velamala2012_cicc_aging-dvs-log-model` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 135 | `velamala2012_dac_physics-matters-statistical-aging` | none (no statement in full text; web search: none found) |
| 136 | `velamala2012_irps_aging-statistics-td` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 137 | `velamala2013_irps_log-bti-dynamic` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 138 | `velamala2013_tdmr_asymmetric-aging-nbti` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 139 | `velamala2013_ted_statistical-bti-td` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 140 | `vijayan2018_tcad_runtime-stress-delay-prediction` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 141 | `wang2015_tvlsi_interconnect-length-bti-hci` | none (no statement in full text; not web-searched: device/ASIC/model paper) |
| 142 | `xilinx-wp224-v1.1_nbti-90nm` | n/a (vendor/standard document) |
| 143 | `xilinx-wp256-v1.2_sub-40nm` | n/a (vendor/standard document) |
| 144 | `xu2013_essderc_stt-mtj-spice` | not checked: PDF not in sources/ (INDEX lists it as not relevant or duplicate) |
| 145 | `xu2014_sse_stt-mtj-compact-model` | not checked: PDF not in sources/ (INDEX lists it as not relevant or duplicate) |
| 146 | `yabuuchi2010_fpt_nbti-guardband` | none (no statement in full text; web search: none found) |
| 147 | `yabuuchi2012_ipsj_routing-nbti` | none (web: open PDF on J-STAGE; author doctoral thesis www-vlsi.es.kit.ac.jp/thesis/doctor/pdf/yabuuchi.pdf - text only, no code/data) |
| 148 | `ye2024_tcad_ts-gnn-aging-sta` | none (accepted manuscript on Loughborough figshare 24877263 = paper only, no code/data) |
| 149 | `yu2010_fpt_process-variation` | none (author PDFs at cse.cuhk.edu.hk / cel.eng.sydney.edu.au, paper only) |
| 150 | `yu2012_tr_bayesian-model-averaging-alt` | none (re-analyses published CMOS IC data) |
| 151 | `zhang2026_mr_atan-gnn-aging-sta` | none: "confidential" (txt l.515-518) |
| 152 | `zick2014_fpl_lut-burn-in` | none (no statement in full text; web search: none found) |
| 153 | `zvei2015_robustness-validation-handbook` | n/a (vendor/standard document) |
| 154 | `coutet2020_thesis` | none (HAL tel-03352879: PDF only) |
| 155 | `naouss2016_thesis` | none (HAL tel-01412351: PDF only) |
| 156 | `sobas2023_thesis` | none (HAL tel-04400829: PDF only) |
| 157 | `azizi2015_patent-us8977998_eol-pessimism-removal` | n/a (patent) |
| 158 | `duong2011_patent-us7979834_timing-degradation-prediction` | n/a (patent) |
| 159 | `subbareddy2025_patent-us12216150_on-die-aging-timing` | n/a (patent) |

## 3. Detailed sections: sources with code or data

The use classes are those of the brief: (i) reproduce a number we use; (ii) validate our method; (iii) give
a parameter we lack; (iv) nothing.

### 3.1 Cook et al. TRETS 2022 (+ preprint), Cook PhD 2024; Gaskin FPL 2020 (same method), all BYU
* Statement: "They can be found at https://github.com/byuccl/short_circuit_aging"
  (`cook2022_trets_...txt` l.414; preprint l.508; thesis l.2295-2296: "designs have been released on GitHub").
* Verified: `git ls-remote` HEAD 977da82 (2024-05-19), unchanged since the 2026-10-17 pin. Licence MIT
  (`LICENSE.txt`). Java, RapidWright.
* Content: `src/edu/byu/shortCircuits/shorts/ShortTools.java:24,30` `createShort(Design, Site, Site, BEL,
  BEL, String shortedNode)` and `:48,125,158` `findShorts(...)`. Two drivers with opposite constants are put
  on one routing node. Examples are in `examples/SimpleShortedDesign.java` and `ManualShortedDesign.java`.
  There is no measurement data, no RO or characterisation design, and no code for the FPL 2024 /
  thesis-chapter LUT and routing stressors. A search of the repository for "toggle", "duty" and "freq"
  finds nothing: the stress is DC only.
* Use: **(iv)** for numbers. As method it confirms that the BYU accelerated-ageing designs are plain
  bitstream manipulations on XC7A35T/XC7S50. That is not usable in our flow (no board).
* Note: Gaskin 2020 and Cook FPL 2024 name RapidWright but no URL. Their stressors (FPL 2024: "aging rate by
  over 2x" from signal/LUT configuration, abstract) would be the closest thing to a duty-dependence data
  set on 28 nm, but they are not public.

### 3.2 Hesselbarth et al. HOST 2018 (Fraunhofer AISEC)
* Statement §VI "Availability": "The raw RO frequency data is publicly available at
  science.robert-hesselbarth.de/2018fpga-ro-data" (txt l.572-575). Verified on 2026-10-27: that URL
  redirects (HTTP 200) to `s3.eu-central-1.amazonaws.com/aisecresearchdata/2018fpga-ro-data/index.html`.
  GitHub mirror `Fraunhofer-AISEC/fpga-ro-data`, HEAD f7ce26a (2018-07-12), unchanged. No licence file.
* Content (README l.4, 28, 31): XC7A35T-1CPG236C; temperature set: 50 FPGAs at 5-55 degC ambient; evaluation-
  time set: 217 FPGAs at room temperature; HDF5 via git-lfs, plus placement CSVs.
* Use: **(i)** done: the 217-device die-to-die spread of 4.7 % and the cross-campaign floor were reproduced
  in RELATED_CODE_REVIEW §2.3. **(ii)** partly: our exact part, so it can serve as the silicon side of a
  Vivado-vs-silicon test once the RO is rebuilt (the netlist is not in the repository). **(iii)** none:
  fresh devices only, so no ageing, duty or edge data.

### 3.3 Herkle et al. HOST 2019 (Ulm)
* Statement: "We will make the framework and the measurement data used in this work accessible on our
  institute homepage" (txt l.680-686). That page now redirects to the "finished projects" page (HTTP 200).
  Data: OPARU 10.18725/OPARU-14107 (CC BY 4.0, 5 zips, 0.53-0.60 GB each, listed on OPARU).
  Code: `IFM-Ulm/ro-pr-fw` HEAD b091f03 (2020-04-01), GPL-3.0 (`License.md`), unchanged.
* Content re-checked: `tcl/impl_place_route_ro4.tcl:45-48` FIXED_ROUTE of the four RO nets (D->C5, C->B6,
  B->A4, A->D1); `:51` sets `fixed_route` on `$net_1` again with only the feedback branch (B->D6), which
  overwrites line 47; the same pair recurs in all eight tile/slice variants (`:57/61, 74/78, 84/88, 101/105, 111/115, 128/132, 138/142`). `tcl/impl_extract_ro4.tcl:26-47` reads
  `FAST_MIN/FAST_MAX/SLOW_MIN/SLOW_MAX` of `get_net_delays -filter "NAME =~ *$lut_name*"`: net delays only,
  no LUT arcs. `matlab/import_netdelays.m:39` passes `delimiter` to `textscan`, but line 30 is only a
  comment, so the variable is never defined.
* **Correction to RELATED_CODE_REVIEW §1**: that review cites the extraction as `impl_extract_ro4.tcl:179-200`,
  but the file has 103 lines; the extraction is at lines 26-47. The bug statements themselves are confirmed.
* Use: **(ii)** as before (Vivado-vs-silicon on 28 nm 7-series fabric, study C8/S9; needs the user's Vivado).
  **(iii)** none: fresh devices.

### 3.4 Lanzieri et al. DSD 2024 and arXiv:2412.15720 (DESY XFEL)
* The paper texts do not mention the data release. The DSD text names only the "open source DESY FPGA
  Framework" (`lanzieri2024_dsd...txt` l.172; arXiv l.193). Data: figshare 10.6084/m9.figshare.29950100.v1.
  The figshare API on 2026-10-27 gives the title "Ring Oscillator Measurements for Long-term Study of
  Propagation Delay", CC BY 4.0, files `ro_measurements_summer_shutdown_2024.parquet` and
  `ro_measurements_winter_shutdown_2023.parquet`. The second set (29949176.v1) was not re-queried.
  Firmware and forecasting code are not public (B_code §1.2).
* Use: **(i)** done (CODE_AND_DATA §2: -0.0496 % reproduced exactly). **(ii)** weak field check (40 nm
  Virtex-6). **(iii)** none: no temperature, voltage or activity columns, so no duty or edge information.

### 3.5 Babaei & Koch FCCM 2024 (ManAge); also FPL 2022 and TCHES 2026 (same group)
* `FPGA-Research-Manchester/ManAge` HEAD 7858997 (2024-09-18), Apache-2.0. None of the three paper texts
  gives the URL (the FCCM text only names "ManAge"). There is no TCHES artifact: the TCHES article page and
  the IACR artifact index for 2026 do not list one.
* **New finding** (not in the earlier reviews): `ManAge/Ageing_Experiment/Ageing.py` (106 lines) is the
  driver for the stress/recovery protocol of the hotspot experiment. `heatup()` programs the RO (heater)
  bitstream and waits `burning_time` (hours, `:28-31`, `:61-64`). `recovery()` programs a blank bitstream
  and waits `recovery_time` (minutes, `:66-69`). `characterize()` runs `run_experiment.py run ... -RFB -t 220`
  (`:96`), i.e. rising, falling and both transitions (`run_experiment.py:30-32`; `-t` is a UART read timeout
  of 220 s, `:34`). It has no default timings, no heater design, no temperature log data and no results.
  The phase-step formula is `sps = 1/(56*fvco)` (`experiment/clock_manager.py:34`), which matches the FPL
  2022 method. `tcl/` holds only bitstream generation, programming and `log_temp.tcl`; the flow does not
  extract Vivado timing.
* Use: **(iv)** for numbers. The separate rising/falling characterisation is the right instrument for the
  16 nm edge asymmetry (Babaei 2026: 1.14-2.6x, per INDEX), but no per-edge data are released. **(iii)**
  would need the authors' data, which is not public.

### 3.6 Drewes et al. ASPLOS 2024 (Pentimento) -> KastnerRG/Tunable-TDC
* The paper releases nothing of its own. It uses "the open-source Tunable Dual-Polarity TDC [18]"
  (`drewes2024...txt` l.192; ref [18] = Drewes et al. FPGA'23). The FPGA'23 paper gives
  `https://github.com/KastnerRG/Tunable-TDC` (web: isfpga23 PDF, footnote 1). Verified: HEAD 790efd8
  (2022-05-11). **No licence file.** The Zenodo DOI 10.5281/zenodo.7338328 that indexers list for this
  repository returns HTTP 410: "Spam record, removed by Zenodo staff" (removed 2022-12-13).
* Content: `burn/ip/carrycross/carry.v:3-5` `module carry #(parameter C_OUT_WIDTH=1024, C_SYNC_DEPTH=2)`, a
  CARRY4 delay line (`:63-64`). It also has HLS pulse/phase generators (`burn/ip/pulsegen`, `burn/ip/phase`),
  PYNQ-Z1/Z2 builds for Vivado 2018.2 with committed bitstreams (`burn/z1/picorv/picorv32.bit`), and a
  notebook with a side-channel trace (`notebooks/sds_trace_data.dat`). A search for "aging" or "bti" finds
  nothing: no BTI measurement code or data. The Pentimento AWS F1 / ZCU102 routing BTI data are not public.
* Use: **(iv)**. It would only matter for a future board test (a dual-polarity per-edge route measurement on
  Zynq-7000).

### 3.7 Klemme & Amrouch TCSI 2021
* Statement: "Our machine learning implementation for standard cell library characterization is publicly
  available. Download: https://opensource.mlcad.org" (txt l.35-37). On 2026-10-27 curl got no HTTP response
  (code 000). B_code reported the same (proxy connect refused). **Not checked.** Even if obtained, it is
  ASIC Liberty characterisation (use class iv).

### 3.8 Third-party designs only (no release by the authors)
Cook ICFPT 2022: bitcoin miner from `github.com/progranism/Open-Source-FPGA-Bitcoin-Miner` (txt l.508;
ls-remote HEAD fd76bc9). Iyer ICFPT 2024: refs [27] `github.com/preusser/q27`, [28] "mih0/FPGA Mining AWS".
Ramadan Access 2024: NyuziProcessor (txt l.402). Klemme 2022a/b: `pulp-platform/regression_tests`.
These are workloads, so use class (iv). Only one thing could matter: the Cook ICFPT 2022 workload ages the
fabric "without recovery" (INDEX). It is a public design whose activity could be simulated in xsim to give
a SAIF for comparison with their measured ageing, but the measured data are not public.

## 4. Statements that close the same-node model sources (quoted)
| Source | Statement (txt line) |
|---|---|
| Coutet MR 2023 (28 nm model) | "The data that has been used is confidential." (l.571) |
| Coutet thesis 2020 | none; HAL tel-03352879 holds only `COUTET_JULIEN_2020.pdf` (HAL API) |
| Sobas MR 2022 | "The authors do not have permission to share data." (l.329) |
| Sobas MR 2023 (static/dynamic, recovery) | "The data that has been used is confidential." (l.402) |
| Sobas Micromachines 2024 | "Data are contained within the article. For reasons of confidentiality, we cannot provide any further details on the data." (l.1551-1552) |
| Sobas ESREF 2025 (HAL) | no statement; HAL hal-05323090 holds only the PDF |
| **Sobas MR 2026 (20,000 h)** | "Data will be made available on request." (l.387) |
| Sobas thesis 2023 | none; HAL tel-04400829 PDF only |
| Naouss MR 2026 (duty law) | "The data that has been used is confidential." (l.729) |
| Naouss thesis 2016 | none; HAL tel-01412351 PDF only |
| **Guo MR 2026 (RO-PUF Ea/gamma)** | "Data will be made available on request." (l.507) |
| **Diaz-Fortuny Micromachines 2024** (28 nm static vs dynamic RO) | "Data can be provided upon request." (l.3219) |

## 5. Ranked findings

1. **No public code or data set from any listed source provides the dynamic-stress weight, the
   duty/frequency dependence, the routing/LUT degradation ratio or per-edge ageing at 28 or 16 nm.** The
   dominant uncertainty of the project (the dynamic weight) cannot be closed from released material. The
   in-hand route is still Coutet thesis Figs. 98-104 (BRIEF "open").
2. **Three "on request" statements are the only open doors to measured data relevant to our parameters:**
   Sobas MR 2026 (16 nm, 20,000 h, would test the 16 nm extrapolation directly), Diaz-Fortuny Micromachines
   2024 (28 nm HKMG static vs dynamic RO, S13), Guo MR 2026 (Ea/gamma cross-check, S14). A request to the
   authors is the only action. It is outside the review, and any data obtained would count as
   "cited/communicated data", which the owner must accept under the no-guess rule.
3. The released data sets that are usable are unchanged: Fraunhofer XC7A35T (217 devices, fresh), Ulm
   XC7Z010 (19 boards, fresh; RO netlist with fixed routes), XFEL figshare (40 nm, field-aged). All three
   repositories are still at the pinned commits (ls-remote 2026-10-27). They support (i) and (ii) only.
4. **ManAge contains the stress/recovery driver of the Babaei hotspot experiment** (`Ageing.py`) and the
   separate rising/falling characterisation (`run_experiment.py:30-32`). It is the right method for 16 nm
   per-edge data but releases no data. A request to the Manchester/Heidelberg group for the TCHES 2026 per-
   resource rising/falling degradation would be the only route to measured 16 nm edge asymmetry with
   routing/LUT separation (it would bear on kappa and r at 16 nm).
5. Corrections and bookkeeping: (a) the ro-pr-fw extraction is at `impl_extract_ro4.tcl:26-47`, not
   `:179-200` (RELATED_CODE_REVIEW §1). (b) The Zenodo record of Tunable-TDC was deleted as spam; cite the
   GitHub repository with its commit instead. (c) Hesselbarth's own URL now redirects to the AISEC S3
   archive, so cite the S3 archive or the GitHub repository. (d) Klemme's opensource.mlcad.org is still
   unreachable. (e) Tunable-TDC and the Fraunhofer repository have no licence file: cite them only, do not
   redistribute.
6. Bugs and questionable points in released code (all re-verified): ro-pr-fw overwrites the A4 loop
   branch's FIXED_ROUTE (`impl_place_route_ro4.tcl:47` vs `:51`, repeated in all 8 variants up to `:138/142`); its extraction has net
   delays only, no LUT arcs (`impl_extract_ro4.tcl:26-47`); `import_netdelays.m:39` uses an undefined
   `delimiter`. ManAge's `Ageing.py` exits on any subprocess error without logging the elapsed stress time
   (`:53-56`, `:99-102`), so an interrupted run loses its stress record. That is a reproducibility risk
   for their data, not for ours.

## 6. Could not be checked
* `opensource.mlcad.org` (Klemme 2021): no HTTP response.
* GitHub organisation listings (byuccl, FPGA-Research-Manchester, KastnerRG, IFM-Ulm, Fraunhofer-AISEC):
  the API is closed to this session, so other repositories of these groups could only be found via the web
  search.
* Six index entries without a local PDF (§0).
* About 43 device-physics, ASIC and statistics papers were checked by full-text search only (marked "not
  web-searched"). For industrial device papers (Intel, GF, IBM, TI, imec IRPS) a data release is unlikely,
  but I did not verify it.
* OPARU and figshare 29949176: not re-downloaded (already analysed in CODE_AND_DATA / RELATED_CODE_REVIEW).
