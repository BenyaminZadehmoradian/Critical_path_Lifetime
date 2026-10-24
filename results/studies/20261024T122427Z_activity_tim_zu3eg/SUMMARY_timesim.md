# Functional vs timing simulation (20261024T122427Z_activity_tim_zu3eg)

| design | common nets | testbench results equal | nets with |dSP| > 0.05 | max |dSP| | toggles timing/func, all nets | path nets | toggles timing/func, path nets | timing-check messages | usable |
|---|---|---|---|---|---|---|---|---|---|
| aes | 10284 | yes (4) | 0 | 0.00657 | 3.414 | 124 | 3.921 | 8 (recrem:8 removal:8) | yes |
| picorv32 | 2646 | n/a (0) | 0 | 0.03106 | 1.313 | 96 | 1.307 | 2882 (width:5764) | yes |
| sha256 | 6831 | yes (9) | 0 | 0.00899 | 9.873 | 202 | 28.755 | 3 (recrem:3 removal:3) | yes |

usable = the testbench results are identical (or not printed) and no net's static probability
moves by more than 0.05: the timing simulation computes the same as the functional one, and its
extra toggles are glitches. SDF slow-corner maxima, no pulse rejection: the glitch count is an upper
bound for the SDF delays.
