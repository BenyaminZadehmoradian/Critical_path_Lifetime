# Power, junction temperature and vectorless activity (20261025T211312Z_activity_power_a35t)

## S8 Power and junction temperature (Vivado, default board / heat sink)

| design | mode | ambient | total W | dynamic W | Tj | Tj - ambient | g(Tj)/g(100 degC) |
|---|---|---|---|---|---|---|---|
| aes.random | vectorless | 25 | 0.083 | 0.014 | 25.4 | 0.4 | 0.502 |
| aes.random | vectorless | 50 | 0.101 | 0.014 | 50.5 | 0.5 | 0.656 |
| aes.random | vectorless | 85 | 0.191 | 0.014 | 86.0 | 1.0 | 0.898 |
| aes.random | saif | 25 | 0.097 | 0.029 | 25.5 | 0.5 | 0.503 |
| aes.random | saif | 50 | 0.116 | 0.029 | 50.6 | 0.6 | 0.656 |
| aes.random | saif | 85 | 0.206 | 0.029 | 86.0 | 1.0 | 0.898 |
| picorv32.random | vectorless | 25 | 0.086 | 0.017 | 25.4 | 0.4 | 0.502 |
| picorv32.random | vectorless | 50 | 0.104 | 0.017 | 50.5 | 0.5 | 0.656 |
| picorv32.random | vectorless | 85 | 0.194 | 0.017 | 86.0 | 1.0 | 0.898 |
| picorv32.random | saif | 25 | 0.089 | 0.020 | 25.4 | 0.4 | 0.502 |
| picorv32.random | saif | 50 | 0.108 | 0.020 | 50.5 | 0.5 | 0.656 |
| picorv32.random | saif | 85 | 0.197 | 0.020 | 86.0 | 1.0 | 0.898 |
| sha256.random | vectorless | 25 | 0.078 | 0.010 | 25.4 | 0.4 | 0.502 |
| sha256.random | vectorless | 50 | 0.097 | 0.010 | 50.5 | 0.5 | 0.656 |
| sha256.random | vectorless | 85 | 0.186 | 0.010 | 85.9 | 0.9 | 0.897 |
| sha256.random | saif | 25 | 0.091 | 0.023 | 25.5 | 0.5 | 0.503 |
| sha256.random | saif | 50 | 0.110 | 0.023 | 50.6 | 0.6 | 0.656 |
| sha256.random | saif | 85 | 0.200 | 0.023 | 86.0 | 1.0 | 0.898 |

## S7 Static probability of the path nets: Vivado (vectorless / from the SAIF) vs the SAIF parse

| design | mode | nets matched | median abs difference | quasi-static share, Vivado | quasi-static share, SAIF |
|---|---|---|---|---|---|
| aes.random | vectorless | 0 | - | - | - |
| aes.random | saif | 0 | - | - | - |
| picorv32.random | vectorless | 0 | - | - | - |
| picorv32.random | saif | 0 | - | - | - |
| sha256.random | vectorless | 0 | - | - | - |
| sha256.random | saif | 0 | - | - | - |
