# Context of the LUT arcs of the worst paths (20261024T162409Z_lutctx_lutctx)

## xc7a35tcpg236-1

Timing-arc property equal to the report_timing value in 310 of 310 distinct arcs; configurations (REF, INIT, logical pin, physical pin, sibling, O5/O6) that occur both slow and fast: 5 of 153.

310 distinct LUT arcs on the worst paths, 116 at >= 0.25 ns (37.4 %); rows with unexpected path pin order: 0.

Booked LUT arc delays (ns: arcs): 0.124: 178, 0.327: 25, 0.306: 17, 0.299: 13, 0.303: 12, 0.332: 10, 0.302: 8, 0.295: 7, 0.326: 6, 0.15: 6, 0.328: 4, 0.307: 4

Single properties (purity = share of arcs in groups of >= 5 arcs that are all slow or all fast):

| property | purity | groups |
|---|---|---|
| init | 0.371 | 70 |
| in_net_fanout | 0.219 | 19 |
| bel_pin | 0.068 | 6 |
| next_ref | 0.052 | 8 |
| out_route_head | 0.052 | 30 |
| out_net_fanout | 0.045 | 17 |
| next_pin | 0.019 | 10 |
| prev_ref | 0.000 | 1 |
| prev_same_site | 0.000 | 1 |
| site_type | 0.000 | 2 |
| sibling_used | 0.000 | 2 |
| out_bel_pin | 0.000 | 2 |
| next_same_site | 0.000 | 2 |
| report_edge | 0.000 | 2 |
| y_bin | 0.000 | 2 |
| design | 0.000 | 3 |
| prev_pin | 0.000 | 3 |
| sense | 0.000 | 3 |
| ref | 0.000 | 5 |
| in_pin | 0.000 | 6 |
| x_bin | 0.000 | 7 |
| bel | 0.000 | 8 |
| out_site_pin | 0.000 | 9 |

Best pairs of properties:

| properties | purity | groups |
|---|---|---|
| next_ref + x_bin | 0.419 | 30 |
| in_net_fanout + next_pin | 0.403 | 52 |
| in_net_fanout + x_bin | 0.384 | 46 |
| in_net_fanout + next_ref | 0.371 | 42 |
| in_pin + in_net_fanout | 0.339 | 45 |
| in_net_fanout + y_bin | 0.319 | 22 |
| in_net_fanout + out_net_fanout | 0.300 | 42 |
| next_pin + x_bin | 0.294 | 38 |
| in_net_fanout + sense | 0.274 | 26 |
| next_pin + sense | 0.271 | 21 |

Groups of the best selector (next_ref + x_bin), largest first:

| value | arcs | slow | share slow |
|---|---|---|---|
| FDRE / 0 | 59 | 23 | 0.39 |
| LUT6 / 40 | 41 | 0 | 0.00 |
| CARRY4 / 10 | 33 | 14 | 0.42 |
| FDCE / 10 | 28 | 28 | 1.00 |
| FDCE / 50 | 19 | 5 | 0.26 |
| LUT6 / 10 | 16 | 16 | 1.00 |
| LUT6 / 30 | 11 | 0 | 0.00 |
| LUT6 / 0 | 11 | 6 | 0.55 |
| LUT5 / 40 | 9 | 0 | 0.00 |
| LUT5 / 50 | 9 | 0 | 0.00 |
| LUT6 / 50 | 9 | 0 | 0.00 |
| FDRE / 10 | 8 | 4 | 0.50 |
| LUT4 / 10 | 7 | 0 | 0.00 |
| LUT5 / 0 | 6 | 3 | 0.50 |
| FDCE / 30 | 5 | 4 | 0.80 |
| FDCE / 40 | 4 | 2 | 0.50 |
| LUT5 / 30 | 4 | 0 | 0.00 |
| LUT4 / 40 | 4 | 0 | 0.00 |
| LUT4 / 0 | 4 | 0 | 0.00 |
| LUT3 / 0 | 4 | 3 | 0.75 |
| CARRY4 / 0 | 3 | 0 | 0.00 |
| LUT3 / 10 | 3 | 3 | 1.00 |
| CARRY4 / 20 | 3 | 3 | 1.00 |
| LUT2 / 30 | 2 | 0 | 0.00 |
| FDCE / 60 | 2 | 0 | 0.00 |

## xczu3eg-sbva484-1-i

Timing-arc property equal to the report_timing value in 282 of 282 distinct arcs; configurations (REF, INIT, logical pin, physical pin, sibling, O5/O6) that occur both slow and fast: 0 of 208.

282 distinct LUT arcs on the worst paths, 0 at >= 0.25 ns (0.0 %); rows with unexpected path pin order: 0.

Booked LUT arc delays (ns: arcs): 0.1: 27, 0.039: 26, 0.063: 20, 0.064: 18, 0.116: 15, 0.038: 14, 0.098: 13, 0.062: 13, 0.147: 11, 0.148: 11, 0.149: 10, 0.04: 8

No slow class on this part (control).
