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
