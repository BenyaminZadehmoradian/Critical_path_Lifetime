# Where each step of the flow comes from

Every step of the Vivado flow uses a documented Vivado/xsim feature, and every number of the
ageing model comes from a cited source or from our own Vivado runs. This file lists both. It
does not repeat the page-level checks of `docs/VERIFICATION.md`.

## 1. Tool features (official AMD/Xilinx documentation)

The check runs on the tools that are installed. Run it on the machine that has Vivado:

    python3 vivado/local_run/audit_commands.py

It reads every command the drivers use (`run_*.tcl`, `lib*.tcl`, `export_timing_paths.tcl`,
`check_parts.tcl`, and the xsim batch script that `run_activity.tcl` writes) and checks
each one against the help text that ships with the installed tools:

- **Vivado commands:** `help -syntax <command>` inside Vivado. This text is the command's
  entry in UG835.
- **Simulator command lines (xvlog, xelab, xsim):** `<tool> --help`, which matches the
  Simulator Command-Line Reference in UG900.

The script writes `docs/command_audit.csv` and exits with a failure if any Vivado or
simulator command, or any option, is not in that help. Tcl built-in commands (Tcl 8.6
manual) and the project's own procs are listed but not checked.

| step | commands | official document |
|---|---|---|
| synthesis (out of context, directives, flattening, retiming, generics) | `synth_design -mode out_of_context -directive -flatten_hierarchy -retiming -generic` | UG901 Synthesis; UG835 |
| clock and constraints | `create_clock`, `set_clock_uncertainty -setup`, `set_max_delay`, `reset_path` | UG903 Using Constraints; UG835 |
| no derating in Vivado | `set_timing_derate` is in UG903's list of unsupported SDC commands, so the aged timing is computed afterwards from the per-element report delays | UG903 |
| implementation (directives, unplace/unroute, pblocks) | `opt_design`, `place_design [-directive] [-unplace]`, `phys_opt_design`, `route_design [-directive] [-unroute]`, `create_pblock`, `resize_pblock` | UG904 Implementation; UG835 |
| operating conditions | `set_operating_conditions -grade` | UG835; UG907 Power Analysis |
| timing corners and paths | `config_timing_corners -corner -delay_type`, `get_timing_paths -setup -max_paths -nworst`, `report_timing -of_objects -return_string` | UG906 Design Analysis and Closure; UG835 |
| net and arc delays | `get_net_delays -to -interconnect_only`, `get_timing_arcs -from`, arc properties `DELAY_SLOW_MAX_RISE` etc. (the run lists the property names Vivado reports: `ulmro_arcprops.txt`) | UG835; UG912 Properties Reference |
| fixed placement and pins of the RO | `LOC`, `BEL`, `LOCK_PINS`, `ALLOW_COMBINATORIAL_LOOPS` | UG912; UG903 (placement constraints) |
| physical objects | `get_sites`, `get_tiles`, `get_bel_pins`, `get_site_pins`, `get_nodes`, net property `ROUTE` | UG835; UG912 |
| netlist for simulation | `write_verilog -mode funcsim` (functional; no SDF delays, so glitches are not simulated) | UG900; UG835 |
| simulation and SAIF | `xvlog`, `xelab -debug typical -L unisims_ver -generic_top -s`, `xsim -tclbatch`, then inside xsim `open_saif`, `log_saif`, `run`, `close_saif` | UG900 Logic Simulation (SAIF dumping); UG835 |
| workload of the simulation (tier workload, activity-9) | the testbench's top-level generic set with `xelab -generic_top WORKLOAD=<0/1/2>` (aes, sha256) or `-generic_top FIRMWARE=<hex>` (picorv32); netlist, corner and period identical across workloads | UG900 (xelab -generic_top) |
| timing simulation with glitches (tier timing, activity-11) | `write_verilog -mode timesim -sdf_anno true -sdf_file`, `write_sdf -mode timesim -process_corner slow`; `xelab --relax -maxdelay -transport_int_delays -pulse_r 0 -pulse_int_r 0 -pulse_e 0 -pulse_int_e 0 -L simprims_ver -L secureip` (the options of Vivado's own post-implementation timing simulation) | UG900 (post-implementation timing simulation, SDF annotation); UG835 |
| controlled LUT arc experiment (run_lutarc.tcl) | LUT primitives with `LOCK_PINS`, `BEL`, `LOC` (DONT_TOUCH), `get_timing_arcs -from -to` and the timing-arc properties `DELAY_{SLOW,FAST}_MAX_{RISE,FALL}`, `report_timing` on the worst path through each input, `get_bel_pins` | UG903 (LOCK_PINS, BEL, LOC), UG912 (timing_arc properties), UG835 |
| context of the LUT arcs on the worst paths (run_lutctx.tcl) | same implementation as run 6; `get_timing_paths`, `get_pins -of_objects <path>` (path order), `report_timing -of_objects -return_string`, `get_timing_arcs` + timing-arc properties incl. SENSE, cell properties REF_NAME/INIT/BEL/LOC, `get_bel_pins`, `get_site_pins`, net FLAT_PIN_COUNT | UG835, UG912 |
| LUT arcs by physical input (analyze_activity.py Q4b) | analysis of the report_timing text and of `get_bel_pins` (arcs.csv); no new Vivado command | - |
| mixed, mitigation, seed and length tiers (activity-12) | testbench generics with `xelab -generic_top ACTIVE_PERCENT= KEEPALIVE_N= SEED= MIX_NS=`; simulated time with xsim `run` | UG900 |
| power and junction temperature (tier power, S7/S8) | `read_saif -strip_path <tb>/dut`, `set_operating_conditions -ambient_temp`, `report_power -file`, `report_switching_activity -static_probability -signal_rate -file`; vectorless run without read_saif | UG907 Power Analysis and Optimization (vectorless analysis, junction temperature); UG835 |
| clock tree and hold (tier clock, S10) | `HD.CLK_SRC` on the clock port (clock delay/skew estimate from a BUFGCTRL/BUFGCE site; the clock net stays 'unset', i.e. not routed, out of context), `config_timing_corners -delay_type min_max`, `get_timing_paths -setup/-hold`, `report_timing -path_type full_clock_expanded` | UG905 Hierarchical Design (HD.CLK_SRC); UG906; UG835 |
| part patterns (S9) | `get_parts <pattern>` lists every installed speed grade / VCCINT option (Zynq UltraScale+: -2LE and -1LI devices run at VCCINT 0.85 V or 0.72 V, DS925 v1.30 p. 1; Vivado lists them as -2L/-1L and -2LV/-1LV) | UG835; DS925 (DS923 states the same for Virtex UltraScale+) |
| activity read-back | Vivado has no `STATIC_PROBABILITY` net property to read back (found in the run-6 smoke test). `analyze_activity.py` parses the SAIF text that xsim writes (T0/T1/TC counts per net and DURATION) | UG900 |

## 2. Numbers of the ageing model (published sources, not Vivado)

These values are not produced by Vivado. Each one is taken from a cited publication. The
files are under `params/`, and the PDF of each thesis is in `sources/` with its SHA-256.

| value | where it comes from |
|---|---|
| drift g = 3.34 % (Artix-7 28 nm, K = 1, 20 y, 100 °C, 1.05 V) | Coutet 2020 thesis, DC0/DC1 model (`params/coutet2020_artix7_28nm.yaml`) |
| g = 1.234 % (Zynq UltraScale+ 16 nm, 0.90 V) | Sobas 2023 thesis (`params/sobas2023_zynqusp_16nm.yaml`) |
| κ = 1.56, r = 0.57 (range 0.47–0.67) | `params/path_mapping_factors.yaml`, with the derivation and its sources |
| f_RO (pin-corrected) 0.30 (7 series) / 0.45 (UltraScale+) | Coutet's chain packing, corrected with our own Vivado pin-booking runs (run 5) |
| static stress causes about 10 times the Vth shift of dynamic stress (dynamic weight 0.1) | Xilinx WP224 v1.1 |
| study S2 alternatives: dynamic weight 1/3 (16 nm) | Sobas 2023 thesis p. 156 |
| study S2 alternatives: duty-cycle law of the rise/fall shift (65 nm, 1.8 V, 3000 h; sensitivity only) | Naouss et al. 2026, Microelectronics Reliability 186, 116314, Eq. 14 and Table 3 |
| vendor anchors: about 3 % lifetime slow-down; designed for 20 years; HTOL FIT counts | WP224, WP256, UG116 rev 10.20 |

## 3. Numbers measured by our own runs

These values come only from a study directory: its `MANIFEST.json`, `events.jsonl` and
CSV outputs. They are listed per study in `results/db/studies.csv` and
`results/db/tables_index.csv`, which `export_results.py` writes. They include:

- WNS and period of every condition;
- per-element path delays;
- the logic and route split, and ρ;
- per-site RO delays;
- switching activity;
- memory and run time.

No value is extrapolated. The monitor reports finished and planned units as exact counts and
gives no time-to-completion.

## 4. Known approximations (stated, not hidden)

- **Functional simulation for the SAIF.** Glitches are missing, so the toggle rate (and with
  it HCI) is too low. The static probability, which drives BTI, is only slightly affected.
- **Dynamic weight 0.1.** This is WP224's "about 10 times" (90 nm), applied to 28 and
  16 nm.
- **Workload.** The activity is the testbench's (200 µs), not a field application's.
