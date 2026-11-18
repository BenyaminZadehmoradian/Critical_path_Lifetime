## Findings

1. **28 nm: unchanged.** With the implementation sampled per design, the bands of S27 are reproduced within
   Monte Carlo and implementation scatter: median P95 of the random workload 6.4-8.2 % of the critical delay
   over the five amplitude distributions of S23 (S27: 6.3-8.0 %), largest P95 x population 9.0-11.4 %
   (8.8-11.3 %); idle 7.1-9.4 % and 9.7-12.5 %. The amplitude keeps a median total index of 0.94-0.97 under the five distributions (single designs 0.81-0.99);
   the implementation carries 0.003 (median), at most 0.07 (picorv32).
2. **16 nm, random workload: the band moves up and the largest design value rises by half.** P5 / P50 / P95 =
   1.03 / 1.67 / 2.24 % (S27: 0.87 / 1.44 / 2.05 %). The largest P95 is 3.94 % (picorv32; S27 2.50 %) and
   5.1 % with the population factor (S27 3.25 %). Causes: the reference implementation of picorv32 was the
   lowest of its set, kappa now starts at its 10-year value (2.98-3.73 at 10 y, 3.07-3.93 at 20 y) instead of
   2.41, and the quasi-static threshold is sampled.
3. **16 nm: the implementation matters in two designs only.** Total index of the implementation, random
   workload: picorv32 0.57, aes 0.50, the other four designs 0.02-0.06 (median over designs 0.05). Idle:
   picorv32 0.39, aes 0.07, others about 0.01. S27's pooled figure of 0.28 for every design was an artefact.
   Median total indices, random workload: amplitude 0.59 (0.26-0.76), duty model 0.13 (0.02-0.29), horizon
   0.08, implementation 0.05, kappa 0.05, threshold 0.01 (aes 0.24).
4. **16 nm, idle workload:** 3.06 / 4.05 / 5.32 % (S27: 2.69 / 3.86 / 5.23 %; the lower end rises because of
   kappa); largest P95 x population 7.0 %.
5. **Sensitivity to the Coutet 1.0 V points (audit finding B4).** A lognormal through the three remaining
   near-nominal in-range values (Coutet Fig. 99 1.14, Li 2.03, Gehrer 0.54; n = 3, sigma_ln 0.66) gives a median
   P95 of 10.7 % (random) and 11.7 % (idle), and 15-16 % with the population factor. The 28 nm upper band
   therefore rests on whether the digitised 1.0 V points are accepted; no analysis of the existing data can
   settle this (S23: the 90 degC fitting panels at 1.1-1.2 V digitise to 0.31-0.61 of the model as well).
6. S27 is superseded by this study for all 16 nm numbers and for the statement about the implementation.
