# S30: Free-running and long-disabled gated clock domains with crossing paths

| | |
|---|---|
| Study | S30 |
| Status | complete |
| Started (UTC) | 2026-11-18T18:28:58+00:00 |
| Finished (UTC) | 2026-11-18T18:28:58+00:00 |
| Implemented by | claude-fable-5-2 (configured session model; Claude Code, Anthropic) |
| Code commit | `9f0a123002` (uncommitted changes in src/scripts/params) |
| Command | `python3 scripts/s30_xdomain.py <xdomain run>` |
| Python / numpy | 3.13.18 / 2.5.3 |

**Question.** When a gated clock tree is held disabled (static stress) next to a free-running tree from the same input, how much setup and hold slack do the paths that cross between the two domains lose, and can the asymmetric clock ageing create a hold violation?

## Findings

1. **No setup or hold violation in any scenario** on either part (aged_slack.csv), including the extreme case
   (gated tree under static stress for the whole mission, free tree not aged at all, data paths on their best
   edge, 16 nm kappa at its 20-year value 3.93).
2. **Same-domain paths are insensitive to gating.** fa->fa and gb->gb share their clock tree; the skew change is
   0 ps by construction of the common-path removal, and the remaining error from the part of Vivado's clock
   pessimism that is not matched by name is at most 16 ps (hold, 28 nm) and 5 ps (16 nm) (clock_pessimism.csv).
3. **Crossing paths lose hold slack when the gated tree is disabled for long.** Free -> gated (fa->gb), the
   capture clock is the gated one and slows down:
   - xc7a35t: fresh worst hold slack 113 ps; gate always enabled 106 ps; disabled 93 ps (data fresh) to 98 ps;
     extreme (free tree fresh) 83 ps. Loss 20-31 ps.
   - xczu3eg: fresh 34 ps; enabled 30-33 ps; disabled 20-23 ps; disabled with kappa 3.93: 13-16 ps; extreme
     10 ps. Loss 11-24 ps, up to 71 % of the fresh hold slack.
   The loss is a x D_static x (delay of the gated branch after the divergence point): 0.85 ns of gated clock
   delay at 28 nm and 0.57 ns at 16 nm on these paths.
4. **Gated -> free (gb->fa) loses setup slack instead:** with the gate disabled the launch clock slows more
   than the capture clock: skew change -31 ps at 28 nm and -19 ps (-30 ps with kappa 3.93) at 16 nm; in the
   extreme case with a fresh free tree -60 ps and -36 ps. This adds to 57-214 ps of data-path ageing (bound).
   Hold on these paths improves.
5. **Consequence.** The design survives because its fresh crossing hold slack is 34-113 ps. Vivado only
   guarantees a hold slack >= 0, so a crossing path that is routed to a fresh hold slack below about 31 ps
   (28 nm) or 24 ps (16 nm, kappa 3.93) with a comparable gated-branch delay would be violated after a mission
   spent with the gate disabled. A hold uncertainty of that size on free -> gated crossings
   (set_clock_uncertainty -hold between the two domains' register groups) covers it. The reviewer's analytic
   bound of 18-64 ps (review 2026-10-28, R-11) is confirmed in order of magnitude: 11-31 ps here.
6. **Limits.** One synthetic design (32-bit, four register groups), one implementation per part; the gated
   tree is assumed to age with the worst-edge static factor of the fabric (no measured BTI data for BUFGCE or
   clock routing exist in the sources); hold at the fast corner with ageing proportional to the fast-corner
   delays.

## Data

| part | group | check | paths | fresh worst slack ns | launch clock (non-common) ns | capture clock (non-common) ns | of which gated ns | data ns | D toggling | D static | kappa 20 y | D best edge | P ns | buffers | clock pin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | fa_fa | setup | 100 | 0.462 | 0 | 0 | 0 | 4.404 | 0.9169 | 1.5914 |  | 0.2963 | 5.076 | BUFG:1 BUFGCTRL:1 | A16 |
| xc7a35tcpg236-1 | fa_gb | setup | 32 | 0.967 | 3.921 | 3.681 | 1.526 | 3.866 | 0.9169 | 1.5914 |  | 0.2963 | 5.076 | BUFG:1 BUFGCTRL:1 | A16 |
| xc7a35tcpg236-1 | gb_gb | setup | 64 | 0.998 | 0 | 0 | 0 | 3.966 | 0.9169 | 1.5914 |  | 0.2963 | 5.076 | BUFG:1 BUFGCTRL:1 | A16 |
| xc7a35tcpg236-1 | gb_fa | setup | 64 | 0.651 | 3.927 | 3.677 | 1.654 | 4.081 | 0.9169 | 1.5914 |  | 0.2963 | 5.076 | BUFG:1 BUFGCTRL:1 | A16 |
| xc7a35tcpg236-1 | fa_fa | hold | 100 | 0.05 | 0 | 0 | 0 | 0.432 | 0.9169 | 1.5914 |  | 0.2963 | 5.076 | BUFG:1 BUFGCTRL:1 | A16 |
| xc7a35tcpg236-1 | fa_gb | hold | 32 | 0.113 | 1.385 | 1.719 | 0.854 | 0.539 | 0.9169 | 1.5914 |  | 0.2963 | 5.076 | BUFG:1 BUFGCTRL:1 | A16 |
| xc7a35tcpg236-1 | gb_gb | hold | 64 | 0.087 | 0 | 0 | 0 | 0.458 | 0.9169 | 1.5914 |  | 0.2963 | 5.076 | BUFG:1 BUFGCTRL:1 | A16 |
| xc7a35tcpg236-1 | gb_fa | hold | 64 | 0.154 | 1.384 | 1.719 | 0.582 | 0.581 | 0.9169 | 1.5914 |  | 0.2963 | 5.076 | BUFG:1 BUFGCTRL:1 | A16 |
| xczu3eg-sbva484-1-i | fa_fa | setup | 100 | 1.152 | 0 | 0 | 0 | 2.121 | 0.7621 | 2.6584 | 3.925 | -1.2461 | 3.381 | BUFGCTRL:2 | A4 |
| xczu3eg-sbva484-1-i | fa_gb | setup | 32 | 1.284 | 1.318 | 1.17 | 0.838 | 1.942 | 0.7621 | 2.6584 | 3.925 | -1.2461 | 3.381 | BUFGCTRL:2 | A4 |
| xczu3eg-sbva484-1-i | gb_gb | setup | 64 | 1.338 | 0 | 0 | 0 | 1.926 | 0.7621 | 2.6584 | 3.925 | -1.2461 | 3.381 | BUFGCTRL:2 | A4 |
| xczu3eg-sbva484-1-i | gb_fa | setup | 64 | 1.349 | 1.342 | 1.141 | 0.967 | 1.824 | 0.7621 | 2.6584 | 3.925 | -1.2461 | 3.381 | BUFGCTRL:2 | A4 |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 0.05 | 0 | 0 | 0 | 0.143 | 0.7621 | 2.6584 | 3.925 | -1.2461 | 3.381 | BUFGCTRL:2 | A4 |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 0.034 | 0.662 | 0.781 | 0.567 | 0.198 | 0.7621 | 2.6584 | 3.925 | -1.2461 | 3.381 | BUFGCTRL:2 | A4 |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 0.052 | 0 | 0 | 0 | 0.105 | 0.7621 | 2.6584 | 3.925 | -1.2461 | 3.381 | BUFGCTRL:2 | A4 |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 0.091 | 0.662 | 0.775 | 0.491 | 0.251 | 0.7621 | 2.6584 | 3.925 | -1.2461 | 3.381 | BUFGCTRL:2 | A4 |

Delays are those of the worst fresh path of each group. Setup at the slow corner, hold at the fast corner.

## Hold (aged_slack.csv): 96 scenario rows, violations: 0

| part | group | check | paths | fresh worst ps | clock scenario | data case | aged worst ps | change on that path ps | change of worst slack ps | worst skew change ps | status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | fa_fa | hold | 100 | 50.0 | enabled | no_data | 50.0 | 0.0 | 0.0 | 0 | met |
| xc7a35tcpg236-1 | fa_fa | hold | 100 | 50.0 | enabled | best_edge | 53.7 | 3.7 | 3.7 | 0 | met |
| xc7a35tcpg236-1 | fa_fa | hold | 100 | 50.0 | enabled | bound | 69.9 | 19.9 | 19.9 | 0 | met |
| xc7a35tcpg236-1 | fa_fa | hold | 100 | 50.0 | disabled | no_data | 50.0 | 0.0 | 0.0 | 0 | met |
| xc7a35tcpg236-1 | fa_fa | hold | 100 | 50.0 | disabled | best_edge | 53.7 | 3.7 | 3.7 | 0 | met |
| xc7a35tcpg236-1 | fa_fa | hold | 100 | 50.0 | disabled | bound | 69.9 | 19.9 | 19.9 | 0 | met |
| xc7a35tcpg236-1 | fa_fa | hold | 100 | 50.0 | disabled_free_fresh | no_data | 50.0 | 0.0 | 0.0 | 0 | met |
| xc7a35tcpg236-1 | fa_fa | hold | 100 | 50.0 | disabled_free_fresh | best_edge | 53.7 | 3.7 | 3.7 | 0 | met |
| xc7a35tcpg236-1 | fa_fa | hold | 100 | 50.0 | disabled_free_fresh | bound | 69.9 | 19.9 | 19.9 | 0 | met |
| xc7a35tcpg236-1 | fa_gb | hold | 32 | 113.0 | enabled | no_data | 106.3 | -6.7 | -6.7 | 6.8 | met |
| xc7a35tcpg236-1 | fa_gb | hold | 32 | 113.0 | enabled | best_edge | 111.0 | -2.0 | -2.0 | 6.8 | met |
| xc7a35tcpg236-1 | fa_gb | hold | 32 | 113.0 | enabled | bound | 131.5 | 18.5 | 18.5 | 6.8 | met |
| xc7a35tcpg236-1 | fa_gb | hold | 32 | 113.0 | disabled | no_data | 93.3 | -19.7 | -19.7 | 19.7 | met |
| xc7a35tcpg236-1 | fa_gb | hold | 32 | 113.0 | disabled | best_edge | 98.0 | -15.0 | -15.0 | 19.7 | met |
| xc7a35tcpg236-1 | fa_gb | hold | 32 | 113.0 | disabled | bound | 118.6 | 5.6 | 5.6 | 19.7 | met |
| xc7a35tcpg236-1 | fa_gb | hold | 32 | 113.0 | disabled_free_fresh | no_data | 82.5 | -30.5 | -30.5 | 30.5 | met |
| xc7a35tcpg236-1 | fa_gb | hold | 32 | 113.0 | disabled_free_fresh | best_edge | 87.2 | -25.8 | -25.8 | 30.5 | met |
| xc7a35tcpg236-1 | fa_gb | hold | 32 | 113.0 | disabled_free_fresh | bound | 107.7 | -5.3 | -5.3 | 30.5 | met |
| xc7a35tcpg236-1 | gb_gb | hold | 64 | 87.0 | enabled | no_data | 87.0 | 0.0 | 0.0 | 0 | met |
| xc7a35tcpg236-1 | gb_gb | hold | 64 | 87.0 | enabled | best_edge | 90.9 | 3.9 | 3.9 | 0 | met |
| xc7a35tcpg236-1 | gb_gb | hold | 64 | 87.0 | enabled | bound | 107.9 | 20.9 | 20.9 | 0 | met |
| xc7a35tcpg236-1 | gb_gb | hold | 64 | 87.0 | disabled | no_data | 87.0 | 0.0 | 0.0 | 0 | met |
| xc7a35tcpg236-1 | gb_gb | hold | 64 | 87.0 | disabled | best_edge | 90.9 | 3.9 | 3.9 | 0 | met |
| xc7a35tcpg236-1 | gb_gb | hold | 64 | 87.0 | disabled | bound | 107.9 | 20.9 | 20.9 | 0 | met |
| xc7a35tcpg236-1 | gb_gb | hold | 64 | 87.0 | disabled_free_fresh | no_data | 87.0 | 0.0 | 0.0 | 0 | met |
| xc7a35tcpg236-1 | gb_gb | hold | 64 | 87.0 | disabled_free_fresh | best_edge | 90.9 | 3.9 | 3.9 | 0 | met |
| xc7a35tcpg236-1 | gb_gb | hold | 64 | 87.0 | disabled_free_fresh | bound | 107.9 | 20.9 | 20.9 | 0 | met |
| xc7a35tcpg236-1 | gb_fa | hold | 64 | 154.0 | enabled | no_data | 147.2 | -6.8 | -6.8 | 6.8 | met |
| xc7a35tcpg236-1 | gb_fa | hold | 64 | 154.0 | enabled | best_edge | 152.2 | -1.8 | -1.8 | 6.8 | met |
| xc7a35tcpg236-1 | gb_fa | hold | 64 | 154.0 | enabled | bound | 173.9 | 19.9 | 19.9 | 6.8 | met |
| xc7a35tcpg236-1 | gb_fa | hold | 64 | 154.0 | disabled | no_data | 156.1 | 2.1 | 2.1 | -2.0 | met |
| xc7a35tcpg236-1 | gb_fa | hold | 64 | 154.0 | disabled | best_edge | 161.1 | 7.1 | 7.1 | -2.0 | met |
| xc7a35tcpg236-1 | gb_fa | hold | 64 | 154.0 | disabled | bound | 182.8 | 28.8 | 28.8 | -2.0 | met |
| xc7a35tcpg236-1 | gb_fa | hold | 64 | 154.0 | disabled_free_fresh | no_data | 174.9 | 20.9 | 20.9 | -20.9 | met |
| xc7a35tcpg236-1 | gb_fa | hold | 64 | 154.0 | disabled_free_fresh | best_edge | 179.9 | 25.9 | 25.9 | -20.9 | met |
| xc7a35tcpg236-1 | gb_fa | hold | 64 | 154.0 | disabled_free_fresh | bound | 201.6 | 47.6 | 47.6 | -20.9 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | enabled | no_data | 50.0 | 0.0 | 0.0 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | enabled | best_edge | 47.7 | -2.3 | -2.3 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | enabled | bound | 54.9 | 4.9 | 4.9 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | disabled | no_data | 50.0 | 0.0 | 0.0 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | disabled | best_edge | 47.7 | -2.3 | -2.3 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | disabled | bound | 54.9 | 4.9 | 4.9 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | disabled_k20 | no_data | 50.0 | 0.0 | 0.0 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | disabled_k20 | best_edge | 47.7 | -2.3 | -2.3 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | disabled_k20 | bound | 54.9 | 4.9 | 4.9 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | disabled_free_fresh | no_data | 50.0 | 0.0 | 0.0 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | disabled_free_fresh | best_edge | 47.7 | -2.3 | -2.3 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | disabled_free_fresh | bound | 54.9 | 4.9 | 4.9 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | disabled_free_fresh_k20 | no_data | 50.0 | 0.0 | 0.0 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | disabled_free_fresh_k20 | best_edge | 47.7 | -2.3 | -2.3 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 50.0 | disabled_free_fresh_k20 | bound | 54.9 | 4.9 | 4.9 | 0 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | enabled | no_data | 33.2 | -0.8 | -0.8 | 0.9 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | enabled | best_edge | 30.1 | -3.9 | -3.9 | 0.9 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | enabled | bound | 39.7 | 5.7 | 5.7 | 0.9 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | disabled | no_data | 23.0 | -11.0 | -11.0 | 11.1 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | disabled | best_edge | 19.9 | -14.1 | -14.1 | 11.1 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | disabled | bound | 29.6 | -4.4 | -4.4 | 11.1 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | disabled_k20 | no_data | 16.2 | -17.8 | -17.8 | 17.9 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | disabled_k20 | best_edge | 13.2 | -20.8 | -20.8 | 17.9 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | disabled_k20 | bound | 22.8 | -11.2 | -11.2 | 17.9 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | disabled_free_fresh | no_data | 19.8 | -14.2 | -14.2 | 14.3 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | disabled_free_fresh | best_edge | 16.7 | -17.3 | -17.3 | 14.3 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | disabled_free_fresh | bound | 26.3 | -7.7 | -7.7 | 14.3 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | disabled_free_fresh_k20 | no_data | 13.0 | -21.0 | -21.0 | 21.1 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | disabled_free_fresh_k20 | best_edge | 9.9 | -24.1 | -24.1 | 21.1 | met |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 34.0 | disabled_free_fresh_k20 | bound | 19.5 | -14.5 | -14.5 | 21.1 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | enabled | no_data | 52.0 | 0.0 | 0.0 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | enabled | best_edge | 50.2 | -1.8 | -1.8 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | enabled | bound | 55.9 | 3.9 | 3.9 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | disabled | no_data | 52.0 | 0.0 | 0.0 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | disabled | best_edge | 50.2 | -1.8 | -1.8 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | disabled | bound | 55.9 | 3.9 | 3.9 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | disabled_k20 | no_data | 52.0 | 0.0 | 0.0 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | disabled_k20 | best_edge | 50.2 | -1.8 | -1.8 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | disabled_k20 | bound | 55.9 | 3.9 | 3.9 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | disabled_free_fresh | no_data | 52.0 | 0.0 | 0.0 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | disabled_free_fresh | best_edge | 50.2 | -1.8 | -1.8 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | disabled_free_fresh | bound | 55.9 | 3.9 | 3.9 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | disabled_free_fresh_k20 | no_data | 52.0 | 0.0 | 0.0 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | disabled_free_fresh_k20 | best_edge | 50.2 | -1.8 | -1.8 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 52.0 | disabled_free_fresh_k20 | bound | 55.9 | 3.9 | 3.9 | 0 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | enabled | no_data | 90.2 | -0.8 | -0.8 | 0.8 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | enabled | best_edge | 86.9 | -4.1 | -4.1 | 0.8 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | enabled | bound | 97.2 | 6.2 | 6.2 | 0.8 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | disabled | no_data | 99.0 | 8.0 | 8.0 | -7.9 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | disabled | best_edge | 95.7 | 4.7 | 4.7 | -7.9 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | disabled | bound | 106.0 | 15.0 | 15.0 | -7.9 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | disabled_k20 | no_data | 104.9 | 13.9 | 13.9 | -13.7 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | disabled_k20 | best_edge | 101.6 | 10.6 | 10.6 | -13.7 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | disabled_k20 | bound | 111.9 | 20.9 | 20.9 | -13.7 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | disabled_free_fresh | no_data | 103.3 | 12.3 | 12.3 | -12.2 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | disabled_free_fresh | best_edge | 100.0 | 9.0 | 9.0 | -12.2 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | disabled_free_fresh | bound | 110.3 | 19.3 | 19.3 | -12.2 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | disabled_free_fresh_k20 | no_data | 109.2 | 18.2 | 18.2 | -18.0 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | disabled_free_fresh_k20 | best_edge | 105.9 | 14.9 | 14.9 | -18.0 | met |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 91.0 | disabled_free_fresh_k20 | bound | 116.2 | 25.2 | 25.2 | -18.0 | met |

## Setup: 32 scenario rows, violations: 0

| part | group | check | paths | fresh worst ps | clock scenario | data case | aged worst ps | change on that path ps | change of worst slack ps | worst skew change ps | status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | fa_fa | setup | 100 | 462.0 | enabled | bound | 239.9 | -222.1 | -222.1 | 0 | met |
| xc7a35tcpg236-1 | fa_fa | setup | 100 | 462.0 | disabled | bound | 239.9 | -222.1 | -222.1 | 0 | met |
| xc7a35tcpg236-1 | fa_fa | setup | 100 | 462.0 | disabled_free_fresh | bound | 239.9 | -222.1 | -222.1 | 0 | met |
| xc7a35tcpg236-1 | fa_gb | setup | 32 | 967.0 | enabled | bound | 765.1 | -201.9 | -201.9 | -4.9 | met |
| xc7a35tcpg236-1 | fa_gb | setup | 32 | 967.0 | disabled | bound | 788.6 | -178.4 | -178.4 | 18.5 | met |
| xc7a35tcpg236-1 | fa_gb | setup | 32 | 967.0 | disabled_free_fresh | bound | 825.5 | -141.5 | -141.5 | 55.4 | met |
| xc7a35tcpg236-1 | gb_gb | setup | 64 | 998.0 | enabled | bound | 807.0 | -191.0 | -191.0 | 0 | met |
| xc7a35tcpg236-1 | gb_gb | setup | 64 | 998.0 | disabled | bound | 807.0 | -191.0 | -191.0 | 0 | met |
| xc7a35tcpg236-1 | gb_gb | setup | 64 | 998.0 | disabled_free_fresh | bound | 807.0 | -191.0 | -191.0 | 0 | met |
| xc7a35tcpg236-1 | gb_fa | setup | 64 | 651.0 | enabled | bound | 437.0 | -214.0 | -214.0 | -5.1 | met |
| xc7a35tcpg236-1 | gb_fa | setup | 64 | 651.0 | disabled | bound | 411.5 | -239.5 | -239.5 | -30.5 | met |
| xc7a35tcpg236-1 | gb_fa | setup | 64 | 651.0 | disabled_free_fresh | bound | 382.0 | -269.0 | -269.0 | -60.1 | met |
| xczu3eg-sbva484-1-i | fa_fa | setup | 100 | 1152.0 | enabled | bound | 1086.1 | -65.9 | -65.9 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | setup | 100 | 1152.0 | disabled | bound | 1086.1 | -65.9 | -65.9 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | setup | 100 | 1152.0 | disabled_k20 | bound | 1086.1 | -65.9 | -65.9 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | setup | 100 | 1152.0 | disabled_free_fresh | bound | 1086.1 | -65.9 | -65.9 | 0 | met |
| xczu3eg-sbva484-1-i | fa_fa | setup | 100 | 1152.0 | disabled_free_fresh_k20 | bound | 1086.1 | -65.9 | -65.9 | 0 | met |
| xczu3eg-sbva484-1-i | fa_gb | setup | 32 | 1284.0 | enabled | bound | 1223.5 | -60.5 | -60.5 | -1.3 | met |
| xczu3eg-sbva484-1-i | fa_gb | setup | 32 | 1284.0 | disabled | bound | 1238.4 | -45.6 | -45.6 | 13.2 | met |
| xczu3eg-sbva484-1-i | fa_gb | setup | 32 | 1284.0 | disabled_k20 | bound | 1248.3 | -35.7 | -35.7 | 22.9 | met |
| xczu3eg-sbva484-1-i | fa_gb | setup | 32 | 1284.0 | disabled_free_fresh | bound | 1245.4 | -38.6 | -38.6 | 20.4 | met |
| xczu3eg-sbva484-1-i | fa_gb | setup | 32 | 1284.0 | disabled_free_fresh_k20 | bound | 1255.3 | -28.7 | -28.7 | 30.1 | met |
| xczu3eg-sbva484-1-i | gb_gb | setup | 64 | 1338.0 | enabled | bound | 1279.5 | -58.5 | -58.5 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | setup | 64 | 1338.0 | disabled | bound | 1279.5 | -58.5 | -58.5 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | setup | 64 | 1338.0 | disabled_k20 | bound | 1279.5 | -58.5 | -58.5 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | setup | 64 | 1338.0 | disabled_free_fresh | bound | 1279.5 | -58.5 | -58.5 | 0 | met |
| xczu3eg-sbva484-1-i | gb_gb | setup | 64 | 1338.0 | disabled_free_fresh_k20 | bound | 1279.5 | -58.5 | -58.5 | 0 | met |
| xczu3eg-sbva484-1-i | gb_fa | setup | 64 | 1349.0 | enabled | bound | 1291.5 | -57.5 | -57.5 | -1.4 | met |
| xczu3eg-sbva484-1-i | gb_fa | setup | 64 | 1349.0 | disabled | bound | 1274.4 | -74.6 | -74.6 | -18.6 | met |
| xczu3eg-sbva484-1-i | gb_fa | setup | 64 | 1349.0 | disabled_k20 | bound | 1262.9 | -86.1 | -86.1 | -30.0 | met |
| xczu3eg-sbva484-1-i | gb_fa | setup | 64 | 1349.0 | disabled_free_fresh | bound | 1268.9 | -80.1 | -80.1 | -24.0 | met |
| xczu3eg-sbva484-1-i | gb_fa | setup | 64 | 1349.0 | disabled_free_fresh_k20 | bound | 1257.4 | -91.6 | -91.6 | -35.5 | met |

## Clock pessimism (clock_pessimism.csv)

Vivado's clock pessimism against the launch/capture delay difference of the elements removed as common here;
the last column is the largest ageing error this difference can cause (static D, logic coefficient).

| part | group | check | paths | Vivado CPR max ns | largest difference ns | ageing error bound ps |
|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | fa_fa | hold | 100 | 0.522 | 0.266 | 16.23 |
| xc7a35tcpg236-1 | fa_gb | hold | 32 | 0.189 | 0.0 | 0.0 |
| xc7a35tcpg236-1 | gb_fa | hold | 64 | 0.189 | 0.0 | 0.0 |
| xc7a35tcpg236-1 | gb_gb | hold | 64 | 0.523 | 0.269 | 16.42 |
| xc7a35tcpg236-1 | fa_fa | setup | 100 | 0.375 | 0.115 | 7.02 |
| xc7a35tcpg236-1 | fa_gb | setup | 32 | 0.133 | 0.0 | 0.0 |
| xc7a35tcpg236-1 | gb_fa | setup | 64 | 0.133 | 0.0 | 0.0 |
| xc7a35tcpg236-1 | gb_gb | setup | 64 | 0.351 | 0.113 | 6.9 |
| xczu3eg-sbva484-1-i | fa_fa | hold | 100 | 0.293 | 0.057 | 2.47 |
| xczu3eg-sbva484-1-i | fa_gb | hold | 32 | 0.186 | 0.001 | 0.04 |
| xczu3eg-sbva484-1-i | gb_fa | hold | 64 | 0.186 | 0.001 | 0.04 |
| xczu3eg-sbva484-1-i | gb_gb | hold | 64 | 0.294 | 0.054 | 2.34 |
| xczu3eg-sbva484-1-i | fa_fa | setup | 100 | 0.432 | 0.115 | 4.97 |
| xczu3eg-sbva484-1-i | fa_gb | setup | 32 | 0.269 | 0.002 | 0.09 |
| xczu3eg-sbva484-1-i | gb_fa | setup | 64 | 0.269 | 0.002 | 0.09 |
| xczu3eg-sbva484-1-i | gb_gb | setup | 64 | 0.436 | 0.12 | 5.19 |

Total violations over all scenarios: 0.

## Provenance

Sources:

- Vivado run 20261102T091759Z_xdomain (run_xdomain.tcl xdomain-2, Vivado 2025.2.1); designs_incontext/ic_xdomain.v
- Arasu et al., ISQED 2014; Ramadan et al., IEEE Access 2024; review 2026-10-28 item R-11

Inputs (SHA-256):

- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/path_props.csv` 04112d3d057e17d8
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_hold_fa_fa.xc7a35tcpg236-1.txt` fabf249ecae388c9
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_hold_fa_fa.xczu3eg-sbva484-1-i.txt` a8c9247b77916c48
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_hold_fa_gb.xc7a35tcpg236-1.txt` 1813c495e9009efe
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_hold_fa_gb.xczu3eg-sbva484-1-i.txt` 7f3d992b1ac76869
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_hold_gb_fa.xc7a35tcpg236-1.txt` 73fb19970d516a6e
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_hold_gb_fa.xczu3eg-sbva484-1-i.txt` 12d350912c5daf58
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_hold_gb_gb.xc7a35tcpg236-1.txt` 96ebf3451d552532
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_hold_gb_gb.xczu3eg-sbva484-1-i.txt` 0b9b239af3894529
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_setup_fa_fa.xc7a35tcpg236-1.txt` a38de847b8fa7ebd
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_setup_fa_fa.xczu3eg-sbva484-1-i.txt` 12b35e18557cfaaa
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_setup_fa_gb.xc7a35tcpg236-1.txt` b52b5d7c15343f96
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_setup_fa_gb.xczu3eg-sbva484-1-i.txt` 35c3ce2d1b02d063
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_setup_gb_fa.xc7a35tcpg236-1.txt` 1564303d3ce15744
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_setup_gb_fa.xczu3eg-sbva484-1-i.txt` 67f12f7a13702552
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_setup_gb_gb.xc7a35tcpg236-1.txt` 4e279495bf4056d3
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/reports/xd_setup_gb_gb.xczu3eg-sbva484-1-i.txt` b3b2e98934861711
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T091759Z_xdomain/timing_summary.csv` 978d9e5e9e4ee7dd
- `scripts/s15_element_model_v2.py` 4dc776e91e5f2b69
- `scripts/s26_checks_v2.py` 82d3840c8efcf25b
- `scripts/s30_xdomain.py` fc89ba0b5eba98f5
- `studies/S24_usp_sensitivity/kappa_growth.csv` be30e341daa69eac

Outputs: listed with SHA-256 in `study.json`.
