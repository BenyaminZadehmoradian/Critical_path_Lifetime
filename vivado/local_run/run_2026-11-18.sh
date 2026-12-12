#!/bin/bash
# Vivado runs of the review of 2026-11-18 (docs/review_2026-11-18/SIMULATION_PLAN.md, items V4-V14).
#   bash vivado/local_run/run_2026-11-18.sh smoke     short check of every new export on aes (run this first)
#   bash vivado/local_run/run_2026-11-18.sh a35t      all long runs on xc7a35tcpg236-1, one after the other
#   bash vivado/local_run/run_2026-11-18.sh zu3eg     all long runs on xczu3eg-sbva484-1-i
#   bash vivado/local_run/run_2026-11-18.sh xdomain   gated-clock design, six implementations, both parts
#   bash vivado/local_run/run_2026-11-18.sh parts     V14: shortest-period implementations on further parts
#   bash vivado/local_run/run_2026-11-18.sh fix_a35t  2026-12-08: picorv32 again (testbench fix) on xc7a35t
#   bash vivado/local_run/run_2026-11-18.sh fix_zu3eg 2026-12-08: picorv32 again + blake2s (run stopped) on xczu3eg,
#                                                     then tightx, clktree, dhry of xczu3eg (never started)
#   bash vivado/local_run/run_2026-11-18.sh timingfix 2026-12-12: timing simulations again with IN_DLY (C11, tightx)
# 'a35t' and 'zu3eg' can run at the same time in two terminals; so can 'xdomain' and 'parts' afterwards.
# Each stage continues with the next run if one fails; run_info.txt of every run ends with 'done'.
cd "$(dirname "$0")/../.." || exit 1
if ! command -v vivado >/dev/null; then
    echo "vivado not on PATH: source /mnt/data/Apps/2025.2.1/Vivado/settings64.sh first"; exit 1
fi
A35=xc7a35tcpg236-1
ZU3=xczu3eg-sbva484-1-i
ALL8=aes,picorv32,sha256,sha512,chacha,blake2s,serv,xgmii_tx
run() { python3 vivado/local_run/start_run.py "$@"; }

long_runs() {   # $1 part, $2 short name
    run activity --tier deep    --parts "$1" --label "deep_$2"    --purpose "Review 2026-11-18 V4-V7, V13: all endpoints, rise/fall ends, nworst, LUT inputs, net segments; 8 designs, 7 implementations, random + idle, $2"
    run activity --tier tightx  --parts "$1" --label "tightx_$2"  --purpose "Review 2026-11-18 V10, V11: shortest-period implementations, timing simulation and power, 8 designs, $2"
    run activity --tier clktree --parts "$1" --label "clktree_$2" --purpose "Review 2026-11-18 V8: routed clock tree from an instantiated global buffer, setup and hold, 8 designs, random + idle, $2"
    run activity --tier dhry    --parts "$1" --label "dhry_$2"    --purpose "Review 2026-11-18 V12: picorv32 running Dhrystone on its 7 implementations, $2"
}

case "$1" in
smoke)
    run activity --tier deepq       --parts $A35 --label smoke_deepq_a35t   --purpose "Review 2026-11-18 smoke test: deep export on aes, a35t"
    run activity --tier deepq       --parts $ZU3 --label smoke_deepq_zu3eg  --purpose "Review 2026-11-18 smoke test: deep export on aes, zu3eg"
    run activity --tier clktree:aes --parts $A35 --label smoke_clktree_a35t --purpose "Review 2026-11-18 smoke test: clock-buffer wrapper on aes, a35t"
    run activity --tier clktree:aes --parts $ZU3 --label smoke_clktree_zu3eg --purpose "Review 2026-11-18 smoke test: clock-buffer wrapper on aes, zu3eg"
    run activity --tier tightx:aes  --parts $A35 --label smoke_tightx_a35t  --purpose "Review 2026-11-18 smoke test: timing simulation and power on aes, a35t"
    run activity --tier tightb:serv,xgmii_tx --parts $A35 --label smoke_new_designs_a35t --purpose "Review 2026-11-18 smoke test: serv and xgmii_tx testbenches on the netlist, a35t"
    ;;
a35t)  long_runs $A35 a35t ;;
zu3eg) long_runs $ZU3 zu3eg ;;
xdomain)
    run xdomain --tier spread --purpose "Review 2026-11-18 V9: gated + free clock domains under five placer directives and at the shortest period"
    ;;
parts)
    # V14: other speed grades, a larger device and a second family of each node (parts of the 2026-10 campaign;
    # a part that is not installed is logged as ERROR and skipped)
    for P in xc7a35tcpg236-2 xc7a35tcpg236-3 xc7a100tcsg324-1 xc7k70tfbg484-1 \
             xczu3eg-sbva484-2-e xczu7ev-ffvc1156-2-e xcku3p-ffva676-1-e xcau10p-sbvb484-1-e; do
        run activity --tier "tightb:$ALL8" --parts "$P" --label "tightb_$P" --purpose "Review 2026-11-18 V14: shortest-period implementations of 8 designs, random + idle, $P"
    done
    # the two new designs on the two main parts are part of tier deep (stage a35t / zu3eg)
    ;;
fix_a35t)
    # 2026-12-08: every picorv32 simulation of activity-15 failed in xvlog (n_stores used before its
    # declaration, VRFC 10-3380). Implementations are deterministic, so only picorv32 is run again.
    run activity --tier deep:picorv32    --parts $A35 --label deep_picorv32_a35t    --purpose "Review 2026-11-18 V4-V7, V13: picorv32 again after the testbench fix, a35t"
    run activity --tier tightx:picorv32  --parts $A35 --label tightx_picorv32_a35t  --purpose "Review 2026-11-18 V10, V11: picorv32 again after the testbench fix, a35t"
    run activity --tier clktree:picorv32 --parts $A35 --label clktree_picorv32_a35t --purpose "Review 2026-11-18 V8: picorv32 again after the testbench fix, a35t"
    run activity --tier dhry             --parts $A35 --label dhry_a35t_fix         --purpose "Review 2026-11-18 V12: Dhrystone again after the testbench fix, a35t"
    ;;
fix_zu3eg)
    # picorv32 as above; blake2s because 20261122T100058Z_activity_deep_zu3eg stopped on 2026-11-24 inside blake2s
    run activity --tier deep:picorv32,blake2s --parts $ZU3 --label deep_picorv32_blake2s_zu3eg --purpose "Review 2026-11-18 V4-V7, V13: picorv32 after the testbench fix and blake2s after the stopped run, zu3eg"
    run activity --tier tightx  --parts $ZU3 --label tightx_zu3eg  --purpose "Review 2026-11-18 V10, V11: shortest-period implementations, timing simulation and power, 8 designs, zu3eg"
    run activity --tier clktree --parts $ZU3 --label clktree_zu3eg --purpose "Review 2026-11-18 V8: routed clock tree from an instantiated global buffer, setup and hold, 8 designs, random + idle, zu3eg"
    run activity --tier dhry    --parts $ZU3 --label dhry_zu3eg    --purpose "Review 2026-11-18 V12: picorv32 running Dhrystone on its 7 implementations, zu3eg"
    ;;
timingfix)
    # docs/review_2026-11-18/TIMING_SIM_STIMULUS.md: every earlier timing simulation had the stimulus inside the
    # setup/hold window of the input registers; activity-16 moves it 0.4 period after the rising edge.
    run activity --tier timing --parts $A35 $ZU3 --label timing_infix --purpose "Timing simulation again with the stimulus 0.4 period after the rising edge (C11 redo), both parts"
    run activity --tier tightx --parts $A35 --label tightx_infix_a35t  --purpose "Tier tightx again with the timing-simulation stimulus fix, a35t"
    run activity --tier tightx --parts $ZU3 --label tightx_infix_zu3eg --purpose "Tier tightx again with the timing-simulation stimulus fix, zu3eg"
    ;;
*)
    sed -n 2,13p "$0"; exit 1 ;;
esac
