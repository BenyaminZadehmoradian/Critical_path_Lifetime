# B. Public code and datasets for FPGA ageing, ageing-aware STA, ML degradation predictors and Vivado activity tooling (review of 2026-10-26)

Scope and rules. This pass builds on `docs/RELATED_CODE_REVIEW_2026-10.md` and `docs/CODE_AND_DATA.md`, which
already cover ro-pr-fw, OPARU-14107, Fraunhofer fpga-ro-data, short_circuit_aging, ropuf_host2010, ManAge,
GoAhead, COFFE, GNN4REL, prjxray-db and the XFEL figshare sets. Those are not re-reviewed here except where
something new was found. The flow constraint is unchanged: Vivado 2025.2.1 is the only tool in the flow; no board.
Third-party data exported *from Vivado* (prjxray/prjuray) are treated as data, not as tools.

Method. The GitHub search API is closed to this session (HTTP 403: "sessions are bound to their configured
repositories"); Firecrawl developer search returned HTTP 402. I found repositories through Exa web search, the
papers' own code links and group pages. Every repository below was checked with `git ls-remote` and cloned
(`--depth 1`, sparse where large) into
`/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/repos/<name>`. Downloaded code was
read and **not executed**. Only small read-only Python one-liners were run on data files (with `python3 -I`, from a
separate directory). Dates are the last commit on the default branch (`git log -1 --format=%cI`).

## 0. Summary: ten most useful sources, ranked for our flow

| # | Source | New? | What it gives us | Use class |
|---|---|---|---|---|
| 1 | **f4pga/prjuray-db** (CC0) | **new analysis** | Vivado's UltraScale+ model puts the LUT6 pin dependence **in the cell arc** (SLOW max I0 0.174-0.182 ns vs I5 0.038-0.041 ns, +0.139 ns), whereas the 7-series model (prjxray-db) puts it on the site pin. This is independent support for `analyze_aged.py` moving pin delay only for family "7s" | cross-check (reviewer-reproducible, no Vivado) |
| 2 | Lanzieri XFEL figshare 29950100 / 29949176 (CC BY 4.0) | already reproduced | field-aged 40 nm data; extra finding: the RO/PDM firmware is **not** public (DESY GitLab search below) | validation dataset (weak, other node) |
| 3 | Fraunhofer-AISEC/fpga-ro-data | already used | 217 x XC7A35T fresh RO; population spread | context / Vivado-vs-silicon once RO rebuilt |
| 4 | IFM-Ulm/ro-pr-fw + OPARU-14107 | already used | Ulm RO netlist with fixed routes + 19 Zybo boards | Vivado-vs-silicon test (study C8/S9) |
| 5 | **parallaxsw/OpenSTA `power/SaifReader.cc`** (GPL-3.0) | new | independent SAIF reader. It defines duty = T1/DURATION, ours is T1/(T0+T1) (differs only when TX/TZ > 0); there is no ageing code in OpenSTA | cross-check of our SAIF parser |
| 6 | **pedrofausto/Reliability** (no licence file) | new | RelXpert (Cadence) aged rise/fall delays of ISCAS circuits and inverter chains under mission-profile histograms (activity 10-90 %, Vdd 0.9-1.3) | sensitivity shape only (generic Cadence models, not measured) |
| 7 | **ianrmhill/gerabaldi** (Apache-2.0) | new | generic wear-out simulator; "equivalent stress time" back-calculation for changing stress, lot/chip/device Monte Carlo | method for S3 (mixed profiles) and population statistics; its cookbook NBTI has a sign problem |
| 8 | **jesselooney/vivado-report-parser** (GPL-3.0) | new | parses `report_power` tables incl. "Junction Temperature (C)" | cross-check of `analyze_power.py` (S8) |
| 9 | **chriskim00/synthesizable_odometer** (no licence) | new | RTL of the UMN beat-frequency silicon odometer (101- vs 103-stage NOR/NAND/INV ROs, stress/reference pair) | concept for a future board test; not usable now (ASIC cells) |
| 10 | byuccl/short_circuit_aging (MIT) | already listed | RapidWright short-circuit stressor library | method citation only |

Sources I could not access (details in §6): KIT CES "Degradation-Aware Cell Libraries V1.0" (the download link on
the page is empty), Klemme/Amrouch ML characterisation (`opensource.mlcad.org`, connection refused by the proxy),
Comphy (GPL-3.0, but only after registration), KIT GAME tool (2014, no link). For MAPLE (Ghavami 2021), Khaleghi
FPL'16/TVLSI'19, Amouri/Tahoori, the Ye et al. temporal-spatial GNN, an ageing-aware COFFE or VPR fork, or any
Sobas/Coutet data, the search found no code and no data.

## 1. FPGA ageing characterisation

### 1.1 f4pga/prjuray-db — Vivado UltraScale+ timing export (NEW, highest value)
* URL https://github.com/f4pga/prjuray-db, commit affbc5e, 2020-07-21, licence CC0 1.0 (`COPYING`), data (SDF + JSON).
  Built with Project U-Ray fa205c0 (`Info.md:42`). The database does not state the Vivado version.
* Contents relevant to us: `zynqusp/timings/{SLICEL,SLICEM,RAMB181,RAMBFIFO36}.sdf`. The cell arcs have two groups,
  `(a::b)(c::d)`. By analogy with prjxray-db, used the same way in §2.1 of the previous review, the second group is
  SLOW min::max.
* What it shows. `SLICEL.sdf:6520-6530` (A6LUT):
  ```
  (IOPATH I0 O (0.06::0.093)(0.115::0.178))
  (IOPATH I1 O (0.05::0.077)(0.1::0.149))
  (IOPATH I2 O (0.041::0.061)(0.081::0.115))
  (IOPATH I3 O (0.035::0.053)(0.07::0.1))
  (IOPATH I4 O (0.022::0.033)(0.043::0.064))
  (IOPATH I5 O (0.014::0.021)(0.027::0.039))
  ```
  Over all 8 LUT6 BELs of SLICEL and SLICEM, the SLOW max relative to I5 is I0 +0.139..+0.141, I1 +0.109..+0.110,
  I2 +0.076, I3 +0.059..+0.061, I4 +0.024..+0.025 ns. In prjxray-db (7 series) the LUT6 cell arc is a single value
  (0.100::0.124) and the per-pin term is on the site pin (previous review §2.1).
* Use for us. This is a reviewer-checkable statement that **the two families book the LUT pin delay in different
  places in Vivado's own model**: in the net/site pin on 7 series and in the LUT arc on UltraScale+.
  `analyze_aged.py:170-179` moves the net-booked pin delay to the LUT only when `fam == "7s"`, and on UltraScale+ it
  leaves the delay where Vivado reports it. This source supports that design choice. If the 2025.2 reports of the
  xczu3eg studies show per-pin LUT arcs of about these magnitudes, the treatment is consistent. Suggested
  addition: `scripts/analyze_prjuray_pins.py` (the twin of `analyze_prjxray_pins.py`) plus one comparison row
  against the run-5 xczu3eg arcs.
* Caveats. The Vivado version is unknown (around 2019-2020) and the speed grade/part is not stated in the SDF
  header. Only SLICE and BRAM are covered; there are no routing PIP delays in `timings/`.

### 1.2 Lanzieri / DESY XFEL (data already reproduced; firmware status NEW)
* Data: figshare 10.6084/m9.figshare.29950100.v1 and 29949176.v1 (CC BY 4.0), pinned in
  `scripts/fetch_external.sh:42-44`. Reproduced in `docs/CODE_AND_DATA.md` §2.
* Code. The papers say the PDM module builds on the open DESY FPGA framework. `gitlab.desy.de/fpgafw/fwk` is public
  (`git ls-remote` HEAD 90ec32b). However, a GitLab API search of the `fpgafw` group for "ring", "oscillator",
  "pdm", "delay" and "aging" returns only `scr/test_pattern_monitoring` and `scr/pzt4_python_library`. **The RO/PDM
  firmware and the Darts/Optuna forecasting code are not public.** Lanzieri's GitHub has only RIOT/IoT repositories.
* Use: unchanged (weak independent field check). The ML forecasting of their arXiv:2412.15720 cannot be reproduced
  from code.

### 1.3 byuccl/short_circuit_aging (re-checked)
* https://github.com/byuccl/short_circuit_aging, 977da82, 2024-05-19, MIT (`LICENSE.txt`), Java (RapidWright).
  Core: `ShortTools.createShort(...)` (`src/edu/byu/shortCircuits/shorts/ShortTools.java:24`) and `findShorts`
  (`:48`). These enable two PIPs into one routing mux from a LUT and an FF that drive opposite constants.
* No measurement data and no code for the FPL 2024 fine-grained LUT/routing stressors: the BYU org listing shows no
  other ageing repository. Use: method citation only (unchanged).

### 1.4 gabrielkulp/fpga-variation
* https://github.com/gabrielkulp/fpga-variation, d430e29, 2022-03-18, no licence file, Python/Amaranth, iCE40.
  Per-tile RO speed of 2 iCEBreaker boards (`results/board{0,1}-raw.json`), fresh only. Not usable: other vendor,
  2 boards, no ageing.

### 1.5 Literature found during the search (no code)
* Sobas & Marc, "Comparison of semi empirical modelling of FinFET FPGA ageing based on high stress short time with
  20000 hours low stress measures", HAL hal-05323090 (2025-10-06): 9 FPGAs x 567 ROs, more than 20,000 h. It
  compares a 1000 h high-stress fit with 20,000 h low-stress data. **This bears directly on our 16 nm
  extrapolation (Sobas model, 20 y)**. The paper is not in our list; the HAL record has no data attachment. To be
  read in full.
* Wang, Keane, Jain, Reddy, Kim, "Duty-cycle shift under asymmetric BTI aging", IRPS 2013 (open PDF on Zenodo
  record 1273846): measured clock duty-cycle shift under DC BTI, 65 nm. Relevant to S10/S10b (clock-network ageing).

## 2. Ageing-aware STA, ageing-aware libraries, SPICE BTI models

### 2.1 parallaxsw/OpenSTA (power/SAIF part only)
* https://github.com/parallaxsw/OpenSTA, b3e1b39, 2026-10-24, GPL-3.0, C++ (sparse checkout of `power/`).
* **OpenSTA has no ageing support.** `Power.cc` contains no "aging" or "derate" ageing code. The only
  ageing-relevant part is the SAIF reader, `power/SaifReader.cc:167-174`:
  ```
  double t1 = durations[static_cast<int>(SaifState::T1)];
  float duty = t1 / duration_;
  double tc = durations[static_cast<int>(SaifState::TC)];
  float density = tc / (duration_ * timescale_);
  ```
* Comparison with ours. `vivado/local_run/analyze_activity.py:165` uses `t1 / (t0 + t1)`. The two agree when
  TX = TZ = 0. With X time (before reset in xsim), OpenSTA biases the duty towards 0, while ours renormalises over
  the known time. Ours is the better choice for ageing (the X interval is not a stress state). Note that ours
  silently assumes the X interval is negligible. Check: for each SAIF, log the fraction TX/DURATION of the path
  nets. Our S7 result that Vivado's `read_saif` reproduces our SP (median difference 0.000-0.002) suggests TX is
  small. Use: cross-check of the parser (no tool in the flow).
* The-OpenROAD-Project/OpenSTA (HEAD 150bc0d) and cai-zhi-jie/OpenSTA (HEAD 1c7f022) exist. The fork shows no sign
  of ageing extensions in its README (not cloned further). No OpenROAD ageing extension was found. The ISVLSI 2025
  ASAP7 ageing model (Gupta et al.) is announced "to be released along with OPENROAD", but no repository was found.

### 2.2 pedrofausto/Reliability (RelXpert wrapper and aged-delay tables)
* https://github.com/pedrofausto/Reliability, 19b1254, 2017-09-22, **no licence file**, Python 2 / R / MATLAB,
  21 MB.
* What it computes. `scripts/run_aging.py:19-60` writes Spectre netlists by `sed` substitution: `dc=` (Vdd, :30),
  `temp=` (:37), pulse width from activity % (:46), period (:53), `age Nh` (:60). It then runs Cadence RelXpert
  (not included). The results are tables `Tables/BDPE/tabelaCompleta_delays_<circuit>_<profile>.csv`, 18 files,
  for example 93 rows for c499. Columns: counts of the mission profile in activity bins 10/30/50/70/90 % and Vdd
  bins 0.9-1.3 V, then `DelayRising;DelayFalling;WorstCase` in seconds. Input profiles are in
  `Tables/Input Profiles/*.csv`. Models: `model/{nmos,pmos}.scs`, the Cadence generic BSIM4 cards
  ("not representative of any real process", header).
* Use for us. This is the only open dataset found that gives **aged rise vs fall delay as a function of a
  duty/activity profile** for real gate netlists. It could be a third shape sensitivity next to WP224/Sobas/Naouss
  in S2, but only as a labelled simulation from generic models. The RelXpert ageing parameters are not given, so
  the magnitude is meaningless; only the duty dependence (rise vs fall asymmetry) is usable. Questionable points:
  delays of around 2e-13 to 2e-12 s per row look like delay *shifts*, not absolute delays (no unit statement); the
  code is Python 2 (`print "..."`); there is no licence, so we may only cite it, not redistribute it.

### 2.3 KIT CES (Amrouch/Henkel) degradation-aware cell libraries — NOT ACCESSIBLE
* The page https://ces.itec.kit.edu/dependable-hardware.php describes "Degradation-Aware Cell Libraries, V1.0"
  (121 libraries, Nangate 45 nm + 45 nm PTM, BTI ΔVth and Δµ, lambda 0..1 in steps of 0.1; DAC 2016, cited as
  publicly available). The page says "To visit our download page, please click ." with an empty link, and no
  download URL could be found. The 2014 KIT "GAME" tool (gate-level ageing and masking estimator,
  https://ces.itec.kit.edu/61_831.php) has no link either.
* Even if obtained, these are ASIC Liberty libraries (45 nm PTM). Usable only as a qualitative cross-check of
  "Vth + mobility vs Vth only" (+19 % guardband, DAC'16 Fig. 5); not as a parameter source for 28/16 nm FPGA fabric.

### 2.4 Klemme & Amrouch ML cell-library characterisation — NOT ACCESSIBLE
* TCSI 68(6) 2021 gives `https://opensource.mlcad.org` as the download. Exa reported a crawl error, and curl
  through the proxy was refused (`connect_rejected`). Not verified and not reviewed.

### 2.5 Comphy (TU Wien / imec) — registration needed
* https://www.comphy.eu: GPL-3.0 Python package (ComphyV3 3.0.0.1 per the installation guide). It downloads only
  after registration, and I did not register. The previous review already judged it unusable for us (it needs
  gate-stack and defect parameters that are not published for the 28/16 nm FPGA processes).

### 2.6 nanocad-lab/PROCEED-LT
* https://github.com/nanocad-lab/PROCEED-LT, b50143a, 2025-03-19, MIT, MATLAB. A circuit-level Vdd/Vth/sizing
  optimiser (GF12LP, LDH-based). Ageing enters through `aging_fnc.m:4-9`, a lookup of Vth shift from
  `input_files/aging_<T>.csv` for T in {85, -196} °C. It is called at
  `detail_delay_and_power_simulation_ng_bndry_fast.m:253` and `xk_initial_delay_estimation_ng_fast.m:29`. The rows
  BTN/BTP hold, for example, 1.76e-7 .. and 8.58e-5 .. V; the provenance of these values is not documented.
* Dead code with errors: `BTI.m:1-19` (`Vth = A*exp(-k/temp)*(t^alpha)*(Eox^gama)`) is never called. It also uses
  `temp = temp + 275` (line 2; should be 273.15) and `k = 50` in `exp(-k/T)` (lines 8, 14). That corresponds to an
  activation energy of about 4 meV, a ratio of 1.03 between 25 and 85 °C, i.e. practically no temperature
  dependence, and t is fixed at 1e8 s (line 3). Not usable (ASIC, undocumented tables).

### 2.7 SPICE-level BTI/HCI code
* **Samizo-AITL/SemiDevKit**, 33907d8, 2026-01-21, "SemiDevKit Hybrid License" (custom), Python + ngspice. In
  `bsim/bsim4_analyzer_reliability/run/run_nbti_pmos.py:136-142`, ΔVth = 5e-4·t^0.20 and ΔId/Id = −1e-2·t^0.20,
  with no voltage or temperature dependence despite the stress-bias tables in the README. Educational; not usable.
* **dwarning/VA-Models** (found via the ngspice OSDI page): Verilog-A compact models. None is an ageing model; not
  relevant.
* Zenodo 2558154 (Fraunhofer IIS / X-FAB, 2019): a PDF on implementing user-defined NBTI/HCI models across EDA
  environments (XU035, 0.35 µm). Paper only; no models.
* No open MOSRA/RelXpert/OMI equivalent was found. The open path today is "power-law ΔVth in Python plus ngspice".
  That would bring unmeasured transistor parameters into our flow, which our rules forbid.

### 2.8 Other characterisation tools checked (no ageing): stineje/CharLib (987e90f, GPL-2.0), mtmoreira/lichen,
skycrapers/ZlibBoost, vyges-tools/sta-si: NLDM characterisers or STA engines with no ageing features. Not relevant.

## 3. Machine-learning ageing and degradation predictors

### 3.1 lilasrahis/GNN4REL (re-checked)
* f836fc1, 2022-12-09, no licence file in the repository. The released labels are
  `Path_PNA/data/degradation_info/<design>/<design>_degradation_{avg,max,std}.txt`: process-variation-induced path
  degradation only (README: "predicting the average process-variation-induced degradation"). There are no ageing
  labels; this confirms the previous review. Not usable.

### 3.2 DfX-NYUAD/GNN4IC (paper list)
* 6647a13, 2025-07-10. The "Aging Delay Prediction" section (README:290-321) lists GNN4REL (code), H-GCN/Deep
  H-GCN (analog, Hisilicon 5 nm, no code), the temporal-spatial GNN of Ye et al. TCAD 2023 (no code) and the GAT of
  Mohamed et al. TCSI 2024 (no code). So **GNN4REL is the only GNN ageing repository, and it has no ageing data.**

### 3.3 ianrmhill/gerabaldi (generative wear-out simulator)
* https://github.com/ianrmhill/gerabaldi, 31db533, 2024-07-31, Apache-2.0, Python.
* Core: `DegMechMdl.calc_equiv_strs_time` (`gerabaldi/models/devices.py:508-552`). After a stress change it
  back-solves the time that gives the current degradation under the new conditions (golden-section on
  [1e-3, 1e10]). This is the standard "equivalent time" superposition, with lot/chip/device latent variables.
* Cookbook model, `gerabaldi/cookbook/mech_mdls.py:26-27`:
  `a_0 * np.exp(e_aa / (BOLTZMANN_CONST_EV * temp)) * (vdd**alpha) * (time**n)` with
  e_aa ~ N(0.05, 0.0002) eV, a_0 ~ N(0.006, ...), alpha ~ N(3.4, ...), n ~ N(0.21, ...) (lines 33-36). **Sign
  problem:** with a positive e_aa and a positive exponent, the NBTI shift *decreases* with temperature (factor 0.68
  from 25 to 100 °C). The docstring cites JEP122H Eq. 5.3.1 and calls the latent distributions "ballpark".
* Use for us: as a method only. Equivalent time is how S3 (mixed active/idle) could be extended from microsecond
  alternation to hours/days phases if a measured recovery law existed. Our Coutet/Sobas power laws in t^n would
  plug into it directly. No parameters are taken from it.

### 3.4 dairong-wu/Aging_Predictor (LSTM)
* f2f73a1, 2026-01-21, no licence file, Python (PySpice + PyTorch, Sky130). The labels are synthetic.
  `data_gen.py:26-30, 116-118` defines ΔVth = 1e-2·(√(Vgs·Vds))^3·exp(−0.05/kT)·t^0.25 plus 2 % noise. The SPICE
  drain current is computed but does not enter the label; if ngspice fails, a Level-1 fallback is used
  (`:90-106`). The LSTM therefore learns a closed-form power law: the approach is circular. Not usable.

### 3.5 joxeina/AgeingForecastingMOSFETs
* 0ad597c, 2025-03-20, MIT, Jupyter. Temporal Fusion Transformer on the NASA PCoE power-MOSFET thermal-overstress
  dataset (discrete power devices). Not related to CMOS logic BTI; not usable.

### 3.6 FPGA-specific ML/RUL code
* None found. The Li et al. (Sensors 2022, 24 7-series devices, four ML regressors) and Lanzieri (Darts/Optuna)
  papers do not publish code. Earlier conclusion still holds: no public ML ageing predictor trained on FPGA data.

## 4. Sensors (RO/TDC) with code

* **chriskim00/synthesizable_odometer** (linked from reliability-research/odometer d2dfc1d, whose README only
  redirects). eebf382, 2025-01-15, no licence file, Verilog. `RTL/Odometer_normal_rvt/ROSC_ALL_RVT.v:4-28`
  defines a reference RO of 103 NOR stages (`parameter num = 103`, :7) and a stressed one of 101 (:28), with the
  same pairs for NAND (:46-69) and INV (:87-109). The cells are TSMC-style (`NR2D2`, `TIEL`). The beat-frequency
  measurement is in `odometer_meas_detect.v` and the AC stress VCO is in `RTL/VCO/`. Not usable in our flow: ASIC
  cells, needs silicon. For a future board test, the stress/reference beat principle avoids the 0.01 % absolute
  frequency resolution limit we face with plain RO counters.
* TDC repositories checked (m-labs/tdc-core Spartan-6; caichao/parchar Kintex-7/US+; DevMajed carry-chain
  capture; icebai-ustc/TDC Cyclone V): delay-line instruments, none with ageing data. They would only matter if the
  flow ever got a board.

## 5. Vivado power, thermal and SAIF tooling

* **jesselooney/vivado-report-parser**: f3f78ec, 2024-11-08, GPL-3.0, Python, also on PyPI (0.5.0). It parses
  "tables-style" reports: `parse_table` (`vivado_report_parser/tables.py:12`) and `parse_tables_report` (`:122`).
  The test fixture is a Vivado 2018.3 `report_power` with "Junction Temperature (C)". Use: an independent parser to
  cross-check the Tj and total-power numbers extracted by our `analyze_power.py` (S8). It is not a flow tool.
  GPL-3.0 means we can call it in a check script but should not vendor it.
* wsong83/cppSaif (59b6ce5, 2020-03-03, LGPL-3.0, C++/Bison): SAIF grammar. It would only be needed if our
  minimal SAIF reader met constructs it does not handle (IG, TZ, nested INSTANCE with escaped names). Low value.
* uvahotspot/HotSpot (f18831e, 2022-08-09, UVa BSD-style permission licence, C): the floorplan thermal model used
  by Amouri 2012 and Ebrahimi 2016/2020. Vivado's own Tj model (S8) is in-flow and gave Tj − Ta ≤ 1.7 °C for our
  designs. HotSpot would add only within-die gradients, which need a floorplan power map Vivado does not export
  per tile. Not usable in a Vivado-only flow; cite only to explain why prior work had non-uniform T and we do not.
* paulscherrerinstitute/VivadoScripting, antmicro power-workflow scripts: build/ILA helpers and ASIC power parsing;
  nothing on switching activity or ageing.
* No public tool converts Vivado SAIF/static probability into per-element ageing derates. Our
  `analyze_aged.py` route (no `set_timing_derate` on cells, UG903) remains, as far as this search shows, the only
  public implementation.

## 6. Searched, not found or not accessible

| Target | Result |
|---|---|
| BYU Cook & Goeders FPL 2024 stressors / characterisation code | not public; only `short_circuit_aging` |
| Lanzieri PDM firmware, forecasting code | not public (DESY GitLab `fpgafw` search; GitHub user page) |
| Sobas/Marc, Coutet/LIRMM code or data | none; HAL 2025 20,000 h paper has no data attachment |
| KIT Amrouch/Henkel degradation-aware libraries | page exists, download link empty |
| KIT/Tahoori ageing-aware synthesis/STA code | none found |
| Khaleghi (FPL'16, TVLSI'19) VTR ageing | none found (paper PDF only, cseweb.ucsd.edu) |
| Ghavami MAPLE (FPL'21) | none found |
| ageing-aware VPR/VTR or COFFE fork | none found (COFFE @0987102 has no ageing code, previous review) |
| OpenSTA/OpenROAD ageing extension | none; ASAP7 ageing model announced, not found |
| Klemme/Amrouch ML libraries | `opensource.mlcad.org` refused by the proxy |
| Comphy | needs registration (GPL-3.0) |
| ASU PTM ageing models | the search found only third-party use of PTM cards with HSPICE MOSRA (commercial); ptm.asu.edu itself was not fetched (WebFetch allowlist), so a PTM ageing page is unverified |
| Ye et al. TS-GNN, H-GCN, GAT (Amrouch 2024) | no code |
| Li et al. 2022 dataset (24 x 7-series) | none |

## 7. Bugs and questionable assumptions found (summary)

1. Gerabaldi `mech_mdls.py:27`: `exp(+e_aa/kT)` with e_aa > 0 makes NBTI decrease with temperature.
2. PROCEED-LT `BTI.m:2` uses 275 K as the Celsius offset; `BTI.m:8,14` k = 50 gives about 4 meV activation (dead
   code). The lookup tables' origin is undocumented.
3. Aging_Predictor `data_gen.py:116-118`: labels are an analytic formula, and the simulated drain current is unused
   in the label (circular ML).
4. SemiDevKit `run_nbti_pmos.py:136-142`: degradation independent of the stress V and T it is parameterised with.
5. pedrofausto/Reliability: no licence; delay unit/meaning undocumented; Python 2.
6. OpenSTA `SaifReader.cc:168`: duty = T1/DURATION counts X time as logic 0. This is not a bug for power, but it
   differs from our T1/(T0+T1). Recommended for us: log TX/DURATION per path net.
7. prjuray-db: the Vivado version and speed grade are not stated, so it supports the *mechanism* (where the pin
   term is booked), not 2025.2 values.

## 8. Recommended actions (no board, Vivado only)

| Action | Gives | Effort |
|---|---|---|
| `scripts/analyze_prjuray_pins.py`: table of LUT6 I0..I5 arcs (SLICEL/SLICEM, FAST/SLOW) from prjuray-db, next to the prjxray site-pin table, plus run-5/act_zu3eg xczu3eg arcs | the "pin booking differs by family" statement becomes reviewer-checkable without Vivado; justifies the `fam == "7s"` branch of `analyze_aged.py` | 0.5 day |
| Add TX/DURATION to the SAIF parse output and fail or flag above 1 % | closes the only difference to the OpenSTA/IEEE 1801 duty convention | 1 h |
| Cross-check `analyze_power.py` Tj with vivado-report-parser on the S8 reports | independent parse of the self-heating numbers | 1 h |
| Read Sobas & Marc HAL 2025 (20,000 h vs 1000 h fits) | directly tests the extrapolation behind the 16 nm g = 1.234 % | reading |
| Optional S2 shape sensitivity from pedrofausto/Reliability rise/fall vs activity | a third duty-shape curve (labelled generic simulation) | 0.5 day |
