# S40 findings (2026-12-24, claude-opus-5-6)

Question (plan item V11): is Tj = 100 degC still right when the design heats itself at its shortest period? Source: Vivado report_power,
eight designs per part, default board and airflow, ambient 25, 50 and 85 degC.

1. Tj above ambient at 85 degC ambient: 0.9-1.3 degC (28 nm) and 1.6-2.1 degC (16 nm). Largest: xgmii_tx, 0.26 W and 0.77 W in total.
2. Sensitivity of the 20-year drift at 100 degC: 0.74 % per degC (28 nm) and 2.31 % per degC (16 nm), relative.
3. If 100 degC were the ambient and not the junction temperature, the drift would be 1.0 % and 4.9 % larger (relative).
   Example: a 28 nm margin of 4.8 % would become 4.85 %. The assumed Tj is a junction temperature, so nothing is added to the margins.
4. At Tj 85 degC the drift is 10.9 % (28 nm) and 30.1 % (16 nm) smaller than at 100 degC.
5. Vectorless dynamic power differs from that with simulated activity by a factor of 0.23 to 23. It is no substitute for a simulation.

Limits: designs that use a small part of the device; a full device dissipates more. report_power is a model, not a measurement, and gives one
Tj for the whole die. Largest ambient reported: 85 degC.
