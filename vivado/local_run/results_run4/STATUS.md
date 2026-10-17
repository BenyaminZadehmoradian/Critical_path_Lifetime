# Run 4 (sensitivity sweep) — backup of the user's machine

Copied from `~/Critical_path_Lifetime/vivado/local_run/sweep/` on the machine that runs
Vivado (2025.2.1, tier `full`), so the results can be recovered from GitHub if the local
files are lost. Snapshots are committed while the run is in progress; this file records
the state of the last snapshot.

| Snapshot (UTC) | Ring-oscillator runs | Design conditions | Errors |
|---|---|---|---|
| 2026-10-16 08:40 | 150 / 150 (300 reports, 4 parts) | 2 / 42 (picorv32: base, synth_area) | 0 |
| 2026-10-16 09:47 | 150 / 150 | 10 / 42 (picorv32: base … period_relaxed; density_85 in progress) | 0 |
| 2026-10-16 10:47 | 150 / 150 | 15 / 42 (picorv32 all 14 done; aes: base done, synth_area in progress) | 0 |
| 2026-10-16 11:47 | 150 / 150 | 20 / 42 (picorv32 14/14; aes: base … place_spread; place_netdelay in progress) | 0 |
| 2026-10-16 12:47 | 150 / 150 | 24 / 42 (picorv32 14/14; aes 10/14, density_85 in progress) | 0 |
| 2026-10-16 13:49 | 150 / 150 | 28 / 42 (picorv32 14/14; aes 14/14; sha256 base in progress) | 0 |
| 2026-10-16 14:52 | 150 / 150 | 32 / 42 (picorv32 14/14; aes 14/14; sha256 4/14, place_timing in progress) | 0 |
| 2026-10-16 15:55 | 150 / 150 | 36 / 42 (picorv32 14/14; aes 14/14; sha256 8/14, period_tight in progress) | 0 |
| 2026-10-16 16:57 | 150 / 150 | 41 / 42 (sha256 speed_3 in progress) | 0 |
| 2026-10-16 17:39 | 150 / 150 | 42 / 42 — run finished (`done`) | 0 |
