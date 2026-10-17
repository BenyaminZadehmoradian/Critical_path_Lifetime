# Literature check, October 2026 (17 papers read in full)

Sources: backward chase of the Coutet, Sobas and Naouss thesis bibliographies; OpenAlex
citation graph around 18 of our references (376 candidates, 106 relevant); topic searches.
PDFs supplied by the user are in `~/Critical_path_Lifetime/sources/` on the user's machine
(not committed: copyright). Numbers below carry the page/table of the source.

## 1. Effect on the novelty claim (paper, "Gap addressed here")

| Paper | What it already does | What it does not do |
|---|---|---|
| Ebrahimi & Navabi, IEEE TCAD 39(10) 2020, 10.1109/TCAD.2019.2953174 | **Closest prior work.** BTI (Eq. 5) and HCI (Eq. 6) models fitted to Artix-7 28 nm RO measurements (5 chips, 310-350 K, duty 10-90 %, Table I p.2981), applied per node to post-route PlanAhead/ISE timing paths with HotSpot temperature and XPA activity; 6-month on-chip validation (Table V p.2987). | No slack-to-lifetime, no voltage dependence, no validity ranges; one factor applied to logic and routing alike (implicitly kappa = 1, rho = 1); E_A value not printed. |
| Aguirre-Morales, Marc, Bensoussan, Durier, MR 88-90 (2018) 1130, 10.1016/j.microrel.2018.07.151 | Measured Naouss 65 nm per-LUT NBTI+HCI model applied to Cyclone IV circuits (Quartus SDO back-annotation, ModelSim); failure = slowest LUT chain exceeds the clock period; closed-form T_fail (Eqs. 3-8). Same aggregation as our R8/R9. | Coefficients from another family at one accelerated condition (1.8 V); routing not aged; no STA slack; no V/T law. |
| Aguirre-Morales & Marc, MR 117 (2021) 113964, 10.1016/j.microrel.2020.113964 | Same flow plus process dispersion and a failure-time distribution (Eqs. 16-21). Voltage dependence listed as future work (p.6). | As above. |
| Ghavami et al., MAPLE, FPL 2021, 10.1109/FPL53798.2021.00070 | Ageing-aware STA of whole designs in VTR/Tatum with DNN block models (22 nm PTM, HSPICE MOSRA). | No measured model, no commercial tool, no lifetime at slack 0. |
| Karapetyan & Schlichtmann, VLSI-DAT 2015 | ASIC analogue: aged delays annotated into PrimeTime. | ASIC; model calibration not stated. |
| Mottaghi et al., IEEE TR 69(2) 2020, 10.1109/TR.2019.2897591 | Closed-form aged delay of a synthetic 15-element path (45 nm simulated). | No real design, no tool, no measured model. |

Rewording required: prior work has applied measured FPGA ageing models to FPGA timing
(Ebrahimi 2020: same device family, post-route paths; Aguirre-Morales 2018/2021: failure time
of FPGA circuits). What remains ours: same-technology **V- and T-resolved** model to **slack
and lifetime** with the exact drift-to-delay mapping; the bounded RO-to-path factor
K = kappa * rho (prior work sets it to 1 implicitly); validity ranges and parameter trail;
the Vivado pin-delay booking measurement; the required-margin framing.

## 2. Inputs

**kappa (edge factor)**
- Babaei, Powell, Koch, TCHES 2026(3) 1256: XCZU9EG/XCVU9P (16 nm), falling degrades
  1.14-2.6x rising (Figs. 11, 14, 17; Table 5 p.1274; Table 6 p.1278) -> kappa ~1.07-1.43 if fresh
  edges are equal (derived). First measured edge asymmetry on UltraScale+.
- Naouss, Alghoul, Saadi, Marc, MR 186 (2026) 116314 (65 nm, 1.8 V): at duty 0 or 1 one edge
  *improves* while the other degrades (Fig. 20) -> worst/mean 2.8-3.8 (derived from Eq. 14 /
  Table 3). The kappa <= 2 envelope assumes both edges degrade; must be stated or widened.
- Yabuuchi & Kobayashi, IPSJ TSLDM 5 (2012) 143, Table 2 (65 nm NBTI-only simulation):
  routing worst/mean 1.4-1.74 (TT/FF/SF), 2.7-2.8 (SS/FS).
- Amouri, Kiamehr, Tahoori FPT 2012; Kiamehr et al. FPT 2011 (PTM): one edge can speed up
  while the other slows; STA-style max(rise, fall) used.

**r (routing vs LUT relative degradation)**
- No measured value for 28 nm in any of the 17 papers.
- Cook & Goeders, FPL 2024 (XC7S50, 7-series 28 nm, >170 degC self-heated, 1.1 V, 168 h):
  qualitatively "LUTs cause more aging than routing" (Table I p.181); LUT ageing PBTI-dominated,
  no measurable LUT NBTI (pp.182-183).
- Babaei 2026 (16 nm): routing ps degradation ~1.06-1.10x LUT pass-through (Table 5),
  opposite to Sobas; weak (below 0.744 ps resolution, HCI-heavy stress).
- Simulations (Yabuuchi 2010: r ~ 0; Amouri 2012 + Kiamehr 2011: 0.2-1.4) are mutually
  inconsistent -> r must come from measurement; keep Sobas/Stott range, note the 16 nm
  counter-indication. Note: r -> 1 drives rho -> 1, so the envelope extremes depend on low r.

**Recovery**
- Cook et al., TRETS 15(4) 2022 Art. 41 (XC7A35T, >=177.7 degC lower bound, 0.95 V): ~0 %
  recovery after 26-30 days (pp.41:16-22); Cook et al., ICFPT 2022: none under real workloads.
- Slimani 2017 (via TRETS p.41:4): ~56 % recovery after 125 degC oven stress on Artix-7.
- Babaei 2026: 0.7-40 % after two weeks (pp.1275-1277). Amouri FPL 2014: ~25 % after 1 day (45 nm).

**Naouss section**: Naouss et al. 2026 re-fits the same 1.8 V / 316 K / 3000 h Cyclone III
data with a 5-term-per-edge model (Eq. 14, Table 3, n = 0.28874; in-sample R^2 0.989-0.994,
Table 4). Letter roles differ from 2016. Our 5F+5R example: 15.3 ps at 3000 h (2016: 20.7 ps);
T_fail for 20 ps ~4270 h (extrapolated). Sec. 6.3: not transferable to other V/T.

**Path selection (worst-slack path fails first)**: Ebrahimi 2020 shows selected paths
accumulate more delay only through non-uniform HotSpot temperature and XPA duty/activity;
its Fig. 8 has the critical path still reaching the clock period first. Firouzi et al.
TODAES 2015 and Karapetyan 2015 (ASIC) show reordering only under workload-dependent stress.
Aguirre-Morales 2021 assumes the slowest chain fails (p.3). Consistent with our result under
uniform stress; state the assumption.

**Vivado pin finding**: Ebrahimi, Sadeghi, Navabi, IEEE TC 69(10) 2020, Fig. 1: A1 drives the
first (deepest) stage, A6 the output stage (from Xilinx patent US 7471104B1) - consistent
with A1 slowest. Cook & Goeders 2024: internal-path ageing differs up to ~50 % (Table III).
Amouri et al. FPL 2014 p.3 fixed the LUT input configuration to keep internal paths equal.

**No usable temperature**: Cook 2022/2024 and Babaei 2026 do not know T_J, so none can test
the Coutet model; TRETS says so itself (p.41:30).

## 3. Still to obtain
- Slimani, Benkalaia, Naviner, MR 76-77 (2017) 168 - controlled 125 degC Artix-7 with recovery
  (only candidate for a quantitative check of Coutet at 28 nm).
- Khaleghi et al., IEEE TVLSI 27(3) 2019 - routing ageing (possible r).
- X. Wang et al., IEEE TVLSI 23(2) 2015 - BTI/HCI frequency degradation vs interconnect length.
- Gaskin et al., FPL 2020; Yu, Xu, Leong, FPT 2010 (10 % guardband); Lorenz et al. ICCAD 2010.
