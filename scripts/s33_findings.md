## Findings

1. **Within a node, the margin in % of the critical delay does not depend on the part.**
   - Coverage: per-design ratios against the reference part (median over the six S29 designs) for speed grades
     -2/-3, a larger die, Kintex-7 / Kintex UltraScale+ / Artix UltraScale+.
   - Bound: 0.97-1.01. Random workload: 0.97-1.01. Idle: 0.98-1.03.
   - Node medians over eight designs:
     - 28 nm: bound 4.77-4.89 %, random 3.47-3.82 %, idle 4.46-4.60 %.
     - 16 nm: bound 3.03-3.10 %, random 1.02-1.21 %, idle 2.98-3.06 %.
2. **The critical delay shrinks with the faster grades, the percentage does not.**
   - Critical delay at 28 nm: grade -2 0.82, grade -3 0.72, Kintex-7 0.68 of the -1 Artix-7.
   - Critical delay at 16 nm: grade -2 0.84 of the -1 Zynq US+.
   - The margin per design stays within ±5 % of the reference except where the implementation already changed
     it in S28/S29.
3. **The designs that vary between parts are the ones that vary between placer runs** (S28, S29): picorv32,
   serv and xgmii_tx.
   - 16 nm, running workload, max/min over the parts of the node: AES 1.61, picorv32 1.38, serv 1.71; every
     other design 1.03-1.08.
   - 28 nm: at most 1.23 (serv); bound at most 1.20 (16 nm) and 1.17 (28 nm).
   - A new part is therefore one more implementation, no more.
4. **What this does not show.** The ageing constants are those of the measured node for every part (28 nm:
   Coutet's XC7A15T; 16 nm: Sobas' Zynq US+). Whether a faster speed grade, another 7-series family or Kintex
   and Artix UltraScale+ age like the measured devices is not established by any source in the repository; the
   result is that the implementation does not change the percentage, not that the devices age alike.
   - picorv32 on xczu3eg-1 and xcku3p: 93 % of the path nets have SAIF activity (distributed-RAM nets, as S29).
