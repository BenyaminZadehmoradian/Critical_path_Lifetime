# Second review of related code and data (2026-10-17), and what it adds to the paper

Scope: every source file of the repositories in `docs/CODE_AND_DATA.md` (ro-pr-fw, fpga-ro-data,
short_circuit_aging, ropuf_host2010, ManAge, GoAhead, COFFE, GNN4REL) was read line by line,
plus a new search for public code/data. Constraint unchanged: our flow uses Vivado only, no
board, no unreferenced estimates. Third-party databases exported *from Vivado* (prjxray-db) are
used as data, not as tools in the flow.

## 1. Findings per repository

| Repository | What it really contains (verified) | Use for us |
|---|---|---|
| IFM-Ulm/ro-pr-fw @ b091f03 | RO = 4 LUT6 in one slice, loop D.I0(A1)->C.I4(A5)->B.I5(A6)->A.I3(A4), one LOGIC_OUTS->IMUX hop per net with FIXED_ROUTE (`tcl/impl_place_route_ro4.tcl`), DSP48 P+1 counter clocked by the RO, gates 1 us..1 ms. Vivado extraction = `get_net_delays` FAST/SLOW MIN/MAX of the 4 nets only, no LUT arcs (`tcl/impl_extract_ro4.tcl:179-200`). | Exact RO netlist with fixed routes: can be rebuilt in Vivado on xc7z010 and xc7a35t. Example line `matlab/import_netdelays.m:31`: A1-ending net 684 ps vs A6-ending 159 ps (slow max), i.e. +0.525 ns, same as our run-5 A1 +0.528 ns. |
| same, bugs | `fixed_route` set twice on net_1 (lines 47/51, 57/61, ...): the A4 loop branch is left to the router; the two sinks of net_1 come back in unspecified order (`impl_extract_ro4.tcl:181`); `import_netdelays.m:39` undefined `delimiter`; no supply voltage logged. | Any reuse of their delays must re-extract the B->A4 branch. |
| OPARU 10.18725/OPARU-14107 (CC BY 4.0) | 5 zips (0.56-0.63 GB each). README: counts, reference-RO counts, slice X/Y; **no Vivado delays**. 21 Zybo boards (id08 excluded; id17 absent in the CSV set -> 19 used), 3800 ROs each, 1000 readouts. | Analysed here (§2.2). |
| Fraunhofer fpga-ro-data @ f7ce26a + S3 archive (sha256 211efac4...) | Temperature set (2017-07, 50 boards) and evaluation-time set (2018-04, 217-218 boards, 15 gates); 49-50 boards in both. No RO netlist, no timestamps per readout. | Analysed here (§2.3): 217-device spread, cross-campaign floor. |
| byuccl/short_circuit_aging | RapidWright library creating configuration short circuits; no measurement data, no RO, no timing extraction. | Method citation only. |
| ropuf_host2010 | 193 Spartan-3E chips x 512 RO, fresh only: die-to-die 6.15 %, within-die 0.73 %. No aged data (the FPL 2011 aging paper has no public data). | Cross-node footnote at most. |
| ManAge @ 7858997 | UltraScale+ only; 131 MB "models" are routing graphs (bz2 pickles, **zero float values: no delays**). Phase-sweep step 0.744 ps (`run_experiment.py:64-74`), rising/falling measured separately. Base project missing. | Confirms "0.7 ps" we cite; isolation mechanism (LOC/BEL/LOCK_PINS/FIXED_ROUTE) is plain Vivado. |
| GoAhead | Constraint generator; can read a timing CSV, ships none. | None. |
| COFFE @ 0987102 | No aging code. SPICE per-input 6-LUT delays: farthest input 2.1-3.3x the nearest, order a≈b>c≫d≈e>f (e.g. `finfet_20nm_pass_report.txt:136-151`). | Structural (not numeric) support for the LUT pin hierarchy. |
| GNN4REL | ASIC 14 nm, process-variation labels only, no aging labels. | None. |

## 2. New sources and analyses run here

### 2.1 Vivado's own device model stores the LUT pin delay on the site pin (prjxray-db @ 0a0added, CC0)
`scripts/analyze_prjxray_pins.py`. Project X-Ray exported Vivado 2017.2 (-1) timing. Every
SLICE site pin A1..A6 carries its own delay; the LUT6 cell arc is one value for all six inputs
(0.100::0.124 ns slow min::max). SLOW_MAX relative to A6, artix7 and zynq7 identical:

| | A1 | A2 | A3 | A4 | A5 |
|---|---|---|---|---|---|
| prjxray SLICEL (Vivado 2017.2 model) | 0.511-0.517 | 0.502-0.507 | 0.339-0.351 | 0.279-0.281 | 0.107-0.114 |
| prjxray SLICEM | 0.508-0.518 | 0.491-0.498 | 0.355-0.357 | 0.287-0.295 | 0.110-0.124 |
| run 5 (Vivado 2025.2, xc7a35t, median, 10 designs) | 0.528 | 0.533 | 0.303 | 0.282 | 0.061 |

This is the mechanism behind finding run-5/A2: the pin-dependent delay is a site-pin (net-side)
attribute of the device model. It can be checked by any reviewer without Vivado. The 2017
model has no 0.30 ns LUT arc; the 0.30 ns class of run 5 is therefore not a base cell delay of
that model (open; could be a later-version or load-dependent term).

### 2.2 Ulm XC7Z010 data, 19 boards x 3800 sites (`scripts/analyze_oparu.py`)
| quantity | value |
|---|---|
| median RO frequency | 476 MHz (repeatability 0.026 %) |
| die-to-die SD / 95:5 ratio | 6.7 % / 1.22 |
| within-die SD | 2.6 %, of which **2.55 % systematic** (same in every board, split-half r = 0.992) and 0.82 % board-specific |
| systematic part explained by slice column | 98 %; odd slice columns 5.1 % faster than even |
| RO / reference-RO ratio, die-to-die SD | 0.28 % |

Per-site pattern: `results/oparu_xc7z010_site_pattern.csv`. In the prjxray model the even and
odd slices of the Ulm RO use identical site pins (D1, C5, B6, A4) and LOGIC_OUTS->IMUX PIPs of
identical delay (0.138 ns slow max), so the 2017 model predicts no odd/even difference except
wire RC and the router-chosen A4 branch (bug above). **Whether Vivado resolves this 5 %
deterministic layout effect is a clean, board-free test of how physical Vivado's resource-level
delays are** - the assumption behind computing rho from Vivado shares (needs the Vivado run in §3).

Silicon vs Vivado: one Ulm example line gives 1.58 ns of slow-max net delay in the loop, plus
4 LUT arcs (4 x 0.124 ns) = 2.07 ns per half period, i.e. ~240 MHz at the Slow corner against
476 MHz measured at room temperature: silicon delay ≈ 0.5x Vivado Slow, as Sobas (16 nm, 50-70 %).
To be replaced by a per-site Vivado extraction (§3).

### 2.3 Fraunhofer XC7A35T, full archive (`scripts/analyze_fraunhofer_campaigns.py`)
| quantity | LEFT-LOWER | LEFT-UPPER | RIGHT-LOWER | RIGHT-UPPER |
|---|---|---|---|---|
| boards | 217 | 218 | 218 | 218 |
| die-to-die SD | 4.74 % | 4.66 % | 4.77 % | 4.68 % |
| 95 % / 5 % device mean | 1.182 | 1.180 | 1.187 | 1.184 |
| same board, 2018-04 vs 2017-07, at 30 degC (median) | -0.100 % | -0.071 % | -0.040 % | -0.042 % |
| 5-95 % of that change | -0.14..-0.05 | -0.12..-0.03 | -0.09..-0.01 | -0.07..-0.01 |
| boards slower | 100 % | 98 % | 96 % | 96 % |
| gate offset / count at 1e6 cycles | 5e-6 | 5e-6 | 5e-6 | 5e-6 |

The 217-device die-to-die spread (4.7 %) replaces the 50-device 3.6 % as population context.
The cross-campaign change is a *floor*, not an ageing result (unknown storage, ambient
temperature, different campaign set-up): a single-board test across campaigns resolves drifts
above ~0.1-0.15 %; the predicted 1000 h drift at 100 degC / 1.05 V is 0.24-1.7 %, 2-17x larger.

### 2.4 Vendor statements (verified full text)
* Xilinx WP224 v1.1 (2005, 90 nm Virtex-4): "fabric speed decreases by about 3% over the lifetime of the part under the worst case static condition"; speed-binning margins were increased. Our envelope, K = 1, 10 y, 100 degC, 1.05 V: **2.77 %** (20 y: 3.34 %).
* Xilinx WP256 v1.2 (2011): circuits designed for the threshold shifts of 20 years of operation.
* UG116 rev 10.20 (2025-07-23): 7 series 432 XC7Z020, 10 lots, 778,000 h at Tj ≥ 125 degC, 12 FIT; UltraScale+ 324 devices (180 XCZU3EG). The paper quoted an old revision (447 devices, 11 FIT) - corrected.
* Altera 2025 Reliability Monitoring Report: useful-life goal 100,000 h; HTOL failure = data sheet not met.
* Model at HTOL stress (115 degC edge of fit, 1.05-1.10 V, 1000-2000 h, K = 1): 0.94-1.20 %, i.e. one HTOL run produces roughly a third of the 20-year margin (3.34 %); passing HTOL does not show the 20-year timing margin is covered.

## 3. Ranked additions (no board)

| # | Addition | What it gives the paper | Needs | Effort / risk |
|---|---|---|---|---|
| 1 | **Activity-aware aged STA inside Vivado**: per-cell/per-net `set_timing_derate -late` from the drift model and the run-6 SAIF static probabilities, re-time and re-implement | Turns the margin from one number into a design-specific aged WNS; shows whether the critical path changes with ageing (path reshuffling), and how much of the uniform margin an activity-aware derate saves. Same idea as the Altera patent (per-arc EOL from signal probability), done with a commercial tool and published | User's Vivado; check that `set_timing_derate` accepts cell objects in 2025.2 (UG835) | 2-3 days / medium |
| 2 | **Ulm RO rebuilt in Vivado at all 3800 Zybo sites** (fixed routes, A4 branch fixed), net + LUT arcs at 4 corners | Per-site Vivado delay vs measured frequency of 19 boards: (a) silicon/Vivado-Slow ratio on 28 nm, (b) does Vivado predict the 5 % deterministic odd/even pattern -> tests the physical meaning of Vivado shares used in rho; (c) third check of pin booking | User's Vivado (xc7z010 is in the free edition) | 1-2 days / low |
| 3 | Pin booking explained by Vivado's device model (prjxray) | Mechanism + reviewer-reproducible table for the run-5 pin finding | done (§2.1) | done |
| 4 | Vendor anchors (WP224 3 %, WP256 20 y, UG116 update, Altera 100,000 h, HTOL equivalence) | Calibrates the headline against the only vendor number; answers "is ageing already covered by HTOL?" | done in text (vendor paragraph, assessment section) | done |
| 5 | Population and measurement floor on our part (217 devices; cross-campaign floor 0.04-0.10 %) | Tighter population context; feasibility of the falsifiable test | done (§2.3); text to be added to sec:spread and sec:prediction | 0.5 day / low |
| 6 | Corner-headroom decomposition: Vivado Slow vs measured typical silicon (×~2) split into process (95:5 = 1.18-1.22), temperature (measured +0.006 %/K, inverse), voltage, and an unexplained remainder | Data-backed answer to "the Slow corner already hides the ageing allowance": shows how large the hidden allowance can be, and that it is undocumented | needs #2 for the Vivado side; voltage sensitivity from a referenced source | 1 day / medium |
| 7 | COFFE per-input LUT delays as structural support | One sentence + citation next to Sobas | done (numbers in §1) | trivial |

Not worth adding: GNN4REL, GoAhead, BYU code, Maiti data (beyond a footnote), Comphy (would need unmeasured gate-stack parameters).
