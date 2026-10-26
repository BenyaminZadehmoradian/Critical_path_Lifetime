# Vivado studies — index

Each study is isolated in its own directory with a `MANIFEST.json` (code commit, SHA-256 of
every input and output, tool version, parts, status, notes). Nothing is ever written into
another study's directory, analyses read exactly one directory, and
`tests/test_provenance.py` re-verifies every manifest on each test run, so a changed,
missing or added file is detected.

| Study | Kind | Code (git) | Vivado | Part(s) | Status | Purpose | Used by |
|---|---|---|---|---|---|---|---|
| run1 | local | `b1f9820` | 2025.2.1 | xc7a35tcpg236-1 | complete | First static-timing estimate of f_RO and f_path (superseded; see NOTE.md) | nothing (superseded, see NOTE.md) |
| run2 | local | `8e58cf1` | 2025.2.1 | xc7a35tcpg236-1 | failed_at_start | Second attempt (script v2); stopped at once with 'No open project', no data | nothing |
| run3 | local | `1cc875e` | 2025.2.1 | xc7a35tcpg236-1 | complete | Static-timing estimate of f_RO (4 placements) and f_path (picorv32, AES, SHA-256) | paper §13.4; params `vivado_sta_run3`; results/vivado_routing_shares.* |
| run4 | sweep | `2169838` | 2025.2.1 | xc7a35tcpg236-1 xc7a35tcpg236-2 xc7a35tcpg236-3 xc7a100tcsg324-1 | complete | Sensitivity sweep of f_RO / f_path to part, grade, corner, LUT pin, packing, placement and tool directives | paper §13.5 (sec:sta-sweep), params `vivado_sta_run4`, tests/test_run4_sweep.py; analysis results/studies/run4/ |
| run5 | resources | `2436ade` | 2025.2.1 | xc7a35tcpg236-1 xczu3eg-sbva484-1-i | complete_with_errors | LUT input pin vs routing (get_bel_pins, get_nodes) for chains and 10 designs (neorv32 optimised away, see below); Sobas Table 3.3 check on ZU3EG; slice output and edge of every LUT arc (A5) | docs/IDEA_AUDIT_2026-10.md A2, A5; analysis results/studies/20261017T134926Z_resources/ |
| run6 | activity | `5fb431e` | 2025.2.1 | xc7a35tcpg236-1 | complete | Switching activity (xsim SAIF, 200 us) of the nets of the 100 worst paths and LUT arc classes, picorv32/aes/sha256 | docs/IDEA_AUDIT_2026-10.md A3, A5; analysis results/studies/20261017T125327Z_activity/ |

## Rules

1. **New studies** are started with `start_run.py`, which creates
   `runs/<UTC time>_<kind>[_<label>]/`, refuses an existing directory, refuses a working tree
   with uncommitted changes under `vivado/`, writes the manifest before Vivado starts and
   seals it (output hashes, tool info, status) when Vivado exits.
2. **Inside a study**, every Vivado job runs in a fresh in-memory project
   (`fresh` in `lib.tcl`: close design, close project, create project), so no constraint,
   placement or setting carries over from one job to the next.
3. **Analyses** (`analyze_local.py`, `analyze_sweep.py`) take one study directory and write
   their summary into it, stamped with the study id and code commit. Numbers are never
   pooled across studies; a comparison between studies is a separate, named step.
4. **Adopting a result** (paper, `params/`, `results/`): the params block names the study
   (`source_run`) and the SHA-256 of its manifest; `tests/test_provenance.py` checks that the
   manifest still has that hash.
5. **Backups of a study in progress** use `archive_run.py <source> results_<id> --kind ...`,
   which copies only into that study's directory, re-seals the manifest and refuses to touch a
   study sealed as complete.

## campaign 2026-10 (run_campaign.py), first start 20261018T080705Z: stopped
Smoke stage passed (ulmro on xc7z020, 48 sites, routes and net delays as in the Ulm paper's
Tcl; impl on xc7a35t, picorv32 base WNS 0.790 ns at 6.692 ns = run 6 exactly). The impl smoke
showed 102 of 300 guard_aware endpoints as 'null': the endpoint objects and the extra delays
were appended to one Tcl list, which mixed Vivado object containers. Fixed in impl-2 (dict of
endpoint name strings). The first start was stopped after ~35 min (impl_a35t, impl_zu3eg,
res_artix7_big in their first designs) and restarted with impl-2; those three partial
studies stay in runs/ with status in_progress and are not used.
Second start 20261018T085534Z (impl-2): the smoke run still skipped 102 of 300 endpoints - the
names exist in the routed base design but not in the synthesised netlist the condition starts
from (cells renamed or replicated during implementation), so the list was never the cause.
The campaign was left running; its guard_aware rows constrain about two thirds of the worst
endpoints and are superseded. impl-3 (tier "guard") reopens the routed base checkpoint,
unroutes and unplaces it, applies the over-constraint to that netlist and places and routes
again; it is run as separate studies after the campaign (impl tier guard, both parts).
The first guard study (20261018T091338Z_impl_guard_a35t, impl-3) still skipped ~100 of 300 per
design and now printed the names: "null". The real cause: `"[get_property ENDPOINT_PIN $p]"`
is the Vivado object itself, and its string form becomes "null" once that design is closed.
impl-4 stores `format %s [get_property NAME ...]`, a plain string. That guard study was stopped
and is superseded; the guard studies are re-run with impl-4. The campaign's guard_aware rows
(impl-2, same defect) are superseded as well.
Status 2026-10-19 09:15: the user's chain had already run both guard studies with impl-3
(20261018T091338Z_impl_guard_a35t, 20261018T111927Z_impl_guard_zu3eg, both ~1/3 of the
endpoints "null"): superseded, to be re-run with impl-4/5. impl_a35t (20261018T091231Z) ended
after 17.2 h with Vivado rc 139 (segmentation fault) at serv / grade_hot; 8 designs complete
(picorv32 ... fpu_add) and serv up to dens_60 are valid; the remaining designs are run as a
separate study with impl-5 tier "full:xgmii_tx,biriscv,neorv32,serv" (serv last). The two
studies are combined only in a named cross-study step.
Incident 2026-10-19: an automatic package upgrade of the user's Ubuntu 26.04 replaced the ncurses
libraries while the campaign ran (running Vivados mapped `libtinfo.so.6.4 (deleted)`) and left no
`libncurses.so.5`; every new Vivado batch session failed with "couldn't load file
libxv_commontasks.so: libncurses.so.5". Run dirs 20261019T0722*/0723*/0725* and 20261019T090101Z_*
(MANIFEST only, no Vivado output) are these failed or PATH-less starts and are not used. Fix (no
sudo): symlink `<Vivado>/lib/lnx64.o/libncurses.so.5 -> /usr/lib/x86_64-linux-gnu/libncurses.so.6`,
verified with a batch session. At ~09:35 local the machine then froze (free physical memory
~1.1 GB in the last Vivado log lines) and was restarted; impl_zu3eg (7 designs complete, serv
21/27 conditions), res_zynqusp and res_spartan7 were lost mid-run, the queued studies never
started. Restart 11:06 local: `run_campaign.py --no-smoke --jobs 2 --only res_zynqusp res_spartan7
res_zynq7 res_artixusp ulm_z7010 ulm_z7020 ulm_a35t act_zu3eg`, plus one chain impl_zu3eg_rest,
impl_a35t_rest (both tier full:xgmii_tx,biriscv,neorv32,serv), guard_a35t_v5, guard_zu3eg_v5.

## Plan 2026-10-24: studies S1-S12 (activity-12, lutarc-3, ulmro-3; prepared 2026-10-24)

Definitions, sources and validity checks: `docs/STUDY_PLAN_2026-10-24.md`. One command starts
S1, S3-S11 (each its own study directory, manifest and tier; at most `--jobs` at a time) and runs
each study's analyses after Vivado exits:

    python3 vivado/local_run/run_campaign.py --plan 2026-10-24 --list
    python3 vivado/local_run/run_campaign.py --plan 2026-10-24 --jobs 2 [--only lutgrid power_a35t ...]

Log `runs/PLAN_<stamp>.log`, record `runs/PLAN_<stamp>.json`, table `runs/PLAN_<stamp>.md`.

| ID | label(s) | driver / tier | analyses |
|---|---|---|---|
| S1 | lutgrid | run_lutarc.tcl `grid` (LUT6 over the die, LOCK_PINS vs unlocked) | analyze_lutarc.py |
| S2 | – (analysis only) | analyze_aged.py weight models static, wp224, sobas, naouss_worst, naouss_mean -> aged_weights.csv | re-run on every activity study |
| S3 | mix_a35t, mix_zu3eg | run_activity.tcl `mix` (ACTIVE_PERCENT 10/50/90 within MIX_NS windows) | analyze_activity.py, analyze_aged.py |
| S4 | mit_a35t, mit_zu3eg | `mitigate` (idle_toggle; keepalive KEEPALIVE_N 64..1024) | same |
| S5 | act6_a35t, act6_zu3eg | `workload:sha512,chacha,blake2s` | same |
| S6 | seeds_*, simlen_* | `seeds` (SEED generic, 5 seeds), `simlen` (50-800 us) | same |
| S7/S8 | power_a35t, power_zu3eg | `power`: vectorless and SAIF (`read_saif -strip_path`) power at ambient 25/50/85 degC, `report_switching_activity` | + analyze_power.py |
| S9 | volt_lut, volt_ulm | run_lutarc.tcl `full`, run_ulmro.tcl `quick` on part patterns (`get_parts`): every speed grade / VCCINT option | analyze_lutarc.py, analyze_ulmro.py |
| S10 | clock_a35t, clock_zu3eg | `clock`: HD.CLK_SRC (clock-delay estimate from a BUFG site; out of context the clock stays an unrouted estimate), setup and hold paths with `-path_type full_clock_expanded` | + analyze_clock.py |
| S11 | kpaths_a35t, kpaths_zu3eg | `kpaths` (K_REPORT 1000) | analyze_activity.py, analyze_aged.py |
| S12 | – (analysis only) | scripts/exposure_elements.py over the activity studies -> results/cross/2026-10/S12_exposure.csv | – |

Results of the first plan run (PLAN_20261025T081610Z): `docs/STUDY_PLAN_2026-10-24.md`, section "Results".

Activity tiers can name designs (`workload:sha512,chacha`); bus-only tiers leave picorv32 out.
Each xsim generic (WORKLOAD, ACTIVE_PERCENT, KEEPALIVE_N, SEED) is checked in the elaborated
snapshot before the SAIF is used (as in activity-10).

## LUT arc context (lutctx-1, prepared 2026-10-24)

**Result (2026-10-24, 20261024T162409Z_lutctx_lutctx, Vivado rc 0, 57 min).** xc7a35t: 310 distinct LUT
arcs on the 100 worst paths of aes, picorv32, sha256 (same implementations as run 6: periods and WNS
identical), 116 at 0.295-0.348 ns. The timing-arc property of the cell instance equals the
report_timing value in 310 of 310: the class belongs to the instance's arc, not to the path. No
recorded property separates it (best single property INIT, purity 0.37 over groups of >= 5 arcs;
best pair 0.42), and 5 of 153 configurations (REF, INIT, logical pin, physical pin, sibling, O5/O6)
occur both slow and fast. xczu3eg: no arc >= 0.25 ns (control). Next: tier grid of run_lutarc.tcl
(lutarc-2) varies location over the whole die and the pin lock, and records the input-net ROUTE.

Question: which readable property of a LUT arc's context selects the 7-series 0.30 ns class, now
that no isolated LUT reproduces it (lutarc-1)? run_lutctx.tcl implements aes, picorv32, sha256 as
run 6 and records for every LUT arc of the 100 worst paths the cell (REF, INIT, BEL, site type,
sibling, O5/O6), the arc (timing-arc properties incl. SENSE, report_timing delay and edge), the
input side (physical pin, driver cell/pin, same site, fan-out) and the output side (fan-out, slice
output pin, route head, next cell/pin, same site). analyze_lutctx.py tests every property and pair
as a selector (purity over groups of >= 5 arcs). Parts xc7a35tcpg236-1 and xczu3eg (control).
Not simulated, because no simulation can give them: the 28 nm dynamic-stress factor and the
combination of active and idle phases over the lifetime (physical properties of the silicon;
Vivado has no ageing model).

## Timing simulation, LUT arc experiment, Q4b (prepared 2026-10-24)

**Timing-simulation result (2026-10-24, 20261024T122427Z_activity_tim_a35t / _tim_zu3eg, activity-11,
Vivado rc 0, 64 / 94 min).** compare_timesim.py: 5 of 6 timing simulations compute exactly what the
functional ones compute (testbench results identical, no net moves its static probability by more
than 0.05, max 0.006-0.038); glitches raise the toggle count by 1.3x (picorv32) to 3.4-4.4x (aes) and
9.9x (sha256 16 nm), slow-corner SDF maxima without pulse rejection. a35t sha256.timing at 12.293 ns
(= period - WNS, zero setup slack in STA) gives different digests (1201 nets |dSP| > 0.05): excluded.
Timing-check messages: picorv32 a35t 115172 (setup/hold at FFs fed by the testbench's posedge-driven
memory model; results nevertheless equal), zu3eg aes / sha256 3-8 recovery/removal at reset release,
zu3eg picorv32 5764 $width.

**LUT arc result (2026-10-24, 20261024T122427Z_lutarc_lutarc, lutarc-1, Vivado rc 0, 190 s).** 2 parts x
20 cases x 124 arcs, every cell on the requested site/BEL, timing-arc property = report_timing value in
all 248 arcs. xc7a35t: 6LUT 0.124 ns on every physical pin in every case (alone, reversed lock, LUT5
alone, fractured), 5LUT 0.116-0.157 ns: no controlled case gives the 0.30 ns class -> it depends on the
routed-design context. xczu3eg: arc set by the physical pin only (6LUT A1 0.174-0.179 ... A6
0.038-0.040 ns; L6 = L6R; 5LUT +~0.02 ns), matching the worst-path arcs of all four 16 nm activity
studies (C10). Audit after activity-11/lutarc-1: 3033 command uses, all ok (docs/command_audit.csv).

1. **tier timing (activity-11).** Question: does the zero-delay functional SAIF of run 6 / C4 / C9
   miss activity that glitches add? Each of aes, picorv32, sha256 is implemented once and simulated
   with the run-6 workload as functional netlist and as timing netlist with the slow-corner SDF,
   xelab options as in Vivado's own post-implementation timing simulation (transport interconnect
   delays, no pulse rejection: every glitch the SDF delays produce reaches the SAIF). Clock period
   = implemented period, or period - WNS when WNS < 0 (a35t sha256: 12.293 ns) so that the timing
   simulation has no setup violation; the driver logs the number of "timing violation" messages.
   Labels <design>.func / <design>.timing. Also: sibling-LUT detection now A-H (UltraScale+).
2. **run_lutarc.tcl (lutarc-1).** Controlled experiment on the 7-series 0.30 ns LUT arc class:
   one LUT per slice with hand-set kind (LUT6 alone, reversed lock, LUT5 alone, LUT5 + LUT2 on the
   same site in both directions), site type and LUT letter; arc = timing-arc property and the
   report_timing value. Parts xc7a35tcpg236-1 and xczu3eg-sbva484-1-i.
3. **Q4b (analysis only).** analyze_activity.py now groups the LUT arcs of the worst paths by
   physical input. On xczu3eg (wl_zu3eg, random): 6LUT A1 0.178, A2 0.149, A3 0.116, A4 0.098,
   A5 0.063, A6 0.039 ns in all three designs (within 0.004 ns); on run 6 (xc7a35t) the 6LUT median
   is 0.124 ns on every pin of aes, but 0.30 ns on some pins of picorv32 / sha256 - the 7-series
   class is not set by the physical pin alone.

## Workload sensitivity (activity-9, tier "workload"), prepared 2026-10-22

**First attempt rejected (2026-10-22, 20261022T104646Z_activity_wl_a35t / _wl_zu3eg).** Both studies were
started in parallel from the repository root. xvlog/xelab/xsim keep their library and snapshot in
`xsim.dir/` of the working directory (UG900), so the two studies shared `xsim.dir/work` and the
snapshot `act_snap`. The a35t sha256.random xsim died with FATAL_ERROR in a process of
`tb_picorv32_activity(CLK_HALF_PERIOD=1.55, firmware_const.hex)` - the zu3eg study's snapshot. A
netlist or snapshot swap cannot be excluded for any other simulation of either study, so both are
registered `no`. activity-10: each simulation runs with its sim dir as working directory, and the
driver rejects a SAIF unless xsim's top scope is this testbench with this clock and workload
generic, and the log has no FATAL_ERROR (tests/test_workload.py). Earlier activity studies (run 6,
act_zu3eg) ran with no other simulation in parallel.

Question: how much does the activity-aware ageing margin (C4) depend on the workload chosen for the
simulation? Each of aes, picorv32, sha256 is implemented once (same two-pass period as run 6 /
act_zu3eg) and simulated three times on the same post-route netlist:
random (the run-6 workload, unchanged), constant (the same operation or instruction sequence on fixed
data), idle (reset released, clock running; aes/sha256: no bus access; picorv32: `jal x0, 0`).
Selected with the documented xelab `-generic_top` (UG900). Rows and sim dirs are `<design>.<workload>`;
analyze_activity.py / analyze_aged.py read them unchanged. Tiers quick/full keep the activity-8 commands
(tests/test_workload.py). Testbench pre-check on the RTL with Icarus (not part of any study), 100 us at
10 ns: constant repeats the same aes result / sha256 digest / picorv32 stores, idle makes no bus
access / no store, no trap. Parts: xc7a35tcpg236-1 and xczu3eg-sbva484-1-i (two studies).

**Result (2026-10-24, 20261022T120331Z_activity_wl_a35t / _wl_zu3eg, activity-10, Vivado rc 0, 9/9 SAIF
each, top scope checked, 77 / 101 min).** analyze_activity.py + analyze_aged.py rc 0; C9 in
results/cross/2026-10. Random rows identical to run 6 and act_zu3eg. Activity-aware margin random /
constant / idle (static bound): a35t aes 1.17/0.86/4.15 (4.15), picorv32 2.76/2.86/4.14 (4.14), sha256
0.48/0.48/4.82 (4.82); zu3eg aes 0.27/0.43/1.23 (1.23), picorv32 0.23/0.23/0.60 (1.17), sha256
0.16/0.16/1.59 (1.59). Q4 (LUT arc classes) is empty on zu3eg, as in act_zu3eg.

## Ulm factor 1.95 explained (C8, analysis only, 2026-10-22)

`scripts/ulm_barycentric.py runs/20261020T010918Z_ulmro_ulm_z7010` applies Sobas's barycentric
coordinate (thesis Eqs. 3.1-3.3, pp. 93-95) per site and board. 0 of 72,200 measured periods lie
outside [Fast Min, Slow Max]; alpha median 0.738 (IQR 0.678-0.781), per board 0.608-0.834 (median of
boards 0.747) vs Sobas 0.5-0.7 on 16 nm. The 1.95 is the slow-corner sign-off headroom, not a model
error. No new Vivado run. Output: results/cross/2026-10/C8_ulm_barycentric.csv.

## Guard-band spread studies (impl-7, tier "spread"), started 2026-10-20
Question: is the difference between base, flat and ageing-aware guard (C2) larger than the scatter
of one strategy when only the placer directive changes? Tier spread runs base / guard_flat /
guard_aware under Default, Explore, ExtraTimingOpt, ExtraNetDelay_high and
WLDrivenBlockPlacement (15 implementations per design, 11 designs) on xc7a35tcpg236-1 and
xczu3eg-sbva484-1-i, as two separate studies. impl-7 also passes the condition's placer and
router directives to the re-placement of guard_aware (impl-5 called place_design/route_design
without -directive there, which is identical for the Default directive used so far).
Comparison C7 in scripts/cross_study_2026_10.py.
Result (both complete 2026-10-21, 165/165 units ok, Vivado rc 0, 21.2 h / 23.0 h, peak tree RSS
6.3 / 6.9 GB): base alone moves 3.5 % (28 nm) / 5.0 % (16 nm) median over the directives; on 28 nm
the flat guard shortens the aged period in 11 of 11 designs (median -2.0 %, sign test p = 0.001),
the ageing-aware guard lengthens it in 10 of 11 (median +3.3 %, p = 0.012); on 16 nm neither is
detectable (5 and 4 of 11). This refines C2 (one implementation per strategy).

## Campaign 2026-10 complete (2026-10-20)
All studies finished: impl_zu3eg_rest, impl_a35t_rest, both guard studies v5 (all 300 endpoints
constrained in all 22 designs), res_* on seven families, ulm_* on three parts, act_zu3eg. The
three studies lost in the freeze (20261018T091231Z_impl_impl_zu3eg, 20261019T022642Z and
053605Z resources) had never been sealed (the launcher died with Vivado); they were sealed on
2026-10-20 as `crashed_system_freeze` so that their outputs are hashed and analyses go to
results/studies/. The analyses that failed for lack of numpy were re-run in a venv. Named
cross-study comparisons C1-C6: scripts/cross_study_2026_10.py -> results/cross/2026-10/; paper
section "Aged Static Timing Across Implementation Settings, Families and Guard Bands", book
chapter 22.

## Logging, monitor and results store (2026-10-20)
From driver versions impl-6, resources-4, ulmro-2 and activity-8 on (lib_log.tcl), and for every
study started with start_run.py (runlog.py), the study directory also holds events.jsonl,
run_log.tsv, resources.csv and vivado_messages.csv (README "Log, monitor and results store").
start_run.py now seals a run that ended with a non-zero Vivado exit code before "done" as
`crashed_rc<rc>` instead of `in_progress`. The guard studies 20261020T070949Z_impl_guard_a35t_v5
and the parallel guard_zu3eg_v5 started before this change (impl-5, no event log); monitor.py
finds their Vivado process by its command line. The decision for every study (use yes / no /
partial, with the reason) is kept in study_registry.csv and copied into results/db/studies.csv
by export_results.py.

## run 6 (complete, 20261017T125327Z_activity -> results_run6): critical-path switching activity and LUT arc classes
Driver `run_activity.tcl` (`start_run.py activity --tier full`), part xc7a35tcpg236-1, designs
picorv32/aes/sha256 with testbenches in `tb/` (post-implementation functional simulation in
xsim, SAIF, read_saif). Outputs: static probability and signal rate of every net of the 100
worst paths, whole-design static-probability histogram, LUT BEL/sibling/pin per LUT on the
paths. Analysis `analyze_activity.py`. Purpose: docs/IDEA_AUDIT_2026-10.md findings A3, A5, A7.

Run history (all on the user's machine, kept in `runs/`, not archived): 110133Z, 111415Z,
112222Z failed (secworks testbenches, missing trace info, xsim prompt); 113954Z empty SAIF
(log_saif found no object); 115625Z / 120247Z SAIF correct but read_saif failed on the xsim
top-scope name `tb_aes(CLK_HALF_PERIOD=...)`; 122231Z picorv32 TRAP at 107 ns (reset released
during glbl GSR). **125327Z (script activity-7, commit 5fb431e)**: all three designs 200 us,
every path net matched in the SAIF (986/578/1066), picorv32 active (15 094 mem_valid
transitions, 1 372 byte-0 store strobes, trap never set). Archived unchanged as
`results_run6/` (26 output hashes verified against MANIFEST.json, SHA-256 of the manifest
8282bfff...c2deb12c). Results: docs/IDEA_AUDIT_2026-10.md A3 and A5 ("Run 6 result").

## run 5 (complete_with_errors, 20261017T134926Z_resources -> results_run5)
Driver `run_resources.tcl` script resources-2 (commit 2436ade), tier full, xc7a35tcpg236-1 and
xczu3eg-sbva484-1-i, 48 oscillator-chain implementations per part (3 corners each), designs
picorv32 aes sha256 sha512 chacha blake2s fpu_add serv xgmii_tx biriscv (Slow and Fast corner,
2000 paths, 100 reports). 189 output hashes verified against MANIFEST.json (SHA-256 of the
manifest fe9e2ce5...266df366). Errors: neorv32 on both parts synthesised to 1 slice (default
generics disable every interface, so the core has no observable output; Synth 8-3917 "port
... driven by constant 0"), excluded. Fixed for later runs in resources-3 (XBUS_EN=true,
IO_GPIO_NUM=8; an empty WNS now raises a clear error). The analysis needed one fix after the
run: UltraScale+ reports, and CARRY4 arcs on 7 series, put the delays on the line after the
cell name (`unwrap` in analyze_resources.py, test_unwrap_ultrascale_report); before the fix
the CARRY4 arcs of the 7-series design paths were silently dropped, which is why the first
commit message (6be0871) quotes rho 0.75-0.96 instead of the correct 0.79-1.05. Results: docs/IDEA_AUDIT_2026-10.md,
A2 and A5 ("Run 5 result").
