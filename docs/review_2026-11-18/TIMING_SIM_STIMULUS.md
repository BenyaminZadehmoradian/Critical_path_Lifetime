# Timing simulations: testbench stimulus inside the setup/hold window of the input registers

Date: 2026-12-12. Model: claude-opus-5-5 (configured session model; Claude Code, Anthropic).

## Finding

Every post-implementation timing simulation (xsim, slow-corner SDF, UG900 options) reported setup/hold
violations. Counts of "violation detected" in `step3_xsim.log`:

| run | design | part | period | messages |
|---|---|---|---|---|
| 20261024T122427Z_activity_tim_a35t (C11) | aes / picorv32 / sha256 | xc7a35t | two-pass | 160 / 115,172 / 2,369 |
| 20261024T122427Z_activity_tim_zu3eg (C11) | aes / picorv32 / sha256 | xczu3eg | two-pass | 8 / 2,882 / 3 |
| 20261122T032450Z_activity_tightx_a35t | aes, serv, xgmii_tx, sha256, sha512, chacha, blake2s | xc7a35t | tightb | 206, 9,152, 33, 38, 3, 0, 0 |
| 20261208T181946Z_activity_tightx_picorv32_a35t | picorv32 | xc7a35t | tightb 5.127 ns | 22,226 |
| 20261209T070612Z_activity_tightx_zu3eg | aes, picorv32, serv, xgmii_tx, sha256, sha512, chacha, blake2s | xczu3eg | tightb | 3,334, 1,712, 165, 1,688, 17,505, 5,513, 1, 2 |

The violated registers are those loaded from top-level inputs, or registers fed through them:
- picorv32: `mem_rdata_q`, `decoded_*`, `cpu_state`.
- serv: `rf_ram_if/rdata0`, `immdec/*`.
- aes: `key_reg`, `block_reg`.
- sha256: `block_reg`, then `core/a_reg` and `e_reg`.
- xgmii_tx: `s_tdata_reg`.

Two mechanisms:
- **Rising-edge stimulus (picorv32, serv).** The testbench changes the DUT inputs on the rising edge. The change reached
  the input registers 0.23 ns after their clock (clock insertion delay), inside the hold window (limit 0.26 ns).
- **Falling-edge stimulus (bus and AXI-Stream testbenches).** The inputs change on the falling edge. At the shortest
  periods the unconstrained input paths of the out-of-context implementations took longer than half a period: setup
  violations by 15-70 ps.

Register-to-register paths are not involved: they are the paths Vivado closes, and the first violation of every log
is on an input-fed register. The functional simulations (zero delay, no timing checks) are not affected. Every
activity, margin and budget result uses functional SAIF, except:
- C11 (timing vs functional);
- the timing variant of tier tightx;
- the paper sentence "timing simulation ... change the margin by at most 0.08 percentage points (S6, C11)".
That claim stands on simulations whose input registers went through notifier/X events. C11 already marked
sha256 on xc7a35t as unusable (path-net toggles x37); this is the cause.

## Fix (activity-16)

Testbench parameter `IN_DLY` (ns), default 0 (all earlier runs unchanged). The timing variant passes
`IN_DLY = 0.8 * CLK_HALF_PERIOD` (0.4 period):
- **bus and AXI-Stream testbenches:** stimulus IN_DLY after the rising edge of the cycle in which it used to fall.
  The read is taken at that instant, before cs is released (read_data is combinational from cs/address). Reset is
  released by a delayed non-blocking assignment.
- **picorv32 and serv:** the DUT inputs are delayed copies of the testbench registers (`assign #(IN_DLY)`).

Check: `tests/test_tb_in_dly.py` runs every testbench on the RTL with IN_DLY = 0 and IN_DLY = 0.8 x half period.
The DUT outputs at every rising edge are identical over 2,000 cycles (all eight designs; aes also with the constant
workload).

Margins:
- hold: 0.4 period minus clock insertion, against the 0.23 ns observed;
- setup: the falling-edge stimulus (0.5 period) failed by at most 0.07 ns, so 0.4 period leaves about
  0.1 period less 0.07 ns.
Whether 0.4 period is inside the window for every design and part is measured, not assumed: the driver logs the
violation count of every timing simulation.

## Runs needed

`bash vivado/local_run/run_2026-11-18.sh timingfix`: tier timing (C11) and tier tightx on both parts. Then
C11 and the tightx comparison are redone. The paper sentence stays out until then.

## Result of the timingfix runs (2026-12-14)

Runs:
- 20261214T091251Z_activity_timing_infix: tier timing, two-pass period. Only xc7a35t ran: the timing tier takes
  its first part.
- 20261214T100533Z_activity_tightx_infix_a35t and 20261214T131905Z_activity_tightx_infix_zu3eg: tier tightx,
  shortest met period.

All three runs finished. "violation detected" messages, before -> after (IN_DLY = 0.4 period):

| design | timing a35t | tightx a35t | tightx zu3eg |
|---|---|---|---|
| aes | 160 -> **0** | 206 -> **0** | 3,334 -> 1,492 |
| picorv32 | 115,172 -> 686 | 22,226 -> 9,704 | 1,712 -> 20,088 |
| sha256 | 2,369 -> 2,369 | 38 -> **0** | 17,505 -> **0** |
| sha512 | - | 3 -> 484 | 5,513 -> **0** |
| serv | - | 9,152 -> 60 | 165 -> 165 |
| xgmii_tx | - | 33 -> **0** | 1,688 -> 1,671 (3,186 $width on R) |
| chacha | - | 0 -> **0** | 1 -> **0** |
| blake2s | - | 0 -> **0** | 2 -> 1 |

Clean after the fix: 9 of 19 simulations (corrected 2026-12-24; "10" was a miscount).

Two different causes remain:
1. **Input paths of the out-of-context implementations.** These paths are unconstrained, and their delay relative to
   the register clock differs by design and part:
   - aes on xczu3eg: CE of `key_reg` arrives 18-41 ps inside the setup window with the stimulus at 0.4 period;
     at 0.5 period it failed as well.
   - picorv32 on xc7a35t: at 0 the change came inside the hold window.
   - A single fixed delay cannot place every design inside its window. The window has to be measured per design
     with static timing: `set_input_delay` on the routed design for analysis only, setup and hold slack from the
     inputs.
2. **Internal registers at the two-pass period** (sha256 `core/a_reg` on xc7a35t, 2,369 messages unchanged; part
   of picorv32). The data change arrives 0-259 ps after the clock edge against a 262 ps hold limit. The register
   is internal, so the stimulus cannot cause it.
   - Candidate cause: the timing simulation uses the maximum SDF delays (`-maxdelay`, as Vivado's own
     post-implementation flow does) on a clock that is not buffered (out-of-context, no BUFG), so clock skew
     under maximum delays exceeds the short data paths.
   - Not yet checked.

Status: the timing-simulation comparison is valid only for the clean simulations above. The paper claim stays
withdrawn. Next steps:
- measure the input window per design with static timing (cause 1);
- for cause 2, compare `report_timing -hold` of `core/a_reg` with the simulated arrival, then simulate with
  the clock buffer (tier clktree netlists) or with -mindelay for the hold check.

## Correction and analysis (2026-12-24, claude-opus-5-6, study S39)

"No violation message" does not mean that the simulation is valid. In three of the nine clean simulations the design does not run: sha256 on
both parts and sha512 on xczu3eg (tier tightx). About 99 % of the nets that toggle in the functional simulation stay constant. The cause is
not known. The clean aes simulation of tier timing was not checked, because its data were not needed.

Usable: aes, xgmii_tx, chacha and blake2s on xc7a35t, chacha on xczu3eg; blake2s on xczu3eg has one message. The comparison with the
functional simulation is in studies/S39_workloads. The old figure (0.08 pp) stays withdrawn.
