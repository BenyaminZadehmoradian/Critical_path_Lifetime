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
