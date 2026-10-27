# Power, junction temperature and vectorless activity (20261025T212007Z_activity_power_zu3eg)

## S8 Power and junction temperature (Vivado, default board / heat sink)

| design | mode | ambient | total W | dynamic W | Tj | Tj - ambient | g(Tj)/g(100 degC) |
|---|---|---|---|---|---|---|---|
| aes.random | vectorless | 25 | 0.231 | 0.010 | 25.6 | 0.6 | 0.119 |
| aes.random | vectorless | 50 | 0.297 | 0.010 | 50.8 | 0.8 | 0.273 |
| aes.random | vectorless | 85 | 0.585 | 0.010 | 86.6 | 1.6 | 0.727 |
| aes.random | saif | 25 | 0.254 | 0.034 | 25.7 | 0.7 | 0.119 |
| aes.random | saif | 50 | 0.320 | 0.034 | 50.9 | 0.9 | 0.274 |
| aes.random | saif | 85 | 0.609 | 0.034 | 86.7 | 1.7 | 0.729 |
| picorv32.random | vectorless | 25 | 0.240 | 0.019 | 25.7 | 0.7 | 0.119 |
| picorv32.random | vectorless | 50 | 0.305 | 0.019 | 50.8 | 0.8 | 0.273 |
| picorv32.random | vectorless | 85 | 0.593 | 0.019 | 86.6 | 1.6 | 0.727 |
| picorv32.random | saif | 25 | 0.244 | 0.023 | 25.7 | 0.7 | 0.119 |
| picorv32.random | saif | 50 | 0.310 | 0.023 | 50.8 | 0.8 | 0.273 |
| picorv32.random | saif | 85 | 0.598 | 0.023 | 86.6 | 1.6 | 0.727 |
| sha256.random | vectorless | 25 | 0.228 | 0.008 | 25.6 | 0.6 | 0.119 |
| sha256.random | vectorless | 50 | 0.294 | 0.008 | 50.8 | 0.8 | 0.273 |
| sha256.random | vectorless | 85 | 0.582 | 0.008 | 86.6 | 1.6 | 0.727 |
| sha256.random | saif | 25 | 0.252 | 0.031 | 25.7 | 0.7 | 0.119 |
| sha256.random | saif | 50 | 0.318 | 0.031 | 50.9 | 0.9 | 0.274 |
| sha256.random | saif | 85 | 0.606 | 0.031 | 86.7 | 1.7 | 0.729 |

## S7 Static probability of the path nets: Vivado (vectorless / from the SAIF) vs the SAIF parse

| design | mode | nets matched | median abs difference | quasi-static share, Vivado | quasi-static share, SAIF |
|---|---|---|---|---|---|
| aes.random | vectorless | 0 | - | - | - |
| aes.random | saif | 0 | - | - | - |
| picorv32.random | vectorless | 0 | - | - | - |
| picorv32.random | saif | 0 | - | - | - |
| sha256.random | vectorless | 0 | - | - | - |
| sha256.random | saif | 0 | - | - | - |
