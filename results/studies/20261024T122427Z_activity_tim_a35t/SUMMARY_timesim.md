# Functional vs timing simulation (20261024T122427Z_activity_tim_a35t)

| design | common nets | testbench results equal | nets with |dSP| > 0.05 | max |dSP| | toggles timing/func, all nets | path nets | toggles timing/func, path nets | timing-check messages | usable |
|---|---|---|---|---|---|---|---|---|---|
| aes | 10283 | yes (3) | 0 | 0.01249 | 4.427 | 121 | 4.286 | 160 (hold:80 setup:80 setuphold:160) | yes |
| picorv32 | 2650 | n/a (0) | 0 | 0.03785 | 1.335 | 98 | 1.635 | 115172 (hold:57586 setup:57586 setuphold:115172) | yes |
| sha256 | 6840 | no (5) | 1201 | 0.18984 | 12.127 | 220 | 37.07 | 2369 (hold:1435 setup:934 setuphold:2369) | NO |

usable = the testbench results are identical (or not printed) and no net's static probability
moves by more than 0.05: the timing simulation computes the same as the functional one, and its
extra toggles are glitches. SDF slow-corner maxima, no pulse rejection: the glitch count is an upper
bound for the SDF delays.
