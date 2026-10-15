# Vivado-derived routing shares (local run)

Caveat: 7-series Vivado reports the variable part of the LUT delay as net delay
(UG906 v2022.2 p.236). The shares below are Vivado net shares; the narrowed envelope
assumes they approximate physical routing shares. The unconditional envelope stays
the reference.

## Ring-oscillator chain, per stage (from the full timing reports)
| mode | chain lengths | LUT (ns) | net mean (ns) | net min–max (ns) | f_RO | f_RO (fit of totals) |
|---|---|---|---|---|---|---|
| column | [4, 8, 16] | 0.124 | 0.295 | 0.149–0.465 | 0.704 | 0.726 |
| free | [4, 8, 16] | 0.124 | 0.221 | 0.149–0.426 | 0.641 | 0.672 |
| one_per_slice | [4, 8, 16] | 0.124 | 0.402 | 0.402–0.402 | 0.764 | 0.764 |
| spread | [4, 8, 16] | 0.124 | 1.473 | 1.466–1.494 | 0.922 | 0.923 |

## Real designs (out of context, at their own timing limit; 50 most critical paths)
| design | period (ns) | paths | f_path crit p10 / median / p90 | all paths median | LUT-only median |
|---|---|---|---|---|---|
| picorv32 | 6.692 | 1587 | 0.698 / 0.736 / 0.758 | 0.752 | 0.767 |
| aes | 9.896 | 2000 | 0.805 / 0.829 / 0.844 | 0.820 | 0.820 |
| sha256 | 12.127 | 2000 | 0.530 / 0.544 / 0.560 | 0.855 | 0.864 |

Pooled critical paths: f_path p10–p90 = 0.539–0.831

## K envelope and 20-year margin (Artix-7, 100 °C, 1.05 V, static-stress BTI)
| case | K min | K max | margin range |
|---|---|---|---|
| unconditional (report) | 0.474 | 4.222 | 1.6–14.1 % |
| f_RO all placements, f_path free | 0.715 | 3.887 | 2.4–13.0 % |
| f_RO compact placements, f_path free | 0.752 | 3.346 | 2.5–11.2 % |
| f_RO all placements, f_path p10–p90 of critical paths | 0.849 | 2.784 | 2.8–9.3 % |
| f_RO compact, f_path p10–p90 of critical paths | 0.894 | 2.397 | 3.0–8.0 % |

(K = 1 margin: 3.34 %; κ range [1, 2] unchanged, from Coutet Fig. 105)
