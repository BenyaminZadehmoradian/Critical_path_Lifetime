# S33: Margin on further parts and speed grades

| | |
|---|---|
| Study | S33 (run 2) |
| Status | complete |
| Started (UTC) | 2026-12-15T09:40:30+00:00 |
| Finished (UTC) | 2026-12-15T09:42:37+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `7e4b6e4208` (uncommitted changes in src/scripts/params) |
| Command | `python3 scripts/s33_other_parts.py <20261210T010955Z_activity_tightb_xc7a35tcpg236-2> <20261210T032121Z_activity_tightb_xc7a35tcpg236-3> <20261210T054242Z_activity_tightb_xc7a100tcsg324-1> <20261210T074801Z_activity_tightb_xc7k70tfbg484-1> <20261210T100718Z_activity_tightb_xczu3eg-sbva484-2-e> <20261210T141329Z_activity_tightb_xczu7ev-ffvc1156-2-e> <20261210T184629Z_activity_tightb_xcku3p-ffva676-1-e> <20261210T232155Z_activity_tightb_xcau10p-sbvb484-1-e>` |
| Python / numpy | 3.13.18 / 2.5.3 |

**Question.** Does the end-of-life margin in % of the critical delay of the shortest-period implementation change with the speed grade, the die size or the family within each node, when the ageing constants of the node are kept?

## Findings

1. **Within a node, the margin in % of the critical delay does not depend on the part.**
   - Coverage: per-design ratios against the reference part (median over the six S29 designs) for speed grades
     -2/-3, a larger die, Kintex-7 / Kintex UltraScale+ / Artix UltraScale+.
   - Bound: 0.97-1.01. Random workload: 0.97-1.01. Idle: 0.98-1.03.
   - Node medians over eight designs:
     - 28 nm: bound 4.77-4.89 %, random 3.47-3.82 %, idle 4.46-4.60 %.
     - 16 nm: bound 3.03-3.10 %, random 1.02-1.21 %, idle 2.98-3.06 %.
2. **The critical delay shrinks with the faster grades, the percentage does not.**
   - Critical delay at 28 nm: grade -2 0.82, grade -3 0.72, Kintex-7 0.68 of the -1 Artix-7.
   - Critical delay at 16 nm: grade -2 0.84 of the -1 Zynq US+.
   - The margin per design stays within ±5 % of the reference except where the implementation already changed
     it in S28/S29.
3. **The designs that vary between parts are the ones that vary between placer runs** (S28, S29): picorv32,
   serv and xgmii_tx.
   - 16 nm, running workload, max/min over the parts of the node: AES 1.61, picorv32 1.38, serv 1.71; every
     other design 1.03-1.08.
   - 28 nm: at most 1.23 (serv); bound at most 1.20 (16 nm) and 1.17 (28 nm).
   - A new part is therefore one more implementation, no more.
4. **What this does not show.** The ageing constants are those of the measured node for every part (28 nm:
   Coutet's XC7A15T; 16 nm: Sobas' Zynq US+). Whether a faster speed grade, another 7-series family or Kintex
   and Artix UltraScale+ age like the measured devices is not established by any source in the repository; the
   result is that the implementation does not change the percentage, not that the devices age alike.
   - picorv32 on xczu3eg-1 and xcku3p: 93 % of the path nets have SAIF activity (distributed-RAM nets, as S29).

## Results

### Per part (random workload unless noted; % of the critical delay)

| part | what | n | bound median (min-max) | random median (min-max) | idle median | bound / reference | random / reference | idle / reference | crit. delay / reference |
|---|---|---|---|---|---|---|---|---|---|
| xc7a35tcpg236-1 | reference (S29) | 6 | 4.89 (4.57-4.92) | 3.82 (3.5-4.39) | 4.57 | - | - | - | - |
| xc7a100tcsg324-1 | Artix-7, larger die | 8 | 4.77 (4.43-5.05) | 3.82 (3.09-4.48) | 4.5 | 1.006 (0.963-1.033) | 1.002 (0.968-1.043) | 1.018 | 0.98 |
| xc7a35tcpg236-2 | Artix-7, same die, grade -2 | 8 | 4.77 (4.41-5.03) | 3.73 (3.15-4.34) | 4.6 | 1.004 (0.965-1.029) | 1.0 (0.893-1.011) | 1.023 | 0.817 |
| xc7a35tcpg236-3 | Artix-7, same die, grade -3 | 8 | 4.86 (4.56-5.19) | 3.82 (3.5-4.5) | 4.58 | 1.01 (0.955-1.039) | 0.997 (0.987-1.048) | 1.025 | 0.718 |
| xc7k70tfbg484-1 | Kintex-7 | 8 | 4.77 (4.02-5.04) | 3.47 (3.22-4.29) | 4.46 | 0.972 (0.968-1.027) | 0.969 (0.950-0.979) | 0.984 | 0.682 |
| xczu3eg-sbva484-1-i | reference (S29) | 6 | 3.1 (2.82-3.18) | 1.17 (0.92-2.32) | 3.06 | - | - | - | - |
| xcau10p-sbvb484-1-e | Artix UltraScale+ | 8 | 3.05 (2.72-3.27) | 1.02 (0.88-2.75) | 3.0 | 0.98 (0.889-1.012) | 0.976 (0.627-1.183) | 0.979 | 1.043 |
| xcku3p-ffva676-1-e | Kintex UltraScale+ | 8 | 3.05 (2.83-3.19) | 1.16 (0.94-1.99) | 3.03 | 1.01 (0.965-1.083) | 1.011 (0.791-1.048) | 1.001 | 0.994 |
| xczu3eg-sbva484-2-e | Zynq US+, same die, grade -2 | 8 | 3.03 (2.76-3.15) | 1.21 (0.89-2.24) | 2.99 | 0.997 (0.959-1.116) | 0.985 (0.876-1.069) | 0.988 | 0.841 |
| xczu7ev-ffvc1156-2-e | Zynq US+, larger die, grade -2 | 8 | 3.08 (2.73-3.27) | 1.21 (0.9-2.33) | 2.98 | 0.995 (0.962-1.159) | 1.006 (0.971-1.056) | 0.995 | 0.843 |

Ratios are per design against the shortest-period implementation of the same design on the reference part of the node (S29, six designs), median and range over the designs.

### Spread over the parts of a node, per design

| node | design | quantity | parts | min | median | max | max/min |
|---|---|---|---|---|---|---|---|
| 7s | aes | bound | 5 | 4.422 | 4.569 | 4.665 | 1.055 |
| 7s | aes | random | 5 | 3.83 | 3.948 | 4.001 | 1.045 |
| 7s | aes | idle | 5 | 4.135 | 4.293 | 4.408 | 1.066 |
| 7s | sha256 | bound | 5 | 4.793 | 4.913 | 4.943 | 1.031 |
| 7s | sha256 | random | 5 | 3.392 | 3.489 | 3.503 | 1.033 |
| 7s | sha256 | idle | 5 | 4.538 | 4.657 | 4.751 | 1.047 |
| 7s | sha512 | bound | 5 | 4.771 | 4.917 | 5.005 | 1.049 |
| 7s | sha512 | random | 5 | 3.417 | 3.558 | 3.599 | 1.053 |
| 7s | sha512 | idle | 5 | 4.484 | 4.675 | 4.739 | 1.057 |
| 7s | chacha | bound | 5 | 4.764 | 5.027 | 5.076 | 1.065 |
| 7s | chacha | random | 5 | 4.079 | 4.342 | 4.5 | 1.103 |
| 7s | chacha | idle | 5 | 4.463 | 4.698 | 4.755 | 1.065 |
| 7s | blake2s | bound | 5 | 4.625 | 4.809 | 4.837 | 1.046 |
| 7s | blake2s | random | 5 | 3.521 | 3.657 | 3.695 | 1.049 |
| 7s | blake2s | idle | 5 | 4.458 | 4.591 | 4.634 | 1.039 |
| 7s | picorv32 | bound | 5 | 4.68 | 4.729 | 5.036 | 1.076 |
| 7s | picorv32 | random | 5 | 3.915 | 4.294 | 4.386 | 1.12 |
| 7s | picorv32 | idle | 5 | 4.002 | 4.558 | 4.725 | 1.181 |
| 7s | serv | bound | 4 | 4.017 | 4.487 | 4.577 | 1.139 |
| 7s | serv | random | 4 | 3.314 | 3.875 | 4.086 | 1.233 |
| 7s | serv | idle | 4 | 3.782 | 3.837 | 3.913 | 1.035 |
| 7s | xgmii_tx | bound | 4 | 4.433 | 4.642 | 5.187 | 1.17 |
| 7s | xgmii_tx | random | 4 | 3.087 | 3.184 | 3.497 | 1.133 |
| 7s | xgmii_tx | idle | 4 | 3.664 | 4.191 | 4.623 | 1.262 |
| usp | aes | bound | 5 | 2.723 | 2.946 | 3.062 | 1.124 |
| usp | aes | random | 5 | 1.028 | 1.437 | 1.65 | 1.605 |
| usp | aes | idle | 5 | 2.723 | 2.813 | 3.062 | 1.124 |
| usp | sha256 | bound | 5 | 3.016 | 3.098 | 3.142 | 1.042 |
| usp | sha256 | random | 5 | 0.879 | 0.904 | 0.942 | 1.072 |
| usp | sha256 | idle | 5 | 3.006 | 3.07 | 3.132 | 1.042 |
| usp | sha512 | bound | 5 | 3.106 | 3.15 | 3.18 | 1.024 |
| usp | sha512 | random | 5 | 0.897 | 0.959 | 0.965 | 1.076 |
| usp | sha512 | idle | 5 | 3.023 | 3.077 | 3.138 | 1.038 |
| usp | chacha | bound | 5 | 3.12 | 3.133 | 3.186 | 1.021 |
| usp | chacha | random | 5 | 1.353 | 1.39 | 1.394 | 1.03 |
| usp | chacha | idle | 5 | 3.048 | 3.084 | 3.117 | 1.023 |
| usp | blake2s | bound | 5 | 2.98 | 3.049 | 3.063 | 1.028 |
| usp | blake2s | random | 5 | 0.968 | 1.015 | 1.034 | 1.068 |
| usp | blake2s | idle | 5 | 2.942 | 3.007 | 3.063 | 1.041 |
| usp | picorv32 | bound | 5 | 2.745 | 3.058 | 3.272 | 1.192 |
| usp | picorv32 | random | 5 | 1.992 | 2.32 | 2.745 | 1.378 |
| usp | picorv32 | idle | 5 | 2.745 | 2.927 | 3.058 | 1.114 |
| usp | serv | bound | 4 | 2.739 | 2.795 | 2.936 | 1.072 |
| usp | serv | random | 4 | 1.281 | 1.631 | 2.195 | 1.714 |
| usp | serv | idle | 4 | 2.393 | 2.67 | 2.728 | 1.14 |
| usp | xgmii_tx | bound | 4 | 2.728 | 2.951 | 3.266 | 1.197 |
| usp | xgmii_tx | random | 4 | 0.932 | 0.961 | 0.998 | 1.071 |
| usp | xgmii_tx | idle | 4 | 2.322 | 2.901 | 3.019 | 1.3 |

## Provenance

Sources:

- Vivado runs 20261210T010955Z_activity_tightb_xc7a35tcpg236-2, 20261210T032121Z_activity_tightb_xc7a35tcpg236-3, 20261210T054242Z_activity_tightb_xc7a100tcsg324-1, 20261210T074801Z_activity_tightb_xc7k70tfbg484-1, 20261210T100718Z_activity_tightb_xczu3eg-sbva484-2-e, 20261210T141329Z_activity_tightb_xczu7ev-ffvc1156-2-e, 20261210T184629Z_activity_tightb_xcku3p-ffva676-1-e, 20261210T232155Z_activity_tightb_xcau10p-sbvb484-1-e (run_activity.tcl activity-15, tier tightb)
- Studies S15, S22, S29; docs/review_2026-11-18/SIMULATION_PLAN.md item V14

Inputs (SHA-256):

- `params/element_model_v2.yaml` 3d9db0653a9ff53e
- `scripts/s15_element_model_v2.py` a160d0ac1c857928
- `scripts/s29_idle_spread_tightb.py` 4884a8d4389de797
- `scripts/s33_other_parts.py` 37deb46cc4ec3ed9
- `studies/S29_idle_spread_tightb/implementations.csv` a6fe85a41bad7105
- `vivado/local_run/runs/20261210T010955Z_activity_tightb_xc7a35tcpg236-2/arcs.csv` 369e2ee4a99a4650
- `vivado/local_run/runs/20261210T010955Z_activity_tightb_xc7a35tcpg236-2/design_paths.csv` 8d4fe50634b9c0b3
- `vivado/local_run/runs/20261210T010955Z_activity_tightb_xc7a35tcpg236-2/net_activity.csv` 61ed69520a7c7d27
- `vivado/local_run/runs/20261210T010955Z_activity_tightb_xc7a35tcpg236-2/periods.csv` 21837d5cd82e1bbf
- `vivado/local_run/runs/20261210T032121Z_activity_tightb_xc7a35tcpg236-3/arcs.csv` edf5251a2ca75be7
- `vivado/local_run/runs/20261210T032121Z_activity_tightb_xc7a35tcpg236-3/design_paths.csv` 5e9e98d89b9a7690
- `vivado/local_run/runs/20261210T032121Z_activity_tightb_xc7a35tcpg236-3/net_activity.csv` 95420342e8de7d89
- `vivado/local_run/runs/20261210T032121Z_activity_tightb_xc7a35tcpg236-3/periods.csv` 3d19564ba32fff6d
- `vivado/local_run/runs/20261210T054242Z_activity_tightb_xc7a100tcsg324-1/arcs.csv` a4a50b719d5132e5
- `vivado/local_run/runs/20261210T054242Z_activity_tightb_xc7a100tcsg324-1/design_paths.csv` a24e06569f0205f9
- `vivado/local_run/runs/20261210T054242Z_activity_tightb_xc7a100tcsg324-1/net_activity.csv` edc117cbfb02ff6e
- `vivado/local_run/runs/20261210T054242Z_activity_tightb_xc7a100tcsg324-1/periods.csv` 9f7d9e7dac9ecaff
- `vivado/local_run/runs/20261210T074801Z_activity_tightb_xc7k70tfbg484-1/arcs.csv` 3bca136437cb6bc6
- `vivado/local_run/runs/20261210T074801Z_activity_tightb_xc7k70tfbg484-1/design_paths.csv` cf125567f1f8da52
- `vivado/local_run/runs/20261210T074801Z_activity_tightb_xc7k70tfbg484-1/net_activity.csv` a135184ceba81d74
- `vivado/local_run/runs/20261210T074801Z_activity_tightb_xc7k70tfbg484-1/periods.csv` e2a3f3b2724bb28a
- `vivado/local_run/runs/20261210T100718Z_activity_tightb_xczu3eg-sbva484-2-e/arcs.csv` 7191c2c69a81e03b
- `vivado/local_run/runs/20261210T100718Z_activity_tightb_xczu3eg-sbva484-2-e/design_paths.csv` 8a121e5c909211e6
- `vivado/local_run/runs/20261210T100718Z_activity_tightb_xczu3eg-sbva484-2-e/net_activity.csv` ae4aa1c7c8c457b9
- `vivado/local_run/runs/20261210T100718Z_activity_tightb_xczu3eg-sbva484-2-e/periods.csv` f7600c03fa0b34b8
- `vivado/local_run/runs/20261210T141329Z_activity_tightb_xczu7ev-ffvc1156-2-e/arcs.csv` 0b32944e95630d75
- `vivado/local_run/runs/20261210T141329Z_activity_tightb_xczu7ev-ffvc1156-2-e/design_paths.csv` da9e9fdcea96cde2
- `vivado/local_run/runs/20261210T141329Z_activity_tightb_xczu7ev-ffvc1156-2-e/net_activity.csv` 32fbc21366477c32
- `vivado/local_run/runs/20261210T141329Z_activity_tightb_xczu7ev-ffvc1156-2-e/periods.csv` a75ca71187e1c64b
- `vivado/local_run/runs/20261210T184629Z_activity_tightb_xcku3p-ffva676-1-e/arcs.csv` 38c0bfd972633ad1
- `vivado/local_run/runs/20261210T184629Z_activity_tightb_xcku3p-ffva676-1-e/design_paths.csv` c40ac604f87f365a
- `vivado/local_run/runs/20261210T184629Z_activity_tightb_xcku3p-ffva676-1-e/net_activity.csv` 6d9ca75d440bb5dd
- `vivado/local_run/runs/20261210T184629Z_activity_tightb_xcku3p-ffva676-1-e/periods.csv` 0e20b7139cca9b2c
- `vivado/local_run/runs/20261210T232155Z_activity_tightb_xcau10p-sbvb484-1-e/arcs.csv` 0774a019e69122ee
- `vivado/local_run/runs/20261210T232155Z_activity_tightb_xcau10p-sbvb484-1-e/design_paths.csv` 41f57ca2ede3bc7d
- `vivado/local_run/runs/20261210T232155Z_activity_tightb_xcau10p-sbvb484-1-e/net_activity.csv` f14e49d9bff42013
- `vivado/local_run/runs/20261210T232155Z_activity_tightb_xcau10p-sbvb484-1-e/periods.csv` 76567d7c52ed1469

Outputs: listed with SHA-256 in `study.json`.
