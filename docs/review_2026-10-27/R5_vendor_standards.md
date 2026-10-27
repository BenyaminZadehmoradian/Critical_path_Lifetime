# R5: vendor documents, standards and patents, with an audit of how the project cites them

Reviewer scope (BRIEF.md, 2026-10-27): the 28 official vendor documents, standards and patents in
`sources/` (text in `sources/txt/`), checked against every vendor or standard citation in
`docs/OFFICIAL_METHOD_MAP.md`, `docs/command_audit.csv`, `vivado/local_run/*.tcl`, `params/*.yaml`,
`paper/main.tex` (+ `paper/references.bib`) and `docs/STUDY_PLAN_2026-10-24.md`.

Conventions. "p." is the PDF page of the file in `sources/` unless marked "printed". Quotes are
copied from the text layer. Each item is labelled **[S]** (what the source states), **[C]** (what I
computed from it) or **[J]** (my judgement). Verdicts: **OK**, **OK-nuance** (supported but the wording
or the version/page needs a fix), **WRONG** (the document says something else or nothing of the kind),
**UNSUPPORTED** (the document does not contain the claim), **UNVERIFIABLE** (the cited version is not
on file).

---------------------------------------------------------------------------------------------------

## 1. Findings that change the project, ranked

1. **WRONG: the Xilinx patent US 7,979,834 (Duong 2011) has nothing to do with ageing.** [S] It
   predicts "push-out" and "pull-in" of data signals caused by simultaneous switching outputs, ground
   bounce and rail collapse (col. 3: "Push-out and pull-in are two timing degradations that operate
   on data signals"; Figs. 6-8 are WASSO flows). The words aging, ageing, wear, lifetime and
   end-of-life do not occur in the text (0 hits). The paper uses it twice as evidence about ageing
   (main.tex l.165 "A Xilinx patent predicts device-level timing degradation from resource usage with
   look-up tables measured on real devices"; l.743 "Xilinx also holds a patent on predicting timing
   degradation from device usage ... It is therefore likely ... that the Vivado delay d0 already
   contains an end-of-life allowance"). [J] Remove both uses; the inference in l.743 loses one of its
   three supports.

2. **The 20-year horizon at 100 degC is twice the lifetime AMD itself states for its timing.**
   [S] WP517 v1.0 p.2: "Standard Extended grade devices can maintain 0 degC to 100 degC continuous
   operation over a ten-year lifetime. Similarly, Industrial grade devices ... -40 degC to 100 degC
   continuous operation over a ten-year lifetime." Same page: the excursion devices "are tested to
   meet the timing performance levels indicated by the Vivado Design Suite, even when operating at up
   to 110 degC ... and still meet their full lifetime specification of ten years operation"; Table 1:
   "1% of lifetime (876 consecutive or accumulative hours)" (876 h = 1 % of 87,600 h = 10 y).
   DS925 v1.30 p.5, Table 2 note 17: "Timing parameters adhere to the same speed file at 110 degC ...
   Operation up to Tj = 110 degC is limited to 1% of the device lifetime". Altera: 11.4 years / 100,000 h
   (AN 950 p.3, RR69 p.5). [C] With the project's time exponents (n = 0.24-0.262), 20 y gives
   2^n = 1.18-1.20 times the 10-year drift (the paper's own Table tab:margin: 3.34 % vs 2.77 % at
   28 nm). [J] Report the 10-year (vendor lifetime) margin as the primary number for UltraScale+ and
   keep 20 y as a stated extension; WP517 covers UltraScale+/Versal only, not the 7 series.

3. **AMD has, for UltraScale+, published what the paper says it has not.** main.tex l.743: "AMD/Xilinx
   has not published an equivalent statement for the 7 series"; l.167 states as fact that "vendor
   timing models ... already contain an undisclosed end-of-life margin", while l.743 calls the same
   thing "likely, though not documented". [S] For the 7 series I find no statement either (DS181,
   UG116, UG474: no lifetime/ageing text). For UltraScale+, WP517 p.2 and DS925 note 17 tie the Vivado
   speed file to a ten-year lifetime (item 2). UG906 v2026.1 p.86 adds: "Because the delay and jitter
   values are already conservative, AMD does not recommend adding extra uncertainty to guarantee
   hardware functionality." [J] Cite WP517/DS925 in sec:vendor for the 16 nm device, keep "not
   documented" only for the 7 series, and make l.167 consistent with l.743.

4. **The dynamic-stress weight 0.1 is a generic, uncited-node PMOS statement, and JEDEC says no such
   general factor exists.** [S] WP224 v1.1 p.2 (section "What is the NBTI Effect?"): "Static stress
   shifts the voltage threshold roughly ten times more than does dynamic stress [Ref 3]. For example,
   a shift of 10 mV can occur in a dynamic (switching) situation, and a shift of 100 mV can occur in
   the static case." Ref 3 is an external 2002 IEEE EDL paper on dynamic NBTI (WP224 p.4, URL
   "CG EDL DNBTI 2002"); WP224 gives no node, voltage, frequency or duty cycle for it, and no Virtex-4
   measurement. JEP122H p.17 (printed), 5.3.1: "it is expected that AC-level NBTI is less than what is
   measured in DC ... A general relation between DC and AC NBTI is not established yet. It is expected
   to be frequency independent, but duty cycle dependent". [J] "Weight 0.1 (WP224, 90 nm)" is not a fair
   label: the statement is about threshold shift of a PMOS transistor, from a cited outside paper, at
   an unstated node; it does not depend on static probability, while the project applies it to every
   net with 0.05 < SP < 0.95 (WP224 contrasts "stuck at 1 or 0" with "switching", p.3). Keep it as an
   order-of-magnitude illustration only; the S2 band (0.1 / 1/3 / Naouss duty law) is the defensible
   statement, and JEP122H should be cited for "no general DC/AC relation".

5. **The 16 nm "maximum supply" 0.90 V is above the data-sheet maximum of the part used.** [S] DS925
   v1.30 p.4, Table 2, "VCCINT PL internal supply voltage 0.825 / 0.850 / 0.876 V"; 0.873/0.900/0.927 V
   applies only "For -3E devices"; Table 3 p.6 lists -1I at 0.85 V. The device is xczu3eg-sbva484-1-i
   (-1I). The project uses g = 1.234 % at 0.90 V as "maximum supply" (BRIEF; OFFICIAL_METHOD_MAP §2;
   main.tex l.768, l.943-944, l.1079). [C] With Sobas's gamma = 2.96-3.16 /V, 24 mV less lowers the drift
   by a factor exp(gamma*0.024) = 1.074-1.079, i.e. g(0.876 V) is about 1.14-1.15 % instead of 1.23 %
   (linear interpolation of the paper's own 0.85/0.90 V rows gives 1.15 %). [J] Either evaluate at
   0.876 V or label 0.90 V as a deliberate over-voltage (it is the -3E nominal, not a -1I limit).

6. **The UG116 numbers in the paper are superseded and the table numbers are wrong.** main.tex l.165 and
   references.bib `ug116` (rev 10.20, "Tables 14 and 16"): "7 series 432 devices of 10 lots (all
   XC7Z020), 778,000 device hours ..., 12 FIT; UltraScale+ 324 devices including 180 XCZU3EG, 11 FIT".
   [S] UG116 v10.21 (2026-09-23, the file on hand): Table 35 p.31 "XC7Z020 11 lots, 0 fails, 475
   devices, 864,000 h actual, 1,112,987 h equivalent, 11 FIT"; Table 37 p.31 "XCZU3EG 5 lots, 225
   devices, 450,000 h; XCZU9EG 96 devices; UltraScale+ devices 7 lots, 321 devices, 594,000 h, 10 FIT".
   Tables 14 and 16 are ESD/latch-up tables (p.14 and p.17). Revision history p.79: v10.21 "Updated tables
   with the latest test results". v10.20 is not on file (UNVERIFIABLE), but "Tables 14 and 16" is wrong
   in v10.21 and almost certainly in v10.20. [J] Cite v10.21, Tables 22/35/37, with the new numbers.

7. **`set_operating_conditions` does not change timing, so the "grade" study measured nothing.**
   [S] UG903 v2026.1 p.188, Table 14: "use the set_operating_conditions command only to set operating
   conditions for power analysis. This command does not affect timing reports. The timing engine is
   controlled by the config_timing_analysis command." UG835 v2026.1 p.1788: "Set operating conditions
   for power estimation." Exception, p.1789: a `-voltage` outside the valid range "can change the
   device speedgrade ... This can have an affect on timing analysis". The project uses
   `set_operating_conditions -grade` in run_impl.tcl l.333 and run_sweep.tcl l.184 and lists it under
   "operating conditions" in OFFICIAL_METHOD_MAP; params/path_mapping_factors.yaml records
   `no_effect: [grade_industrial]`. [J] The null result is what the documentation predicts; state it as
   such and drop it as evidence about temperature grades. Related [S]: DS181 p.1 "the timing
   characteristics of a -1M speed grade military device are the same as for a -1C speed grade
   commercial device", and Table 2 p.3 gives -1M a Tj range of -55 to 125 degC, so the -1 speed
   specification has to hold at 125 degC, 25 K above the ageing temperature (useful for the C8
   "corner headroom" discussion; DS925 p.1 says the same for -1E/-1I).

8. **Three method-map citations are not in the cited documents.**
   - Timing-arc properties `DELAY_SLOW_MAX_RISE` etc. "UG912" (OFFICIAL_METHOD_MAP rows "net and arc
     delays" and "controlled LUT arc experiment"; main.tex l.1156 "arc from the UG912 timing-arc
     properties"): UG912 v2026.1 has no timing-arc object section and none of these names (0 hits); UG835
     `get_timing_arcs` (p.1027) names only "FROM_PIN", "TO_PIN" and "LIB_CELL". UNSUPPORTED: they are
     undocumented properties found with `list_property` (the map's parenthesis says so; the paper does not).
   - `ALLOW_COMBINATORIAL_LOOPS` "UG912; UG903": 0 hits in UG912, UG903, UG906, UG835 v2026.1. UNSUPPORTED.
   - `reset_path` "UG903" (C2 guard removal, run_impl.tcl l.370): UG903 v2026.1 documents only the
     `-reset_path` option of the exception commands (p.143); UG835 v2026.1 has
     no `reset_path` entry (it is only mentioned in the group_path note, p.1052). It is also absent from
     `docs/command_audit.csv`, whose checker silently drops any word Vivado's `info commands` does not
     know (audit_commands.py l.166 and l.313-314). The call is `catch {reset_path -to $obj}`, so a
     failure would be silent and the ageing-aware `set_max_delay` guards would stay in force when the
     guard_aware WNS is measured. [J] Check the vivado.log of 20261020T070949Z/083602Z_impl_guard_* and
     20261020T130758Z_impl_spread_* before C2/C7 are used; the run logs are not in the repository.

9. **The command audit is stale and has a blind spot.** [S] `docs/command_audit.csv` was checked on
   2026-10-24; run_activity.tcl was changed on 2026-10-26 (audited up to its line 385 of 533) and
   run_lutctx.tcl is not in the CSV at all. Not audited: `read_saif -strip_path`, `report_power -file`,
   `report_switching_activity -static_probability -signal_rate -file`, `set_operating_conditions
   -ambient_temp`, `HD.CLK_SRC`, `get_timing_paths -hold`, `config_timing_corners -delay_type min_max`,
   `report_timing -path_type full_clock_expanded`, `reset_path`. I checked the first eight against
   UG835 v2026.1 by hand: all are documented (read_saif p.1272, report_switching_activity p.1573,
   set_operating_conditions p.1788, config_timing_corners p.194, report_timing -path_type and
   get_timing_paths -hold in their syntax blocks; HD.CLK_SRC UG905 Table 6 and UG912 port table).
   [J] Re-run the audit and make "not a command" a FAIL instead of a silent drop.

10. **The 0.30 ns LUT arc class is not explained by any data-sheet switching characteristic.** (Task 3,
    §5.) [S] DS181 v1.27.1 Table 27 p.28: TILO = 0.13 ns (-1); Vivado's 0.124/0.105/0.097 ns at -1/-2/-3
    (STUDY_PLAN S9) are 0.95/0.95/0.97 of TILO 0.13/0.11/0.10, so the fast class is TILO. TILO_2
    (0.36 ns at -1, 0.30 at -2) is the path "through the F7AMUX multiplexer to the AMUX output" (UG474
    Table 11 p.64), which Vivado books as a separate MUXF7 cell; the slow class sits on plain LUT cell
    arcs leaving through A/B/C/D, the intrasite FF path and the MUX outputs alike (lutctx.csv, 310 arcs:
    slow on A 9, B 8, C 15, D 12, intrasite 63, AMUX 2, BMUX 2, CMUX 3, DMUX 2). [S] DS181 p.12 tells the
    reader to use the static timing analyser for "more specific, more precise, and worst-case guaranteed
    data", and Vivado's own 5LUT arcs (0.146-0.157 ns, run_lutarc) already exceed TILO 0.13 ns, so the
    data sheet cannot bound or explain Vivado's arc classes. [J] Keep "unexplained"; drop the
    expectation in STUDY_PLAN l.153-154 that DS181/UG474 would settle it.

11. **Patents: vendor practice supports the activity-aware idea but removes part of its novelty.**
    [S] Azizi et al., US 8,977,998 B1 (Altera, filed 2013-02-21), col. 6-7: "instead of increasing just
    the maximum delay by a worst-case EOL effect without increasing the minimum delay, both the minimum
    and maximum delays may be increased by a specific EOL effect factor that is scaled based on the
    static probability of the signal"; the static probability "may be estimated from simulation test
    vectors for the circuit design, user input or functional analysis" (col. 8); clocks at 50 % SP,
    recovery from clock frequency and from the longest constant interval. [J] Per-arc SP-scaled ageing
    from simulation vectors is patented prior art (2013). The paper cites it (l.165) but its novelty list
    (l.167) should say that the SP-based relaxation itself is not new; what is new is a measured weight
    for it, which the project does not have (item 4).

12. **Version and page drift in the bibliography.** `ug906` and `ug835` are cited as v2022.2 (p.236),
    `ds181` as "v1.27, February 2022", `ug116` as rev 10.20; the files on hand are UG906/UG835 v2026.1,
    DS181 v1.27.1 (2024-07-03) and UG116 v10.21; the tool used is Vivado 2025.2.1. The UG906 statement
    exists in v2026.1 at p.256 (item A10 below) with different wording. UG905 v2023.2 is marked
    "OBSOLETE" by AMD (p.1-3, "Obsolete Document Notice"). DS923 p.1 states the 0.85/0.72 V option for
    -2LE only, not for -1LI (STUDY_PLAN l.125 and the method map imply both). [J] Cite the versions on file
    (or the 2025.2 ones matching the tool) with their pages.

---------------------------------------------------------------------------------------------------

## 2. Audit table of claims

### 2.1 docs/OFFICIAL_METHOD_MAP.md, §1 (tool features)

| # | row / claim | document checked | verdict | evidence |
|---|---|---|---|---|
| M1 | synthesis `synth_design -mode out_of_context -directive -flatten_hierarchy -retiming -generic` | UG901, UG835 v2026.1 | OK | all options present in UG901 (out_of_context 5, -flatten_hierarchy 7, -generic 5, -retiming 1 hits) and in the audit CSV |
| M2 | `create_clock`, `set_clock_uncertainty -setup`, `set_max_delay`, `reset_path` / UG903, UG835 | UG903, UG835 | OK except `reset_path`: UNSUPPORTED | see finding 8 |
| M3 | "set_timing_derate is in UG903's list of unsupported SDC commands" | UG903 v2026.1 App. A p.188-189 | OK | "Unsupported SDC Commands ... • set_timing_derate" |
| M4 | implementation commands / UG904, UG835 | UG904, UG835 | OK | directives Default/Explore/ExtraTimingOpt/ExtraNetDelay_high/WLDrivenBlockPlacement present (UG904 l.3917 etc.) |
| M5 | "operating conditions `set_operating_conditions -grade` / UG835; UG907" | UG835 p.1788, UG903 p.188 | OK-nuance (command documented; effect on timing contradicted) | "This command does not affect timing reports" (UG903 Table 14) |
| M6 | `config_timing_corners`, `get_timing_paths`, `report_timing` / UG906, UG835 | UG835 p.194 | OK | p.194: "The slow corner represents a device operating with the greatest manufacturing tolerances, the lowest voltage, and the highest temperature" (see §6.4) |
| M7 | `get_net_delays -to -interconnect_only`, `get_timing_arcs -from` / UG835 | UG835 p.904, p.1027 | OK | p.905: "The net delay can also include delay through logic elements or device sites, or just include the interconnect delay" |
| M8 | arc properties `DELAY_SLOW_MAX_RISE` etc. / UG912 | UG912 v2026.1, UG835 | UNSUPPORTED | not in UG912; UG835 names only FROM_PIN, TO_PIN, LIB_CELL |
| M9 | `LOC`, `BEL`, `LOCK_PINS` / UG912, UG903 | UG912 p.249, UG903 p.148 | OK | UG912: "timing-critical LUT inputs to be mapped to the fastest A6 and A5 physical LUT inputs" |
| M10 | `ALLOW_COMBINATORIAL_LOOPS` / UG912, UG903 | UG912, UG903, UG906, UG835 | UNSUPPORTED | 0 hits |
| M11 | `get_sites`, `get_tiles`, `get_bel_pins`, `get_site_pins`, `get_nodes`, net property `ROUTE` | UG835, UG912 | OK | ROUTE in UG912 net property table (p.107) |
| M12 | `write_verilog -mode funcsim` ... "no SDF delays, so glitches are not simulated" | UG900, UG907 | OK | UG907 p.21: "Functional simulations do not capture glitch activity." |
| M13 | xvlog/xelab/xsim, `open_saif`, `log_saif`, `run`, `close_saif`, `-debug typical` | UG900 v2026.1 | OK | UG900 "Generating SAIF Dumping": "Compile your RTL code with the -debug typical option to enable SAIF dumping" |
| M14 | `xelab -generic_top` for workloads | UG900 | OK | option listed (3 hits) |
| M15 | timing simulation `--relax -maxdelay -transport_int_delays -pulse_r 0 -pulse_int_r 0 -pulse_e 0 -pulse_int_e 0` "(the options of Vivado's own post-implementation timing simulation)" | UG900 | OK-nuance | all options exist; UG900 names only "-transport_int_delays, -pulse_r 0, and -pulse_int_r 0" as required ("IMPORTANT! Vivado simulator models include interconnect delays..."); that the rest are "Vivado's own" set is not stated in UG900 |
| M16 | `write_sdf -mode timesim -process_corner slow` | UG835 | OK | "-process_corner [ fast | slow ] ... By default, the SDF file is written for the slow process corner" |
| M17 | power tier: `read_saif -strip_path`, `set_operating_conditions -ambient_temp`, `report_power`, `report_switching_activity` / UG907 (vectorless, junction temperature) | UG907, UG835 | OK (not in audit CSV) | UG907 p.19 "Vectorless Power Analysis"; UG835 p.1272, p.1573 |
| M18 | `HD.CLK_SRC` "(clock delay/skew estimate ...; the clock net stays 'unset', i.e. not routed, out of context)" / UG905 | UG905 v2023.2 p.9, Table 6 | OK (document obsolete) | p.9: "the clock net is not routed during the OOC implementation, and timing estimations are used to determine clock delays/skew. The HD.CLK_SRC constraint should be used to help improve timing estimations" - the S10 null result was predictable from this |
| M19 | "Zynq UltraScale+: -2LE and -1LI devices run at VCCINT 0.85 V or 0.72 V, DS925 v1.30 p. 1; Vivado lists them as -2L/-1L and -2LV/-1LV" | DS925 p.1, p.28 | OK | p.1 "Some -2LE and -1LI devices can operate at a VCCINT voltage at 0.85V or 0.72V"; p.28 Table 26 note 1 "listed in the Vivado Design Suite as -1LV and -2LV" |
| M20 | "(DS923 states the same for Virtex UltraScale+)" | DS923 v1.20 p.1 | OK-nuance | DS923 p.1 names "-2LE" only |
| M21 | "Vivado has no STATIC_PROBABILITY net property" | UG912, UG907 | OK (consistent) | UG912 has no such property; UG907 defines SP only as an activity value (p.9) |

### 2.2 docs/OFFICIAL_METHOD_MAP.md, §2 and §4

| # | claim | verdict | evidence |
|---|---|---|---|
| M22 | "static stress causes about 10 times the Vth shift of dynamic stress (dynamic weight 0.1) / Xilinx WP224 v1.1" | OK-nuance (quote exists; "weight" and "90 nm" are the project's) | WP224 p.2, quoted in finding 4 |
| M23 | §4 "Dynamic weight 0.1. This is WP224's 'about 10 times' (90 nm)" | OK-nuance | WP224 says "roughly ten times", in a 90 nm white paper, sourced to Ref 3 (node not stated) |
| M24 | "vendor anchors: about 3 % lifetime slow-down; designed for 20 years; HTOL FIT counts / WP224, WP256, UG116 rev 10.20" | 3 %: OK (WP224 p.3); 20 y: OK-nuance (WP256 p.3, see A6); UG116 10.20: UNVERIFIABLE, superseded by 10.21 | finding 6 |

### 2.3 params/*.yaml

| # | file:line, claim | verdict | evidence |
|---|---|---|---|
| P1 | path_mapping_factors.yaml l.33 "DS181 max 1.05 V" | OK | DS181 Table 2 p.2: "For -3, -2, -2LE (1.0V), -1, -1Q, -1M devices: internal supply voltage 0.95 1.00 1.05 V" |
| P2 | l.50, 61, 82, 119 "UG906 v2022.2 p.236: on 7 series the variable part of LUT delay is reported as net delay" | UNVERIFIABLE for v2022.2; OK-nuance in v2026.1 | v2026.1 p.256: "In 7 series devices, LUT delay is included in net delay. In UltraScale devices, it appears under logic delay. Expect higher Net Delay to Logic Delay ratios in 7 series architectures." The doc says "LUT delay", not "the variable part"; the project's own measurement (LUT arc 0.124 ns on every pin, pin difference in the net) is what supports "variable part". |
| P3 | sobas2023_zynqusp_16nm.yaml l.21 "vnom 0.85 V" | OK vs DS925 (Table 2 p.4 typ 0.850 V) | - |
| P4 | coutet2020 yaml l.116 "Vnom + 5 % (1.05 V)" | OK vs DS181 | - |

### 2.4 paper/main.tex and references.bib

| # | line, claim | verdict | evidence |
|---|---|---|---|
| A1 | l.165, l.743 Intel: "aspects of the FPGAs degrade with time" ... "is captured and modeled in the delay databases" | OK | WP-01139 p.3: "As with many electrical components, aspects of the FPGAs degrade with time. This degradation causes the transistors that make up the FPGA to slow down due to end- of-life effects such as electromigration, negative bias temperature instability, and hot carrier injection. This type of variation is captured and modeled in the delay databases." Also p.7: "Guard bands are added to the preliminary models to account for ... end-of-life deterioration." No horizon is stated. |
| A2 | l.165 "Altera patents describe removing end-of-life pessimism per timing arc from signal probabilities" | OK | Azizi US 8,977,998, abstract and col. 6-8 (finding 11) |
| A3 | l.165 "replacing a fixed lifetime guardband by on-die aging measurement" | OK | Subbareddy US 12,216,150 (OCR) Background: "Device guard-banding is often used to compensate for device aging. A die that is intended to operate for a given number of years may be guard-banded based on the given number of years." and "Currently, the timing models may include timing guard-bands that provide that the circuit device will operate appropriately for the intended lifetime ... sometimes referred to as upfront guard-bands." |
| A4 | l.743 "its patents treat end-of-life delay increase as a worst-case term in timing analysis" | OK | Azizi col. 6: "increasing just the maximum delay by a worst-case EOL effect"; Subbareddy: upfront guard-bands "generally pessimistic" |
| A5 | bib altera2025patent "assigned to Altera Corp." | OK-nuance | front page: "Applicant: Intel Corporation"; "Assignee: Altera Corporation"; division of 16/232,023 filed 2018-12-25 |
| A6 | l.165 "a 2011 white paper states that circuits are designed for the threshold shifts expected over 20 years of operation" (WP256) | OK-nuance | WP256 p.3 lists it as one option for chip designers: "These effects can be reduced by applying lower voltage and temperature stresses, by using thicker oxide, or by designing the circuits to function within the range of threshold shifts that are expected to occur over 20 years of operation." The Xilinx-specific sentence is "Xilinx technology is designed for a less than 0.1% wear-out expectation per device after more than twenty years at maximum junction temperature." (a wear-out failure fraction, Virtex-6/Spartan-3 generation, not timing). Quote that one. |
| A7 | l.165, l.743 WP224 quote "simulations showed that the fabric speed decreases by about 3% ... worst case static condition", speed bins increased | OK | WP224 p.3, "Virtex-4 NBTI Characterization" |
| A8 | l.743 "undefined 'lifetime'" (WP224) | OK-nuance | WP224 p.2 gives the design target: "Typically, these conditions must allow for at least ten years of operation at the highest voltage and the highest temperature." The 3 % is not tied to it explicitly, but the paper's 10-year comparison is the right one. |
| A9 | l.165, l.743 Xilinx patent US 7,979,834 | **WRONG** | finding 1 |
| A10 | l.926, l.977, l.1010, bib ug906 "p.236: on 7 series the variable part of LUT delay is reported as net delay" | UNVERIFIABLE (v2022.2) / OK-nuance (v2026.1 p.256) | see P2 |
| A11 | l.165, bib ug116 (HTOL numbers, Tables 14 and 16, rev 10.20) | **WRONG table numbers; numbers superseded** | finding 6 |
| A12 | l.750 "55 degC ... the use temperature of the vendor's HTOL projection" | OK | UG116 Table 18 note p.22: "FIT is calculated based on 0.7 eV (0.58 eV for EPROM), 60% C.L. and TJ of 55 degC." [C] AF(125->55 degC, 0.7 eV) = 77.6; 0 fails, chi2(60 %, 2 dof) = 1.833 gives 10.6 FIT for 1,112,987 h: reproduces the 11 FIT. |
| A13 | l.750 "85 degC commercial, 100 degC extended/industrial" and nominal/maximum VCCINT | OK | DS181 Table 2 p.2-3 |
| A14 | l.750 "data-sheet minimum of 0.95 V and the 0.9 V of the -2L grade" | OK | DS181 Table 2 |
| A15 | l.875 "data-sheet tolerance +-50 mV" | OK | 0.95 / 1.00 / 1.05 V |
| A16 | l.899, l.914 "1.10 V is 50 mV above the data-sheet maximum" | OK | also [S] DS181 Table 1 p.1: absolute maximum VCCINT 1.1 V; Coutet's 1.50 V points are 0.4 V above absolute maximum ("Exposure to Absolute Maximum Ratings conditions for extended periods of time might affect device reliability", note 1). Strengthens the choice not to use kappa(1.50 V). Similarly DS925 Table 1 p.1: absolute max VCCINT 1.000 V, below Sobas's 1.105 V stress (context, not a citation error). |
| A17 | l.165 "The Artix-7 data sheet characterises timing at worst-case voltage and temperature and makes no statement about time" | OK | DS181 p.12: "All AC switching characteristics are representative of worst-case supply voltage and junction temperature conditions."; no lifetime/ageing text in DS181 |
| A18 | l.165 "Altera states a useful-life goal of 100,000 h (11.4 years) and counts an HTOL failure only when a device no longer meets the data sheet" | OK | RR69 p.5 "Product needs to meet lifetime goal of 100,000h of useful life." p.8 "A device is considered a failure if it does not pass data sheet specifications." |
| A19 | l.768, 943-944, 1079: 16 nm at 0.90 V | **WRONG as a data-sheet limit** for -1I | finding 5 |
| A20 | l.1079 "Vivado has no set_timing_derate (UG903, unsupported SDC commands)" | OK | UG903 p.189 |
| A21 | l.1130, l.1364 "the WP224 weight of 0.1 for dynamic stress ... WP224's 90 nm statement" | OK-nuance | finding 4 |
| A22 | l.1132 "xelab -generic_top, UG900" | OK | - |
| A23 | l.1154 timing simulation options "(UG900)" | OK-nuance | M15 |
| A24 | l.1156 "arc from the UG912 timing-arc properties" | **UNSUPPORTED** | M8 |
| A25 | l.1180 placer directives "UG904" | OK | - |
| A26 | l.167 "vendor timing models are closed and already contain an undisclosed end-of-life margin" | OK-nuance / inconsistent | Intel: documented; AMD UltraScale+: WP517/DS925 (finding 3); AMD 7 series: not documented. l.743 says "likely, though not documented" |
| A27 | bib ds181 "v1.27, February 2022" | OK-nuance | file is v1.27.1, 2024-07-03 |
| A28 | bib xilinxwp224 "NBTI Effects in 90 nm PMOS (Virtex-4 Family), WP224 v1.1, 2005 Nov" | OK | title page |

### 2.5 docs/STUDY_PLAN_2026-10-24.md

| # | line, claim | verdict | evidence |
|---|---|---|---|
| S1 | l.38-39 "WP224 statement that static stress shifts the threshold ~10x more than dynamic stress (weight 0.1; Xilinx WP224, 90 nm)" | OK-nuance | finding 4 |
| S2 | l.106 vectorless "UG907, 'Vectorless Power Analysis'; set_switching_activity, report_switching_activity" | OK | UG907 p.19; UG835 p.1573 |
| S3 | l.110 "read_saif -strip_path, UG835" | OK | UG835 p.1272: "Strip the specified instance path prefix ..." |
| S4 | l.116 "UG907 'Junction Temperature'; set_operating_conditions" | OK | UG907 l.716, l.1058 of the text; UG835 p.1788 |
| S5 | l.125 "-2LE and -1LI ... (DS925 v1.30 p. 1 ...; DS923 v1.20 p. 1 for Virtex UltraScale+)" | OK-nuance | DS923 names -2LE only |
| S6 | l.153-155 "DS181 and UG474 PDFs ... still needed (no full text here)" | stale | both are now in sources/ (see finding 10) |
| S7 | l.200-204 S10 result "HD.CLK_SRC does not produce a routed clock tree out of context" | OK, predicted by UG905 p.9 | M18 |
| S8 | l.205-209 S9 "7-series LUT6 arc: -1 0.124, -2 and -2L 0.105, -3 0.097 ns" | consistent with DS181 TILO (§5) | - |

---------------------------------------------------------------------------------------------------

## 3. Per-document notes

**WP224 v1.1 (2005, Virtex-4, 90 nm).** [S] p.2: NBTI definition; "Typically, these conditions must
allow for at least ten years of operation at the highest voltage and the highest temperature."; the 10x
static/dynamic sentence (finding 4). p.3: 3 % fabric slow-down by simulation, speed bins increased;
qualification "at voltages and temperatures well beyond the absolute maximum ratings"; DCM: "Dynamic NBTI
stress, however, does not lead to any reduction in performance because any voltage shift is applied
equally to both of the matched PMOS transistors in each delay tap." [J] The DCM sentence is the vendor's
own statement that the harm of static stress is the asymmetry between matched devices: under dynamic
stress both edges age alike. That supports the project's edge factor kappa (static) collapsing toward 1
for toggling nets, a point the activity-aware variant does not yet use (it scales amplitude only).

**WP256 v1.2 (2011, Virtex-6 / Spartan-3 generation).** [S] No statement about static vs dynamic stress
at all; only the generic wear-out paragraph and the "<0.1 % wear-out ... after more than twenty years at
maximum junction temperature" sentence (p.3). [J] Usable as a 20-year, max-Tj reliability anchor for a
40 nm generation; not usable for a timing margin or a stress weight.

**WP-01139-1.1 (Intel).** [S] EOL effects (EM, NBTI, HCI) modelled in the delay databases (p.3);
guard bands for "end-of-life deterioration" added to preliminary models (p.7); Commercial 0-85 degC,
industrial -40-100 degC (p.3). No lifetime horizon.

**UG116 v10.21.** [S] HTOL at "TJ = 125 degC temperature, maximum VDD and either dynamic or static
operation" (p.27); 0.7 eV Arrhenius, 60 % CL, FIT at 55 degC (p.22, p.27); 7 series 11 FIT, UltraScale+ 10
FIT (Tables 22, 35, 37). No lifetime horizon, no wear-out or timing statement. [J] HTOL pass/fail with a
0.7 eV extrapolation says nothing about BTI delay drift (BTI Ea is 0-0.15 eV per JEP122H), so the FIT
numbers are context only, as the paper uses them.

**RR69 (Altera 2025).** [S] p.5: "<200 FIT at 70 degC use condition", "lifetime goal of 100,000h of useful
life", "The wear-out mechanisms are outside of the useful life of the product." p.8: HTOL at 125 degC,
1.1-1.2 Vcc; Stratix II/Cyclone II "static life test mode", newer families "dynamic lifetest with a real
clocked configuration"; failure = fails data-sheet specifications; Ea 0.7 eV; per-mechanism constants
"see Table IV" (Table IV is not in the text layer of the file; unreadable/absent).

**AN 950 (Altera 2026.02.03).** [S] p.3: "-40 degC to 100 degC supports continuous operation over 11.4
years"; excursions 100-105 degC up to 5 % / 5,000 h, 100-110 degC up to 4.1 % / 4,100 h (Table 2, p.5);
p.8 "Excursion junction temperatures above 100 degC may have an impact on timing closure."

**WP517 v1.0 (AMD 2019).** [S] quoted in finding 2. UltraScale+ and Versal only.

**DS181 v1.27.1.** Table 2 (VCCINT, Tj), Table 27 (CLB switching), p.12 (worst-case V/T; use the STA for
precise data). [S] p.1: "-1LI devices ... have the same speed specifications as the -1 speed grade"
and the -1C/-1M equality (finding 7).

**DS925 v1.30 / DS923 v1.20.** VCCINT tables (finding 5), low-voltage naming (M19/M20), note 17 (finding
2). DS925 has no CLB switching table (0 hits for TILO/CLB delays), so there is no data-sheet LUT delay for
the 16 nm part.

**UG474 v1.9.** [S] p.18: "The propagation delay through a LUT is independent of the function implemented."
(consistent with lutctx: INIT does not separate the classes, purity 0.37). Table 10 p.62 (TILO note 1:
"This parameter includes a LUT configured as two five-input functions"), Table 11 p.64 (TOPAB, TILO_2),
Table 12 (carry). The running header of this file reads "UltraScale Architecture CLB User Guide" (a
document glitch); cite it as the 7 Series CLB User Guide.

**UG903 / UG835 / UG906 / UG904 / UG900 / UG901 / UG907 / UG912 v2026.1, UG905 v2023.2.** See §2.1 and §7.

**JEP122H (2016).** [S] NBTI, 5.3.2 p.18 (printed): Eaa "experimentally measured values range between
-0.01 to +0.15 eV", gate-voltage exponent "3 to 4", time exponent n "0.15 to 0.25"; 5.3.1 p.17: DC/AC
relation not established, duty-cycle dependent; "The estimated DC lifetime should be considered a figure
of merit for a process or technology comparison. A short DC NBTI 'lifetime' does not imply unacceptable
product performance under AC conditions." HCI 5.2 p.14: "For a digital circuit, like an inverter, HCI
stress only occurs during the device switching ... the conversion factor between DC stress and AC stress
can be large"; HCI Eaa -0.2 to +0.4 eV (n-channel). Table 6-1 p.83: NBTI rows Eaa -0.02 eV (power law in
V, exponent 3-4) and 0.55 eV (time exponent 1/6). Greek symbols (alpha, beta) are lost in the text layer.

**AEC-Q100 Rev J (2023).** [S] HTOL Grade 1 "+125 degC Ta for 1000 hours" (Table 2, printed p.12); HCI and
BTI (tests D3, D4): "The data, test method, calculations and internal criteria should be available to the
user upon request for new technologies" (p.14) - no conditions, no limits; Appendix 7 Table A7.1 (printed
p.42): example mission profile "tu = 12,000 hr (average operating use time over 15 yr)", "Tu = 87 degC
(average junction temperature in use environment)", "Ea = 0.7 eV (activation energy; 0.7 eV is a typical
value, actual values depend on failure mechanism and range from -0.2 to 1.4 eV)"; "for reference only".

**ZVEI Robustness Validation Handbook (2015).** [S] Table 5.1 p.18: "15 years (= 131,400 h), 600,000 km,
engine on 12,000 h, engine off 3,000 h, non-operating 116,400 h"; Fig. 9.2 p.30: 10,000 h operation in 15
years; Appendix F Table F1 p.64: 1000 h at 48 degC, 1600 h at 71 degC, 6500 h at 108 degC, 890 h at 150 degC;
FM1 "transistor degradation (Vt-shift) due to H2 diffusion thru silica with Ea = 0.42 eV"; NBTI stress
factors include "T; f; duty cycle" (failure-mechanism table, p.25).

**WP532.** Pre-route ML delay estimation for UltraScale+/Versal; irrelevant to post-route ageing.

**Patents.** See §6.

---------------------------------------------------------------------------------------------------

## 4. Task 2: WP224 and WP256 on static vs dynamic stress

- **WP224 quote** (p.2, "What is the NBTI Effect?"): "Static stress shifts the voltage threshold roughly
  ten times more than does dynamic stress [Ref 3]. For example, a shift of 10 mV can occur in a dynamic
  (switching) situation, and a shift of 100 mV can occur in the static case." Also p.2 Introduction: the
  shift is caused by "the duty cycle of the stressing voltage (static stress as compared to dynamic
  stress)"; p.3: "It is important to investigate NBTI under such static (stuck at 1 or 0), as well as
  dynamic stress conditions."
- **Node.** The white paper is about 90 nm Virtex-4, but the 10x sentence is a general PMOS statement
  attributed to Ref 3 (2002 EDL paper on dynamic NBTI); WP224 states no node, Vdd, frequency or duty
  cycle for it and reports no Virtex-4 static/dynamic measurement.
- **Is "dynamic weight 0.1" fair?** [J] Only as an order of magnitude for a PMOS Vth shift under 50 %-like
  AC switching versus DC, at an unstated older node. It is not a delay weight for 28 nm HKMG or 16 nm
  FinFET, it does not depend on duty cycle (JEP122H says the DC/AC relation is duty-cycle dependent and
  "not established"), and it says nothing about nets with SP between 0.05 and 0.95 being alike. The
  two measured FPGA sources the project already has (Sobas 16 nm ~1/3; Naouss duty law) are better
  anchors; 0.1 is the optimistic end of the band.
- **WP256**: no statement about static vs dynamic stress; nothing to read as a weight.

## 5. Task 3: DS181 / UG474 values and the 0.30 ns class

DS181 v1.27.1, Table 27 p.28, "ns, Max" (columns: -3, -2/-2LE at 1.0 V, -1, -1Q/-1M, -1LI at 0.95 V,
-2LE at 0.9 V):

| symbol | description (DS181) | -3 | -2/-2LE 1.0V | -1 | -1Q/-1M | -1LI | -2LE 0.9V |
|---|---|---|---|---|---|---|---|
| TILO | An-Dn LUT address to A | 0.10 | 0.11 | 0.13 | 0.13 | 0.13 | 0.15 |
| TILO_2 | An-Dn LUT address to AMUX/CMUX | 0.27 | 0.30 | 0.36 | 0.36 | 0.36 | 0.41 |
| TILO_3 | An-Dn LUT address to BMUX_A | 0.42 | 0.46 | 0.55 | 0.55 | 0.55 | 0.65 |
| TITO | An-Dn inputs to A-D Q outputs | 0.94 | 1.05 | 1.27 | 1.27 | 1.27 | 1.51 |
| TAXA / TAXB / TAXC / TAXD | AX inputs to A/B/C/DMUX | 0.62/0.58/0.60/0.68 | 0.69/0.66/0.68/0.75 | 0.84/0.83/0.82/0.90 | same as -1 | same as -1 | 1.01/0.98/0.98/1.08 |
| TBXB / TBXD / TCXC / TCXD / TDXD | BX/CX/DX to MUX outputs | 0.51/0.62/0.42/0.53/0.52 | 0.57/0.69/0.48/0.59/0.58 | 0.69/0.82/0.58/0.71/0.70 | same | same | 0.82/0.99/0.69/0.86/0.84 |
| TAS / TAH | An-Dn input to CLK on A-D FFs (setup/hold, Min) | 0.07/0.12 | 0.09/0.14 | 0.11/0.18 | 0.11/0.28 | 0.11/0.18 | 0.11/0.22 |
| TCKO | clock to AQ-DQ | 0.40 | 0.44 | 0.53 | 0.53 | 0.53 | 0.62 |

UG474 v1.9 definitions: TILO "A/B/C/D inputs to A/B/C/D outputs" incl. dual-LUT5 (Table 10 p.62); TITO
"through transparent latch" (Table 10); TILO_2 "through the F7AMUX multiplexer to the AMUX output ... or
... through the F7BMUX multiplexer to the CMUX output" and TOPAB/TOPBA/... "A/B/C/D inputs to AMUX/BMUX/CMUX
outputs" (Table 11 p.64); TOPCYA.. and TBYP for carry (Table 12). DS181 Table 27 gives **no values** for
TOPAB, TOPCY* or TBYP.

[C] Vivado slow-corner LUT6 arc / TILO: -1 0.124/0.13 = 0.954; -2 0.105/0.11 = 0.955; -3 0.097/0.10 = 0.97
(Vivado values from STUDY_PLAN S9). The fast class is TILO. The slow class (0.295-0.348 ns at -1, lutctx)
is 2.3-2.7 TILO. Scaling TILO_2 (0.36) by 0.954 gives 0.343 ns, within the observed range, but [J] TILO_2
cannot apply: it is the F7-mux path, which Vivado books as a MUXF7 cell, and the slow arcs are plain LUT
cell arcs whose outputs go to A/B/C/D, to the in-site flip-flop and to MUX pins in about the same
proportion as the fast arcs. TITO (latch flow-through) and TILO_3 (F8) do not apply either; TAS is a
setup, not an arc. Conclusion: no documented switching characteristic explains the class. Since DS181
values are "Max" over a speed grade and Vivado's own 5LUT arcs exceed TILO (0.146-0.157 vs 0.13 ns), the
data sheet can neither bound nor identify Vivado arc classes. A cheap check that remains: whether the
slow class scales with speed grade like TILO (x0.85 from -1 to -2) or like TILO_2 (x0.83); the lutgrid
study (S1) on -2/-3 parts would show it, but neither ratio identifies a mechanism.

## 6. Task 4 and 5: lifetime, mission profile, Ea, n; patents

### 6.1 What the documents state

| source | horizon | conditions | Ea | n / other |
|---|---|---|---|---|
| WP517 (AMD US+/Versal) | 10 y | continuous 0/-40 to 100 degC; 1-5 % of lifetime at 100-110 degC | - | Vivado timing met over lifetime (excursion devices) |
| DS925 note 17 | "device lifetime" | 1 % at 110 degC, same speed file | - | - |
| WP224 (Virtex-4) | "at least ten years" | "highest voltage and the highest temperature" | - | 3 % fabric slow-down, static worst case |
| WP256 | >20 y | "maximum junction temperature" | - | <0.1 % wear-out per device |
| UG116 | none | HTOL TJ >= 125 degC, VDD max, 1000 h, static or dynamic | 0.7 eV (failure rate) | FIT at 55 degC, 60 % CL |
| RR69 (Altera) | 100,000 h | <200 FIT at 70 degC | 0.7 eV | HTOL 125 degC, 1.1-1.2 Vcc |
| AN 950 | 11.4 y | continuous up to 100 degC | - | excursions 4.1-5 % |
| AEC-Q100 Rev J | 15 y service, 12,000 h operating (example) | avg Tj 87 degC | 0.7 typical, -0.2..1.4 eV | BTI/HCI data on request only |
| ZVEI 2015 | 15 y, 12,000 h engine-on; 10,000 h example | binned 48/71/108/150 degC (10/16/65/9 %) | 0.42 eV Vt-shift example; -0.2..1.4 eV | NBTI factors V, T, f, duty |
| JEP122H | - | - | NBTI -0.01..+0.15 eV; HCI -0.2..+0.4 eV | NBTI n 0.15-0.25, V exponent 3-4 |

### 6.2 What it means for 20 y / 100 degC [C] and [J]

- 20 y continuous = 175,200 h. Relative to 10 y (AMD), 11.4 y (Altera), 12,000 h and 10,000 h
  operating (AEC, ZVEI), the drift factor (t ratio)^n with n = 0.24-0.262 is 1.18-1.20, 1.14-1.16,
  1.90-2.02 and 1.99-2.12. The 20-year number is therefore 15-20 % above the vendors' own lifetime
  and about twice an automotive operating-hours profile at the same Tj.
- Temperature: with the project's low BTI activation energies the horizon matters more than Tj.
  100 -> 87 degC (AEC average) lowers the drift by x0.905 (Ea 0.089 eV, Coutet DC0), x0.834 (0.162 eV),
  x0.734 (0.275 eV, Sobas). JEP122H's NBTI range (-0.01..0.15 eV) contains Coutet DC0 (0.089) and is
  below Sobas (0.27); Coutet n = 0.262 is just above JEP122H's 0.15-0.25. The 0.7 eV of UG116/RR69/AEC
  is a failure-rate convention and must not be used for BTI drift (the project does not).
- 100 degC continuous is the Tj limit of E/I grades (DS181, DS925); for a C-grade -1 Artix-7 the
  limit is 85 degC. The project's "data-sheet limit" wording should name the grade.
- Recommendation [J]: give the margin at the vendor lifetime (10 y AMD) at 85/100 degC as the main
  number, 20 y as an extension; mention the automotive profile as a much milder case.

### 6.3 Patents

| patent | what it says | effect on the project |
|---|---|---|
| Azizi et al., US 8,977,998 B1 (Altera, 2015; filed 2013) | worst-case EOL by default; scale EOL per arc by static probability from "simulation test vectors ..., user input or functional analysis"; clocks at 50 % SP; recovery from clock frequency and from the longest constant interval; remove EOL pessimism on common clock segments; min and max delays both adjusted | supports the activity-aware idea and its inputs (SAIF SP); undermines novelty of "SP-aware ageing per arc"; confirms vendor default = worst-case EOL; no numbers |
| Subbareddy et al., US 12,216,150 B2 (Intel applicant, Altera assignee, 2025) | timing models "may include timing guard-bands ... for the intended lifetime", "upfront guard-bands" applied "uniformly across the entirety of the core fabric", "generally pessimistic"; replace by on-die aging measurement circuits (transition counters) feeding the timing model | supports "d0 contains a uniform EOL guardband" (for Intel/Altera); supports the paper's "required margin" framing; mechanism list in the background names thermal expansion, electromigration, oxidation, not BTI |
| Duong, US 7,979,834 B1 (Xilinx, 2011) | SSO / ground-bounce push-out and pull-in vs resource usage and clock-enable duty cycle | irrelevant to ageing; remove (finding 1) |
| Cho et al., US 2024/0137016 A1 (Intel, CPU) | "As a chip ages, a conventional clock gating technique can cause asymmetric degradation of transistors in the local clock network. The asymmetric degradation shifts the duty cycle of the clock signal"; fix: choose gating polarity | independent industrial evidence that static (gated) nodes age asymmetrically, i.e. the kappa/edge effect and clock-tree ageing the project cannot compute out of context (S10); not an FPGA timing-model statement; not cited in the paper (cite in S10b) |

None of the patents gives a number for the EOL guardband or for a static/dynamic weight. [J] Net effect:
they support the approach and the "required margin" framing, weaken the novelty claim for SP-based
relaxation, and leave the 0.1 weight unsupported.

## 7. Task 6: Vivado features related to ageing, derating or activity

[S] Searched UG835, UG903, UG904, UG906, UG907, UG912 v2026.1 for aging/ageing, end-of-life, wear-out,
NBTI/BTI, hot carrier, lifetime, derate, OCV: no ageing feature and no timing derate exists;
`set_timing_derate` is unsupported (UG903 p.189); `config_timing_analysis` (UG835 p.191) has no derate
option. Features the project does not use and could:

- `set_switching_activity` (UG835; UG907 p.20, "Power Constraints to Improve Vectorless Analysis"):
  set static probability / signal rate on inputs, resets, clock enables, or `-default_static_probability`,
  for a "designer-stated activity" variant of S7. UG907 p.20 gives the vectorless defaults: primary
  inputs "default static probability of 0.5 and a default toggle rate of 12.5%", reset inputs SP 0,
  clock-enable inputs SP 0.99. These defaults explain part of S7 (vectorless puts more path nets in the
  quasi-static band). `report_switching_activity` also reports "state dependent static probabilities on
  cells" (UG835 p.1573).
- `read_saif -out_file` (UG835 p.1273): writes the unmatched nets; quantifies the SAIF match rate that S7
  reports only through propagated nets.
- UG907 p.21-22: "Post-implementation simulation results are preferred ... Full timing simulation would
  be much more accurate, because it helps with capturing timing glitch information" - supports C11.
- `set_operating_conditions -voltage` (UG835 p.1789) can switch an UltraScale device to/from its
  low-voltage speed file; an alternative to separate part names for S9 (to be confirmed in a run).
- Clock uncertainty as a guard: UG906 p.86 (uncertainty for over-constraining, and AMD "does not
  recommend adding extra uncertainty to guarantee hardware functionality"); TIMING-44/45 (p.377): "Avoid
  overconstraining beyond 0.5 ns". [C] The C2 flat guard kappa*g*P (1.56 x 3.34 % x ~10 ns = 0.52 ns) sits
  at that DRC threshold; mention it.
- `report_design_analysis -extend` / logic vs net delay categories (UG906 p.255-256) and the 7-series
  note already used (P2).
- UG912 has no timing-arc properties, so the arc-property method rests on `list_property` only (M8).

## 8. Unreadable or unverifiable items

- Not on file, so not verifiable: UG906 v2022.2 (p.236), UG835 v2022.2, UG116 v10.20, DS181 v1.27
  (Feb 2022), WP224 Ref 3 (the source of the 10x statement).
- RR69 Table IV (per-mechanism constants) is referenced on p.8 but absent from the text layer.
- Subbareddy and Cho patents: OCR text; drawings and figure labels are garbled; claims and description
  readable. Azizi and Intel WP: two-column text interleaved, readable with care.
- JEP122H Table 6-1 and eqs. 5.3.1-5.3.4: Greek symbols lost in the text layer (values readable).
- ZVEI Fig. F1 / Table 9.1 histogram: too small to read at 130 dpi; the same data are in Table F1 (p.64).
- AEC-Q100 Table A7.1: layout scrambled in the text layer; values readable.
- The guard-study Vivado logs (needed for finding 8, `reset_path`) are not in the repository.
