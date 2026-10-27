# S20: Falling-edge, half-cycle and gated-clock paths (Krishnan 2010)

| | |
|---|---|
| Study | S20 |
| Status | complete |
| Started (UTC) | 2026-10-27T10:56:58+00:00 |
| Finished (UTC) | 2026-10-27T10:57:00+00:00 |
| Implemented by | claude-opus-5-5 (configured session model; Claude Code, Anthropic) |
| Code commit | `53fdd42900` |
| Command | `s20_clock_edges.py <runs> <registry> <plan>` |
| Python / numpy | 3.13.16 / 2.5.3 |

**Question.** Do the designs contain half-cycle (falling-edge) or gated-clock paths, for which Krishnan et al. 2010 report a larger ageing multiplier than for the full-cycle paths assumed by the margin?

## Method
(a) RTL scan of every design in vivado/local_run/designs (comments removed): clock edges in sensitivity lists
and VHDL edge functions, clock buffers with enable and clock multiplexers, and every negedge signal.
(b) Timing scan of every distinct implementation of the activity studies: start/end cells of the reported paths
(report_timing header: rising/falling edge-triggered) and the requirement of each of up to 2000 endpoints
(design_paths.csv) against the clock period (a half-cycle path has requirement = period / 2).

## Results
RTL (rtl_scan.csv):

| design | posedge clk | rising_edge() | negedge clk | falling_edge() | clock buffer en/mux | negedge any | negedge signals |
|---|---|---|---|---|---|---|---|
| aes | 5 | 0 | 0 | 0 | 0 | 5 | reset_n |
| biriscv | 65 | 0 | 0 | 0 | 0 | 0 |  |
| blake2s | 3 | 0 | 0 | 0 | 0 | 0 |  |
| chacha | 2 | 0 | 0 | 0 | 0 | 0 |  |
| fpu_add | 1 | 0 | 0 | 0 | 0 | 0 |  |
| neorv32 | 0 | 212 | 0 | 0 | 0 | 0 |  |
| picorv32 | 25 | 0 | 0 | 0 | 0 | 0 |  |
| serv | 30 | 0 | 0 | 0 | 0 | 0 |  |
| sha256 | 3 | 0 | 0 | 0 | 0 | 3 | reset_n |
| sha512 | 3 | 0 | 0 | 0 | 0 | 3 | reset_n |
| xgmii_tx | 1 | 0 | 0 | 0 | 0 | 0 |  |

Timing (timing_scan.csv):

| run | design | part | period ns | endpoints | requirement != period | groups | cells rising | cells falling | clocks |
|---|---|---|---|---|---|---|---|---|---|
| activity | aes | xc7a35tcpg236-1 | 9.896 | 2000 | 0 | clk | 200 | 0 | clk |
| activity | picorv32 | xc7a35tcpg236-1 | 6.692 | 1587 | 0 | clk | 200 | 0 | clk |
| activity | sha256 | xc7a35tcpg236-1 | 12.127 | 2000 | 0 | clk | 200 | 0 | clk |
| act_zu3eg | aes | xczu3eg-sbva484-1-i | 6.495 | 2000 | 0 | clk | 200 | 0 | clk |
| act_zu3eg | picorv32 | xczu3eg-sbva484-1-i | 3.099 | 1542 | 0 | clk | 200 | 0 | clk |
| act_zu3eg | sha256 | xczu3eg-sbva484-1-i | 6.242 | 2000 | 0 | clk | 200 | 0 | clk |
| act6_a35t | blake2s | xc7a35tcpg236-1 | 16.282 | 2000 | 0 | clk | 200 | 0 | clk |
| act6_a35t | chacha | xc7a35tcpg236-1 | 13.605 | 2000 | 0 | clk | 200 | 0 | clk |
| act6_a35t | sha512 | xc7a35tcpg236-1 | 13.221 | 2000 | 0 | clk | 200 | 0 | clk |
| act6_zu3eg | blake2s | xczu3eg-sbva484-1-i | 8.04 | 2000 | 0 | clk | 200 | 0 | clk |
| act6_zu3eg | chacha | xczu3eg-sbva484-1-i | 6.805 | 2000 | 0 | clk | 200 | 0 | clk |
| act6_zu3eg | sha512 | xczu3eg-sbva484-1-i | 7.343 | 2000 | 0 | clk | 200 | 0 | clk |
| clock_a35t | aes | xc7a35tcpg236-1 | 9.775 | 2000 | 0 | clk | 200 | 0 | clk |
| clock_a35t | picorv32 | xc7a35tcpg236-1 | 6.809 | 1587 | 0 | clk | 200 | 0 | clk |
| clock_a35t | sha256 | xc7a35tcpg236-1 | 12.067 | 2000 | 0 | clk | 200 | 0 | clk |
| clock_zu3eg | aes | xczu3eg-sbva484-1-i | 6.516 | 2000 | 0 | clk | 200 | 0 | clk |
| clock_zu3eg | picorv32 | xczu3eg-sbva484-1-i | 3.007 | 1542 | 0 | clk | 200 | 0 | clk |
| clock_zu3eg | sha256 | xczu3eg-sbva484-1-i | 6.272 | 2000 | 0 | clk | 200 | 0 | clk |

## Findings
1. RTL: 0 falling-clock-edge constructs and 0 clock buffers with enable or clock multiplexers in
   all designs; the negedge signals are resets only (rtl_scan.csv, last column).
2. Timing: 0 falling-edge-triggered cells in the reported paths and 0 of the listed endpoints with a
   requirement different from the clock period, over 18 distinct implementations.
3. No half-cycle or gated-clock path was found: the full-cycle, rising-edge assumption of the margin holds for the studied designs, and the Krishnan 2010 multiplier does not apply to them. Designs with clock gating or DDR paths are outside the scope of the margin.

## Limitations
- The RTL scan is lexical; clock gating built from logic (a LUT in the clock net) would only show in the
  netlist. In the routed designs the clock path is not reported out of context (S10), so the timing scan
  cannot see it either; S21 (in-context clock tree) closes this.

## Provenance

Sources:

- Krishnan et al., IEDM 2010 (paper 4.3), Secs. I (clock gating) and II (half-cycle paths), Figs. 5-8

Inputs (SHA-256):

- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/runs/PLAN_20261025T081610Z.md` ced5c93255450d8d
- `/mnt/user-data/uploads/Critical_path_Lifetime/vivado/local_run/study_registry.csv` b90c6258159adb72
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261017T125327Z_activity/design_paths.csv` bee34d8b9750636a
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261017T125327Z_activity/reports/des_aes_Slow.txt` 8cbc33ed9ba47abf
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261017T125327Z_activity/reports/des_picorv32_Slow.txt` 12a071c3a0e3a04c
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261017T125327Z_activity/reports/des_sha256_Slow.txt` 66c00e9b3582b268
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261020T015618Z_activity_act_zu3eg/design_paths.csv` 080f1ddf759aecee
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261020T015618Z_activity_act_zu3eg/reports/des_aes_Slow.txt` d0b23a4c221d0497
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261020T015618Z_activity_act_zu3eg/reports/des_picorv32_Slow.txt` c18f387fe692cada
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261020T015618Z_activity_act_zu3eg/reports/des_sha256_Slow.txt` 04453722473a26e0
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T095925Z_activity_act6_a35t/design_paths.csv` d046a7b92fd190af
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T095925Z_activity_act6_a35t/reports/des_blake2s.constant_Slow.txt` 281eace8526432c0
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T095925Z_activity_act6_a35t/reports/des_chacha.constant_Slow.txt` 1429762c2b39e7eb
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T095925Z_activity_act6_a35t/reports/des_sha512.constant_Slow.txt` 04d4b6825fc0a20f
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T105903Z_activity_act6_zu3eg/design_paths.csv` 48f2e257bb3c7259
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_blake2s.constant_Slow.txt` 543fa59654d43b53
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_chacha.constant_Slow.txt` dfd0b607b29f1901
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T105903Z_activity_act6_zu3eg/reports/des_sha512.constant_Slow.txt` 218f531deaa0ffac
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T225130Z_activity_clock_a35t/design_paths.csv` 04288ed8d285eea4
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T225130Z_activity_clock_a35t/reports/des_aes.random_Slow.txt` 07dbf5bfdd191f4b
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T225130Z_activity_clock_a35t/reports/des_picorv32.random_Slow.txt` 67c300057a123921
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T225130Z_activity_clock_a35t/reports/des_sha256.random_Slow.txt` 2e33b8765239a16d
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T232843Z_activity_clock_zu3eg/design_paths.csv` ced360a2ecdca353
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T232843Z_activity_clock_zu3eg/reports/des_aes.random_Slow.txt` 35139f5eba7614da
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T232843Z_activity_clock_zu3eg/reports/des_picorv32.random_Slow.txt` 30c45c461e6c9a34
- `/tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad/s15/runs/20261025T232843Z_activity_clock_zu3eg/reports/des_sha256.random_Slow.txt` 7b0f3fcdb9c8e1fb
- `scripts/s20_clock_edges.py` aa3d66b977aa5db0
- `sources/krishnan2010_iedm_product-drift-nbti.pdf` 7e50c8e03d2ce93f
- `vivado/local_run/designs/aes/aes.v` bc52be90d3d1da1a
- `vivado/local_run/designs/aes/aes_core.v` 06259118659263d2
- `vivado/local_run/designs/aes/aes_decipher_block.v` ab2bcfd2b665b0a4
- `vivado/local_run/designs/aes/aes_encipher_block.v` 333d985833e52e10
- `vivado/local_run/designs/aes/aes_inv_sbox.v` 2e64290bf1083000
- `vivado/local_run/designs/aes/aes_key_mem.v` d5fbd6124f7b4ac2
- `vivado/local_run/designs/aes/aes_sbox.v` 60e7939de3a53917
- `vivado/local_run/designs/biriscv/biriscv_alu.v` e8628af2c5c5bc70
- `vivado/local_run/designs/biriscv/biriscv_csr.v` 02a5eb4a1274493b
- `vivado/local_run/designs/biriscv/biriscv_csr_regfile.v` 9da3fe973e208a5b
- `vivado/local_run/designs/biriscv/biriscv_decode.v` 77ee30273be3456f
- `vivado/local_run/designs/biriscv/biriscv_decoder.v` 47805ee880fdba67
- `vivado/local_run/designs/biriscv/biriscv_defs.v` dcfb61c19a3d12cd
- `vivado/local_run/designs/biriscv/biriscv_divider.v` 5e73c61ce2aa6e82
- `vivado/local_run/designs/biriscv/biriscv_exec.v` 93b11cc356986baa
- `vivado/local_run/designs/biriscv/biriscv_fetch.v` bfe0afa48a744da2
- `vivado/local_run/designs/biriscv/biriscv_frontend.v` e3524075ae1feb3d
- `vivado/local_run/designs/biriscv/biriscv_issue.v` 3ba90dc520a538e6
- `vivado/local_run/designs/biriscv/biriscv_lsu.v` 3c579674a0851335
- `vivado/local_run/designs/biriscv/biriscv_mmu.v` d6de4ba3ee65db0d
- `vivado/local_run/designs/biriscv/biriscv_multiplier.v` defc1feea8adf240
- `vivado/local_run/designs/biriscv/biriscv_npc.v` f6c9e984d80d1ef4
- `vivado/local_run/designs/biriscv/biriscv_pipe_ctrl.v` 6524fa1ff08abe2f
- `vivado/local_run/designs/biriscv/biriscv_regfile.v` 61cd309835ace8ed
- `vivado/local_run/designs/biriscv/biriscv_xilinx_2r1w.v` 0dc41745138d3b17
- `vivado/local_run/designs/biriscv/riscv_core.v` 139de10a842d7572
- `vivado/local_run/designs/blake2s/blake2s.v` e5fb06d1acda386c
- `vivado/local_run/designs/blake2s/blake2s_G.v` 99b187924e844132
- `vivado/local_run/designs/blake2s/blake2s_core.v` 04c766292dca8722
- `vivado/local_run/designs/blake2s/blake2s_m_select.v` d1b7ef2678b8862b
- `vivado/local_run/designs/chacha/chacha.v` bfe1c8fff8161093
- `vivado/local_run/designs/chacha/chacha_core.v` 498bde1d1e83793e
- `vivado/local_run/designs/chacha/chacha_qr.v` d6bef8c91bba0f11
- `vivado/local_run/designs/fpu_add/double_adder.v` fab4f4ccd43c8d45
- `vivado/local_run/designs/neorv32/neorv32_bootrom.vhd` 864ed544828aefc7
- `vivado/local_run/designs/neorv32/neorv32_bootrom_image.vhd` 1c6850bcb7d68790
- `vivado/local_run/designs/neorv32/neorv32_bus.vhd` 69fceec4e7ec45fe
- `vivado/local_run/designs/neorv32/neorv32_cache.vhd` 5cdb13ace513ee32
- `vivado/local_run/designs/neorv32/neorv32_cache_ram.vhd` aac96e3dbd1e30c9
- `vivado/local_run/designs/neorv32/neorv32_cfs.vhd` 7ce358ebe80f0580
- `vivado/local_run/designs/neorv32/neorv32_clint.vhd` 53bb874e9a299c6b
- `vivado/local_run/designs/neorv32/neorv32_core_complex.vhd` 06e03138c93859e4
- `vivado/local_run/designs/neorv32/neorv32_cpu.vhd` 77e44b422b07b6d8
- `vivado/local_run/designs/neorv32/neorv32_cpu_alu.vhd` e1cbe0044f470c78
- `vivado/local_run/designs/neorv32/neorv32_cpu_alu_bitmanip.vhd` 02f59104a768a631
- `vivado/local_run/designs/neorv32/neorv32_cpu_alu_cfu.vhd` 83d442fce2e8f4ba
- `vivado/local_run/designs/neorv32/neorv32_cpu_alu_cond.vhd` 47874dce2f222a3d
- `vivado/local_run/designs/neorv32/neorv32_cpu_alu_crypto.vhd` 4e3989e94ec1669c
- `vivado/local_run/designs/neorv32/neorv32_cpu_alu_fpu.vhd` 632d93286e9714e6
- `vivado/local_run/designs/neorv32/neorv32_cpu_alu_muldiv.vhd` fedd9a1f750b1f7c
- `vivado/local_run/designs/neorv32/neorv32_cpu_alu_shifter.vhd` 94213127a23b31e3
- `vivado/local_run/designs/neorv32/neorv32_cpu_control.vhd` d476c4b577c65239
- `vivado/local_run/designs/neorv32/neorv32_cpu_counters.vhd` fbb85384911d6f29
- `vivado/local_run/designs/neorv32/neorv32_cpu_decompressor.vhd` f30761a981cab7ba
- `vivado/local_run/designs/neorv32/neorv32_cpu_frontend.vhd` 5a6e1681ad160980
- `vivado/local_run/designs/neorv32/neorv32_cpu_hwtrig.vhd` ddec6f31be354f10
- `vivado/local_run/designs/neorv32/neorv32_cpu_lsu.vhd` 5db91374038ab7c6
- `vivado/local_run/designs/neorv32/neorv32_cpu_pmp.vhd` aa812d40a8f0fc35
- `vivado/local_run/designs/neorv32/neorv32_cpu_regfile.vhd` 3ab615409ca5f0ed
- `vivado/local_run/designs/neorv32/neorv32_cpu_trace.vhd` 4bb86223d40efe74
- `vivado/local_run/designs/neorv32/neorv32_debug_auth.vhd` ec1c1ccb0291bd8c
- `vivado/local_run/designs/neorv32/neorv32_debug_dm.vhd` 2697c7afbefbaedd
- `vivado/local_run/designs/neorv32/neorv32_debug_dtm.vhd` f54e288a38bcca94
- `vivado/local_run/designs/neorv32/neorv32_dma.vhd` 5506c745f5389c03
- `vivado/local_run/designs/neorv32/neorv32_dmem.vhd` 49e84193e9ab5ef5
- `vivado/local_run/designs/neorv32/neorv32_gpio.vhd` 0f512d1a6f500941
- `vivado/local_run/designs/neorv32/neorv32_gptmr.vhd` 31f55164095b2eeb
- `vivado/local_run/designs/neorv32/neorv32_imem.vhd` d33c1fbb56cf7b65
- `vivado/local_run/designs/neorv32/neorv32_imem_image.vhd` f92f9fe72e3013c7
- `vivado/local_run/designs/neorv32/neorv32_neoled.vhd` dfc677d52a8b6299
- `vivado/local_run/designs/neorv32/neorv32_onewire.vhd` d223d9ce91dafa27
- `vivado/local_run/designs/neorv32/neorv32_package.vhd` 5a6df3c49885e1c2
- `vivado/local_run/designs/neorv32/neorv32_prim.vhd` 2aa574538aaecbd9
- `vivado/local_run/designs/neorv32/neorv32_pwm.vhd` d690ac292df24b88
- `vivado/local_run/designs/neorv32/neorv32_sdi.vhd` 8fbbefafff21c01d
- `vivado/local_run/designs/neorv32/neorv32_slink.vhd` 25f99d8db8c30379
- `vivado/local_run/designs/neorv32/neorv32_smc.vhd` 1093f8d84105d3ad
- `vivado/local_run/designs/neorv32/neorv32_spi.vhd` 63ceeeb3f3646ce2
- `vivado/local_run/designs/neorv32/neorv32_sys.vhd` ab7004fbea1e9d0d
- `vivado/local_run/designs/neorv32/neorv32_sysinfo.vhd` 14cf6773ad740d93
- `vivado/local_run/designs/neorv32/neorv32_top.vhd` c75d636654484834
- `vivado/local_run/designs/neorv32/neorv32_tracebuf.vhd` 245077adbb86bd73
- `vivado/local_run/designs/neorv32/neorv32_trng.vhd` 780a99ca1019b331
- `vivado/local_run/designs/neorv32/neorv32_twd.vhd` b3d97be645fa6192
- `vivado/local_run/designs/neorv32/neorv32_twi.vhd` fbc9b213fb12fd9b
- `vivado/local_run/designs/neorv32/neorv32_uart.vhd` 79cd32d5e27f625f
- `vivado/local_run/designs/neorv32/neorv32_wdt.vhd` 5801b5a1def2eea5
- `vivado/local_run/designs/neorv32/neorv32_xbus.vhd` be9eaff80de1a646
- `vivado/local_run/designs/picorv32/picorv32.v` 0836050971b3c6cd
- `vivado/local_run/designs/serv/serv_aligner.v` adeff8f442db6c93
- `vivado/local_run/designs/serv/serv_alu.v` 2e0c31b5b992618e
- `vivado/local_run/designs/serv/serv_bufreg.v` 76404174ec92c6cf
- `vivado/local_run/designs/serv/serv_bufreg2.v` 6586c95a64a064ff
- `vivado/local_run/designs/serv/serv_compdec.v` b1799ad9c5f10756
- `vivado/local_run/designs/serv/serv_csr.v` 2dd7167ed44817d9
- `vivado/local_run/designs/serv/serv_ctrl.v` eb198ba7594f918d
- `vivado/local_run/designs/serv/serv_debug.v` 815a6b0da1a49d41
- `vivado/local_run/designs/serv/serv_decode.v` eac5b2097ebd1f45
- `vivado/local_run/designs/serv/serv_immdec.v` 80ec5a265194eb40
- `vivado/local_run/designs/serv/serv_mem_if.v` a4fbd74579447710
- `vivado/local_run/designs/serv/serv_rf_if.v` 63fd0d2ec2f89201
- `vivado/local_run/designs/serv/serv_rf_ram.v` 779ad3243dfa648f
- `vivado/local_run/designs/serv/serv_rf_ram_if.v` abb39b6bdf4d335b
- `vivado/local_run/designs/serv/serv_rf_top.v` 89faedf7530c3430
- `vivado/local_run/designs/serv/serv_state.v` f7f981a28ed92243
- `vivado/local_run/designs/serv/serv_synth_wrapper.v` ca429e8f6867acb1
- `vivado/local_run/designs/serv/serv_top.v` c35b88bed5732309
- `vivado/local_run/designs/sha256/sha256.v` 091d2338614c2f14
- `vivado/local_run/designs/sha256/sha256_core.v` 81ea4b865b09ab42
- `vivado/local_run/designs/sha256/sha256_k_constants.v` 78a9600a6968eb0d
- `vivado/local_run/designs/sha256/sha256_w_mem.v` 0b4de636364625e3
- `vivado/local_run/designs/sha512/sha512.v` 175837285a5eb7f8
- `vivado/local_run/designs/sha512/sha512_core.v` 4f01ed075906c1ea
- `vivado/local_run/designs/sha512/sha512_h_constants.v` 6ab74a4fb77354a6
- `vivado/local_run/designs/sha512/sha512_k_constants.v` b87e10a1065135f9
- `vivado/local_run/designs/sha512/sha512_w_mem.v` 51aca3c6157670bf
- `vivado/local_run/designs/xgmii_tx/axis_xgmii_tx_64.v` e65559d1aad43507
- `vivado/local_run/designs/xgmii_tx/lfsr.v` 5502c8203b0dfc72

Outputs: listed with SHA-256 in `study.json`.
