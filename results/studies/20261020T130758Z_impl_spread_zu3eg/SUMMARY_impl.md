<!-- study: 20261020T130758Z_impl_spread_zu3eg | code a0ac4f8 | manifest sha256 30c2bab128ec | status complete | analysis code 60bbe04 -->
# Implementation settings: effect on f_path, rho and aged slack (20261020T130758Z_impl_spread_zu3eg)

f_RO (dual chain, column, Slow) per part: xczu3eg-sbva484-1-i 0.529 (pin-corrected 0.424)

## Per design and condition (Slow corner)

| design | condition | part | period | WNS | achieved period | slices | f_path | f_path corr. | ρ corr. (r 0.47–0.67) | aged WNS | aged margin | worst changes | requirement = period |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| aes | base | xczu3eg-sbva484-1-i | 6.495 | 1.496 | 4.999 | 739 | 0.753 | 0.713 | 0.848 (0.803–0.889) | 1.412 | 1.29 % | 0 | True |
| aes | guard_flat | xczu3eg-sbva484-1-i | 6.495 | 1.457 | 5.038 | 723 | 0.769 | 0.734 | 0.837 (0.788–0.881) | 1.373 | 1.30 % | 0 | True |
| aes | guard_aware | xczu3eg-sbva484-1-i | 6.495 | 1.429 | 5.066 | 738 | 0.944 | 0.935 | 0.731 (0.651–0.804) | 1.355 | 1.13 % | 0 | False |
| aes | base.pl_explore | xczu3eg-sbva484-1-i | 6.495 | 1.496 | 4.999 | 739 | 0.753 | 0.713 | 0.848 (0.803–0.889) | 1.412 | 1.29 % | 0 | True |
| aes | guard_flat.pl_explore | xczu3eg-sbva484-1-i | 6.495 | 1.457 | 5.038 | 723 | 0.769 | 0.734 | 0.837 (0.788–0.881) | 1.373 | 1.30 % | 0 | True |
| aes | guard_aware.pl_explore | xczu3eg-sbva484-1-i | 6.495 | 1.429 | 5.066 | 738 | 0.944 | 0.935 | 0.731 (0.651–0.804) | 1.355 | 1.13 % | 0 | False |
| aes | base.pl_timing | xczu3eg-sbva484-1-i | 6.495 | 1.391 | 5.104 | 782 | 0.780 | 0.744 | 0.832 (0.781–0.877) | 1.309 | 1.27 % | 0 | True |
| aes | guard_flat.pl_timing | xczu3eg-sbva484-1-i | 6.495 | 1.386 | 5.109 | 786 | 0.797 | 0.762 | 0.823 (0.769–0.871) | 1.303 | 1.28 % | 0 | True |
| aes | guard_aware.pl_timing | xczu3eg-sbva484-1-i | 6.495 | 1.405 | 5.090 | 840 | 0.807 | 0.777 | 0.815 (0.759–0.865) | 1.332 | 1.13 % | 0 | False |
| aes | base.pl_netdelay | xczu3eg-sbva484-1-i | 6.495 | 1.526 | 4.969 | 741 | 0.790 | 0.764 | 0.821 (0.768–0.870) | 1.454 | 1.11 % | 0 | True |
| aes | guard_flat.pl_netdelay | xczu3eg-sbva484-1-i | 6.495 | 1.434 | 5.061 | 735 | 0.785 | 0.748 | 0.830 (0.778–0.876) | 1.351 | 1.28 % | 0 | True |
| aes | guard_aware.pl_netdelay | xczu3eg-sbva484-1-i | 6.495 | 1.248 | 5.247 | 758 | 0.827 | 0.809 | 0.798 (0.737–0.853) | 1.165 | 1.28 % | 0 | False |
| aes | base.pl_wldriven | xczu3eg-sbva484-1-i | 6.495 | 1.498 | 4.997 | 726 | 0.763 | 0.731 | 0.838 (0.790–0.882) | 1.414 | 1.30 % | 0 | True |
| aes | guard_flat.pl_wldriven | xczu3eg-sbva484-1-i | 6.495 | 1.282 | 5.213 | 725 | 0.760 | 0.715 | 0.847 (0.801–0.888) | 1.195 | 1.34 % | 0 | True |
| aes | guard_aware.pl_wldriven | xczu3eg-sbva484-1-i | 6.495 | 1.783 | 4.712 | 752 | 0.782 | 0.750 | 0.829 (0.777–0.875) | 1.705 | 1.20 % | 0 | False |
| biriscv | base | xczu3eg-sbva484-1-i | 9.020 | 0.192 | 8.828 | 2197 | 0.728 | 0.690 | 0.860 (0.818–0.898) | 0.041 | 1.68 % | 0 | True |
| biriscv | guard_flat | xczu3eg-sbva484-1-i | 9.020 | 0.710 | 8.310 | 2211 | 0.724 | 0.699 | 0.856 (0.812–0.895) | 0.569 | 1.56 % | 0 | True |
| biriscv | guard_aware | xczu3eg-sbva484-1-i | 9.020 | 0.264 | 8.756 | 2076 | 0.720 | 0.689 | 0.860 (0.819–0.898) | 0.110 | 1.70 % | 0 | False |
| biriscv | base.pl_explore | xczu3eg-sbva484-1-i | 9.020 | 0.192 | 8.828 | 2197 | 0.728 | 0.690 | 0.860 (0.818–0.898) | 0.041 | 1.68 % | 0 | True |
| biriscv | guard_flat.pl_explore | xczu3eg-sbva484-1-i | 9.020 | 0.710 | 8.310 | 2211 | 0.724 | 0.699 | 0.856 (0.812–0.895) | 0.569 | 1.56 % | 0 | True |
| biriscv | guard_aware.pl_explore | xczu3eg-sbva484-1-i | 9.020 | 0.264 | 8.756 | 2076 | 0.720 | 0.689 | 0.860 (0.819–0.898) | 0.110 | 1.70 % | 0 | False |
| biriscv | base.pl_timing | xczu3eg-sbva484-1-i | 9.020 | 0.525 | 8.495 | 2414 | 0.732 | 0.698 | 0.856 (0.813–0.895) | 0.380 | 1.60 % | 0 | True |
| biriscv | guard_flat.pl_timing | xczu3eg-sbva484-1-i | 9.020 | 0.476 | 8.544 | 2364 | 0.712 | 0.676 | 0.867 (0.828–0.903) | 0.331 | 1.61 % | 0 | True |
| biriscv | guard_aware.pl_timing | xczu3eg-sbva484-1-i | 9.020 | 0.578 | 8.442 | 2242 | 0.738 | 0.707 | 0.851 (0.806–0.891) | 0.436 | 1.57 % | 0 | False |
| biriscv | base.pl_netdelay | xczu3eg-sbva484-1-i | 9.020 | 0.476 | 8.544 | 2202 | 0.719 | 0.696 | 0.857 (0.814–0.896) | 0.329 | 1.63 % | 0 | True |
| biriscv | guard_flat.pl_netdelay | xczu3eg-sbva484-1-i | 9.020 | 0.853 | 8.167 | 2184 | 0.702 | 0.667 | 0.873 (0.834–0.907) | 0.711 | 1.58 % | 0 | True |
| biriscv | guard_aware.pl_netdelay | xczu3eg-sbva484-1-i | 9.020 | 0.503 | 8.517 | 2211 | 0.735 | 0.720 | 0.845 (0.798–0.887) | 0.360 | 1.59 % | 0 | False |
| biriscv | base.pl_wldriven | xczu3eg-sbva484-1-i | 9.020 | 0.442 | 8.578 | 2197 | 0.740 | 0.709 | 0.850 (0.805–0.891) | 0.297 | 1.60 % | 0 | True |
| biriscv | guard_flat.pl_wldriven | xczu3eg-sbva484-1-i | 9.020 | 0.710 | 8.310 | 2211 | 0.724 | 0.699 | 0.856 (0.812–0.895) | 0.569 | 1.56 % | 0 | True |
| biriscv | guard_aware.pl_wldriven | xczu3eg-sbva484-1-i | 9.020 | 0.508 | 8.512 | 2076 | 0.731 | 0.702 | 0.854 (0.810–0.893) | 0.364 | 1.59 % | 0 | False |
| blake2s | base | xczu3eg-sbva484-1-i | 8.040 | 0.897 | 7.143 | 651 | 0.649 | 0.630 | 0.892 (0.859–0.921) | 0.769 | 1.59 % | 0 | True |
| blake2s | guard_flat | xczu3eg-sbva484-1-i | 8.040 | 0.788 | 7.252 | 620 | 0.655 | 0.636 | 0.889 (0.855–0.919) | 0.659 | 1.60 % | 0 | True |
| blake2s | guard_aware | xczu3eg-sbva484-1-i | 8.040 | 0.590 | 7.450 | 622 | 0.660 | 0.644 | 0.885 (0.850–0.916) | 0.459 | 1.63 % | 0 | False |
| blake2s | base.pl_explore | xczu3eg-sbva484-1-i | 8.040 | 0.897 | 7.143 | 651 | 0.649 | 0.630 | 0.892 (0.859–0.921) | 0.769 | 1.59 % | 0 | True |
| blake2s | guard_flat.pl_explore | xczu3eg-sbva484-1-i | 8.040 | 0.788 | 7.252 | 620 | 0.655 | 0.636 | 0.889 (0.855–0.919) | 0.659 | 1.60 % | 0 | True |
| blake2s | guard_aware.pl_explore | xczu3eg-sbva484-1-i | 8.040 | 0.590 | 7.450 | 622 | 0.660 | 0.644 | 0.885 (0.850–0.916) | 0.459 | 1.63 % | 0 | False |
| blake2s | base.pl_timing | xczu3eg-sbva484-1-i | 8.040 | 0.749 | 7.291 | 627 | 0.655 | 0.631 | 0.891 (0.859–0.921) | 0.618 | 1.63 % | 0 | True |
| blake2s | guard_flat.pl_timing | xczu3eg-sbva484-1-i | 8.040 | 0.455 | 7.585 | 608 | 0.652 | 0.622 | 0.896 (0.865–0.924) | 0.319 | 1.69 % | 0 | True |
| blake2s | guard_aware.pl_timing | xczu3eg-sbva484-1-i | 8.040 | 0.854 | 7.186 | 647 | 0.651 | 0.631 | 0.891 (0.858–0.921) | 0.728 | 1.57 % | 0 | False |
| blake2s | base.pl_netdelay | xczu3eg-sbva484-1-i | 8.040 | 1.013 | 7.027 | 629 | 0.620 | 0.592 | 0.912 (0.886–0.936) | 0.885 | 1.60 % | 0 | True |
| blake2s | guard_flat.pl_netdelay | xczu3eg-sbva484-1-i | 8.040 | 0.611 | 7.429 | 608 | 0.660 | 0.632 | 0.891 (0.858–0.920) | 0.480 | 1.63 % | 0 | True |
| blake2s | guard_aware.pl_netdelay | xczu3eg-sbva484-1-i | 8.040 | 1.003 | 7.037 | 611 | 0.662 | 0.640 | 0.887 (0.852–0.917) | 0.881 | 1.52 % | 0 | False |
| blake2s | base.pl_wldriven | xczu3eg-sbva484-1-i | 8.040 | 0.834 | 7.206 | 662 | 0.658 | 0.632 | 0.891 (0.858–0.920) | 0.704 | 1.62 % | 0 | True |
| blake2s | guard_flat.pl_wldriven | xczu3eg-sbva484-1-i | 8.040 | 0.789 | 7.251 | 638 | 0.628 | 0.604 | 0.906 (0.877–0.931) | 0.656 | 1.65 % | 0 | True |
| blake2s | guard_aware.pl_wldriven | xczu3eg-sbva484-1-i | 8.040 | 0.502 | 7.538 | 659 | 0.664 | 0.644 | 0.884 (0.850–0.916) | 0.372 | 1.61 % | 0 | False |
| chacha | base | xczu3eg-sbva484-1-i | 6.805 | 0.801 | 6.004 | 533 | 0.620 | 0.597 | 0.909 (0.882–0.934) | 0.692 | 1.60 % | 0 | True |
| chacha | guard_flat | xczu3eg-sbva484-1-i | 6.805 | 1.199 | 5.606 | 532 | 0.588 | 0.564 | 0.927 (0.904–0.946) | 1.096 | 1.51 % | 0 | True |
| chacha | guard_aware | xczu3eg-sbva484-1-i | 6.805 | 0.816 | 5.989 | 526 | 0.596 | 0.576 | 0.920 (0.896–0.942) | 0.707 | 1.60 % | 0 | False |
| chacha | base.pl_explore | xczu3eg-sbva484-1-i | 6.805 | 0.801 | 6.004 | 533 | 0.620 | 0.597 | 0.909 (0.882–0.934) | 0.692 | 1.60 % | 0 | True |
| chacha | guard_flat.pl_explore | xczu3eg-sbva484-1-i | 6.805 | 1.199 | 5.606 | 532 | 0.588 | 0.564 | 0.927 (0.904–0.946) | 1.096 | 1.51 % | 0 | True |
| chacha | guard_aware.pl_explore | xczu3eg-sbva484-1-i | 6.805 | 0.816 | 5.989 | 526 | 0.596 | 0.576 | 0.920 (0.896–0.942) | 0.707 | 1.60 % | 0 | False |
| chacha | base.pl_timing | xczu3eg-sbva484-1-i | 6.805 | 1.028 | 5.777 | 573 | 0.586 | 0.560 | 0.929 (0.907–0.948) | 0.922 | 1.56 % | 0 | True |
| chacha | guard_flat.pl_timing | xczu3eg-sbva484-1-i | 6.805 | 0.811 | 5.994 | 589 | 0.609 | 0.591 | 0.912 (0.886–0.936) | 0.702 | 1.61 % | 0 | True |
| chacha | guard_aware.pl_timing | xczu3eg-sbva484-1-i | 6.805 | 0.791 | 6.014 | 574 | 0.627 | 0.606 | 0.905 (0.876–0.930) | 0.684 | 1.57 % | 0 | False |
| chacha | base.pl_netdelay | xczu3eg-sbva484-1-i | 6.805 | 0.821 | 5.984 | 533 | 0.593 | 0.569 | 0.924 (0.901–0.945) | 0.711 | 1.62 % | 0 | True |
| chacha | guard_flat.pl_netdelay | xczu3eg-sbva484-1-i | 6.805 | 0.919 | 5.886 | 529 | 0.619 | 0.611 | 0.902 (0.872–0.928) | 0.813 | 1.55 % | 0 | True |
| chacha | guard_aware.pl_netdelay | xczu3eg-sbva484-1-i | 6.805 | 0.802 | 6.003 | 534 | 0.607 | 0.587 | 0.914 (0.888–0.937) | 0.694 | 1.58 % | 0 | False |
| chacha | base.pl_wldriven | xczu3eg-sbva484-1-i | 6.805 | 0.907 | 5.898 | 539 | 0.606 | 0.587 | 0.915 (0.889–0.938) | 0.799 | 1.59 % | 0 | True |
| chacha | guard_flat.pl_wldriven | xczu3eg-sbva484-1-i | 6.805 | 0.835 | 5.970 | 537 | 0.604 | 0.589 | 0.913 (0.887–0.937) | 0.724 | 1.63 % | 0 | True |
| chacha | guard_aware.pl_wldriven | xczu3eg-sbva484-1-i | 6.805 | 0.671 | 6.134 | 534 | 0.622 | 0.607 | 0.904 (0.875–0.930) | 0.562 | 1.60 % | 0 | False |
| fpu_add | base | xczu3eg-sbva484-1-i | 3.518 | 0.755 | 2.763 | 114 | 0.627 | 0.610 | 0.903 (0.873–0.929) | 0.705 | 1.43 % | 0 | True |
| fpu_add | guard_flat | xczu3eg-sbva484-1-i | 3.518 | 0.703 | 2.815 | 117 | 0.686 | 0.626 | 0.894 (0.862–0.923) | 0.654 | 1.38 % | 0 | True |
| fpu_add | guard_aware | xczu3eg-sbva484-1-i | 3.518 | 0.824 | 2.694 | 116 | 0.698 | 0.680 | 0.866 (0.825–0.902) | 0.778 | 1.30 % | 0 | False |
| fpu_add | base.pl_explore | xczu3eg-sbva484-1-i | 3.518 | 0.755 | 2.763 | 114 | 0.627 | 0.610 | 0.903 (0.873–0.929) | 0.705 | 1.43 % | 0 | True |
| fpu_add | guard_flat.pl_explore | xczu3eg-sbva484-1-i | 3.518 | 0.703 | 2.815 | 117 | 0.686 | 0.626 | 0.894 (0.862–0.923) | 0.654 | 1.38 % | 0 | True |
| fpu_add | guard_aware.pl_explore | xczu3eg-sbva484-1-i | 3.518 | 0.824 | 2.694 | 116 | 0.698 | 0.680 | 0.866 (0.825–0.902) | 0.778 | 1.30 % | 0 | False |
| fpu_add | base.pl_timing | xczu3eg-sbva484-1-i | 3.518 | 0.767 | 2.751 | 119 | 0.762 | 0.737 | 0.835 (0.786–0.880) | 0.717 | 1.43 % | 0 | True |
| fpu_add | guard_flat.pl_timing | xczu3eg-sbva484-1-i | 3.518 | 0.747 | 2.771 | 118 | 0.705 | 0.649 | 0.882 (0.846–0.914) | 0.701 | 1.32 % | 0 | True |
| fpu_add | guard_aware.pl_timing | xczu3eg-sbva484-1-i | 3.518 | 0.835 | 2.683 | 117 | 0.687 | 0.650 | 0.881 (0.846–0.913) | 0.791 | 1.25 % | 0 | False |
| fpu_add | base.pl_netdelay | xczu3eg-sbva484-1-i | 3.518 | 0.924 | 2.594 | 120 | 0.709 | 0.685 | 0.863 (0.821–0.900) | 0.879 | 1.27 % | 0 | True |
| fpu_add | guard_flat.pl_netdelay | xczu3eg-sbva484-1-i | 3.518 | 0.826 | 2.692 | 112 | 0.682 | 0.621 | 0.896 (0.865–0.924) | 0.781 | 1.28 % | 0 | True |
| fpu_add | guard_aware.pl_netdelay | xczu3eg-sbva484-1-i | 3.518 | 0.641 | 2.877 | 108 | 0.700 | 0.658 | 0.877 (0.840–0.910) | 0.595 | 1.31 % | 0 | False |
| fpu_add | base.pl_wldriven | xczu3eg-sbva484-1-i | 3.518 | 0.877 | 2.641 | 117 | 0.734 | 0.713 | 0.848 (0.802–0.889) | 0.832 | 1.28 % | 0 | True |
| fpu_add | guard_flat.pl_wldriven | xczu3eg-sbva484-1-i | 3.518 | 0.843 | 2.675 | 111 | 0.707 | 0.665 | 0.873 (0.835–0.907) | 0.798 | 1.28 % | 0 | True |
| fpu_add | guard_aware.pl_wldriven | xczu3eg-sbva484-1-i | 3.518 | 0.768 | 2.750 | 112 | 0.716 | 0.665 | 0.873 (0.835–0.907) | 0.723 | 1.28 % | 0 | False |
| neorv32 | base | xczu3eg-sbva484-1-i | 3.511 | 0.836 | 2.675 | 188 | 0.716 | 0.694 | 0.858 (0.815–0.896) | 0.789 | 1.33 % | 0 | True |
| neorv32 | guard_flat | xczu3eg-sbva484-1-i | 3.511 | 0.525 | 2.986 | 191 | 0.965 | 0.965 | 0.716 (0.630–0.793) | 0.483 | 1.19 % | 0 | True |
| neorv32 | guard_aware | xczu3eg-sbva484-1-i | 3.511 | 0.593 | 2.918 | 198 | 0.698 | 0.649 | 0.882 (0.846–0.914) | 0.545 | 1.37 % | 1 | False |
| neorv32 | base.pl_explore | xczu3eg-sbva484-1-i | 3.511 | 0.836 | 2.675 | 188 | 0.716 | 0.694 | 0.858 (0.815–0.896) | 0.789 | 1.33 % | 0 | True |
| neorv32 | guard_flat.pl_explore | xczu3eg-sbva484-1-i | 3.511 | 0.525 | 2.986 | 191 | 0.965 | 0.965 | 0.716 (0.630–0.793) | 0.483 | 1.19 % | 0 | True |
| neorv32 | guard_aware.pl_explore | xczu3eg-sbva484-1-i | 3.511 | 0.593 | 2.918 | 198 | 0.698 | 0.649 | 0.882 (0.846–0.914) | 0.545 | 1.37 % | 1 | False |
| neorv32 | base.pl_timing | xczu3eg-sbva484-1-i | 3.511 | 0.820 | 2.691 | 199 | 0.688 | 0.644 | 0.884 (0.850–0.916) | 0.774 | 1.30 % | 1 | True |
| neorv32 | guard_flat.pl_timing | xczu3eg-sbva484-1-i | 3.511 | 0.678 | 2.833 | 198 | 0.687 | 0.645 | 0.884 (0.849–0.915) | 0.631 | 1.35 % | 0 | True |
| neorv32 | guard_aware.pl_timing | xczu3eg-sbva484-1-i | 3.511 | 0.519 | 2.992 | 198 | 0.691 | 0.635 | 0.889 (0.856–0.919) | 0.470 | 1.41 % | 0 | False |
| neorv32 | base.pl_netdelay | xczu3eg-sbva484-1-i | 3.511 | 0.480 | 3.031 | 199 | 0.680 | 0.643 | 0.885 (0.850–0.916) | 0.429 | 1.45 % | 0 | True |
| neorv32 | guard_flat.pl_netdelay | xczu3eg-sbva484-1-i | 3.511 | 0.709 | 2.802 | 191 | 0.718 | 0.677 | 0.867 (0.828–0.903) | 0.661 | 1.38 % | 0 | True |
| neorv32 | guard_aware.pl_netdelay | xczu3eg-sbva484-1-i | 3.511 | 0.818 | 2.693 | 207 | 0.716 | 0.692 | 0.859 (0.817–0.897) | 0.775 | 1.24 % | 0 | False |
| neorv32 | base.pl_wldriven | xczu3eg-sbva484-1-i | 3.511 | 0.836 | 2.675 | 188 | 0.716 | 0.694 | 0.858 (0.815–0.896) | 0.789 | 1.33 % | 0 | True |
| neorv32 | guard_flat.pl_wldriven | xczu3eg-sbva484-1-i | 3.511 | 0.525 | 2.986 | 191 | 0.965 | 0.965 | 0.716 (0.630–0.793) | 0.483 | 1.19 % | 0 | True |
| neorv32 | guard_aware.pl_wldriven | xczu3eg-sbva484-1-i | 3.511 | 0.593 | 2.918 | 198 | 0.698 | 0.649 | 0.882 (0.846–0.914) | 0.545 | 1.37 % | 1 | False |
| picorv32 | base | xczu3eg-sbva484-1-i | 3.099 | 0.770 | 2.329 | 164 | 0.747 | 0.709 | 0.850 (0.805–0.891) | 0.732 | 1.22 % | 0 | True |
| picorv32 | guard_flat | xczu3eg-sbva484-1-i | 3.099 | 0.755 | 2.344 | 162 | 0.720 | 0.696 | 0.857 (0.814–0.896) | 0.715 | 1.29 % | 0 | True |
| picorv32 | guard_aware | xczu3eg-sbva484-1-i | 3.099 | 0.538 | 2.561 | 167 | 0.732 | 0.699 | 0.855 (0.812–0.894) | 0.497 | 1.32 % | 0 | False |
| picorv32 | base.pl_explore | xczu3eg-sbva484-1-i | 3.099 | 0.770 | 2.329 | 164 | 0.747 | 0.709 | 0.850 (0.805–0.891) | 0.732 | 1.22 % | 0 | True |
| picorv32 | guard_flat.pl_explore | xczu3eg-sbva484-1-i | 3.099 | 0.755 | 2.344 | 162 | 0.720 | 0.696 | 0.857 (0.814–0.896) | 0.715 | 1.29 % | 0 | True |
| picorv32 | guard_aware.pl_explore | xczu3eg-sbva484-1-i | 3.099 | 0.538 | 2.561 | 167 | 0.732 | 0.699 | 0.855 (0.812–0.894) | 0.497 | 1.32 % | 0 | False |
| picorv32 | base.pl_timing | xczu3eg-sbva484-1-i | 3.099 | 0.685 | 2.414 | 164 | 0.655 | 0.600 | 0.907 (0.880–0.932) | 0.643 | 1.37 % | 0 | True |
| picorv32 | guard_flat.pl_timing | xczu3eg-sbva484-1-i | 3.099 | 0.654 | 2.445 | 164 | 0.707 | 0.670 | 0.871 (0.832–0.906) | 0.612 | 1.36 % | 0 | True |
| picorv32 | guard_aware.pl_timing | xczu3eg-sbva484-1-i | 3.099 | 0.711 | 2.388 | 162 | 0.719 | 0.689 | 0.861 (0.819–0.899) | 0.669 | 1.35 % | 0 | False |
| picorv32 | base.pl_netdelay | xczu3eg-sbva484-1-i | 3.099 | 0.653 | 2.446 | 166 | 0.694 | 0.665 | 0.874 (0.836–0.908) | 0.610 | 1.38 % | 0 | True |
| picorv32 | guard_flat.pl_netdelay | xczu3eg-sbva484-1-i | 3.099 | 0.728 | 2.371 | 163 | 0.674 | 0.646 | 0.884 (0.849–0.915) | 0.687 | 1.33 % | 0 | True |
| picorv32 | guard_aware.pl_netdelay | xczu3eg-sbva484-1-i | 3.099 | 0.727 | 2.372 | 167 | 0.720 | 0.680 | 0.865 (0.825–0.902) | 0.689 | 1.23 % | 0 | False |
| picorv32 | base.pl_wldriven | xczu3eg-sbva484-1-i | 3.099 | 0.705 | 2.394 | 165 | 0.743 | 0.717 | 0.846 (0.799–0.887) | 0.667 | 1.21 % | 0 | True |
| picorv32 | guard_flat.pl_wldriven | xczu3eg-sbva484-1-i | 3.099 | 0.685 | 2.414 | 166 | 0.641 | 0.599 | 0.908 (0.881–0.933) | 0.641 | 1.41 % | 0 | True |
| picorv32 | guard_aware.pl_wldriven | xczu3eg-sbva484-1-i | 3.099 | 0.803 | 2.296 | 167 | 0.667 | 0.631 | 0.891 (0.859–0.921) | 0.763 | 1.31 % | 0 | False |
| serv | base | xczu3eg-sbva484-1-i | 2.755 | 0.564 | 2.191 | 35 | 0.749 | 0.745 | 0.831 (0.781–0.877) | 0.526 | 1.37 % | 0 | True |
| serv | guard_flat | xczu3eg-sbva484-1-i | 2.755 | 0.599 | 2.156 | 31 | 0.729 | 0.703 | 0.853 (0.809–0.893) | 0.562 | 1.36 % | 0 | True |
| serv | guard_aware | xczu3eg-sbva484-1-i | 2.755 | 0.506 | 2.249 | 33 | 0.708 | 0.682 | 0.864 (0.824–0.901) | 0.468 | 1.38 % | 0 | False |
| serv | base.pl_explore | xczu3eg-sbva484-1-i | 2.755 | 0.564 | 2.191 | 35 | 0.749 | 0.745 | 0.831 (0.781–0.877) | 0.526 | 1.37 % | 0 | True |
| serv | guard_flat.pl_explore | xczu3eg-sbva484-1-i | 2.755 | 0.599 | 2.156 | 31 | 0.729 | 0.703 | 0.853 (0.809–0.893) | 0.562 | 1.36 % | 0 | True |
| serv | guard_aware.pl_explore | xczu3eg-sbva484-1-i | 2.755 | 0.506 | 2.249 | 33 | 0.708 | 0.682 | 0.864 (0.824–0.901) | 0.468 | 1.38 % | 0 | False |
| serv | base.pl_timing | xczu3eg-sbva484-1-i | 2.755 | 0.467 | 2.288 | 36 | 0.705 | 0.660 | 0.876 (0.839–0.910) | 0.426 | 1.48 % | 0 | True |
| serv | guard_flat.pl_timing | xczu3eg-sbva484-1-i | 2.755 | 0.594 | 2.161 | 33 | 0.681 | 0.631 | 0.891 (0.859–0.921) | 0.556 | 1.39 % | 0 | True |
| serv | guard_aware.pl_timing | xczu3eg-sbva484-1-i | 2.755 | 0.494 | 2.261 | 35 | 0.693 | 0.647 | 0.883 (0.848–0.914) | 0.458 | 1.32 % | 0 | False |
| serv | base.pl_netdelay | xczu3eg-sbva484-1-i | 2.755 | 0.500 | 2.255 | 32 | 0.716 | 0.690 | 0.860 (0.818–0.898) | 0.464 | 1.32 % | 0 | True |
| serv | guard_flat.pl_netdelay | xczu3eg-sbva484-1-i | 2.755 | 0.562 | 2.193 | 34 | 0.701 | 0.665 | 0.873 (0.836–0.908) | 0.524 | 1.36 % | 0 | True |
| serv | guard_aware.pl_netdelay | xczu3eg-sbva484-1-i | 2.755 | 0.400 | 2.355 | 34 | 0.700 | 0.647 | 0.883 (0.847–0.914) | 0.361 | 1.41 % | 0 | False |
| serv | base.pl_wldriven | xczu3eg-sbva484-1-i | 2.755 | 0.565 | 2.190 | 34 | 0.691 | 0.653 | 0.880 (0.843–0.912) | 0.529 | 1.30 % | 0 | True |
| serv | guard_flat.pl_wldriven | xczu3eg-sbva484-1-i | 2.755 | 0.611 | 2.144 | 35 | 0.681 | 0.620 | 0.897 (0.866–0.925) | 0.573 | 1.39 % | 0 | True |
| serv | guard_aware.pl_wldriven | xczu3eg-sbva484-1-i | 2.755 | 0.622 | 2.133 | 33 | 0.666 | 0.629 | 0.892 (0.860–0.921) | 0.586 | 1.29 % | 0 | False |
| sha256 | base | xczu3eg-sbva484-1-i | 6.242 | 0.508 | 5.734 | 358 | 0.611 | 0.579 | 0.919 (0.894–0.941) | 0.405 | 1.66 % | 0 | True |
| sha256 | guard_flat | xczu3eg-sbva484-1-i | 6.242 | 0.614 | 5.628 | 343 | 0.648 | 0.628 | 0.893 (0.861–0.922) | 0.513 | 1.62 % | 0 | True |
| sha256 | guard_aware | xczu3eg-sbva484-1-i | 6.242 | 0.616 | 5.626 | 373 | 0.629 | 0.605 | 0.905 (0.877–0.931) | 0.516 | 1.60 % | 0 | False |
| sha256 | base.pl_explore | xczu3eg-sbva484-1-i | 6.242 | 0.508 | 5.734 | 358 | 0.611 | 0.579 | 0.919 (0.894–0.941) | 0.405 | 1.66 % | 0 | True |
| sha256 | guard_flat.pl_explore | xczu3eg-sbva484-1-i | 6.242 | 0.614 | 5.628 | 343 | 0.648 | 0.628 | 0.893 (0.861–0.922) | 0.513 | 1.62 % | 0 | True |
| sha256 | guard_aware.pl_explore | xczu3eg-sbva484-1-i | 6.242 | 0.616 | 5.626 | 373 | 0.629 | 0.605 | 0.905 (0.877–0.931) | 0.516 | 1.60 % | 0 | False |
| sha256 | base.pl_timing | xczu3eg-sbva484-1-i | 6.242 | 0.582 | 5.660 | 405 | 0.617 | 0.591 | 0.912 (0.886–0.936) | 0.480 | 1.64 % | 0 | True |
| sha256 | guard_flat.pl_timing | xczu3eg-sbva484-1-i | 6.242 | 0.602 | 5.640 | 406 | 0.675 | 0.649 | 0.882 (0.847–0.914) | 0.499 | 1.65 % | 0 | True |
| sha256 | guard_aware.pl_timing | xczu3eg-sbva484-1-i | 6.242 | 0.684 | 5.558 | 413 | 0.618 | 0.588 | 0.914 (0.888–0.937) | 0.582 | 1.64 % | 0 | False |
| sha256 | base.pl_netdelay | xczu3eg-sbva484-1-i | 6.242 | 0.904 | 5.338 | 353 | 0.616 | 0.589 | 0.913 (0.887–0.937) | 0.806 | 1.57 % | 0 | True |
| sha256 | guard_flat.pl_netdelay | xczu3eg-sbva484-1-i | 6.242 | 0.706 | 5.536 | 354 | 0.614 | 0.583 | 0.917 (0.892–0.939) | 0.605 | 1.62 % | 0 | True |
| sha256 | guard_aware.pl_netdelay | xczu3eg-sbva484-1-i | 6.242 | 0.671 | 5.571 | 361 | 0.663 | 0.650 | 0.881 (0.845–0.913) | 0.574 | 1.55 % | 0 | False |
| sha256 | base.pl_wldriven | xczu3eg-sbva484-1-i | 6.242 | 0.462 | 5.780 | 361 | 0.629 | 0.608 | 0.903 (0.874–0.929) | 0.359 | 1.65 % | 0 | True |
| sha256 | guard_flat.pl_wldriven | xczu3eg-sbva484-1-i | 6.242 | 0.738 | 5.504 | 338 | 0.636 | 0.609 | 0.903 (0.873–0.929) | 0.638 | 1.60 % | 0 | True |
| sha256 | guard_aware.pl_wldriven | xczu3eg-sbva484-1-i | 6.242 | 0.767 | 5.475 | 370 | 0.643 | 0.622 | 0.896 (0.865–0.924) | 0.671 | 1.55 % | 0 | False |
| sha512 | base | xczu3eg-sbva484-1-i | 7.343 | 0.817 | 6.526 | 711 | 0.615 | 0.589 | 0.913 (0.887–0.937) | 0.698 | 1.62 % | 0 | True |
| sha512 | guard_flat | xczu3eg-sbva484-1-i | 7.343 | 0.680 | 6.663 | 756 | 0.623 | 0.593 | 0.911 (0.885–0.935) | 0.558 | 1.66 % | 0 | True |
| sha512 | guard_aware | xczu3eg-sbva484-1-i | 7.343 | 0.506 | 6.837 | 703 | 0.642 | 0.617 | 0.899 (0.868–0.926) | 0.386 | 1.64 % | 0 | False |
| sha512 | base.pl_explore | xczu3eg-sbva484-1-i | 7.343 | 0.817 | 6.526 | 711 | 0.615 | 0.589 | 0.913 (0.887–0.937) | 0.698 | 1.62 % | 0 | True |
| sha512 | guard_flat.pl_explore | xczu3eg-sbva484-1-i | 7.343 | 0.680 | 6.663 | 756 | 0.623 | 0.593 | 0.911 (0.885–0.935) | 0.558 | 1.66 % | 0 | True |
| sha512 | guard_aware.pl_explore | xczu3eg-sbva484-1-i | 7.343 | 0.506 | 6.837 | 703 | 0.642 | 0.617 | 0.899 (0.868–0.926) | 0.386 | 1.64 % | 0 | False |
| sha512 | base.pl_timing | xczu3eg-sbva484-1-i | 7.343 | 0.581 | 6.762 | 800 | 0.651 | 0.639 | 0.887 (0.853–0.918) | 0.460 | 1.65 % | 0 | True |
| sha512 | guard_flat.pl_timing | xczu3eg-sbva484-1-i | 7.343 | 0.710 | 6.633 | 851 | 0.648 | 0.627 | 0.893 (0.861–0.922) | 0.592 | 1.61 % | 0 | True |
| sha512 | guard_aware.pl_timing | xczu3eg-sbva484-1-i | 7.343 | 0.709 | 6.634 | 861 | 0.617 | 0.594 | 0.911 (0.884–0.935) | 0.588 | 1.64 % | 0 | False |
| sha512 | base.pl_netdelay | xczu3eg-sbva484-1-i | 7.343 | 0.877 | 6.466 | 765 | 0.619 | 0.599 | 0.908 (0.881–0.933) | 0.760 | 1.59 % | 0 | True |
| sha512 | guard_flat.pl_netdelay | xczu3eg-sbva484-1-i | 7.343 | 0.762 | 6.581 | 758 | 0.633 | 0.605 | 0.905 (0.876–0.931) | 0.645 | 1.60 % | 0 | True |
| sha512 | guard_aware.pl_netdelay | xczu3eg-sbva484-1-i | 7.343 | 0.446 | 6.897 | 778 | 0.635 | 0.616 | 0.899 (0.869–0.927) | 0.323 | 1.67 % | 0 | False |
| sha512 | base.pl_wldriven | xczu3eg-sbva484-1-i | 7.343 | 0.976 | 6.367 | 714 | 0.596 | 0.569 | 0.924 (0.901–0.944) | 0.858 | 1.61 % | 0 | True |
| sha512 | guard_flat.pl_wldriven | xczu3eg-sbva484-1-i | 7.343 | 0.753 | 6.590 | 747 | 0.668 | 0.655 | 0.879 (0.842–0.912) | 0.636 | 1.59 % | 0 | True |
| sha512 | guard_aware.pl_wldriven | xczu3eg-sbva484-1-i | 7.343 | 0.642 | 6.701 | 711 | 0.655 | 0.643 | 0.885 (0.851–0.916) | 0.524 | 1.60 % | 0 | False |
| xgmii_tx | base | xczu3eg-sbva484-1-i | 3.919 | 1.086 | 2.833 | 174 | 0.783 | 0.756 | 0.825 (0.773–0.873) | 1.040 | 1.16 % | 0 | True |
| xgmii_tx | guard_flat | xczu3eg-sbva484-1-i | 3.919 | 1.098 | 2.821 | 175 | 0.767 | 0.735 | 0.837 (0.788–0.881) | 1.052 | 1.17 % | 0 | True |
| xgmii_tx | guard_aware | xczu3eg-sbva484-1-i | 3.919 | 0.884 | 3.035 | 186 | 0.784 | 0.756 | 0.826 (0.773–0.873) | 0.834 | 1.28 % | 0 | False |
| xgmii_tx | base.pl_explore | xczu3eg-sbva484-1-i | 3.919 | 1.086 | 2.833 | 174 | 0.783 | 0.756 | 0.825 (0.773–0.873) | 1.040 | 1.16 % | 0 | True |
| xgmii_tx | guard_flat.pl_explore | xczu3eg-sbva484-1-i | 3.919 | 1.098 | 2.821 | 175 | 0.767 | 0.735 | 0.837 (0.788–0.881) | 1.052 | 1.17 % | 0 | True |
| xgmii_tx | guard_aware.pl_explore | xczu3eg-sbva484-1-i | 3.919 | 0.884 | 3.035 | 186 | 0.784 | 0.756 | 0.826 (0.773–0.873) | 0.834 | 1.28 % | 0 | False |
| xgmii_tx | base.pl_timing | xczu3eg-sbva484-1-i | 3.919 | 0.920 | 2.999 | 197 | 0.808 | 0.783 | 0.811 (0.755–0.862) | 0.870 | 1.28 % | 0 | True |
| xgmii_tx | guard_flat.pl_timing | xczu3eg-sbva484-1-i | 3.919 | 1.038 | 2.881 | 182 | 0.777 | 0.744 | 0.832 (0.781–0.877) | 0.990 | 1.24 % | 0 | True |
| xgmii_tx | guard_aware.pl_timing | xczu3eg-sbva484-1-i | 3.919 | 0.710 | 3.209 | 191 | 0.823 | 0.801 | 0.802 (0.743–0.856) | 0.659 | 1.30 % | 0 | False |
| xgmii_tx | base.pl_netdelay | xczu3eg-sbva484-1-i | 3.919 | 1.108 | 2.811 | 180 | 0.750 | 0.723 | 0.843 (0.796–0.885) | 1.059 | 1.24 % | 0 | True |
| xgmii_tx | guard_flat.pl_netdelay | xczu3eg-sbva484-1-i | 3.919 | 1.128 | 2.791 | 180 | 0.760 | 0.723 | 0.843 (0.795–0.885) | 1.084 | 1.14 % | 0 | True |
| xgmii_tx | guard_aware.pl_netdelay | xczu3eg-sbva484-1-i | 3.919 | 0.883 | 3.036 | 185 | 0.813 | 0.787 | 0.809 (0.752–0.861) | 0.836 | 1.20 % | 0 | False |
| xgmii_tx | base.pl_wldriven | xczu3eg-sbva484-1-i | 3.919 | 0.982 | 2.937 | 174 | 0.817 | 0.792 | 0.807 (0.749–0.859) | 0.931 | 1.30 % | 0 | True |
| xgmii_tx | guard_flat.pl_wldriven | xczu3eg-sbva484-1-i | 3.919 | 1.043 | 2.876 | 176 | 0.777 | 0.744 | 0.832 (0.781–0.877) | 0.996 | 1.21 % | 0 | True |
| xgmii_tx | guard_aware.pl_wldriven | xczu3eg-sbva484-1-i | 3.919 | 0.872 | 3.047 | 186 | 0.815 | 0.784 | 0.811 (0.754–0.862) | 0.824 | 1.22 % | 0 | False |

## Spread over conditions, relative to base (median and range over designs)

| condition | Δ achieved period | Δ ρ corr. | Δ aged margin (points) | designs |
|---|---|---|---|---|
| base.pl_explore | +0.000 (+0.000 … +0.000) % | +0.000 (+0.000 … +0.000) | +0.000 (+0.000 … +0.000) | 11 |
| base.pl_netdelay | -0.777 (-6.906 … +13.308) % | +0.015 (-0.040 … +0.029) | -0.033 (-0.181 … +0.158) | 11 |
| base.pl_timing | +2.072 (-3.781 … +5.860) % | -0.004 (-0.067 … +0.057) | -0.004 (-0.072 … +0.148) | 11 |
| base.pl_wldriven | -0.040 (-4.415 … +3.671) % | -0.004 (-0.055 … +0.048) | -0.008 (-0.153 … +0.141) | 11 |
| guard_aware | +2.647 (-2.497 … +9.961) % | +0.000 (-0.117 … +0.033) | +0.015 (-0.156 … +0.121) | 11 |
| guard_aware.pl_explore | +2.647 (-2.497 … +9.961) % | +0.000 (-0.117 … +0.033) | +0.015 (-0.156 … +0.121) | 11 |
| guard_aware.pl_netdelay | +1.846 (-3.523 … +7.485) % | -0.014 (-0.050 … +0.051) | -0.015 (-0.123 … +0.051) | 11 |
| guard_aware.pl_timing | +1.655 (-4.372 … +13.272) % | -0.005 (-0.034 … +0.052) | -0.023 (-0.184 … +0.138) | 11 |
| guard_aware.pl_wldriven | -0.471 (-5.741 … +9.084) % | -0.007 (-0.029 … +0.061) | -0.021 (-0.156 … +0.084) | 11 |
| guard_flat | +0.644 (-6.629 … +11.626) % | -0.003 (-0.142 … +0.022) | -0.016 (-0.141 … +0.072) | 11 |
| guard_flat.pl_explore | +0.644 (-6.629 … +11.626) % | -0.003 (-0.142 … +0.022) | -0.016 (-0.141 … +0.072) | 11 |
| guard_flat.pl_netdelay | +0.091 (-7.488 … +4.748) % | -0.001 (-0.019 … +0.042) | -0.024 (-0.150 … +0.106) | 11 |
| guard_flat.pl_timing | +1.640 (-3.217 … +6.188) % | +0.004 (-0.037 … +0.060) | +0.010 (-0.115 … +0.143) | 11 |
| guard_flat.pl_wldriven | +0.981 (-5.868 … +11.626) % | -0.001 (-0.142 … +0.066) | +0.017 (-0.154 … +0.185) | 11 |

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
