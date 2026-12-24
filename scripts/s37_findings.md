# S37 findings (2026-12-24, claude-opus-5-6)

Data: tier clktree (plan item V8), `20261122T063637Z_activity_clktree_a35t`, picorv32 from `20261208T184601Z...`,
`20261209T161328Z_activity_clktree_zu3eg`. Eight designs per part at their shortest period, clock through one BUFG, routed clock
branches, SAIF for random and idle, 100 worst setup and hold paths with expanded clocks.

1. Setup: clock-tree ageing changes the margin by -0.009 to +0.057 pp (28 nm) and +0.005 to +0.072 pp (16 nm), median +0.015 and
   +0.024 pp. Largest single value: xgmii_tx at 16 nm, 0.728 -> 0.800 %, at a period of 1.93 ns and -0.21 ns skew. The skew
   change is at most 4.9 ps (28 nm) and 1.6 ps (16 nm) on any reported setup path.
2. Hold: no violation in any of the 16 design-part pairs and five data-path cases. With simulated activity (random, idle) the worst hold
   slack rises in every pair. With the data path kept fresh it falls by up to 6.3 ps at 28 nm (sha512 27 -> 20.8 ps) and with the
   improving edge by up to 3.7 ps at 16 nm (smallest aged slack: sha512 16 -> 12.7 ps).
3. Paths beyond the 100 reported ones: to fall below these values with a fresh data path they would need a skew above 4.1 ns;
   the largest skew in the reports is 0.29 ns.
4. Margins at the shortest period with the routed clock (random / idle / bound, medians of 8 designs): 28 nm 3.68 / 4.50 / 4.81 %,
   16 nm 1.10 / 2.90 / 2.99 %.
5. Correction to S21 and S26: both removed clock elements with the same net name on both sides. One net name covers all branches of a
   clock net, so branches that are not shared were dropped too. In S37 that rule hides up to 6.3 ps of hold loss (blake2s, 28 nm: 48.0
   instead of 41.7 ps). S26's statement that matching by name adds at most 3.7 ps considered the clock pessimism only and is
   too small. The S21 / S26 conclusion (no hold violation) is confirmed here with the corrected rule on 16 pairs; their numbers are not
   used any more. S30 compares two differently named clock nets; its crossing paths are not affected by this rule beyond the common
   trunk. Recomputed in S38: its same-domain hold values were up to 9.2 ps too favourable, the crossing values hold.

Limits: slow-corner coefficients on fast-corner delays; clock buffers and clock routing take the logic and routing coefficients.
