# Run 1 (Vivado 2025.2.1, xc7a35tcpg236-1, 2026-10-15) — superseded

Kept for the record. Do not use `SUMMARY_local.md` of this run.

What went wrong (all fixed in script version 2):

1. **Fixed placements were not applied.** The hard-coded sites (SLICE_X20Y50…) do not
   exist on xc7a35t (`run_info.txt`: "missing site"), so `column`, `one_per_slice` and
   most of `spread` fell back to free placement. The rows of these modes in
   `ro_chain_paths.csv` are identical to `free`. Version 2 picks sites from the device.
2. **The synthetic random-logic mesh was degenerate.** 64 of 129 exported paths started at
   the same register, the design missed a 5 ns clock by 7.8 ns, and random connectivity has
   no locality, so its route share (0.865) is not representative of real designs. Version 2
   uses three open-source designs (picorv32, AES, SHA-256) at their own timing limit.
3. **Cell classification.** LUT1 and FDRE were counted as OTHER (`n_lut = 0`) because the
   script assumed PRIMITIVE_GROUP values that Vivado does not use. Version 2 classifies by
   REF_NAME.

What it did confirm:

- The `Data Path Delay` parser reads Vivado 2025.2.1 output correctly (`report_example.txt`).
- LUT1 propagation delay at the slow corner, speed grade −1: 0.124 ns per stage.
- With free placement under a relaxed 20 ns clock, the nets between chain LUTs were
  0.158–0.807 ns (mean 0.518 ns over n[1]..n[7]); the placer scattered the LUTs over three
  slices. A Vivado-net share of about 0.8 for such a chain, but placement was not controlled.
- Vivado inserts an extra LUT1 (`launch_ff_inst`) after the launch flip-flop to honour
  DONT_TOUCH on the net; it is constant in N and excluded by the version-2 parser.
