# Vivado-derived routing shares (local run)

Caveat: 7-series Vivado reports part of the LUT delay as net delay (UG906 v2022.2
p.236). The shares below are Vivado net shares; the narrowed envelope assumes they
approximate physical routing shares. The unconditional envelope stays the reference.

## Ring-oscillator chain, per stage
| mode | chain lengths | logic/stage (ns) | net/stage (ns) | f_RO |
|---|---|---|---|---|
| free | [4, 8, 16] | 0.204 | 0.442 | 0.684 |
| column | [4, 8, 16] | 0.204 | 0.442 | 0.684 |
| one_per_slice | [4, 8, 16] | 0.204 | 0.442 | 0.684 |
| spread | [4, 8, 16] | 0.124 | 0.338 | 0.732 |

## Logic-mesh paths (LUT + routing only, >= 2 levels)
- paths used: 65; f_path p10 / median / p90: 0.863 / 0.865 / 0.867

## K envelope and 20-year margin (Artix-7, 100 °C, 1.05 V, static-stress BTI)
| case | K min | K max | margin range |
|---|---|---|---|
| unconditional (report) | 0.474 | 4.222 | 1.6–14.1 % |
| f_RO over all modes, f_path free | 0.740 | 3.253 | 2.5–10.9 % |
| f_RO compact modes, f_path free | 0.740 | 3.125 | 2.5–10.4 % |
| f_RO all modes, f_path p10 | 0.852 | 1.884 | 2.8–6.3 % |
| f_RO all modes, f_path median | 0.851 | 1.882 | 2.8–6.3 % |
| f_RO all modes, f_path p90 | 0.849 | 1.881 | 2.8–6.3 % |

(K = 1 margin: 3.34 %)
