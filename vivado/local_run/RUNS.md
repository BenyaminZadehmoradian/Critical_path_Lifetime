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
| run5 | resources | (planned) | 2025.2.1 | xc7a35tcpg236-1 xczu3eg-sbva484-1-i | planned | LUT input pin vs routing (get_bel_pins, get_nodes) for chains and 11 designs; Sobas Table 3.3 check on ZU3EG; slice output (direct vs xMUX) of every LUT on the paths for finding A5 (script resources-2) | — |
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
