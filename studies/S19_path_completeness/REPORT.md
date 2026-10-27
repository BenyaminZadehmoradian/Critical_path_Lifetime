# S19: Path completeness of the reported path set (Lorenz 2010 bound)

| | |
|---|---|
| Study | S19 |
| Status | complete |
| Started (UTC) | 2026-10-27T10:53:08+00:00 |
| Finished (UTC) | 2026-10-27T10:53:11+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `661e4dc3c7` |
| Command | `s19_path_completeness.py <runs> <registry> <plan>` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** Is the aged worst path provably inside the set of paths whose ageing was computed, and if not, how many endpoints and which kind of paths remain unchecked?

## Method
Bound (module docstring): aged slack of any path >= s - a_max (R + skew_max - s). a_max: v1 static
kappa g / (1 - f_RO (1 - r)); v2 bound g / (1 - f_RO (1 - r)) x the largest duty factor x the largest frequency
factor (S15). The aged WNS W is the S15 margin of the same model. Each implementation counted once in the summary (the
workloads of a run share the implementation; runs with the same part, design, WNS and list are one implementation).

## Results
| run | design | model | a_max | WNS | aged WNS | listed | reported | candidates | all reported | tail excluded | complete |
|---|---|---|---|---|---|---|---|---|---|---|---|
| activity | aes | v1_static | 0.05982 | 0.347 | -0.063 | 2000 | 100 | 43 | 1 | 1 | 1 |
| activity | aes | v2_bound | 0.06103 | 0.347 | -0.072 | 2000 | 100 | 45 | 1 | 1 | 1 |
| activity | picorv32 | v1_static | 0.05982 | 0.79 | 0.513 | 1587 | 100 | 4 | 1 | 1 | 1 |
| activity | picorv32 | v2_bound | 0.06103 | 0.79 | 0.507 | 1587 | 100 | 4 | 1 | 1 | 1 |
| activity | sha256 | v1_static | 0.05982 | -0.166 | -0.75 | 2000 | 100 | 5 | 1 | 1 | 1 |
| activity | sha256 | v2_bound | 0.06103 | -0.166 | -0.762 | 2000 | 100 | 5 | 1 | 1 | 1 |
| act_zu3eg | aes | v1_static | 0.02387 | 1.496 | 1.416 | 2000 | 100 | 1 | 1 | 1 | 1 |
| act_zu3eg | aes | v2_bound | 0.04325 | 1.496 | 1.357 | 2000 | 100 | 4 | 1 | 1 | 1 |
| act_zu3eg | picorv32 | v1_static | 0.02387 | 0.77 | 0.734 | 1542 | 100 | 2 | 1 | 1 | 1 |
| act_zu3eg | picorv32 | v2_bound | 0.04325 | 0.77 | 0.707 | 1542 | 100 | 4 | 1 | 1 | 1 |
| act_zu3eg | sha256 | v1_static | 0.02387 | 0.508 | 0.409 | 2000 | 100 | 1 | 1 | 1 | 1 |
| act_zu3eg | sha256 | v2_bound | 0.04325 | 0.508 | 0.335 | 2000 | 100 | 2 | 1 | 1 | 1 |
| wl_a35t | aes | v1_static | 0.05982 | 0.347 | -0.063 | 2000 | 100 | 43 | 1 | 1 | 1 |
| wl_a35t | aes | v2_bound | 0.06103 | 0.347 | -0.072 | 2000 | 100 | 45 | 1 | 1 | 1 |
| wl_a35t | picorv32 | v1_static | 0.05982 | 0.79 | 0.513 | 1587 | 100 | 4 | 1 | 1 | 1 |
| wl_a35t | picorv32 | v2_bound | 0.06103 | 0.79 | 0.507 | 1587 | 100 | 4 | 1 | 1 | 1 |
| wl_a35t | sha256 | v1_static | 0.05982 | -0.166 | -0.75 | 2000 | 100 | 5 | 1 | 1 | 1 |
| wl_a35t | sha256 | v2_bound | 0.06103 | -0.166 | -0.762 | 2000 | 100 | 5 | 1 | 1 | 1 |
| wl_zu3eg | aes | v1_static | 0.02387 | 1.496 | 1.416 | 2000 | 100 | 1 | 1 | 1 | 1 |
| wl_zu3eg | aes | v2_bound | 0.04325 | 1.496 | 1.357 | 2000 | 100 | 4 | 1 | 1 | 1 |
| wl_zu3eg | picorv32 | v1_static | 0.02387 | 0.77 | 0.734 | 1542 | 100 | 2 | 1 | 1 | 1 |
| wl_zu3eg | picorv32 | v2_bound | 0.04325 | 0.77 | 0.707 | 1542 | 100 | 4 | 1 | 1 | 1 |
| wl_zu3eg | sha256 | v1_static | 0.02387 | 0.508 | 0.409 | 2000 | 100 | 1 | 1 | 1 | 1 |
| wl_zu3eg | sha256 | v2_bound | 0.04325 | 0.508 | 0.335 | 2000 | 100 | 2 | 1 | 1 | 1 |
| tim_a35t | aes | v1_static | 0.05982 | 0.347 | -0.063 | 2000 | 100 | 43 | 1 | 1 | 1 |
| tim_a35t | aes | v2_bound | 0.06103 | 0.347 | -0.072 | 2000 | 100 | 45 | 1 | 1 | 1 |
| tim_a35t | picorv32 | v1_static | 0.05982 | 0.79 | 0.513 | 1587 | 100 | 4 | 1 | 1 | 1 |
| tim_a35t | picorv32 | v2_bound | 0.06103 | 0.79 | 0.507 | 1587 | 100 | 4 | 1 | 1 | 1 |
| tim_zu3eg | aes | v1_static | 0.02387 | 1.496 | 1.416 | 2000 | 100 | 1 | 1 | 1 | 1 |
| tim_zu3eg | aes | v2_bound | 0.04325 | 1.496 | 1.357 | 2000 | 100 | 4 | 1 | 1 | 1 |
| tim_zu3eg | picorv32 | v1_static | 0.02387 | 0.77 | 0.734 | 1542 | 100 | 2 | 1 | 1 | 1 |
| tim_zu3eg | picorv32 | v2_bound | 0.04325 | 0.77 | 0.707 | 1542 | 100 | 4 | 1 | 1 | 1 |
| tim_zu3eg | sha256 | v1_static | 0.02387 | 0.508 | 0.409 | 2000 | 100 | 1 | 1 | 1 | 1 |
| tim_zu3eg | sha256 | v2_bound | 0.04325 | 0.508 | 0.335 | 2000 | 100 | 2 | 1 | 1 | 1 |
| simlen_a35t | aes | v1_static | 0.05982 | 0.347 | -0.063 | 2000 | 100 | 43 | 1 | 1 | 1 |
| simlen_a35t | aes | v2_bound | 0.06103 | 0.347 | -0.072 | 2000 | 100 | 45 | 1 | 1 | 1 |
| simlen_a35t | picorv32 | v1_static | 0.05982 | 0.79 | 0.513 | 1587 | 100 | 4 | 1 | 1 | 1 |
| simlen_a35t | picorv32 | v2_bound | 0.06103 | 0.79 | 0.507 | 1587 | 100 | 4 | 1 | 1 | 1 |
| simlen_a35t | sha256 | v1_static | 0.05982 | -0.166 | -0.75 | 2000 | 100 | 5 | 1 | 1 | 1 |
| simlen_a35t | sha256 | v2_bound | 0.06103 | -0.166 | -0.762 | 2000 | 100 | 5 | 1 | 1 | 1 |
| simlen_zu3eg | aes | v1_static | 0.02387 | 1.496 | 1.416 | 2000 | 100 | 1 | 1 | 1 | 1 |
| simlen_zu3eg | aes | v2_bound | 0.04325 | 1.496 | 1.357 | 2000 | 100 | 4 | 1 | 1 | 1 |
| simlen_zu3eg | picorv32 | v1_static | 0.02387 | 0.77 | 0.734 | 1542 | 100 | 2 | 1 | 1 | 1 |
| simlen_zu3eg | picorv32 | v2_bound | 0.04325 | 0.77 | 0.707 | 1542 | 100 | 4 | 1 | 1 | 1 |
| simlen_zu3eg | sha256 | v1_static | 0.02387 | 0.508 | 0.409 | 2000 | 100 | 1 | 1 | 1 | 1 |
| simlen_zu3eg | sha256 | v2_bound | 0.04325 | 0.508 | 0.335 | 2000 | 100 | 2 | 1 | 1 | 1 |
| act6_a35t | sha512 | v1_static | 0.05982 | -0.477 | -1.138 | 2000 | 100 | 4 | 1 | 1 | 1 |
| act6_a35t | sha512 | v2_bound | 0.06103 | -0.477 | -1.152 | 2000 | 100 | 4 | 1 | 1 | 1 |
| act6_a35t | chacha | v1_static | 0.05982 | -0.244 | -0.916 | 2000 | 100 | 4 | 1 | 1 | 1 |
| act6_a35t | chacha | v2_bound | 0.06103 | -0.244 | -0.93 | 2000 | 100 | 4 | 1 | 1 | 1 |
| act6_a35t | blake2s | v1_static | 0.05982 | -0.214 | -0.989 | 2000 | 100 | 7 | 1 | 1 | 1 |
| act6_a35t | blake2s | v2_bound | 0.06103 | -0.214 | -1.005 | 2000 | 100 | 7 | 1 | 1 | 1 |
| act6_zu3eg | sha512 | v1_static | 0.02387 | 0.817 | 0.703 | 2000 | 100 | 2 | 1 | 1 | 1 |
| act6_zu3eg | sha512 | v2_bound | 0.04325 | 0.817 | 0.617 | 2000 | 100 | 3 | 1 | 1 | 1 |
| act6_zu3eg | chacha | v1_static | 0.02387 | 0.801 | 0.697 | 2000 | 100 | 3 | 1 | 1 | 1 |
| act6_zu3eg | chacha | v2_bound | 0.04325 | 0.801 | 0.619 | 2000 | 100 | 8 | 1 | 1 | 1 |
| act6_zu3eg | blake2s | v1_static | 0.02387 | 0.897 | 0.775 | 2000 | 100 | 4 | 1 | 1 | 1 |
| act6_zu3eg | blake2s | v2_bound | 0.04325 | 0.897 | 0.683 | 2000 | 100 | 8 | 1 | 1 | 1 |
| mix_a35t | aes | v1_static | 0.05982 | 0.347 | -0.063 | 2000 | 100 | 43 | 1 | 1 | 1 |
| mix_a35t | aes | v2_bound | 0.06103 | 0.347 | -0.072 | 2000 | 100 | 45 | 1 | 1 | 1 |
| mix_a35t | sha256 | v1_static | 0.05982 | -0.166 | -0.75 | 2000 | 100 | 5 | 1 | 1 | 1 |
| mix_a35t | sha256 | v2_bound | 0.06103 | -0.166 | -0.762 | 2000 | 100 | 5 | 1 | 1 | 1 |
| mix_zu3eg | aes | v1_static | 0.02387 | 1.496 | 1.416 | 2000 | 100 | 1 | 1 | 1 | 1 |
| mix_zu3eg | aes | v2_bound | 0.04325 | 1.496 | 1.357 | 2000 | 100 | 4 | 1 | 1 | 1 |
| mix_zu3eg | sha256 | v1_static | 0.02387 | 0.508 | 0.409 | 2000 | 100 | 1 | 1 | 1 | 1 |
| mix_zu3eg | sha256 | v2_bound | 0.04325 | 0.508 | 0.335 | 2000 | 100 | 2 | 1 | 1 | 1 |
| mit_a35t | aes | v1_static | 0.05982 | 0.347 | -0.063 | 2000 | 100 | 43 | 1 | 1 | 1 |
| mit_a35t | aes | v2_bound | 0.06103 | 0.347 | -0.072 | 2000 | 100 | 45 | 1 | 1 | 1 |
| mit_a35t | sha256 | v1_static | 0.05982 | -0.166 | -0.75 | 2000 | 100 | 5 | 1 | 1 | 1 |
| mit_a35t | sha256 | v2_bound | 0.06103 | -0.166 | -0.762 | 2000 | 100 | 5 | 1 | 1 | 1 |
| mit_zu3eg | aes | v1_static | 0.02387 | 1.496 | 1.416 | 2000 | 100 | 1 | 1 | 1 | 1 |
| mit_zu3eg | aes | v2_bound | 0.04325 | 1.496 | 1.357 | 2000 | 100 | 4 | 1 | 1 | 1 |
| mit_zu3eg | sha256 | v1_static | 0.02387 | 0.508 | 0.409 | 2000 | 100 | 1 | 1 | 1 | 1 |
| mit_zu3eg | sha256 | v2_bound | 0.04325 | 0.508 | 0.335 | 2000 | 100 | 2 | 1 | 1 | 1 |
| seeds_a35t | aes | v1_static | 0.05982 | 0.347 | -0.063 | 2000 | 100 | 43 | 1 | 1 | 1 |
| seeds_a35t | aes | v2_bound | 0.06103 | 0.347 | -0.072 | 2000 | 100 | 45 | 1 | 1 | 1 |
| seeds_a35t | sha256 | v1_static | 0.05982 | -0.166 | -0.75 | 2000 | 100 | 5 | 1 | 1 | 1 |
| seeds_a35t | sha256 | v2_bound | 0.06103 | -0.166 | -0.762 | 2000 | 100 | 5 | 1 | 1 | 1 |
| seeds_zu3eg | aes | v1_static | 0.02387 | 1.496 | 1.416 | 2000 | 100 | 1 | 1 | 1 | 1 |
| seeds_zu3eg | aes | v2_bound | 0.04325 | 1.496 | 1.357 | 2000 | 100 | 4 | 1 | 1 | 1 |
| seeds_zu3eg | sha256 | v1_static | 0.02387 | 0.508 | 0.409 | 2000 | 100 | 1 | 1 | 1 | 1 |
| seeds_zu3eg | sha256 | v2_bound | 0.04325 | 0.508 | 0.335 | 2000 | 100 | 2 | 1 | 1 | 1 |
| kpaths_a35t | aes | v1_static | 0.05982 | 0.347 | -0.063 | 2000 | 1000 | 43 | 1 | 1 | 1 |
| kpaths_a35t | aes | v2_bound | 0.06103 | 0.347 | -0.072 | 2000 | 1000 | 45 | 1 | 1 | 1 |
| kpaths_a35t | picorv32 | v1_static | 0.05982 | 0.79 | 0.513 | 1587 | 1000 | 4 | 1 | 1 | 1 |
| kpaths_a35t | picorv32 | v2_bound | 0.06103 | 0.79 | 0.507 | 1587 | 1000 | 4 | 1 | 1 | 1 |
| kpaths_a35t | sha256 | v1_static | 0.05982 | -0.166 | -0.75 | 2000 | 1000 | 5 | 1 | 1 | 1 |
| kpaths_a35t | sha256 | v2_bound | 0.06103 | -0.166 | -0.762 | 2000 | 1000 | 5 | 1 | 1 | 1 |
| kpaths_zu3eg | aes | v1_static | 0.02387 | 1.496 | 1.416 | 2000 | 1000 | 1 | 1 | 1 | 1 |
| kpaths_zu3eg | aes | v2_bound | 0.04325 | 1.496 | 1.357 | 2000 | 1000 | 4 | 1 | 1 | 1 |
| kpaths_zu3eg | picorv32 | v1_static | 0.02387 | 0.77 | 0.734 | 1542 | 1000 | 2 | 1 | 1 | 1 |
| kpaths_zu3eg | picorv32 | v2_bound | 0.04325 | 0.77 | 0.707 | 1542 | 1000 | 4 | 1 | 1 | 1 |
| kpaths_zu3eg | sha256 | v1_static | 0.02387 | 0.508 | 0.409 | 2000 | 1000 | 1 | 1 | 1 | 1 |
| kpaths_zu3eg | sha256 | v2_bound | 0.04325 | 0.508 | 0.335 | 2000 | 1000 | 2 | 1 | 1 | 1 |
| power_a35t | aes | v1_static | 0.05982 | 0.347 | -0.063 | 2000 | 100 | 43 | 1 | 1 | 1 |
| power_a35t | aes | v2_bound | 0.06103 | 0.347 | -0.072 | 2000 | 100 | 45 | 1 | 1 | 1 |
| power_a35t | picorv32 | v1_static | 0.05982 | 0.79 | 0.513 | 1587 | 100 | 4 | 1 | 1 | 1 |
| power_a35t | picorv32 | v2_bound | 0.06103 | 0.79 | 0.507 | 1587 | 100 | 4 | 1 | 1 | 1 |
| power_a35t | sha256 | v1_static | 0.05982 | -0.166 | -0.75 | 2000 | 100 | 5 | 1 | 1 | 1 |
| power_a35t | sha256 | v2_bound | 0.06103 | -0.166 | -0.762 | 2000 | 100 | 5 | 1 | 1 | 1 |
| power_zu3eg | aes | v1_static | 0.02387 | 1.496 | 1.416 | 2000 | 100 | 1 | 1 | 1 | 1 |
| power_zu3eg | aes | v2_bound | 0.04325 | 1.496 | 1.357 | 2000 | 100 | 4 | 1 | 1 | 1 |
| power_zu3eg | picorv32 | v1_static | 0.02387 | 0.77 | 0.734 | 1542 | 100 | 2 | 1 | 1 | 1 |
| power_zu3eg | picorv32 | v2_bound | 0.04325 | 0.77 | 0.707 | 1542 | 100 | 4 | 1 | 1 | 1 |
| power_zu3eg | sha256 | v1_static | 0.02387 | 0.508 | 0.409 | 2000 | 100 | 1 | 1 | 1 | 1 |
| power_zu3eg | sha256 | v2_bound | 0.04325 | 0.508 | 0.335 | 2000 | 100 | 2 | 1 | 1 | 1 |
| clock_a35t | aes | v1_static | 0.05982 | 0.429 | 0.019 | 2000 | 100 | 23 | 1 | 1 | 1 |
| clock_a35t | aes | v2_bound | 0.06103 | 0.429 | 0.011 | 2000 | 100 | 23 | 1 | 1 | 1 |
| clock_a35t | picorv32 | v1_static | 0.05982 | 0.842 | 0.566 | 1587 | 100 | 4 | 1 | 1 | 1 |
| clock_a35t | picorv32 | v2_bound | 0.06103 | 0.842 | 0.561 | 1587 | 100 | 4 | 1 | 1 | 1 |
| clock_a35t | sha256 | v1_static | 0.05982 | -0.184 | -0.768 | 2000 | 100 | 5 | 1 | 1 | 1 |
| clock_a35t | sha256 | v2_bound | 0.06103 | -0.184 | -0.78 | 2000 | 100 | 5 | 1 | 1 | 1 |
| clock_zu3eg | aes | v1_static | 0.02387 | 1.549 | 1.473 | 2000 | 100 | 2 | 1 | 1 | 1 |
| clock_zu3eg | aes | v2_bound | 0.04325 | 1.549 | 1.418 | 2000 | 100 | 4 | 1 | 1 | 1 |
| clock_zu3eg | picorv32 | v1_static | 0.02387 | 0.666 | 0.628 | 1542 | 100 | 1 | 1 | 1 | 1 |
| clock_zu3eg | picorv32 | v2_bound | 0.04325 | 0.666 | 0.6 | 1542 | 100 | 2 | 1 | 1 | 1 |
| clock_zu3eg | sha256 | v1_static | 0.02387 | 0.619 | 0.523 | 2000 | 100 | 5 | 1 | 1 | 1 |
| clock_zu3eg | sha256 | v2_bound | 0.04325 | 0.619 | 0.452 | 2000 | 100 | 6 | 1 | 1 | 1 |

| model | distinct implementations | complete (per endpoint) | tail excluded | min candidates | max candidates |
|---|---|---|---|---|---|
| v1_static | 18 | 18 | 18 | 1 | 43 |
| v2_bound | 18 | 18 | 18 | 2 | 45 |

## Findings
1. Model v2 bound: 18 of 18 implementations have all candidate endpoints inside the reported paths
   and the endpoints beyond the list excluded; model v1: 18 of 18.
2. Candidate endpoints per implementation: 2-45 (v2 bound).
3. Gap that remains in every case: the list holds only the worst path of each endpoint (-nworst 1). A
   second path to a candidate endpoint is not listed; the guarantee needs `report_timing -nworst N` on the
   candidate endpoints (Vivado command for the user's machine, in commands.tcl).

## Limitations
- skew_max is the largest skew of the listed paths; an unlisted path with a larger skew is not covered.
- a_max applies the logic coefficient to the whole data path (routing ages r < 1 times less): conservative.

## Provenance

Sources:

- Lorenz, Barke, Schlichtmann, ICCAD 2010, 77-84, Sec. C 'Path-based reduction step' (pp. 5-6 of the PDF)

Inputs (SHA-256):

- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/PLAN_20261025T081610Z.md` ced5c93255450d8d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/study_registry.csv` b90c6258159adb72
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261017T125327Z_activity/design_paths.csv` bee34d8b9750636a
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261020T015618Z_activity_act_zu3eg/design_paths.csv` 080f1ddf759aecee
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261022T120331Z_activity_wl_a35t/design_paths.csv` 6074c7cce05dcf15
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261022T120331Z_activity_wl_zu3eg/design_paths.csv` dddf7ea42bdb07f7
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261024T122427Z_activity_tim_a35t/design_paths.csv` 412e5ff051b0f72e
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261024T122427Z_activity_tim_zu3eg/design_paths.csv` 6e0846fb7dcd2245
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T081618Z_activity_simlen_a35t/design_paths.csv` 16cf361bd220c691
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T081618Z_activity_simlen_zu3eg/design_paths.csv` 6dee0295b09fcb4c
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T095925Z_activity_act6_a35t/design_paths.csv` d046a7b92fd190af
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T105903Z_activity_act6_zu3eg/design_paths.csv` 48f2e257bb3c7259
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T112929Z_activity_mix_a35t/design_paths.csv` e889bf7a695b811c
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T130833Z_activity_mix_zu3eg/design_paths.csv` 5c45af8099c0927d
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T132459Z_activity_mit_a35t/design_paths.csv` 5881cda8b375eadb
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T145557Z_activity_mit_zu3eg/design_paths.csv` 05aa89686ea80d7b
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T152603Z_activity_seeds_a35t/design_paths.csv` 83c6606eca62ea25
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T173038Z_activity_seeds_zu3eg/design_paths.csv` be547efc0f62998a
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T174449Z_activity_kpaths_a35t/design_paths.csv` 777f8c7f815ec0d1
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T184856Z_activity_kpaths_zu3eg/design_paths.csv` 7dda0f47e34c4394
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T211312Z_activity_power_a35t/design_paths.csv` 777f8c7f815ec0d1
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T212007Z_activity_power_zu3eg/design_paths.csv` 7dda0f47e34c4394
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T225130Z_activity_clock_a35t/design_paths.csv` 04288ed8d285eea4
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T232843Z_activity_clock_zu3eg/design_paths.csv` ced360a2ecdca353
- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `scripts/s19_path_completeness.py` 979b9759b50c3ba4
- `sources/lorenz2010_iccad_gate-macro-cell-aging.pdf` 8888126c916aaae4
- `studies/S15_element_model_v2/margins.csv` 6912018994c5233a
- `vivado/local_run/run_activity.tcl` 2567490fce757c77

Outputs: listed with SHA-256 in `study.json`.
