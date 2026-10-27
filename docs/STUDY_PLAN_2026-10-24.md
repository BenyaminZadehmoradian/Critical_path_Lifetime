# Study plan after the 2026-10 campaign (2026-10-24)

Sources searched for this plan: AMD documentation (UG474, UG835, UG900, UG903, UG906, UG907,
UG912, DS181, DS923, DS925), the 51 papers already read (`docs/LITERATURE_REVIEW_2026-10.md`,
local PDFs), new web/GitHub searches (FPGA ageing 2025-2026, ageing-aware STA code, clock-network
ageing, BTI mitigation, Vivado power/thermal), and every result of C1-C11 and lutarc/lutctx.
Rule unchanged: only the user's Vivado tools in the flow, every number from an official document,
a cited paper or our own simulation; out-of-node models only as labelled sensitivity.

Each study below is separate (own directory, manifest, registry decision) and is defined by:
question, reason (source), method (documented commands), runs, outputs, validity checks.

| ID | Study | Kind | Priority | Status |
|---|---|---|---|---|
| S1 | LUT arc over the whole die, pin lock vs router pins | Vivado | high | refused at start (tier check), to restart |
| S2 | Dynamic-stress weight: WP224 vs Sobas 16 nm vs Naouss 2026 duty law | analysis only | **highest** | implemented (analyze_aged.py); first result on run 6 below |
| S3 | Mixed active/idle profiles simulated directly | Vivado + xsim | high | done (results below) |
| S4 | Idle-time mitigation (input-vector control, keep-alive) | Vivado + xsim | medium | done (results below) |
| S5 | Activity on three more designs (sha512, chacha, blake2s) | Vivado + xsim | high | done (results below) |
| S6 | Statistical validity of the SAIF: simulated length and LFSR seed | Vivado + xsim | high | done (results below) |
| S7 | Vectorless activity (no testbench) vs simulated activity | Vivado | medium | done (results below) |
| S8 | Self-heating: junction temperature from Vivado power | Vivado | medium | done (results below) |
| S9 | Voltage dependence of Vivado's delay model (0.85 V vs 0.72 V devices) | Vivado | medium | done (results below) |
| S10 | Aged hold and clock-network ageing with a real clock tree | Vivado | medium | done: no routed clock out of context -> S10b in-context |
| S11 | Aged worst path beyond the 100 reported paths | Vivado | low | done (results below) |
| S12 | Exposure to elements no source characterises (CARRY, DSP, BRAM) | analysis only | low | implemented (scripts/exposure_elements.py) |

## S1 LUT arc over the whole die (prepared)
* Question: the 0.30 ns 7-series class is a property of the LUT instance (lutctx-1: arc property =
  report in 310/310) but no cell or neighbour property selects it, and identical configurations
  occur in both classes. Every isolated LUT tested (lutarc-1) had LOCK_PINS and sat mid-die.
* Method: `run_lutarc.tcl` tier grid: ~800 LUT6 spread over the die, alternately LOCK_PINS
  I0:A1..I5:A6 and unlocked; arc property, report value, physical pin, input-net ROUTE (UG912).
* Outputs: share of 0.30 ns arcs by lock / X column / clock region; if it appears only unlocked,
  the class follows a router choice -> follow-up on the ROUTE end nodes.

## S2 Dynamic-stress weight (analysis only, existing SAIFs)
* Question: every activity-aware margin (run 6, C4, C9, C11) uses the WP224 statement that static
  stress shifts the threshold ~10x more than dynamic stress (weight 0.1; Xilinx WP224, 90 nm).
  Two measured FPGA sources give a different weight:
  - Sobas 2023 thesis p.156 (16 nm UltraScale+): dynamic stress ages about 3x less (weight ~1/3);
  - Naouss et al. 2026 (MR 186, 116314; 65 nm Cyclone III, 1.8 V, 316 K, 25 Hz, duty 0-100 %):
    Eq. 14 with Table 3 gives, at 3000 h, worst-edge shift 6.12 ps (duty 0), 2.10 ps (duty 0.5),
    4.62 ps (duty 1), i.e. weight 0.34-0.45 at duty 0.5 for the worst edge; the rise+fall sum is
    3.48 / 3.06 / 2.43 ps, i.e. nearly duty-independent (computed here from their Table 3). Their
    text says the fall-edge shift is worst near duty 0.5 (Fig. 20); their fitted model puts the
    maximum at duty 0. This disagreement is reported, not resolved.
* Method: `analyze_aged.py` with a weight model per node instead of the binary rule: (a) WP224 0.1,
  (b) Sobas 1/3 on both nodes (stated as 16 nm), (c) Naouss Eq. 14 as a continuous function of the
  net's static probability, worst edge, normalised to its DC value, (d) the same with the mean of
  the two edges. Inputs: the SAIF-matched path nets of run 6, act_zu3eg, wl_*, tim_*.
* Outputs: margin per design / part / workload for (a)-(d); does "static = upper bound, activity
  removes 33-90 %" survive (b)-(d)? Paper: replaces the single-weight statement by a band.
* Validity: (c), (d) are 65 nm / 1.8 V shapes, used only as sensitivity, as the authors require
  (their Sec. 6.3).

### S2 first result (run 6, xc7a35t, margin % of the period)
| model | aes | picorv32 | sha256 |
|---|---|---|---|
| static (upper bound) | 4.15 | 4.14 | 4.82 |
| wp224 (0.1) | 1.17 | 2.76 | 0.48 |
| sobas (1/3) | 1.86 | 3.12 | 1.61 |
| naouss_worst | 2.69 | 3.03 | 1.73 |
| naouss_mean | 3.79 | 3.84 | 4.25 |

The activity reduction depends strongly on the weight: with WP224 it is 33-90 %, with the
two measured FPGA sources 25-67 % (sobas, naouss_worst) and 7-12 % (naouss_mean). The paper must
give this band, not the single WP224 value. S12 on run 6: sha256 has 15.7 % CARRY share; its
margin drops from 4.81 % to 3.33 % if carry elements did not age at all.

## S3 Mixed active/idle profiles, simulated
* Question: C9 has only pure profiles (always working, always idle). A real device alternates.
  A workload that works a fraction f of the time and idles otherwise can be simulated directly,
  so the time-averaged static probability of every net comes from xsim, not from an assumed rule.
* Method: tier `mix` of `run_activity.tcl`: testbench generic ACTIVE_PERCENT in {10, 50, 90}
  (bursts of operations followed by idle within the 200 us window), same netlist; analysis with
  every weight model of S2.
* Limit: alternation at the microsecond scale; recovery over hours/days between phases is not in
  any simulation (no source for 28 nm) and stays stated.

## S4 Idle-time mitigation
* Question: an idle design returns to the static bound (C9). Can a designer avoid it? Known
  methods: input-vector control in standby (Wu & Marculescu, DATE 2011, refs. 15-16), duty-cycle
  balancing (Khaleghi et al., FPL 2016 / TVLSI 2019), FPGA lifetime countermeasures (Srinivasan et
  al., TDSC 2008).
* Method: workloads `idle_toggle` (the bus master keeps writing LFSR data into the input
  registers without starting an operation) and `idle_keepalive` (one dummy operation every N
  cycles, N from 2^6..2^10), same netlist; aged margin with S2 weights.
* Output: how much of the idle penalty each method recovers; cost in activity (HCI, power from S8).

## S5 Activity on three more designs
* Question: C4/C9/C11 rest on three designs. The secworks cores sha512, chacha and blake2s use the
  same register interface as aes/sha256 and are already in `designs/`.
* Method: extend `tb_bus_activity.v` with their register maps (from the cores' own RTL), tiers
  full and workload on both parts.
* Output: C4/C9 tables with six designs.

## S6 Statistical validity of the SAIF
* Question: is 200 us enough, and how much does the LFSR seed move the margin?
* Method: tier `simlen` (same netlist, 50/100/200/400/800 us) and tier `seeds` (five LFSR seeds,
  generic SEED) for aes, sha256, picorv32 (firmware has no seed: simlen only).
* Output: convergence of the path-net static probabilities and of the margin; seed spread as the
  statistical error of the activity margin.

## S7 Vectorless activity
* Question: a designer without a testbench would use Vivado's vectorless propagation (UG907,
  "Vectorless Power Analysis"; `set_switching_activity`, `report_switching_activity`). How wrong is
  the aged margin then?
* Method: on the routed run-6 netlists, defaults and stated input activity; read the propagated
  static probability per path net; compare with the SAIF (also `read_saif -strip_path`, UG835,
  which failed in run 6 without -strip_path).
* Output: per-net SP error, margin with vectorless vs simulated activity.

## S8 Self-heating
* Question: the margins assume Tj = 100 degC. Vivado's power model gives Tj from power, ambient,
  airflow and heat sink (UG907 "Junction Temperature"; `set_operating_conditions`).
* Method: `report_power` with the SAIF (S7 read_saif fix) and vectorless, for the 11 designs and
  the activity designs, ambient 25/50/85 degC, default board and heat sink.
* Output: Tj - Tambient per design; whether self-heating changes the 20-year margin (through the
  temperature term of the drift model).

## S9 Voltage dependence of Vivado's delay model
* Question: the Ulm factor 1.95 (C8) is the slow-corner headroom; its split into process, voltage
  and temperature is not published. Vivado has delay models at two VCCINT for UltraScale+
  L devices: -2LE and -1LI run at VCCINT 0.85 V or 0.72 V (DS925 v1.30 p. 1 for Zynq UltraScale+; DS923 v1.20 p. 1 for Virtex UltraScale+).
* Method: same design and constraints on xczu3eg -2LE and -2LV (and -1L 7-series if installed),
  per-arc and per-net delays, path delays.
* Output: Vivado's own delay change per volt; one documented component of the corner headroom.
* Needs: `check_parts.tcl` for the L parts.

## S10 Aged hold and clock-network ageing
* Question: all studies are out-of-context with the clock on a port (skew <= 0.05 ns, setup only).
  With a real clock tree (BUFG), clock buffers toggle (dynamic stress) while data nodes may be
  static: asymmetric ageing can change skew and create hold violations (Arasu et al., ISQED 2014;
  "Clock tree design considerations in the presence of asymmetric transistor aging").
* Method: in-context wrapper (IBUF + BUFG, I/O registered), implementation, setup and hold paths
  (`get_timing_paths -hold`), aged delays per element with S2 weights, clock path included.
* Output: aged WHS and skew change per design.

## S11 Aged worst path beyond the reported paths
* Question: the aged analysis uses the 100 worst fresh paths; with activity the aged worst path
  changed in aes on 28 nm. Could a path ranked 100-2000 become the aged worst?
* Method: activity study with reports for 2000 paths (driver parameter K_REPORT).
* Output: rank of the aged worst path; required K.

## S12 Exposure to uncharacterised elements (analysis only)
* Question: carry chains (CARRY4/CARRY8), DSP and BRAM paths age by no published model.
* Method: share of the aged worst-path delay in these elements over all impl studies (11 designs,
  two nodes).
* Output: exposure table; the margin's sensitivity if these elements aged like LUTs or not at all.

## Papers and documents still needed (no full text here)
* AMD DS181 (Artix-7 data sheet) and UG474 (7 Series CLB) PDFs: CLB switching characteristics
  (TILO, TILO_2, TOPAB...) to compare with the 0.30 ns class.
* AMD DS925 (Zynq UltraScale+ data sheet) PDF: -2LE / -2LV timing statement.
* Arasu, Nourani, Cano, Carulli, Reddy, "Asymmetric Aging of Clock Networks in Power Efficient
  Designs", ISQED 2014.
* "Clock Tree Design Considerations in the Presence of Asymmetric Transistor Aging" (VDE, 2015?).
* Wu & Marculescu, "Aging-Aware Timing Analysis and Optimization Considering Path Sensitization",
  DATE 2011 (open PDF found) and its refs. 15-16 (standby input vectors).
* Khaleghi et al., "Stress-Aware Routing to Mitigate Aging Effects in SRAM-based FPGAs", FPL 2016.

## Results of plan run PLAN_20261025T081610Z (code 56f2c25, 2026-10-25/26)

18 of 19 studies `complete`, rc 0. lutgrid (S1) was refused by start_run.py (tier `grid` missing from
its tier check; fixed in 6bc0199) and has to be started again. Margins are % of the period (20 y,
100 degC); "removed" = share of the static-bound margin removed by activity with the WP224 weight.

* S6 length (`simlen`, 50/100/200/400/800 us; 20261025T081618Z_activity_simlen_*): margins identical to
  0.01 pp at every length for static/wp224/sobas; naouss_worst moves at most 0.07 pp (sha256 28 nm
  1.75 -> 1.68 %). 50 us is already converged.
* S6 seed (`seeds`, 5 LFSR seeds; 20261025T152603Z / 20261025T173038Z): spread 0.00 pp (static, wp224,
  sobas), <= 0.09 pp (naouss_worst), <= 0.03 pp (naouss_mean).
* S11 (`kpaths`, 1000 paths; 20261025T174449Z / 20261025T184856Z): same aged WNS and margin as with 100
  paths in all 6 design/part cases; the aged worst path is inside the 100 worst fresh paths.
* S5 (`act6`; 20261025T095925Z / 20261025T105903Z): sha512, chacha, blake2s. idle = static bound on both
  nodes (28 nm 4.76-5.00 %, 16 nm 1.52-1.55 %); random removes 90 % (wp224); blake2s constant 83 % /
  75 %. With six designs the C9 statement holds: idle returns to the static bound.
* S3 (`mix`; 20261025T112929Z / 20261025T130833Z): removed share (wp224) for 10/50/90 % active:
  aes 28 nm 21/62/72 %, 16 nm 5/48/57 %; sha256 87/90/90 % (28 nm), 88/90/90 % (16 nm). sha256 needs
  only 10 % activity to leave the quasi-static band on its path nets, aes needs most of the time.
  With naouss_mean the activity effect is small throughout (aes 28 nm 3.78-3.79 % vs 4.15 % static).
* S4 (`mitigate`; 20261025T132459Z / 20261025T145557Z): idle_toggle (LFSR data into the input registers,
  no start) recovers 0 % (path-net static share 0.99-1.00): the worst paths are inside the cores and
  are not reached by input toggling. Keep-alive every 64 idle cycles: aes 62 % (28 nm) / 48 % (16 nm),
  sha256 90 %; every 1024 cycles: aes 21 % / 5 %, sha256 87-88 %. The binary-model values of keep1024
  equal those of mix10, and keep64 those of mix50 (same static net set; the continuous Naouss models
  differ), to be checked on the SAIFs.
* S8 (`power`; 20261025T211312Z / 20261025T212007Z): Vivado Tj - ambient (default board, heat sink,
  airflow) 0.4-1.0 degC (xc7a35t, 0.08-0.21 W) and 0.6-1.7 degC (xczu3eg, 0.23-0.61 W) at 25/50/85 degC
  ambient. Self-heating of these designs does not change the 100 degC assumption.
* S7 (same studies, analyze_power.py fixed 2026-10-26; aes, sha256 28 nm checked here): Vivado's
  vectorless static probability of the path nets differs from the SAIF by a median 0.03-0.06 and
  puts many more path nets in the quasi-static band (aes 0.47 vs 0.08, sha256 0.15 vs 0.005), so the
  vectorless margin is much closer to the static bound (wp224 aes 2.82 vs 1.17 %, sha256 2.72 vs
  0.48 %). With read_saif Vivado reproduces the SAIF (median difference 0.000-0.002) on the
  simulated nets; the rest are propagated (aes 19 of 121, sha256 129 of 220).
* S10 (`clock`; 20261025T225130Z / 20261025T232843Z): HD.CLK_SRC does not produce a routed clock tree
  out of context; the clock path is one estimated 'net (fo=N, unset)'. Clock-tree ageing (skew) can
  therefore not be computed in this flow. Data-path ageing alone increases the hold slack (aes 28 nm
  0.058 -> 0.060-0.077 ns): no ageing-induced hold violation without asymmetric clock ageing.
  -> S10b: in-context wrapper (IBUF+BUFG, registered and serialised I/O to fit the package).
* S9 (`volt_lut` 20261026T002640Z, `volt_ulm` 20261026T013819Z): Vivado installs xczu3eg -1/-1L (0.85 V),
  -1LV and -2LV (0.72 V), -2/-2L (0.85 V); xc7a35t -1, -2, -2L, -3. Same-grade delay ratio 0.72 V /
  0.85 V (slow max): Ulm RO period x1.337 (-1) and x1.343 (-2); LUT arc A1 x1.42, A6 x1.5; loop
  nets x1.21. 7-series LUT6 arc: -1 0.124, -2 and -2L 0.105, -3 0.097 ns. -1L and -2L have the same
  delays as -1 and -2. This is Vivado's own voltage sensitivity, one documented component of the
  corner headroom (C8).

## How to run
`python3 vivado/local_run/run_campaign.py --plan 2026-10-24 --jobs 2` (see vivado/local_run/RUNS.md).
