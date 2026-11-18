# S32: Path completeness of the S29 implementations

| | |
|---|---|
| Study | S32 |
| Status | complete |
| Started (UTC) | 2026-11-18T18:32:03+00:00 |
| Finished (UTC) | 2026-11-18T18:32:05+00:00 |
| Implemented by | claude-fable-5-2 (configured session model; Claude Code, Anthropic) |
| Code commit | `9f0a123002` (uncommitted changes in src/scripts/params) |
| Command | `python3 scripts/s32_completeness_v3.py <spreadwl a35t> <spreadwl zu3eg> <tightb a35t> <tightb zu3eg>` |
| Python / numpy | 3.13.18 / 2.5.3 |

**Question.** Can an endpoint outside the 100 reported paths host the aged worst path of any implementation of S29 (spread, tight and shortest-period implementations; random and idle workload; bound)?

## Result

| part | case | implementation-workloads | complete | open | largest number of candidates beyond 100 | largest possible margin increase (pp of critical delay) | open cases |
|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | bound | 84 | 84 | 0 | 0 | 0.0 |  |
| xc7a35tcpg236-1 | activity | 84 | 82 | 2 | 23 | 0.2295 | aes.Default.random aes.ExtraTimingOpt.random |
| xczu3eg-sbva484-1-i | bound | 84 | 84 | 0 | 0 | 0.0 |  |
| xczu3eg-sbva484-1-i | activity | 84 | 84 | 0 | 0 | 0.0 |  |

a_max: 28 nm 0.06103, 16 nm 0.04325 (a_L x largest D x F). 'Open' means that at least one
exported endpoint beyond the 100 reported paths has a bound below the aged WNS, or that the 2000-endpoint list
does not close; the last column bounds what such an endpoint could add to the margin. The bound is not a
prediction: it gives every element of the candidate path the largest duty factor.

## Open cases (completeness.csv)

| part | design | impl | workload | case | endpoints | aged WNS ns | candidates | beyond 100 | closed | possible increase pp | status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | aes | Default | random | activity | 2000 | 0.0019 | 106 | 6 | yes | 0.0663 | open |
| xc7a35tcpg236-1 | aes | ExtraTimingOpt | random | activity | 2000 | -0.398 | 123 | 23 | yes | 0.2295 | open |

## Provenance

Sources:

- Lorenz et al., ICCAD 2010; studies S19, S26 (method), S29 (margins)

Inputs (SHA-256):

- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261102T093407Z_activity_spreadwl_a35t/design_paths.csv` 2a32804f2440d6cc
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261103T165536Z_activity_spreadwl_zu3eg/design_paths.csv` 90f0e8d4816db1f6
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T115256Z_activity_tightb_a35t/design_paths.csv` d77f8aa0ec44a6b3
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/20261104T133544Z_activity_tightb_zu3eg/design_paths.csv` c06ddda2e0df0326
- `scripts/s26_checks_v2.py` 82d3840c8efcf25b
- `scripts/s32_completeness_v3.py` 3660a65e1971d721
- `studies/S29_idle_spread_tightb/implementations.csv` a6fe85a41bad7105

Outputs: listed with SHA-256 in `study.json`.
