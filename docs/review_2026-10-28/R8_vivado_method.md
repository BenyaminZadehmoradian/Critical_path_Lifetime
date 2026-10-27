# R8 – Vivado/xsim side of the method

Reviewer R8, 2026-10-28. Scope: the Vivado drivers (`vivado/local_run/run_activity.tcl`, `run_incontext.tcl`,
`run_nworst.tcl`, `run_resources.tcl`, `lib.tcl`, `lib_paths.tcl`, `vivado/export_timing_paths.tcl`), the parsers
(`analyze_aged.py`, `analyze_activity.py`, `analyze_clock.py`, plus the helpers they import from `analyze_resources.py`,
and their reuse in `scripts/s15_element_model_v2.py` and `scripts/s21_incontext_clock.py`), and every statement
`paper/main.tex` makes about Vivado behaviour. I read all of these files line by line. I did not read
`docs/review_2026-10-27/`.

Every check script I wrote is in `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/`
(`chk_sum.py`, `chk_match.py`, `chk_design.py`, `chk_tx.py`, `chk_clk.py`, `chk_cpr.py`, `chk_hold.py`,
`chk_ooc_ic.py`). The inline Python I ran on the S15 CSVs is quoted where I use its result.

## Sections of the AMD guides read

- **UG835 v2026.1**: the full entries of `get_timing_paths` (l. 47209–47560), `report_timing` (l. 72465–72720,
  options and description), `config_timing_corners` (l. 8788–8880) and `synth_design` (syntax and `-mode`,
  l. 84873–85240). The options of `write_sdf` (l. 92611ff), `write_verilog` (l. 92719ff), `read_saif` (l. 58329ff) and
  `report_switching_activity` (l. 72091ff). The `get_package_pins` note (l. 42564).
- **UG900 v2026.1**: "Annotating the SDF File" and "Running Standalone Timing Simulation" (l. 1980–2060).
  Post-synthesis/post-implementation timing simulation (l. 3135–3180). "Power Analysis Using Vivado Simulator" and
  "Generating SAIF Dumping" (l. 5912–6030). The xelab/xsim option table (l. 7140–7380, 7559–7563).
- **UG901 v2026.1**: synthesis settings (`flatten_hierarchy`, l. 334–344) and the directive/default table
  (l. 1816–1822). The OOC flow entries (l. 966–1075) only by search.
- **UG903 v2026.1**: "Unsupported SDC Commands" (l. 9158–9200). The `set_operating_conditions` row of Table 14
  (l. 9138–9150). CLOCK_DEDICATED_ROUTE (l. 6978–6997). Clock uncertainty (l. 4370–4410). The `set_max_delay`
  mentions were located by search only (l. 1678–1903).
- **UG904 v2026.1**: the OOC mentions (l. 2355–2370, 7510–7525) and the directive tables, by search (l. 579–666,
  3878–3898).
- **UG905 v2023.2** (marked "OBSOLETE" in the text, e.g. l. 244): the OOC requirements (l. 232–270). Global clock
  buffers and HD.CLK_SRC (l. 355–368). OOC design constraints (l. 586–600, 786–796, 838).
- **UG906 v2026.1**: Clock Skew and Clock Pessimism Removal (l. 3380–3530, pp. 83–85). Timing report header fields
  (l. 3670–3720, pp. 87–88). Report Design Analysis, timing characteristics (l. 10840–10880, p. 256). A search for
  "pessimism / net delay / LUT delay" over the whole guide.
- **UG907 v2026.1**: Signal Rate, Toggle Rate, Static Probability (l. 320–380). Vectorless analysis and power
  constraints (l. 815–882). SAIF-based analysis (l. 884–990).
- **UG912 v2026.1**: TIMING_PATH properties (l. 8070–8125, p. 136). PACKAGE_PIN properties (l. 6515–6560).
  CLOCK_DEDICATED_ROUTE (l. 9600–9640, p. 163). LOCK_PINS (l. 14708–14740). A search for every net, cell and port
  property the drivers use.

---

## 1. Facts from each source that bear on this work

**UG835 (Tcl reference).**

- `get_timing_paths`: "-max_paths <arg> – The maximum number of paths to output when sorted by slack" (l. 47349).
  "-nworst <arg> – The number of timing paths to show to each endpoint" (l. 47354), default 1. So
  `-max_paths 2000 -nworst 1` lists 2,000 distinct endpoints. `-to <pin> -max_paths 10 -nworst 10` (S19b) lists up to
  ten paths to one endpoint.
- `report_timing`: "-path_type … Default: full_clock_expanded" and "full_clock_expanded – Displays full clock paths
  between a master clock and generated clocks in addition to the full_clock timing path. This is the default
  setting" (l. 72662). This option controls only what is displayed. It does not change how the common clock path is
  treated.
- "The timing engine runs in 'quad' timing mode … Changing the default value is not recommended" (l. 72578).
- `config_timing_corners`: "A -delay_type of 'none' excludes the specified -corner from timing analysis" (l. 8855).
- `synth_design -mode out_of_context` "turns off I/O buffer insertion for the module" (l. 85232–85234).
- `write_sdf -process_corner [fast|slow]`, `write_verilog -mode funcsim|timesim -sdf_anno -sdf_file`,
  `read_saif -strip_path` and `report_switching_activity -static_probability -signal_rate` all exist with the options
  the drivers use.

**UG900 (simulation).**

- SAIF dumping in xsim needs `-debug typical`, then `open_saif`, `log_saif [get_objects -r *]`, `run` and
  `close_saif` (l. 5956–5977). The driver follows exactly this sequence.
- xsim writes "Internal wire declarations" of Verilog to the SAIF (l. 5928–5931). "For RTL-level simulations, only
  block-level ports are generated" (l. 5950). The activity is therefore only available from a netlist simulation,
  which is what the method uses.
- For timing simulation: "RECOMMENDED: To run a setup check, create an SDF file with -process_corner slow, and use the
  max column" (l. 2017). "use the additional switches such as -transport_int_delays, -pulse_r 0, and -pulse_int_r 0"
  (l. 2056, also l. 3146–3148). The timing tier uses `write_sdf -process_corner slow`, `xelab -maxdelay
  -transport_int_delays -pulse_r 0 -pulse_int_r 0 …`, which matches the guide.
- UG900 does not define the SAIF fields T0, T1, TX or TC.

**UG901 (synthesis).** `-flatten_hierarchy` defaults to `rebuilt`, which "rebuild[s] the hierarchy based on the
original RTL" (l. 338–341, 1816). This is why the hierarchical net names of the funcsim netlist match Vivado's net
names. `-global_retiming` defaults to `auto` (l. 1822).

**UG903 (constraints).**

- `set_timing_derate` is in the list of "Unsupported SDC Commands" (l. 9158, 9190).
- `set_operating_conditions`: "use the set_operating_conditions command only to set operating conditions for power
  analysis. This command does not affect timing reports" (l. 9141–9147).
- CLOCK_DEDICATED_ROUTE FALSE lets Vivado route the clock with general routing "only as a last resort"; "The resulting
  routing is suboptimal and can be unpredictable unless combined with FIXED_ROUTE" (l. 6985–6996).

**UG904 (implementation).** Directives exist for opt, place and route (l. 3191ff, 3878ff). The guide has nothing on
OOC timing accuracy beyond pointing to UG892/UG905 (l. 7519).

**UG905 (hierarchical design, v2023.2, marked obsolete).**

- "If an OOC port is driven by a clock net in the top level, the clock net is not routed during the OOC
  implementation, and timing estimations are used to determine clock delays/skew. The HD.CLK_SRC constraint should be
  used to help improve timing estimations … by calculating clock pessimism removal (CPR)" (l. 362–368).
- "For more accurate timing analysis, use of HD.CLK_SRC and create_clock are strongly encouraged" (l. 591–592).

**UG906 (design analysis).**

- "CPR = common clock circuitry (max delay – min delay)" (l. 3456). For setup the tool adds CPR to the destination
  clock path (l. 3463).
- "After routing, the tool identifies the common point as the last shared routing resource between the source and
  destination clock paths in the device architecture. This point does not appear in the netlist, so CRP cannot be
  directly retrieved by subtracting clock delays from the timing report" (l. 3495–3498). Also: "In routed designs, the
  last common clock tree node usually lies in routing resources and does not appear in path details" (l. 3701–3702).
- For setup, the destination clock path uses minimum delays and the source clock path maximum delays (l. 3689–3696).
- "In 7 series devices, LUT delay is included in net delay. In UltraScale devices, it appears under logic delay.
  Expect higher Net Delay to Logic Delay ratios in 7 series architectures" (l. 10869–10870, p. 256).

**UG907 (power).**

- "Static probability defines the fraction of time during which the considered element is driven at a high (1'b1)
  logic level" (l. 358–360).
- "Signal rate is the number of times an element changes state (high-to-low and low-to-high) per second … (Mtr/s)"
  (l. 327–330).
- Vectorless analysis is "not as accurate as a post-route simulation" (l. 829). If no activity is given, primary
  inputs get "a default static probability of 0.5 and a default toggle rate of 12.5%", resets get SP 0 and clock
  enables get SP 0.99 (l. 870–882).
- "Functional simulations do not capture glitch activity" (l. 955). "Post-implementation simulation results are
  preferred … Full timing simulation would be much more accurate" (l. 978–979).

**UG912 (properties).**

- The TIMING_PATH properties CORNER, DATAPATH_DELAY, ENDPOINT_PIN, GROUP, LOGIC_LEVELS, REQUIREMENT, SKEW, SLACK,
  STARTPOINT_PIN and UNCERTAINTY exist (l. 8085–8116). There is also a CLOCK_PESSIMISM property (l. 8088), which the
  drivers do not export.
- LOCK_PINS maps logical to physical LUT inputs, and the router "will not modify pin mappings on locked LUTs"
  (l. 14709–14726).
- The PACKAGE_PIN property list shown (an UltraScale-style pin, bank 44) has IS_GLOBAL_CLK and IS_GENERAL_PURPOSE but
  no IS_CLK_CAPABLE (l. 6527–6545). On the a35t, IS_CLK_CAPABLE exists (run 133615Z,
  `reports/clock_pin_xc7a35tcpg236-1.txt`).
- CLOCK_DEDICATED_ROUTE=FALSE "can result in sub-optimal clock delays" (l. 9608).
- The net properties STATIC_PROBABILITY, TOGGLE_RATE and SIGNAL_RATE are not in UG912. The driver comment ("Vivado
  has no STATIC_PROBABILITY net property") agrees with this.

---

## 2. Claim check

**C1.** §5: "Vivado has no `set_timing_derate`~\cite{ug903}, so ageing is applied after routing to Vivado's own element
delays."

- Source: UG903 l. 9190.
- Verdict: **correct**.

**C2.** §3.3, model bullet: "On 7 series the pin-dependent part of the LUT delay, which Vivado books as net
delay~\cite{ug906}, is moved to the LUT." §3.4: "On 7 series Vivado books the pin-dependent part of the LUT delay as
net delay."

- Source: UG906 l. 10869: "In 7 series devices, LUT delay is included in net delay." The guide does not mention a
  "pin-dependent part".
- The split is the authors' own measurement, which I confirmed in the run-5 reports. On
  `results_run5/reports/ro_xc7a35tcpg236-1_lut6_A?_column_Slow.txt` every LUT arc is `LUT6 (Prop_lut6_I0_O) 0.124` for
  A1–A6. The data-path delay is 8.468 ns with the input locked to A1 and 4.154 ns with A6, 8 stages, so 0.54 ns per
  stage sits in the nets.
- Verdict: **imprecise**. UG906 supports "some LUT delay is reported as net delay on 7 series". It does not say that
  only the pin-dependent part is, or how large it is.
- Fix: quote UG906 verbatim. State that the pin-dependent split (and the assumption that the reported 0.124 ns arc is
  pin-independent) comes from run 5. Note that the extra net delay with the input locked to A1 may also contain real
  interconnect differences: the A6 chain nets alone range 0.149–0.465 ns.
- The 16 nm sentence ("booked mostly in the LUT arc") is consistent with UG906 ("In UltraScale devices, it appears
  under logic delay"). Cite it there too.
- The code comment in `export_timing_paths.tcl` and `run_resources.tcl` cites "UG906 v2022.2 p.236 … variable part".
  That version is not in `sources/` and the v2026.1 wording differs. Update the comment.

**C3.** §7.3: "Study S21 … reported 100 setup and 100 hold paths with the full expanded clock path. … elements common
to the launch and capture clock paths were removed, as Vivado's clock pessimism removal does."

- Sources: UG835 l. 72662 (full_clock_expanded is a display format, the default). UG906 l. 3495–3498 (after routing,
  the common point "does not appear in the netlist, so CRP cannot be directly retrieved by subtracting clock delays
  from the timing report").
- What the code does: `analyze_clock._key` matches common elements by net name or cell output pin. In the in-context
  reports the global clock net appears under different hierarchical segment names on the two sides. For example, AES
  BUFG a35t has `u_dut/core/enc_block/clk` (1.552 ns, max) at launch and `u_dut/core/keymem/clk` (1.438 ns, min) at
  capture (`chk_clk.py`). So the BUFG output net is never treated as common, although Vivado's CPR includes its shared
  part.
- Size of the effect (`chk_cpr.py`). Over the 100 worst setup paths, the part of CPR that lies inside the leaf net
  (CPR minus the max–min difference of the removed elements) has a median of 0.001–0.160 ns. The resulting spurious
  differential ageing is −0.02 to −1.83 ps (median per report set), against a reported skew change of −1.0 to
  −2.7 ps. For SHA-256 BUFGCE a35t the artefact (−1.83 ps) is larger than the whole reported skew change (−1.10 ps).
- The error has the conservative sign for setup (and for hold, where the min/max roles swap) and is a few
  picoseconds, so the conclusion ("skew change ≤ 1 % of the loss of setup slack") survives.
- Verdict: **imprecise**. Matching by name does not reproduce Vivado's CPR, and "as Vivado's clock pessimism removal
  does" overstates the method.
- Fix: write "elements present by name in both clock paths were removed; the shared part of the leaf clock net, which
  Vivado identifies inside routing (UG906 p. 85), is not, which over-states the differential clock ageing by up to
  ~2 ps (conservative)". Better still, export the CLOCK_PESSIMISM property (UG912 l. 8088) and subtract it explicitly.

**C4.** §7.3: "No aged hold violation occurs … the aged hold slack *increases* in every case (by 4–14 ps), because
the data path ages more than the skew changes."

- The S21 numbers reproduce (`studies/S21_incontext_clock/clock_ageing.csv`). However, the data path is aged at the
  v2 bound, which maximises data ageing and is the anti-conservative choice for hold.
- My recomputation with zero data-path ageing (`chk_hold.py`): the largest clock skew change over all hold paths is
  +6.6 ps (a35t) and +2.1 ps (zu3eg). The worst aged hold slack is then still 29–52 ps (a35t) and 25–41 ps (zu3eg).
- Fast-corner hold paths: 400/400 hold paths on a35t and 388/400 on zu3eg are "Min at Fast Process Corner". They are
  aged with slow-corner relative coefficients. With zero data ageing as the bound, the conclusion does not depend on
  that choice.
- Verdict: **conclusion correct, justification imprecise**.
- Fix: state the robust form, "even with no data-path ageing the aged hold slack stays ≥ 25 ps, since the clock skew
  changes by at most +7 ps".

**C5.** §7.3: "Out of context, Vivado books the clock path as one estimated net even with a clock-source constraint,
so the clock tree cannot be aged (S10)."

- Source: UG905 l. 362–368 ("the clock net is not routed during the OOC implementation, and timing estimations are
  used"). The run-6 reports show `net (fo=2989, unset) 0.973`.
- Verdict: **correct**. Cite UG905 at this point.

**C6.** §7.3: "implemented AES and SHA-256 in context, with the clock on a clock-capable package pin … on both parts"
and later "on zu3eg the first run found no clock-capable pin … and used a non-dedicated route".

- `run_info.txt` of 113555Z shows 8/8 zu3eg passes with "WARNING no clock-capable pin found; CLOCK_DEDICATED_ROUTE
  FALSE". The placer chose HPIOB pins J3, A4, B2 and L4. Run 133615Z (driver incontext-2, with the extra filters) ran
  only `parts: xc7a35tcpg236-1`. No zu3eg run with a dedicated clock route exists.
- The likely cause is that IS_CLK_CAPABLE is missing from the UltraScale+ package-pin property list (UG912
  l. 6527–6545). On the a35t pin A16 it exists.
- UG903 l. 6995: a non-dedicated route is "suboptimal and can be unpredictable".
- The route lies in the common clock path, so it cancels in the skew, as the paper says.
- Verdict: **imprecise**. "First run" suggests that a second zu3eg run exists.
- Fix: write "on zu3eg no clock-capable pin was selected; all zu3eg in-context results use a non-dedicated IBUF–BUFG
  route".

**C7.** §5: "two passes: at 10 ns, then at the period P = 10 − WNS of the first pass, so that the critical paths are
timing-driven."

- Second-pass WNS from `studies/S15_element_model_v2/margins.csv` (inline Python, per design and part):
  - zu3eg: WNS/P = +0.23–0.24 (AES), +0.22–0.25 (picorv32), +0.08–0.12 (SHA-256, SHA-512, ChaCha, BLAKE2s).
  - a35t: WNS/P = +0.035–0.044 (AES), +0.12 (picorv32), −0.013 to −0.036 (the other four).
- So on 16 nm the critical paths end up 8–25 % shorter than the period. The margin m = ΔWNS/P (eq. margin) then
  under-states the slack loss of a design run at its own timing limit by the factor (P − WNS)/P.
- Renormalised to P − WNS (computed from the same CSV), the medians are:

  | Node, case | Paper (÷P) | Renormalised (÷(P − WNS)) |
  |---|---|---|
  | 16 nm bound | 2.14 % | 2.78 % (+30 %) |
  | 16 nm activity | 1.00 % | 1.12 % |
  | 28 nm bound | 4.23 % | 4.79 % |
  | 28 nm activity | 3.53 % | 3.62 % |

- Verdict: **imprecise / unsupported** as stated. The two-pass flow does not make the paths timing-driven on the
  16 nm part. This is a systematic, design-dependent bias that the budget does not sample.

**C8.** Abstract and §6 key box: "every other input, including all Vivado-side choices, less than 2 %" / "Every
Vivado-side quantity of the model … is among them."

- The budget samples f_RO, r and the pin correction. It does not sample the period normalisation (C7), the OOC flow,
  or the CPR treatment.
- Verdict: **imprecise**. Restrict the claim to "the Vivado-side constants of the model". Report C7 separately.

**C9.** §5: "The static probability and toggle rate of every net come from the SAIF."

- `parse_saif` returns (T0, T1, TC). `apply_saif` sets SP = T1/(T0+T1) and signal rate = TC/duration. This matches the
  UG907 definitions (l. 358–360 and l. 327–330).
- TX, the unknown state, is excluded from the denominator. It is at most 0.37 % of the simulated time on any SAIF net
  of run 6 (`chk_tx.py`).
- Matching: in run 6, 2,630 of 2,630 report nets of the 100 worst paths (AES 986, picorv32 578, SHA-256 1066) got a
  SAIF value (`chk_match.py`). Over all 160 S15 conditions the lowest matched share is 0.912 (kpaths, picorv32,
  zu3eg). Unmatched nets get the largest D, which is conservative.
- Verdict: **correct**.
- "Toggle rate" in the paper means transitions per cycle, not UG907's toggle rate in % of the clock. Define the term.

**C10.** Table 4 column "Design quasi-static" (7.0 / 48.4 / 16.6 %).

- This is computed over every SAIF net under `tb/dut`. That set includes unconnected CARRY outputs
  (`NLW_*_UNCONNECTED`) and `<const0>`: 329 of 2,667 nets in picorv32 and 326 of 6,868 in SHA-256.
- Without them, the shares are 45.9 % and 14.2 % (`chk_design.py`).
- Verdict: **imprecise** (context number only, no effect on margins). Exclude constant and unconnected nets.
- The column "Path nets" counts net occurrences over the 100 paths, not distinct nets. Say so.

**C11.** §6: "timing simulation with slow-corner SDF instead of functional simulation by at most 0.08" and §2.3: "every
glitch of a slow-corner timing simulation counted".

- The options match UG900 l. 2017, 2056 and 3146–3148 and UG907 l. 955 and 978–979.
- Verdict: **correct**.

**C12.** §6: "Vivado's vectorless propagation … puts many more path nets in the quasi-static band … Do not use
vectorless activity" (§9.3).

- UG907 l. 829 and 870–882: default seeds, resets SP 0, enables SP 0.99.
- Verdict: **correct and explained by UG907**. Cite l. 870–882 as the reason.

**C13.** App. B: "the `-grade` runs, which do not change Vivado's timing~\cite{ug903}."

- UG903 l. 9141–9147 says this about `set_operating_conditions`.
- Verdict: **correct** if "-grade" refers to `set_operating_conditions -grade`. Say so explicitly.

**C14.** §7.1: "the lists contain one path per endpoint … reported up to ten paths to each of the 50 worst endpoints."

- UG835 l. 47349 and 47354; `run_nworst.tcl` l. 225.
- Verdict: **correct**.

**C15.** §5: "The 100 worst setup paths … are reported element by element at the slow corner."

- `select_corner Slow` sets Fast to `none` (UG835 l. 8855).
- I checked the element parse on 23 report files (run 5 and run 6, both parts, CARRY4/CARRY8 and MUXF7/F8 present):
  the parsed elements sum to "Data Path Delay" within 3 ps for every path (`chk_sum.py`).
- Verdict: **correct**.

**C16.** §9.2: "a flat clock uncertainty of κgP" (model v1).

- `lib_paths.tcl` still holds g(16 nm) = 1.234 % at 0.90 V and κ = 1.56 (l. 92–99), both corrected elsewhere in the
  paper.
- Verdict: **correct as labelled "model v1"**. Add that the 16 nm guard used the 0.90 V value.

**C17.** App. C: "Every Vivado and xsim command and option used was checked against the help text."

- I spot-checked the options against UG900 and UG835: `-onfinish`/`-onerror` (UG900 l. 7559–7560), `-generic_top`
  (7181), `-relax` (7319), `-timescale` (7370), `-maxdelay` (7214), `-transport_int_delays` (7373), `-pulse_*`
  (7274–7280), `write_sdf -process_corner`, `write_verilog -sdf_anno/-sdf_file`, `read_saif -strip_path`. All exist.
- Verdict: **correct for these**.

---

## 3. Code review: silent fallbacks and mis-parses (focus d)

The findings below come from reading the code and, where stated, from running checks. In order of importance:

1. **No consistency check between the parsed elements and DATAPATH_DELAY.**
   - `analyze_aged.elements` keeps only lines that match `CELL` ("(Prop_…)" followed by delay and edge) or
     `NET_NAMED` ("net (fo=N, routed)").
   - Any line in a different format would be dropped silently, which gives less ageing (anti-conservative). Examples:
     an "estimated"/"unplaced" net, a future arc label, or a wrapped line that `unwrap` does not join.
   - In the 23 files I could check, the parse is complete. The raw reports of the 22 activity studies are not in the
     repository (only summaries under `results/studies/…activity…`), so S15 cannot be re-verified from the repository.
   - Fix: add `assert |Σ d_e − DATAPATH_DELAY| < 5 ps` per path in `s15_element_model_v2.analyse_run`, and archive
     the reports.
2. **`if not els: continue`** in `analyze_aged.analyse` and `s15.analyse_run` drops an unparsable path without a
   trace. Log and count these paths.
3. **SAIF fallback.**
   - `apply_saif` skips a SAIF that is missing, smaller than 64 bytes or has no nets. All nets then become unmatched,
     and v2 silently returns the bound.
   - The `saif_matched_share` guard catches this (min 0.912 over 160 conditions), so no reported number is affected.
   - Make the guard fatal below a threshold, not only a column.
4. **Pin correction fallbacks.**
   - A missing `bel_pin` ("?") gives pin = 0, which leaves the pin delay in routing (less ageing). Run 6 has 0 of
     1,895 missing.
   - The 7-series pin table (xc7a35t, slow corner) is applied to every 7-series part.
   - S21 calls `ageing_v2(..., bp={})`, so the in-context data paths get **no** pin move. This is why the S21 a35t
     bound (3.86 % AES, 4.74 % SHA-256 BUFG) is lower than the OOC bound with pin move (4.23 %, 4.91 %, `chk_ooc_ic.py`).
5. **Clock common-path matching by name** (C3).
6. **`lib.tcl select_corner ""`** sets both corners to `max` only, not back to the default quad analysis. It is
   harmless because every unit starts with `fresh`, but the comment "restores both" is wrong.
7. **`run_activity.tcl` histogram** reads the non-existent STATIC_PROBABILITY property (empty rows). The design
   histogram is in fact taken from the SAIF by `analyze_activity`, which is correct but confusing.
8. **UltraScale+ format** is handled by `unwrap` (cell arcs wrapped onto the next line) and by `ARC_RE_USP`. The
   USP files of run 5 parse completely. **CARRY arcs** (`Prop_carry4_CI_CO[3]`, `CARRY8`) parse. The 0-ps intra-chain
   nets are kept with their SAIF value.
9. **The capture flip-flop setup time** (`Setup_fdce_C_D`) is never aged. Only the launch clock-to-Q is aged. This is
   small and should be stated.
10. **Stale constants** in `lib_paths.tcl` and `analyze_aged.py` (0.90 V, f_RO 0.45, κ 1.56) only affect the
    "v1 (earlier)" rows and the guard-band runs. They should carry a "superseded" comment.

**(a) Is the SAIF static probability the quantity the model needs?**

- Yes, for the nets. UG907's SP is the time fraction at logic 1 (l. 358). That is how Coutet defines the stress duty
  (*rapport cyclique du signal de stress*, `coutet2020_thesis.txt` l. 5369–5378), and the model maps SP = 0 to DC0
  and SP = 1 to DC1.
- It is read correctly (C9).
- For cells, the model uses the output-net SP, whereas the transistors of a LUT see its input nets. The paper states
  this limitation.

---

## 4. Missing

- **UG906 l. 3495–3498 and UG912 CLOCK_PESSIMISM.** The paper should say that CPR is computed inside routing and not
  reproducible from netlist elements. It should use the exported CLOCK_PESSIMISM property (UG912 l. 8088) for the
  common-path correction.
- **UG905 l. 591–592** ("use of HD.CLK_SRC and create_clock are strongly encouraged" for accurate OOC timing). The 22
  activity studies set HD.CLK_SRC only in tier `clock`. The paper should state that the main results use the OOC
  clock estimate without HD.CLK_SRC. My comparison below shows the effect on the bound is ≤ 4 %.
- **UG907 l. 955** ("Functional simulations do not capture glitch activity"). This is the reason for the
  timing-simulation check and should be cited there.
- **The (P − WNS)/P normalisation bias** (C7) is not discussed anywhere.

---

## 5. Simulation and analysis needs

1. **Third implementation pass, or iterate until |WNS|/P < 2 %** (Vivado alone).
   - Alternatively, report m′ = ΔWNS/(P − WNS) next to m. This needs no new run: it is computable now from
     `margins.csv` and gives 16 nm bound 2.78 % and activity 1.12 % (medians).
   - What it would change: the 16 nm headline numbers by up to +30 % (bound), and possibly the 58 % share of the bound
     removed by activity.
   - Needed: **yes**, at least the analytical renormalisation.
2. **CPR-consistent clock ageing** (analysis only, existing reports).
   - Export CLOCK_PESSIMISM or treat the max–min difference of the leaf net as common, and recompute the S21 skew
     change.
   - Expected change: ≤ 2 ps per path. The conclusion holds. Needed only to make the sentence true.
3. **zu3eg in context with a dedicated clock pin** (Vivado alone).
   - Choose the pin by `PIN_FUNC =~ *GC*`. I did not find this property documented in the guides read, so it should be
     checked in Vivado on the part.
   - Low impact, because the segment is common. Needed for the claim "on both parts with a clock-capable pin".
4. **In-context activity designs?** Not needed for the bound.
   - My comparison on a35t without the pin move (`chk_ooc_ic.py`): OOC 3.72 % (AES) and 4.70 % (SHA-256) against
     in-context 3.86 % (BUFG and BUFGCE), 4.74 % (SHA-256 BUFG) and 4.55 % (SHA-256 BUFGCE). That is within 4 %.
   - An in-context SAIF would be needed only to show that the activity-aware margin also transfers. The AES worst path
     changes between flows, which suggests a check on one design. Optional.
5. **Report/DATAPATH_DELAY consistency check and archiving the raw activity reports** (code only). Needed for
   reproducibility of S15.
6. **Hold.** Nothing more is needed. The zero-data-ageing bound (C4) settles it.

---

## 6. Referee verdict (Vivado/xsim angle)

**Novelty.** Applying element-level, duty-resolved ageing to Vivado's own per-element delays, with a post-route SAIF,
is a sound and practical use of the vendor flow. Checking path completeness, edge types and the in-context clock with
the same tool is a real strength.

**Correctness.** The Vivado and xsim commands and options are used as documented. The SAIF is read correctly and
matches UG907's definitions. The report parse is complete on every file I could check, including the UltraScale+
wrapped lines and the CARRY arcs. No silent fallback biases the published numbers.

**Major issues.**

- (M1) The two-pass period leaves 8–25 % positive slack on 16 nm, so the margin normalised to P under-states the need
  of a tightly timed design by up to 30 %. This bias is absent from the budget, which contradicts "all Vivado-side
  choices < 2 %" (C7, C8).
- (M2) "Common elements removed, as Vivado's CPR does" is not what the code does, by UG906's own statement. The error
  is small and conservative but should be corrected (C3).

**Minor issues.**

- UG906 LUT-delay wording (C2).
- zu3eg clock-pin wording (C6).
- Hold justification (C4).
- Design quasi-static share includes constant and unconnected nets (C10).
- No pin move in S21.
- Unaged setup time.
- Stale constants and comments in the drivers.
- Missing DATAPATH_DELAY consistency check.
- Raw activity reports not archived.

**Significance.** With M1 fixed, the 28 nm conclusions stand essentially unchanged. The 16 nm absolute margins rise by
roughly a tenth (activity) to a third (bound).
