<!-- study: 20261020T083602Z_impl_guard_zu3eg_v5 | code 6be4327 | manifest sha256 393e7a4135fb | status complete | analysis code fe3ff4e -->
# Implementation settings: effect on f_path, rho and aged slack (20261020T083602Z_impl_guard_zu3eg_v5)

f_RO (dual chain, column, Slow) per part: xczu3eg-sbva484-1-i 0.529 (pin-corrected 0.424)

## Per design and condition (Slow corner)

| design | condition | part | period | WNS | achieved period | slices | f_path | f_path corr. | ρ corr. (r 0.47–0.67) | aged WNS | aged margin | worst changes | requirement = period |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| aes | base | xczu3eg-sbva484-1-i | 6.495 | 1.496 | 4.999 | 739 | 0.753 | 0.713 | 0.848 (0.803–0.889) | 1.412 | 1.29 % | 0 | True |
| aes | guard_flat | xczu3eg-sbva484-1-i | 6.495 | 1.457 | 5.038 | 723 | 0.769 | 0.734 | 0.837 (0.788–0.881) | 1.373 | 1.30 % | 0 | True |
| aes | guard_aware | xczu3eg-sbva484-1-i | 6.495 | 1.429 | 5.066 | 738 | 0.944 | 0.935 | 0.731 (0.651–0.804) | 1.355 | 1.13 % | 0 | False |
| biriscv | base | xczu3eg-sbva484-1-i | 9.020 | 0.192 | 8.828 | 2197 | 0.728 | 0.690 | 0.860 (0.818–0.898) | 0.041 | 1.68 % | 0 | True |
| biriscv | guard_flat | xczu3eg-sbva484-1-i | 9.020 | 0.710 | 8.310 | 2211 | 0.724 | 0.699 | 0.856 (0.812–0.895) | 0.569 | 1.56 % | 0 | True |
| biriscv | guard_aware | xczu3eg-sbva484-1-i | 9.020 | 0.264 | 8.756 | 2076 | 0.720 | 0.689 | 0.860 (0.819–0.898) | 0.110 | 1.70 % | 0 | False |
| blake2s | base | xczu3eg-sbva484-1-i | 8.040 | 0.897 | 7.143 | 651 | 0.649 | 0.630 | 0.892 (0.859–0.921) | 0.769 | 1.59 % | 0 | True |
| blake2s | guard_flat | xczu3eg-sbva484-1-i | 8.040 | 0.788 | 7.252 | 620 | 0.655 | 0.636 | 0.889 (0.855–0.919) | 0.659 | 1.60 % | 0 | True |
| blake2s | guard_aware | xczu3eg-sbva484-1-i | 8.040 | 0.590 | 7.450 | 622 | 0.660 | 0.644 | 0.885 (0.850–0.916) | 0.459 | 1.63 % | 0 | False |
| chacha | base | xczu3eg-sbva484-1-i | 6.805 | 0.801 | 6.004 | 533 | 0.620 | 0.597 | 0.909 (0.882–0.934) | 0.692 | 1.60 % | 0 | True |
| chacha | guard_flat | xczu3eg-sbva484-1-i | 6.805 | 1.199 | 5.606 | 532 | 0.588 | 0.564 | 0.927 (0.904–0.946) | 1.096 | 1.51 % | 0 | True |
| chacha | guard_aware | xczu3eg-sbva484-1-i | 6.805 | 0.816 | 5.989 | 526 | 0.596 | 0.576 | 0.920 (0.896–0.942) | 0.707 | 1.60 % | 0 | False |
| fpu_add | base | xczu3eg-sbva484-1-i | 3.518 | 0.755 | 2.763 | 114 | 0.627 | 0.610 | 0.903 (0.873–0.929) | 0.705 | 1.43 % | 0 | True |
| fpu_add | guard_flat | xczu3eg-sbva484-1-i | 3.518 | 0.703 | 2.815 | 117 | 0.686 | 0.626 | 0.894 (0.862–0.923) | 0.654 | 1.38 % | 0 | True |
| fpu_add | guard_aware | xczu3eg-sbva484-1-i | 3.518 | 0.824 | 2.694 | 116 | 0.698 | 0.680 | 0.866 (0.825–0.902) | 0.778 | 1.30 % | 0 | False |
| neorv32 | base | xczu3eg-sbva484-1-i | 3.511 | 0.836 | 2.675 | 188 | 0.716 | 0.694 | 0.858 (0.815–0.896) | 0.789 | 1.33 % | 0 | True |
| neorv32 | guard_flat | xczu3eg-sbva484-1-i | 3.511 | 0.525 | 2.986 | 191 | 0.965 | 0.965 | 0.716 (0.630–0.793) | 0.483 | 1.19 % | 0 | True |
| neorv32 | guard_aware | xczu3eg-sbva484-1-i | 3.511 | 0.593 | 2.918 | 198 | 0.698 | 0.649 | 0.882 (0.846–0.914) | 0.545 | 1.37 % | 1 | False |
| picorv32 | base | xczu3eg-sbva484-1-i | 3.099 | 0.770 | 2.329 | 164 | 0.747 | 0.709 | 0.850 (0.805–0.891) | 0.732 | 1.22 % | 0 | True |
| picorv32 | guard_flat | xczu3eg-sbva484-1-i | 3.099 | 0.755 | 2.344 | 162 | 0.720 | 0.696 | 0.857 (0.814–0.896) | 0.715 | 1.29 % | 0 | True |
| picorv32 | guard_aware | xczu3eg-sbva484-1-i | 3.099 | 0.538 | 2.561 | 167 | 0.732 | 0.699 | 0.855 (0.812–0.894) | 0.497 | 1.32 % | 0 | False |
| serv | base | xczu3eg-sbva484-1-i | 2.755 | 0.564 | 2.191 | 35 | 0.749 | 0.745 | 0.831 (0.781–0.877) | 0.526 | 1.37 % | 0 | True |
| serv | guard_flat | xczu3eg-sbva484-1-i | 2.755 | 0.599 | 2.156 | 31 | 0.729 | 0.703 | 0.853 (0.809–0.893) | 0.562 | 1.36 % | 0 | True |
| serv | guard_aware | xczu3eg-sbva484-1-i | 2.755 | 0.506 | 2.249 | 33 | 0.708 | 0.682 | 0.864 (0.824–0.901) | 0.468 | 1.38 % | 0 | False |
| sha256 | base | xczu3eg-sbva484-1-i | 6.242 | 0.508 | 5.734 | 358 | 0.611 | 0.579 | 0.919 (0.894–0.941) | 0.405 | 1.66 % | 0 | True |
| sha256 | guard_flat | xczu3eg-sbva484-1-i | 6.242 | 0.614 | 5.628 | 343 | 0.648 | 0.628 | 0.893 (0.861–0.922) | 0.513 | 1.62 % | 0 | True |
| sha256 | guard_aware | xczu3eg-sbva484-1-i | 6.242 | 0.616 | 5.626 | 373 | 0.629 | 0.605 | 0.905 (0.877–0.931) | 0.516 | 1.60 % | 0 | False |
| sha512 | base | xczu3eg-sbva484-1-i | 7.343 | 0.817 | 6.526 | 711 | 0.615 | 0.589 | 0.913 (0.887–0.937) | 0.698 | 1.62 % | 0 | True |
| sha512 | guard_flat | xczu3eg-sbva484-1-i | 7.343 | 0.680 | 6.663 | 756 | 0.623 | 0.593 | 0.911 (0.885–0.935) | 0.558 | 1.66 % | 0 | True |
| sha512 | guard_aware | xczu3eg-sbva484-1-i | 7.343 | 0.506 | 6.837 | 703 | 0.642 | 0.617 | 0.899 (0.868–0.926) | 0.386 | 1.64 % | 0 | False |
| xgmii_tx | base | xczu3eg-sbva484-1-i | 3.919 | 1.086 | 2.833 | 174 | 0.783 | 0.756 | 0.825 (0.773–0.873) | 1.040 | 1.16 % | 0 | True |
| xgmii_tx | guard_flat | xczu3eg-sbva484-1-i | 3.919 | 1.098 | 2.821 | 175 | 0.767 | 0.735 | 0.837 (0.788–0.881) | 1.052 | 1.17 % | 0 | True |
| xgmii_tx | guard_aware | xczu3eg-sbva484-1-i | 3.919 | 0.884 | 3.035 | 186 | 0.784 | 0.756 | 0.826 (0.773–0.873) | 0.834 | 1.28 % | 0 | False |

## Spread over conditions, relative to base (median and range over designs)

| condition | Δ achieved period | Δ ρ corr. | Δ aged margin (points) | designs |
|---|---|---|---|---|
| guard_aware | +2.647 (-2.497 … +9.961) % | +0.000 (-0.117 … +0.033) | +0.015 (-0.156 … +0.121) | 11 |
| guard_flat | +0.644 (-6.629 … +11.626) % | -0.003 (-0.142 … +0.022) | -0.016 (-0.141 … +0.072) | 11 |

## Guard-band strategies (true slack after the guard is removed)

A strategy works if the aged WNS is >= 0: the design still meets the clock after 20 years.

| design | base WNS / aged WNS | guard_flat WNS / aged WNS | guard_aware WNS / aged WNS | aware guard mean ns |
|---|---|---|---|---|
| aes | 1.496 / 1.412 | 1.457 / 1.373 | 1.429 / 1.355 | 0.0764 |
| biriscv | 0.192 / 0.041 | 0.710 / 0.569 | 0.264 / 0.110 | 0.1356 |
| blake2s | 0.897 / 0.769 | 0.788 / 0.659 | 0.590 / 0.459 | 0.1153 |
| chacha | 0.801 / 0.692 | 1.199 / 1.096 | 0.816 / 0.707 | 0.0972 |
| fpu_add | 0.755 / 0.705 | 0.703 / 0.654 | 0.824 / 0.778 | 0.0398 |
| neorv32 | 0.836 / 0.789 | 0.525 / 0.483 | 0.593 / 0.545 | 0.0385 |
| picorv32 | 0.770 / 0.732 | 0.755 / 0.715 | 0.538 / 0.497 | 0.0326 |
| serv | 0.564 / 0.526 | 0.599 / 0.562 | 0.506 / 0.468 | 0.0182 |
| sha256 | 0.508 / 0.405 | 0.614 / 0.513 | 0.616 / 0.516 | 0.0585 |
| sha512 | 0.817 / 0.698 | 0.680 / 0.558 | 0.506 / 0.386 | 0.0806 |
| xgmii_tx | 1.086 / 1.040 | 1.098 / 1.052 | 0.884 / 0.834 | 0.0347 |
