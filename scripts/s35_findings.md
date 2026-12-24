# S35 findings (2026-12-24, claude-opus-5-6)

Data: Vivado deep runs (`20261120T111536Z_activity_deep_a35t`, `20261122T100058Z_activity_deep_zu3eg`, picorv32 from
`20261208T143919Z...` and picorv32 + blake2s from `20261208T205639Z...`): 112 implementations, 8 designs, up to 2000
setup paths each with up to 10 paths per endpoint, workload 'random'.

1. The recomputed margin over the 100 worst endpoints equals S29 in all 84 common implementations (within 0.0015 pp).
2. Ageing all listed paths changes 2 of 112 implementations, both at 28 nm in the activity case:
   picorv32 Default 4.183 -> 4.375 % (+0.19 pp, 11.3 ps) and serv ExtraNetDelay_high 3.714 -> 3.807 % (+0.09 pp, 5.4 ps).
   The aged worst path is there a second path to an endpoint already reported. Bound case and 16 nm: no change.
   Medians are unchanged. The S34 upper bounds (up to +1.81 / +1.97 pp) are not approached.
3. Longest path over the graph of all reported arcs (covers recombinations that are not listed): at most
   +0.005 pp beyond item 2, once the deviation of the graph's fresh WNS (at most 3 ps) is removed.
4. What is not proven: most endpoints reach the limit of 10 paths. The Lorenz bound alone does not exclude an
   11th path through an arc that occurs in no listed path (margins.csv, status 'open'). This also qualifies S34:
   'the nworst list closes' holds for endpoints outside the list, not for further paths to a saturated endpoint.
   The same limit applies to the first 100 endpoints in S19, S26 and S32, whose 'complete' refers to endpoints.
5. New designs, activity margin median (range) over 7 implementations: serv 3.66 % (3.46-3.85) at 28 nm and 1.67 %
   (1.48-2.04) at 16 nm; xgmii_tx 3.14 % (2.97-3.39) and 1.72 % (0.89-2.32). Bound: serv 4.31 / 2.84 %, xgmii_tx
   4.44 / 2.65 %.

picorv32 has nets without SAIF data (matched share down to 0.950); they take the largest duty factor (S15 rule).
