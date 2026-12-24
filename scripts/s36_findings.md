# S36 findings (2026-12-24, claude-opus-5-6)

Question (plan item V6): a LUT takes the duty of its output net in model v2 (S15). How much does the margin depend on that
choice? Same 112 implementations and paths as S35, workload random; every LUT input net has SAIF data (100 %).

1. Duty of the path's input net instead of the output net: median change -0.007 pp (28 nm) and -0.009 pp (16 nm);
   range -0.08 to +0.10 pp and -0.21 to +0.23 pp. The choice has no systematic effect.
2. Worst signal at any pin of every LUT: +0.07 pp median, +0.17 pp at most at 28 nm (relative +1.9 %, at most +3.9 %);
   +0.10 pp median, +0.48 pp at most at 16 nm (relative +8.4 %, at most +42 %, xgmii_tx tightb 0.885 -> 1.255 %).
   This extends S25 variant e from 6 to 112 implementations; the medians agree with S25 (+1.9 % and +9.4 %).
3. Best signal at any pin: -0.04 / -0.07 pp median, -0.17 / -0.39 pp at most.
4. Cause of the 16 nm sensitivity: D rises from 1.38 at SP 0.06 to 2.66 for a quasi-static net. 118 of the 448 LUTs on
   the aged worst paths have a quasi-static input, but only 45 a quasi-static output (28 nm: 122 and 49 of 447).
5. The activity-independent bound (S22, S24) gives every element the largest D and is not affected.

Limits: which signal is right is not known from published 28/16 nm FPGA data. The multiplexer nodes inside the LUT are not
documented by the vendor; INIT strings are therefore not used, and the bracket holds for signals at the LUT pins only.
