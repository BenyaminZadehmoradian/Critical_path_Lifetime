# S34 findings (2026-12-24, claude-opus-5-5)

Data: V4/V5 deep runs `20261120T111536Z_activity_deep_a35t`, `20261122T100058Z_activity_deep_zu3eg`
(deep_paths.csv: rise, fall and nworst lists, up to 2000 entries per implementation). Margins: S29 (random workload).

1. Rise and fall lists: identical slack per endpoint in every implementation (largest difference 0.000 ns).
   An edge-resolved model gets no different fresh path per edge from Vivado; the edge model can only differ
   through the ageing of each edge, not through the timing data.
2. Rise/fall lists (one path per endpoint): 28 nm complete except aes Default/ExtraTimingOpt (activity case,
   up to +0.23 pp, as S32); 16 nm complete.
3. nworst lists (several paths per endpoint): every list closes (tail bound above the aged WNS), but the bound
   cannot exclude other paths to already reported endpoints and up to 112 new endpoints:
   28 nm bound 7/42 open (≤ +1.36 pp), activity 28/42 open (≤ +1.81 pp); 16 nm bound 0/41 open,
   activity 27/41 open (≤ +1.97 pp). These are upper bounds (every element at the largest duty).
4. serv and xgmii_tx (14 implementations per part) have no S29 margins and are not tested (unmatched.csv).

Correction (2026-12-24, S35): "closes" in item 3 refers to endpoints outside the list; an endpoint with 10 listed
paths can have further ones. S35 aged all listed paths: only picorv32 Default (+0.19 pp) and serv ExtraNetDelay_high
(+0.09 pp) change, both 28 nm.

Next (done in S35): age the nworst paths themselves with the element model (deep_nworst_*.txt reports) to turn the
open bound into a measured margin change.
