# S41 findings (2026-12-24, claude-opus-5-6)

Question (plan item V5): model v2 ages every element with the worse of its two edges. How much smaller is the margin when one transition is
followed through each path? A net held at 0 slows the falling edge, a net held at 1 the rising edge; inverting LUTs swap the edge.
Example: two buffers in a row. If both outputs are held at 0, a falling transition is slow in both. If the first is held at 0 and the second
at 1, a falling transition is slow only in the first and a rising one only in the second; model v2 counts both as slow.

1. Medians over 56 implementations (eight designs), worst edge -> edge followed:
   28 nm bound 4.79 -> 4.77 %, running 3.66 -> 3.47 %; 16 nm bound 2.99 -> 2.98 %, running 1.34 -> 1.12 %.
   Idle (serv, xgmii_tx): 3.78 -> 3.65 % and 2.59 -> 2.55 %.
2. The edge-followed margin is never larger. Median difference when running: -0.08 pp (28 nm) and 0.00 pp (16 nm); largest -1.03 and
   -0.85 pp. The medians over designs fall more than that because aes, picorv32 and serv change most:
   28 nm aes 3.96 -> 3.34 %, picorv32 4.22 -> 3.47 %; 16 nm aes 1.48 -> 1.09 %, picorv32 1.88 -> 1.57 %, serv 1.67 -> 1.49 %.
3. The medians of chacha, blake2s, sha256 and sha512 change by less than 0.1 pp. Likely reason: their XOR logic passes either edge as either
   edge, so the worst sequence is nearly always possible.
4. The worst-edge rule of model v2 is conservative. The numbers of the paper stay as they are.

Checks: with the worst edge everywhere, S35 is reproduced within 0.0000 pp. The edges printed by Vivado agree with the allowed edge pairs in
94,134 of 94,134 arcs that have a fixed polarity.

Limits: per-edge data come from one ring oscillator type per node (Coutet Fig. 105; Sobas & Marc 2023), 28 nm at five duty values. It is
assumed that LUT and routing share the same edge asymmetry. Several stages inside one LUT are not resolved.
