## Findings

1. **The implementations of S28 are reproduced exactly.** All 72 rebuilt implementations have the same final
   period and WNS; the bound margin is identical and the random-workload activity margin agrees within 0.0005
   percentage points. (The two additional spread runs of 2026-10-31 with activity-13 also repeat every pass of the
   runs of 2026-10-28.) Vivado 2025.2.1 is deterministic on this machine, so an implementation can be rebuilt
   for a further workload instead of being stored.
2. **Idle workload: the margin of most designs does not depend on the implementation.** Per design the largest
   over the smallest margin is 1.05 (28 nm) and 1.07 (16 nm) in the median; the ratio to the design median has
   P5-P95 0.97-1.02 (28 nm) and 0.96-1.10 (16 nm). The worst aged path of an idle bus design is fully
   quasi-static (share 1.0) in every implementation, so the margin equals the bound and inherits its stability.
3. **picorv32 is the exception, also when idle.** Its idle firmware loop keeps part of the processor toggling:
   16 nm 1.70-2.92 % of the critical delay over five implementations (max/min 1.72), 28 nm 3.59-4.49 %
   (1.25). At 16 nm the reference (Default) implementation is the lowest: 0.65 of the design median for idle and
   0.59 for random. S27's assumption of a factor 1 for idle workloads was therefore wrong for this design.
4. **'tightb' reaches the shortest period within |WNS| <= 2.1 % of P on every design** (the old 'tight' ended at
   2.8-9.4 % on xczu3eg). On xczu3eg the shortest met period is much shorter than the two-pass P - WNS:
   critical delay 0.65-0.94 of the two-pass value, median 0.83 (aes 3.24 ns instead of 5.00 ns, picorv32
   1.64 ns instead of 2.33 ns). On xc7a35t it is 0.85-1.04, median 1.02. P - WNS of a two-pass
   implementation is therefore the critical delay of that implementation, not the shortest period the design
   can meet.
5. **The margin in % of the critical delay survives tight closure.** Bound: tightb / Default 1.01 (28 nm) and 1.04
   (16 nm) in the median, at most 1.10. Activity, random workload: median 1.01 and 1.05; idle 0.99 and 1.04.
   Exceptions follow the quasi-static share of the worst aged path, as in S28: picorv32 at 16 nm 2.32 % against
   1.12 % (random; share 0.67 against 0.06) and 2.82 % against 1.70 % (idle), aes at 16 nm 1.64 % against 1.39 %.
   In picoseconds the margin shrinks with the critical delay.
6. **Medians over designs.** Random workload: design medians 3.82 % (28 nm) and 1.22 % (16 nm); Default
   implementations 3.65 % and 1.09 %; tightb 3.82 % and 1.17 %. Idle: 4.60 % and 2.99 %; Default 4.60 % and 2.99 %;
   tightb 4.57 % and 3.06 %.
7. **SAIF coverage.** The share of path nets with a SAIF value is 1.0 except picorv32 (0.98-1.0; tightb on
   xczu3eg 0.934). The unmatched nets are the write-data and write-enable nets inside the distributed-RAM
   register file (cpuregs_reg_r1_*/DI*, /WE: 12 of 161 path nets of the tightb implementation), which the
   functional simulation netlist does not expose. They take the largest duty factor (conservative). If they
   toggled (D(0.5)) instead, the picorv32 tightb margins on xczu3eg would be 1.91 % instead of 2.32 % (random)
   and 2.42 % instead of 2.82 % (idle); the 'tight' implementation of S28 does not change (1.88 %, 2.63 %). The
   picorv32 16 nm values of the shortest-period implementation therefore carry a bracket of -18 %.
