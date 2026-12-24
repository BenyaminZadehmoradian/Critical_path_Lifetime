# S38 findings (2026-12-24, claude-opus-5-6)

Data: `20261210T002034Z_xdomain` (plan item V9): design ic_xdomain under five placer directives and at the shortest period, both parts (on both
parts Explore reproduces Default, so five different implementations per part). Replaces S30.

1. Hold: no violation in any of the 12 implementations, five clock scenarios and three data cases.
2. Free -> gated crossings (fa->gb) lose hold slack through the clock when the gate is held disabled, almost independently of the implementation:
   28 nm 19.7-20.3 ps, extreme case (free tree not aged) 30.5-30.6 ps; 16 nm 11.0-11.3 ps, with kappa at 20 years 17.8-18.2 ps, extreme 21.0-21.5 ps,
   and 25.9 ps together with a data path on its improving edge. Smallest aged slack: 37.6 ps (28 nm) and 9.9 ps (16 nm, fresh 34 ps).
   Vivado guarantees only a slack >= 0, so a hold uncertainty of about 31 ps (28 nm) and 26 ps (16 nm) on such crossings covers the loss at
   this gated-branch delay (S30: 31 and 24 ps).
3. Same-domain paths also lose hold slack: up to 9.4 ps (gated tree disabled) and 5.4 ps (toggling) at 28 nm, 2.2 and 0.5 ps at 16 nm. S30 stated 0 ps
   by construction; that was the net-name rule (S37), up to 9.2 ps too favourable.
4. Setup, gated -> free crossings (gb->fa): the clock takes 30-31 ps (28 nm) and 18-19 ps (16 nm, 30-31 ps with kappa at 20 years) in addition to the
   data path; extreme case 60 and 36 ps.
5. New: this raises the setup margin of the whole design where such a crossing is among the critical paths. Bound, % of critical delay, gate
   disabled against enabled: 28 nm up to 5.80 % (tightb, 5.12 % enabled), at most +0.68 pp; 16 nm up to 3.61 % (ExtraNetDelay_high, 2.74 %
   enabled), +0.87 pp. Extreme case 6.53 % and 3.89 %. In 6 of 12 implementations no such crossing is critical and the margin does not change.
   The single-clock margins (4.8 / 3.0 %) therefore do not cover critical paths that start in a domain gated off for most of the mission.
6. At its shortest period with no margin the 28 nm design fails setup after ageing in every group (up to -185 ps, extreme -213 ps), as the margin predicts.

Limits: one synthetic design; gated tree static for the whole mission; no BTI data for clock buffers and clock routing; derating of
Vivado's hold report remains in the skew.
