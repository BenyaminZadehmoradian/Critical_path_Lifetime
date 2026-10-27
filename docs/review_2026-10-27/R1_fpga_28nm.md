# R1 — Measured ageing of 28 nm and older commercial FPGAs: line-by-line review

Reviewer scope: the FPGA-ageing measurement literature for 28 nm and older nodes (plus Babaei 2026, 16 nm),
and a number-by-number check of `params/coutet2020_artix7_28nm.yaml`, `params/path_mapping_factors.yaml`
and `docs/OFFICIAL_METHOD_MAP.md` against the primary sources. Read-only review; no repository file other
than this one was changed.

Conventions. "States" = the source says it. "Read" = I digitised it from a rendered figure (resolution
given). "Computed" = I computed it from source numbers (script inline in my scratchpad, model code identical
to `src/fpga_aging/models.py`). "Judgement" = mine. Coutet page numbers are PRINTED page numbers
(PDF page = printed + 20, verified on pp. 141–147).

---------------------------------------------------------------------------------------------------

## 0. Answers to the five key questions (short form; evidence in the per-source sections)

**Q1. What do Coutet Figs. 98–104 imply for the dynamic-stress weight at 28 nm near nominal voltage and at
realistic toggle frequencies?**

* There is **no stress-frequency data near nominal voltage in Coutet**: Figs. 102–103 (and the whole
  frequency study, §3.3.2.1.4, pp. 144–146) are at **Vnom+50 % = 1.5 V only** (figure captions). Near
  nominal (lowest stressed voltage with duty data = 1.10 V) the only dynamic stimulus is **25 Hz** with duty
  0.25/0.50/0.75 (Figs. 98–99, 105; Annex B p. 205).
* At 1.10 V the 25 Hz duty-cycled stress degrades the RO **as much as or more than DC** (Read, Fig. 99, p. 142,
  ±0.15 percentage points (pp)): at ~12,500 h, 90 °C: DC1 −1.3 %, 0.75 −1.5 %, 0.5 −1.6 %, DC0 −1.7 %; 115 °C:
  DC1 −1.6 %, 0.25/0.5/0.75 −2.0 to −2.3 %, DC0 hidden under the 0.5 trace (≈ −2.2 %). Ratio 50 %-duty/DC0 at
  RO-mean level ≈ 0.95–1.0; 50 %-duty/DC1 ≈ 1.2–1.4. The author states it (p. 141): "à basse tension plus le
  rapport cyclique est faible, plus les dégradations sont importantes".
* Per edge (Fig. 105, p. 147, 115 °C, 1.10 V, read ±1 ps at ~12,300 h): DC0 rise 3 / fall 10 ps; DC1 rise 7.5 /
  fall 2 ps; duty 0.50 rise ≈ 6.5 / fall ≈ 5 ps; duty 0.25 ≈ 6 / 6.5 ps; duty 0.75 ≈ 7 / 3.5 ps. So duty-cycled
  stress degrades **both edges about equally (edge factor ≈ 1.0–1.1)**, while DC concentrates on one edge
  (κ ≈ 1.54–1.58). **Path-level (worst-edge) weight of 25 Hz/50 % stress relative to the worst DC edge =
  6.5/10 ≈ 0.65** (range 0.6–0.9 depending on which DC state is the reference and on the ±1 ps reading).
* Frequency (1.5 V only, Fig. 103 p. 145, read ±0.3 pp, ~12,300 h, 50 % duty): 115 °C: 25 Hz −7.4 %,
  50 MHz −7.5 %, 400 MHz −4.6 %, 800 MHz −3.4 %; 90 °C: −5.8, −6.0, −4.9, −3.5 %; 55 °C: all four within
  −2.8 to −3.0 % (no frequency effect); −30 °C: −1.3, −1.35, −1.55, −1.9 % (HCI). Ratios to 25 Hz: 50 MHz ≈ 1.0;
  400 MHz 0.6 (115 °C)–0.85 (90 °C); 800 MHz 0.45–0.6; 55 °C ≈ 1.0. The author: the reduction "semble surtout
  intervenir lorsque [la fréquence] dépasse les 100 MHz" (p. 145).
* Combining with the other 28 nm sources (Slimani XC7A35T: 10–300 MHz AC ≈ 0.75 × DC0 at 35 °C and ≈ 0.95 × DC0 at
  125 °C, RO mean; Li 2022: AC ≈ 0.95 × DC0; Gehrer: all stress types within 0.19 pp of ~1 %; Cook ICFPT: 500 MHz
  enabled RO ≈ 0.6 × disabled RO; Cook FPL 2024: targeted LUT-path increment of a toggling RO ≈ const-1 ≈ 0.5 ×
  const-0; Bernstein 2017: no frequency effect 0.2–700 MHz):
  **Judgement: at 28 nm and realistic toggle rates (≤ ~100 MHz per net) the measured dynamic/static ratio is
  0.75–1.0 at RO-mean level and ≈ 0.5–0.9 (central ≈ 0.65) at worst-edge (path) level. No 28 nm source supports
  the WP224 value 0.1 (a 90 nm vendor simulation statement).** Values ≈ 0.45–0.6 appear only at 400–800 MHz
  under 50 % overvoltage. How approximate: the Coutet 1.1 V numbers are ±0.15 pp on drifts of 1.3–2.3 %
  (±10 %), Fig. 105 ±1 ps on 2–10 ps (±10–30 %), Fig. 103 ±0.3 pp; the 1.10 V point is the closest to nominal
  that exists; 25 Hz is quasi-static with respect to fast recovery, so it is an upper bound for MHz toggling at
  1.1 V, but Coutet's own 1.5 V data show 50 MHz ≈ 25 Hz.

**Q2. Is DC0 vs DC1 (envelope) the right model choice given Bernstein 2017 and Li 2022?**
Yes for the envelope; every 28 nm source that compares the two finds DC0 ≥ DC1 near nominal: Coutet p. 164–165
(states DC0 worse at low voltage), Slimani (DC0 > DC1 at 0/35/125 °C, ratio ≈ 2.4 at 35 °C, ≈ 1.3 at
125 °C, Figs. 6–7), Li 2022 (DC0 > DC1 by ≈ 7–10 %, Fig. 5), Gehrer (DC1 lowest), Cook FPL 2024 (const-0 LUT
> const-1 by 0.5–1 pp; routing DC0 > DC1). Bernstein 2017 used only free-running inverter ROs (no static
stress), so it cannot arbitrate DC0 vs DC1; its 28 nm BTI γ = 17.2 V⁻¹, Ea = 0.52 eV (FIT-based, Table 1)
are close to Coutet's DC1-derived statistical values (γ/n = 18.2 V⁻¹, Ea/n = 0.61 eV, p. 172) and to Table 29
(11.88 V⁻¹, 0.81 eV), not to DC0's drift γ/n = 4.7 V⁻¹, Ea/n = 0.34 eV (Computed). Judgement: the envelope is
right; the open issue is the DC0 fit's weak, noise-limited voltage law (p. 165), which the paper already
discusses (main.tex l. 783).

**Q3. Do LUT-vs-routing and per-pin measurements support κ = 1.56 and r ∈ [0.47, 0.67]?**
κ: supported for static stress. Coutet Fig. 105 readings in the YAML are correct (re-read). Independent
corroboration: Stott 2010 (65 nm, DC0) slow-edge vs edge-mean in delay terms gives 1.56 (Computed from Figs. 6
and 9); but Stott's DC1 gives 0.64 (the slow edge degrades less than the mean) and its 1 Hz / 300 MHz give
0.96 / 1.09. So κ ≈ 1.5–1.6 is a DC (static) property; for toggling stress κ ≈ 1.0–1.1 (Coutet Fig. 105,
Stott Fig. 9). r: **no 28 nm source measures r**. Cook FPL 2024 (XC7S50, 28 nm) shows local routing contributes
only 1.5 % (DC1) and 7.5 % (DC0) of the slowdown of a routed buffer chain and that toggling adds ≈ 0 to routing
(0.05 pp; global RUTs −0.16…+0.30 pp), which points to r well below 0.47 for local routing (not computable:
routing share of those chains not given). Zick 2014 and Kiamehr 2011 do not measure routing or pins (Zick:
SRAM-content burn-in, sub-ps; Kiamehr: 22 nm PTM SPICE only). The YAML's `stott_ro` = 0.667 comes from Sobas
p. 52's secondary reading; Stott's primary figures give 0.55–0.98 depending on stress mode (DC0 0.76) for
interconnect circuits that still contain 3 LUTs, and Stott FPL 2010 gives 0.63–0.73.

**Q4. Recovery.** Cook TRETS 2022 / Gaskin 2020 (XC7A35T-1L, 0.95 V, ≥ 177.7 °C self-heating): powered,
blank configuration, 35 °C ambient, 16–30 days: ≤ 0.03 % recovery — but every characterisation is taken after
a cool-down and reconfiguration, so the fast-recoverable part is excluded from all their points. Cook ICFPT
2022: 5 days of real workloads, no significant recovery. Slimani 2017 (Basys3 Artix-7, unpowered, 192 h):
large recovery, Read from Fig. 8: 125 °C DC0 −1.65 → −0.9 % (≈ 45 %), AC −1.55 → −0.75 % (≈ 50 %), DC1
−1.27 → −0.55 % (≈ 55 %); 35 °C DC0 −0.51 → −0.33 % (≈ 35 %), AC −0.37 → −0.29 % (≈ 20 %); 0 °C almost
complete. Amouri 2014 (45 nm Spartan-6, unpowered between daily measurements): Read Fig. 4: S1 4.4 → 3.3 %
(≈ 25 %) after one day, but S3 3.7 → 3.55 % (≈ 4 %), S2 4.9 → 4.5 % (≈ 8 %), S4 4.5 → 4.4 % (≈ 2 %);
**"25 %/day" is the maximum of one sensor type, not a general rate.** Stott 2010 (65 nm): no recovery
experiment; notes that the delay between removing stress and testing "is allowing a degree of recovery" (p. 235).
Coutet MR 2023 p. 5: the 50 % duty curve lies closer to DC1 than midway → "can be a sign of recovery in 25 % to
75 % … and of no recovery in DC1 and DC0. However … even in DC stress, there are some AC stress during
measurement phase, and thus some recoveries" (measure phase 96 s per hour, p. 2); Coutet cannot model recovery.
Gehrer: two one-day breaks caused "a temporary increase of the frequency" (p. 3). Dogan 2014 (90 nm): 0.257 %
recovery after one idle week. Babaei 2026 (16 nm): 0.7–40 % after two weeks.

**Q5. Measured 28 nm data that could validate a path-level prediction?** None of the sources measures the timing
of a real register-to-register path of an implemented design against an ageing prediction. Closest: Cook FPL
2024 (per-LUT-path and per-wire increments, XC7S50, 1.1 V, > 170 °C, 168 h; out of the model's T range);
Slimani (XC7A35T RO data at 0/35/125 °C, 240–336 h); Li 2022 (7-series, 1.1 V, 25/100 °C, 1000 h); Gehrer
(XC7Z020, 1.1 V/125 °C and 1.0 V/85 °C, 120 d); Coutet's functional tests (BRAM/IO/DSP at 25 MHz; no error after
12,000 h up to 1.5 V/115 °C, MR 2023 p. 4) — uninformative for margins. These allow RO-level cross-checks only;
see finding F2.

---------------------------------------------------------------------------------------------------

## 1. Check of the project's transcriptions (number by number)

### 1.1 `params/coutet2020_artix7_28nm.yaml`

| item | YAML | source | verdict |
|---|---|---|---|
| node, Vnom | 28 nm HKMG p.117; Vnom 1 V p.119 | p.117 l.4610; p.119 l.4665 | OK |
| part XC7A15T | MR 2023 p.1 | MR p.1 "part number XC7A15T" | OK |
| DUTs 45 (15+15+15) | Tables 20–22 p.119 | 2+3+3+2+3+2; 1+2+2+2+2+2+4; 1+2+1+1+1+2+2+2+1+1+1 = 15 each | OK |
| ro_per_device [96,192], length [9,17] | p.120 | p.120 | OK |
| chamber T [−30,25,90,115,120] | Tables 20–22 | Table 20 uses 120 °C; p.119 text says Tj −30…115 °C | OK (noted in YAML) |
| Tj groups [−30,55,90,115,120] | Tables 28, 32 | p.170, p.179 | OK |
| voltages 1.0–1.5 | p.121 | p.121 | OK |
| hours [5038, 8123, 11650] | Tables 20–22 | as printed | **Source inconsistency not recorded**: cold-bench DUTs are reported to >16,000 h (p.159 "Même après 16 000 heures", p.178, Fig. 102/103/114 x-axes to ~16,000 h) while Table 22 prints 11,650 h |
| stress frequencies 0/25 Hz/50/400/800 MHz | p.121 | p.121 | OK |
| precision 0.42 % | p.123 | 850 kHz / ~200 MHz, p.123 | OK |
| Eq. 103/104, t in h, % | p.162 | p.162 | OK |
| DC1 exp/pow (Table 26) | −0.06610, 0.2645, 0.1604, 4.804; −6.733, 0.2652, 0.1621, 6.474 | p.163 | OK |
| DC0 exp/pow (Table 27) | −0.5915, 0.2620, 0.08870, 1.231; −2.005, 0.2609, 0.08916, 1.594 | p.165; MR Tables 4–5 | OK (MR writes (V/Vnom), Vnom = 1 V → identical) |
| NBTI literature Ea 0.01–0.4 eV | MR p.6 | MR p.6 l.365 | OK (thesis p.165 also gives α 3–4; MR says "near 3") |
| validity Tj 55–115, V 1.0–1.5 | p.164, p.163 | p.164 "de Tj = 55°C à 115°C"; data Tj > 0 °C, buffer chains | OK |
| DC0 near noise | p.165 | p.165 "proches de la marge de bruit" | OK |
| Eq. 105 p.167, extension p.168 | | ν_f,RO = (1/τ − 1/τ0)/(1/τ0) = τ0/τ − 1; p.168 "n'importe quel chemin" | OK |
| Eq. 108, Table 29 (μ0 3.449 [1.505, 5.393], σ 0.8021 [0.7329, 0.8713], Ea 0.8126 [0.7552, 0.8701], γ 11.88 [11.17, 12.59]) | p.171–172 | Table 29 p.172; "Inf_5 % / Sup_95 %" = 90 % CI | OK |
| 432 ROs, 39 FPGAs, 54 % censored | p.169 | p.169 | OK |
| Table 30 (1586/1298/464/201/109 y) and discrepancy | p.174 | Computed: t50 1297.2, t10 464.1, t1 200.7, t0.1 108.8 y; MTTF Eq.112 1789 y; t50·e^{σ/4} = 1585 y | OK, reproduced |
| HCI Eq.115 / Table 31 (−2.7e−4, 0.46, −0.019 eV, 16 V) | p.176–177 | | OK |
| HCI time unit seconds | inferred | Computed: −30 °C, 1.5 V, 800 MHz, 16,000 h → −0.72 % with t in s; −0.017 % with t in h | inference correct |
| HCI validity Tj < 60 °C, V 1.1–1.5, usable_as_is false | p.176, Table 32, p.177 | | OK |
| max HCI 0.7 % | p.178 | p.178 and p.160 | OK |
| Table 33 (6.4, 1.5, −0.076, 19), Table 35 (758, 84935, 124425, 1.83e−3 FIT) | p.179, p.181 | | OK |
| Eqs. 117–119 p.182 | | | OK |

### 1.2 Inverse of Eq. 105 and its use (`src/fpga_aging/path.py`)
`d(t) = d0/(1+ν)`, `Δτ/τ0 = −ν/(1+ν)`, failure drift `ν* = d0/T − 1`, and with K:
`g* = s0/(K d0)`, `ν* = −g*/(1+g*)` — all exact consequences of Eq. 105 (checked algebraically). The headline
g = 3.34 % (OFFICIAL_METHOD_MAP §2) is reproduced: DC0_exp at 100 °C, 1.05 V, 175,200 h gives ν = −3.229 %,
Δτ/τ0 = 3.337 % (Computed); DC0_pow 3.160 % → 3.26 %. DC0 governs the envelope at 1.05 V (DC1_exp −1.70 %).
Note (judgement): 175,200 h is 14× the longest test (≈ 12,300 h, Fig. 99); 100 °C and 1.05 V are inside the
fitted ranges.

### 1.3 `params/path_mapping_factors.yaml`
* Fig. 105 readings (rise/fall ps, κ = max/mean): re-read at 400 dpi; 1.10 V DC0 (3, 10) → 1.538, DC1 (7.5, 2)
  → 1.579, 1.50 V DC0 (−10, 25.5) → 3.29, DC1 (62, −9) → 2.34; mean 1.5585 → 1.56. **All correct** (colour
  legend: blue = 0.00 = DC0, green = 1.00 = DC1).
* Caveat not recorded: the per-edge extraction (Eqs. 96–98, p.133–134) uses the duty-cycle counter, which
  Coutet abandons as "imprécis" for further modelling (p.156–157) because it drifts at high overvoltage; the
  1.10 V readings are less affected (the instabilities are reported "à forte suralimentation – 1,5V et 115°C",
  p.156). κ near nominal therefore rests on a measurement the author did not reuse.
* `stott_ro` 0.6667: secondary (Sobas p.52); the primary (Stott 2010 FPGA'10, Figs. 6–7, 1750 h, slow-edge
  TP) gives interconnect/LUT = 10.4/13.7 = 0.76 (DC0), 0.76–0.79 (300 MHz), 0.55–0.65 (1 Hz), 0.85–0.98 (DC1);
  Stott FPL 2010 (1000 h, 1.8 V, 125 °C) gives R24/LUT relative = 0.73 (DC0: 169 ps/3.3 ns vs 266 ps/3.8 ns),
  0.67 (HF), 0.63 (LF). Device is Altera Cyclone III EP3C25, 65 nm (YAML: "device not named there").
* `dynamic_over_static_16nm` and Sobas entries: outside my scope.
* `vivado_sta_*`: not literature; not checked here.

### 1.4 `docs/OFFICIAL_METHOD_MAP.md` §2
* g 3.34 % — OK (above). κ 1.56, r 0.57 — transcribed correctly from the YAML.
* "static stress causes about 10 times the Vth shift of dynamic stress (dynamic weight 0.1), Xilinx WP224" —
  WP224 not in my scope to read, but **all 28 nm measurements in my set contradict 0.1** (F1).
* Naouss 2026 Eq. 14 / Table 3: coefficients in `vivado/local_run/analyze_aged.py` l.56–57 match Table 3
  exactly (n 0.28874, A −0.0996598, B −0.0189055, C −0.0976401, D 0.0629631, E −0.0805948, F 0.0504944,
  G −0.099185, H −0.0184892, X 0.0286882, Y 0.0683652) and the matrix product (l.60–68) is Eq. 14 as printed.
  Evaluated at 3000 h (Computed): α = 0 → rise −2.64 ps, fall +6.12 ps; α = 0.5 → +0.96 / +2.10 ps;
  α = 1 → +4.62 / −2.19 ps — consistent with the paper's Fig. 20.

---------------------------------------------------------------------------------------------------

## 2. Per-source sections

### 2.1 Coutet 2020 thesis (NNT 2020BORD0130) — 28 nm model source
**Measured.** Xilinx Artix-7 (XC7A15T per MR 2023), 28 nm HKMG; 45 DUTs; 96/192 ROs each (9- or 17-LUT
buffer, inverter, XOR, LUT2 chains + MUX stage); stress hourly-interrupted (3504 s stress / 96 s measure, MR
p.2); Tj −30…115 (120) °C; 1.0–1.5 V; 0 Hz, 25 Hz, 50/400/800 MHz; duty 0/25/50/75/100 %; 5038–11,650 h (to
~16,000 h on the cold bench); in-situ measurement at stress conditions with a T/V compensation polynomial
(Eq. 94) and first-point adjustment (§3.2.2); noise 0.42 % at 200 MHz (p.123), ≈ 0.3 % cold (p.159).
**Key numbers.** Fig. 96 (p.138): 115 °C, 1.3 V → 3.5 % at 12,000 h; 25 °C → < 1.5 % at 16,000 h; n 0.25–0.30,
first Ea 0.05–0.10 eV (p.139). Fig. 97: 1.5 V/115 °C → 10 % at 12,000 h (p.140). Figs. 98–99, 105 (duty), 102–103
(frequency): see §0 Q1 with readings. Fig. 100 (p.143): all RO types except the pure inverter chain behave
alike; the inverter chain lies between DC0 and DC1 at 1.5 V (Read ≈ −4.2…−5.2 % at 90 °C, −5.5…−6.8 % at
115 °C). p.141: at high V, higher duty → more drift; at low V, lower duty → more drift. p.145: frequency
reduction mainly > 100 MHz; attributed to recovery (with Fig. 104) and partly to local heating (judgement:
heating would increase, not decrease, BTI; the stress-signal integrity of 800 MHz through 9 LUTs is not
verified in the text). §3.3.2.3 (pp.148–157): NMOS/PMOS counting from Xilinx patents, NBTI dominant at low V,
PBTI at high V — author's hypothesis "sous réserves" of the LUT architecture. HCI (§3.3.3): extraction by
subtracting 25 Hz drift (Eq. 102); ≤ 0.7 % after 16,000 h at −30 °C/1.5 V; slope ≈ 0.4 in (f·t) (Fig. 116).
Fig. 114 (p.158): at 55 °C, 1.3 and 1.5 V, 25 Hz–800 MHz give the same drift (Read −2.8…−3.0 % at 1.5 V).
Models Tables 26–35: see §1.1. Coutet's own DC1_exp at 1.1 V under-predicts his Fig. 99 DC1 means (Computed
−0.94/−1.31 % at 90/115 °C vs Read −1.3/−1.6 %); DC0_exp (−1.59/−1.91 %) matches DC0 within ~15 %.
**Our use / errors / implications.** Transcription correct (§1). New: (i) dynamic weight evidence (F1); (ii)
25 Hz duty stress ≥ DC envelope at RO-mean level at 1.1 V (F3); (iii) κ only for static nets (F3); (iv) no
frequency data at ≤ 1.3 V (F5); (v) Table 22 hours vs >16,000 h text (F12).

### 2.2 Coutet, Marc, Clément 2023, Microelectron. Reliab. 146, 115007
**Measured.** Same campaign; "up to 16 months (12,000 h)", 45 FPGA, XC7A15T, oxide 2.9 nm, gate length
32 nm (Fig. 1, p.1). Table 2 dispatch by Tj (55 °C includes 3 reference FPGAs powered only during measurement).
**Key numbers.** Tables 4–5 (p.6) = thesis Tables 26–27 with (V/Vnom); Table 7 = Table 29; Table 6 = Table 28.
DC1 literature Ea "0.12–0.19 eV" (thesis p.163: 0.11–0.15). p.5 recovery paragraph (quoted in Q4). HCI at
55 °C below 0.1 % noise; no HCI above 90 °C (p.8). Functional tests (BRAM, IO, DSP) error-free after
12,000 h (p.4).
**Our use / errors.** YAML OK. **paper/main.tex l.846 misquotes p.5**: "Coutet observed recovery at 25–75 %
duty cycle and none under DC stress" — the source infers a possible sign of recovery and explicitly says DC
stress also had some recovery from the AC measurement phases (F6).

### 2.3 Slimani, Benkalaia, Naviner 2017, MR 76–77, 168–173
**Measured.** 17 Artix-7 on Digilent Basys3 boards (the paper names the board, not the part; the Basys3
carries an XC7A35T — judgement, verify), "TSMC-28 nm"; 200 CUTs/FPGA, 10 per test; DC0, DC1, AC 10–300 MHz,
duty 25/50/75 %; 0, 35, 125 °C (heater plate/Peltier); **voltage not stated**; ~240–336 h (x-axes to 312 h;
Cook/Gaskin quote "14 days"); recovery unpowered 192 h ("recap192").
**Key numbers (Read, Fig. 6 p.171, ±0.03 pp, ~240 h).** 35 °C: DC0 −0.42…−0.46 %, AC −0.31…−0.35 %, DC1
−0.17…−0.19 %; 125 °C: DC0 −1.5…−1.8 % (mean column −1.62 %), AC −1.47…−1.65 %, DC1 −1.20…−1.35 %; 0 °C: DC0
≈ −0.42, AC ≈ −0.40, DC1 ≈ −0.25 %. Fig. 7 distributions agree (35 °C DC0 peak 0.5 %, AC 0.35–0.37 %, DC1 0.19 %).
Text: "0.3 % at 35 °C versa 1.8 % at 125 °C"; n = 0.25 for DC0 at 35 and 125 °C (Fig. 9); duty 25 % > 50 % >
75 % (Fig. 2); no frequency dependence (Fig. 7); DC0 > any AC at all T. Recovery Fig. 8 (Q4).
**Our use / errors / implications.** Same die as the target. Coutet DC0_exp at 1.0 V, 240 h (Computed):
−0.30 % (35 °C), −0.64 % (125 °C); measured/model = **×1.4–1.5 at 35 °C** and ×2.5 at 125 °C (DC1: ×2.3 and
×4). **paper/main.tex Table crosslab (l.795) lists "×1.0 at 35 °C"**, which matches the text's 0.3 % (not
DC0-specific) but not the DC0 curves of Figs. 6–7 (F2). AC/DC0 at RO level: 0.75 (35 °C), 0.95 (125 °C),
≈ 0.95 (0 °C) (F1). Recovery 20–55 % unpowered in 192 h (F6).

### 2.4 Li, Huang, Wang, Wang, Luo 2022, Sensors 22, 4439
**Measured.** 24 "XILINX 7-series FPGAs (28 nm)", part not named; 16 regions each; DC0, DC1, 50/100/300 MHz,
duty 25/50/75 %; BUFFER/AND/XOR/INV LUT configs; 6 CUTs per point; stress at 1.1 V (Table 1), core T 25 and
100 °C (figure labels; Table 1 says 373 K); 1000 h; temperature-correction coefficient λ (Tables 2–3).
**Key numbers (Read, Fig. 5 p.9, ±0.03 pp, 1000 h).** 25 °C: DC0 −0.90 %, AC −0.84…−0.87 %, DC1 −0.80…
−0.83 %; 100 °C: DC0 −1.75 %, AC −1.65…−1.72 %, DC1 −1.62 %. Text: 1.8 % at 100 °C, 0.9 % at 25 °C (p.8). Fig. 6
duty curves almost superimposed (differences ≤ 0.05 pp), although the text claims 25 % > 50 % > 75 %.
**Our use / errors / implications.** Model DC0 at 1.1 V/1000 h (Computed): −0.44 % (25 °C), −0.89 % (100 °C) →
measured ×2.0 (paper's ×2.0 OK). Apparent Ea from 25→100 °C ≈ 0.085 eV (Computed) — matches DC0's 0.089 eV.
AC/DC0 ≈ 0.95, DC0/DC1 ≈ 1.07–1.10. Caveats (judgement): identical wiggles in all curves suggest common-mode
measurement artefacts; §4.2.2 text mentions 10 MHz, a frequency not in their stress list (copied wording from
Slimani §4.1); the "0.5–1.1 V without damage" statement (p.5) is not a data-sheet quotation.

### 2.5 Gehrer, Leger, Sigl 2015 (ReConFig), "Aging Effects on Ring-Oscillator-Based PUFs on FPGAs"
**Measured.** Four XC7Z020 (28 nm); two at 85 °C/1.0 V ("low V/T"), two at 125 °C/1.1 V; 120 days (2880 h)
in 6 h cycles (stress → blank design, cool to 25 °C, measure at 1.0 V); columns with DC0, DC1, 100 Hz,
300 MHz, "no stress" (synthesis-default LUTs).
**Key numbers.** High V/T: frequency to ≈ 99 % after 4 months; low V/T: 99.5 % (Fig. 5, p.3). Stress types
differ by only ≈ 0.19 % absolute; DC1 smallest, 100 Hz largest, 300 MHz less than 100 Hz (p.4). One-day breaks
gave temporary frequency increases (p.3).
**Our use.** Model (Computed): DC0 −1.39/−0.92 % vs ~−1.0/−0.5 % → ×0.7/×0.55 (paper OK). Caveat: medians over
all ROs/stress types and post-cool-down measurement bias the comparison low (partial recovery every 6 h). Dynamic
(300 MHz) vs static within ±0.19 pp of ~1 % → ratio ≈ 0.8–1.0.

### 2.6 Cook et al. 2022, ACM TRETS 15(4) 41 (and preprint) — short-circuit ageing
**Measured.** Four Arty A7-35T, **XC7A35TICSG324-1L** (p.41:12; a −1L low-voltage grade), VCCINT 0.95 V
from an external supply, 35 °C chamber; ~20,800 configuration short circuits, 7.9–8.0 A, on-chip sensor
177.7 °C (lower bound, p.41:16); daily 24 h burns and characterisation after cool-down; 864 + 2208 h burns.
**Key numbers.** Table 1: Mid-RO −5.1 % after 35 days, −8.5 % after the second burn (94 days); top RO (outside
shorts) −1.4/−2.1 %; recovery period (624 h, blank, powered, 47 mA): −0.009 %, −0.032 %, +0.0006 %; High-Density-
Top recovery 720 h: max +0.029 %; Checkerboard +0.0082 %. Authors cannot isolate EM/HCI from BTI (§6.6) and
call the lack of recovery contradictory to BTI (p.41:28).
**Our use / implications.** Model (Computed, outside T range): −1.1 % at 864 h and −1.6 % at 3072 h vs −4.8/
−8.5 % measured (×4.5–5). Recovery evidence is limited to the slow component (F6). paper l.846 "after 26–30 days
at 0.95 V" OK; note 0.95 V is the −1L grade's nominal, not the 1.0 V of our part.

### 2.7 Gaskin et al. 2020 (FPL) — first report of the same experiment
Same device/conditions (0.95 V ± 0.5 mV, 35 °C, daily 24 h burns). Table I: Mid-RO 5.13 %, Bottom 4.81 %,
Top 1.35 % after 27 days; 16-day idle (blank) period: still "up to 5 % slower" (abstract). Duplicates Cook
TRETS for our purposes; paper citation of 0.02 % resolution OK (Table I ± 0.017–0.028 %).

### 2.8 Cook et al. 2022 (ICFPT) — cloning an RO PUF
**Measured.** Arty A7-35T, VCCINT raised from 0.95 to **1.05 V** during stress; shorts (≥ 177 °C);
enabled ROs (≈ 500 MHz) vs disabled ROs (static, every other LUT at positive bias); 19 days; 5-day recovery
running four real benchmark designs, 6 h each per day.
**Key numbers.** Shorted regions −5.34…−6.73 %, **enabled ROs −3.18…−4.84 %, disabled ROs −5.00…−7.92 %**
(p.7). No significant recovery under workloads (Fig. 7).
**Implications.** Dynamic/static at 500 MHz ≈ 0.6 (midpoints 4.0/6.5) under extreme heat (F1).

### 2.9 Cook & Goeders 2024 (FPL) — LUT and routing ageing, 28 nm
**Measured.** One Arty S7 board, XC7S50 (Spartan-7, 28 nm); stress at VCCINT 1.1 V (max rating), 12 h stress
cycles to 168 h; > 20,000 shorts → > 170 °C; characterisation at "the nominal 0.95 V" (judgement: XC7S50
standard grades are 1.0 V nominal — the stated nominal suggests a −1L part or an error); each stressor ≥ 35
tiles; CRO path selection via LUT inputs.
**Key numbers.** Table II (p.182): LUT slowdown inverter/buffer/const0/const1 = −5.49/−6.19/−6.35/−5.65 %
(inputs low), −6.11/−4.99/−6.16/−5.20 % (high). Fig. 5 (Read ±0.2 pp, 0x1F path): stress RO −4.2 %, const-1 −5.2 %,
const-0 −6.1 %; Table III targeted fraction 26.4/34.2/21.7 % → targeted increments ≈ 1.1/2.1/1.1 pp
(Computed). Exp. 3 (p.184): routed vs unrouted buffers +0.08 pp (DC1), +0.50 pp (DC0) = 1.5 % and 7.5 % of the
total slowdown. Exp. 4: toggling adds 0.05 pp to routing. Table IV (global RUTs): En RO −0.16/−0.16/+0.30/
−0.14 pp; DC0 −1.02/−1.10/−0.86/−1.12; DC1 −0.50/−0.41/−0.70/−1.13 (Single/Double/VQuad/VLong12). Exp. 6:
max 6.9 % (routed const-0), min 3.1 % (RO, low inputs). "No measurable NBTI, only PBTI" in the LUT pass
transistors (Table I).
**Implications.** Per-path difference inside one LUT up to 50 % (const-0: 6.1 vs 4.0 %) → per-pin booking
matters; routing ages much less than LUTs and toggling barely ages routing (F4). Does not give r or κ
directly. Out of the model's T range.

### 2.10 Cook 2024 PhD (BYU) — intra-die variation
Compiles 2.6–2.9. Additional: §4.1.3 (p.71–72): disabled ROs +0.45 pp, enabled ROs −0.25 pp relative to the
surrounding shorted regions after 30 days; **blank (unconfigured) regions age like the shorted regions because
Vivado configures unused LUTs as constant-0 (INIT 0x00)** (§4.1.3, §5.3.2). Implication: unused/default LUTs
in a design are DC0-type static stress (relevant to elements without SAIF; the project counts them as static —
consistent).

### 2.11 Hesselbarth et al. 2018 (HOST) — RO-PUF on 28 nm
Fresh devices only: 6592 ROs on 217 XC7A35T (Basys3); inter-die normalised σ ≈ 4.8 %, intra-die ≈ 1 %,
repeatability 0.013 % (p.3–4); temperature coefficients 17.3–29.2 kHz/°C; non-monotonic f(T) (rises below
35 °C, plateau ~45 °C, falls from 55 °C). No ageing. Use: context for the inter-die spread versus a 3–5 %
ageing margin and the measurement precision proposed in paper §prediction (already cited).

### 2.12 Herkle et al. 2019 (HOST) — RO-PUF on Zynq-7000
Fresh XC7Z010 (20 chips), spatial variation up to ±1.23 %, readout σ down to 0.0229 % at 10 µs. No ageing.
Irrelevant to parameters; precision context only.

### 2.13 Stott, Sedcole, Cheung 2009 (FPT) — LUT degradation modelling
SPICE only (45 nm PTM 2-LUT): NBTI makes rising-input delays faster and falling-input delays slower (Fig. 5);
HCI stress of pass transistors varies 27× with function. No measurement. Use: qualitative support for edge
asymmetry (κ > 1) only.

### 2.14 Stott, Wong, Sedcole, Cheung 2010 (FPGA'10) — measurement and modelling
**Measured.** Two Cyclone III EP3C25 (65 nm), stressed 2.2 V (nominal 1.2 V), 150 °C, 75 days (~1750 h);
LUT chains (9 LUTs) and C4/R24 interconnect circuits (3 LUTs in path); DC0, DC1, 1 Hz, 300 MHz; transition-
probability (TP) slow-edge Fmax and RO, measured at 1.2 V/30 °C.
**Key numbers (Read, ±0.3 pp).** Fig. 6 slow-edge LUT: DC0 −13.7 %, 300 MHz −13.9 %, 1 Hz −9.5 %, DC1 −5.3 %
(text: 5–15 %, "almost 3×" between modes). Fig. 7 C4: DC0 −10.5, 300 MHz −10.5, 1 Hz −5.2, DC1 −5.2 %; R24:
−10.3, −11, −6.2, −4.5 %. Fig. 9 (~1600 h) edge-mean TP / RO: DC0 −9.1/−9.3 %, DC1 −8.0/−8.3 %, 1 Hz −9.4/
−9.6 %, 300 MHz −12.4/−12.6 %. Text: DC0 degradation "virtually all … in the slower of the two transitions";
DC1 "the faster edge suffers most".
**Computed.** Worst-edge / mean in delay terms: DC0 1.56, DC1 0.64, 1 Hz 0.96, 300 MHz 1.09. Interconnect/LUT
ratios as in §1.3. 300 MHz ≈ DC0 at worst edge (weight ≈ 1.0 at 65 nm/2.2 V).
**Implications.** Independent support for κ ≈ 1.56 under DC0 and for κ ≈ 1 under toggling; shows κ can be < 1
for DC1 (judgement: at 28 nm Coutet's DC1 κ is 1.58, so do not transfer). Primary r values differ from the
YAML's Sobas-derived 0.667 (§1.3).

### 2.15 Stott, Wong, Cheung 2010 (FPL) — degradation mitigation
**Measured.** Cyclone III 65 nm; "Medium" 1.8 V/125 °C, "High" 2.2 V/150 °C, control at nominal; 1000 h.
**Key numbers.** LUT circuits (Fig. 5, 1000 h, medium): DC0 +266 ps (7 %), LF +144 ps, HF +161 ps (4.3 %),
inactive +109 ps (2.8 %). R24 (Fig. 7): DC0 +169, DC1 +2, LF +80, HF +95 ps; unused alternative route +43 ps
(1.2 %). Fig. 3/text: "under milder conditions, dynamic mechanisms are almost entirely suppressed" while static
degradation "is even measurable in the non-accelerated, control device".
**Implications.** HF/DC0 = 0.61 (LUT), 0.56 (R24); unused LUTs age at 0.41× DC0. A 65 nm data point for a
dynamic weight ≈ 0.6, not 0.1.

### 2.16 Naouss & Marc 2015 (MR 55) — test bench
Cyclone III 65 nm, 1.8 V; free-running ROs 17–110 MHz at nominal show frequency-dependent degradation (110 MHz
~25 ps/LUT more than 85 MHz). Bench description; no 28 nm relevance beyond method.

### 2.17 Naouss & Marc 2016 (FPL) — LUT NBTI
Cyclone III 65 nm, 1.8 V, 316 K, 3000 h, 56 CUTs × 9 LUTs, 25 Hz, duty 0–100 %. Per-LUT fall/rise model
(Eqs. 6, 9; m = 0.3, A = 0.0492 ps/h^2m, B = −0.1902, Kf = 0.02; z = 1.7, z0 = 0.85 ps⁻¹). CUT-level α = 50 %:
fall 20 ps, rise 8 ps (≈ 2/0.8 ps per LUT — consistent with the 2026 paper). Text contains a self-contradictory
sentence ("fall delay is degraded when α is close to 1 and upgraded when α is close to 0", p.2) versus Fig. 5a.

### 2.18 Naouss & Marc 2016 (MR 64) — LUT HCI
Same platform; 25 Hz, 100 MHz, 402 MHz; HF adds ≈ 20 ps (fall) and 14 ps (rise) per CUT over LF after 3000 h;
HCI model Δt = X (f·T)^m, X = 4.6e−9, m = 0.6. 65 nm/1.8 V/43 °C: dynamic ≥ static. Not transferable to 28 nm
(Bernstein, Coutet: HCI negligible above ~55 °C).

### 2.19 Naouss 2016 thesis (Bordeaux)
Eqs. 4.8/4.11 (implemented in `models.NaoussLUT`). §4.2.1 (p.54–55): nominal 1.2 V, 279 K, 1300 h, free-running
ROs: 110 MHz → +25 ps (2.3 %) per LUT, extrapolation to 0 Hz → 7 ps (0.7 %): at 65 nm and cold, frequency
(HCI/EM) dominates at nominal voltage. Not 28 nm.

### 2.20 Naouss, Alghoul, Saadi, Marc 2026 (MR 186, 116314)
Cyclone III 65 nm, 1.8 V (abs. max), 316 K, 3000 h, 56 CUTs, 25 Hz, duty 0/10/30/50/70/90/100 %; Eq. 14 and
Table 3 (transcribed correctly, §1.4). Initial delays 2.4/2.35 ns; worst per-LUT shift ≈ 6 ps (0.25 %). **Internal
inconsistency**: §6.1 says fall-delay degradation is worst "near α = 50 %", whereas Fig. 20(a) and Eq. 14 put the
maximum at α = 0 (6.1 ps) with α = 0.5 at ≈ 2 ps. The authors restrict use to the tested condition (§6.3,
"should not be transferred … without recalibration"). Our study-S2 use as a shape only is consistent with that.

### 2.21 Amouri et al. 2014 (FPL)
**Measured.** Spartan-6 xc6slx16 (45 nm), 1.8 V (150 %), 80 °C, 7 days, then powered off with daily
characterisation at 1.2 V/25 °C via EM probing; free-running ROs S1–S4 (350/900 MHz, enable SP 5 %/95 %).
**Key numbers.** Up to 5.17 % (S2). S1 > S3 by 18 %, S2 > S4 by 10 % on Day 7; frequency (2.5×) adds only
12–21 % ageing → BTI dominant. Recovery Read from Fig. 4: S1 ≈ 25 % in one day; S3 ≈ 4 %, S2 ≈ 8 %, S4 ≈ 2 %.
**Errors.** paper l.161 and l.846, INDEX.md, LITERATURE_REVIEW say "about 25 % recovery in one day" without
qualification (F6).

### 2.22 Dogan, Forte, Tehranipoor 2014 (DFT)
Spartan-3E (90 nm), 125 °C/1.8 V; 1.16–1.49 % after 3 h accelerated ageing (Table II, mean 1.283 %); one-week
idle recovery 0.257 %. Cites a prior 6.7 % after 400 h (5.1 % first 200 h). Use: recovery context only.

### 2.23 Zick, Li, French 2014 (FPL), "High-precision self-characterization for the LUT burn-in information leakage threat"
**Measured.** Kintex-7 (TSMC 28HPL), KC705; 2048 SRAM-driver paths in 16 LUTs; 922 h static content stress at
319 K (82 h), 358 K (198 h), ~388 K (642 h); voltage not stated (presumably nominal); launch input Addr0
toggling; measurement σ 0.03–0.06 ps; measured at Tj ≈ 30 °C; powered off for weeks after.
**Key numbers.** Differential bias-1 vs bias-0 shift ≈ 0.1 ps at 280 h (example path 166.8 ps); predictability
of bias 50 → 70.2 %, stable "near 70 % in the weeks after" (semi-permanent).
**Implications.** Not a LUT-vs-routing or per-pin result; it does not support or test κ or r. It shows SRAM
configuration content (static) leaves a tiny, semi-permanent imprint at near-nominal conditions.

### 2.24 Bernstein, Bensoussan, Bender 2017 (MR 68, 91–97) — MTOL
**Measured.** Spartan-6 XC6SLX9 (45 nm, Mojo) and a Zynq-7000 on a Zybo (28 nm; part not stated); 140
free-running inverter ROs (3–4001 stages, ≈ 200 kHz–700 MHz); 100–200 h per test, −50…150 °C, core up to
1.6 V (28 nm); continuous measurement every 5 min ("no recovery effect whatsoever", p.1).
**Key numbers.** 28 nm: no HCI and no EM ("no slope … versus frequency", p.4); BTI Ea 0.52 eV, γ 17.2 V⁻¹
(Table 1), FIT from t^0.5 extrapolation to 10 % (Eqs. 4–7; note their BTI decay is said to follow t^0.25 while
the FIT formula uses the square — internal inconsistency).
**Implications.** At 28 nm the degradation under continuous toggling does not depend on frequency over three
decades → supports "duty, not frequency" (F1). Cannot test DC0 vs DC1. PDF note below.

### 2.25 Guo et al. 2026 (MR 182, 116183)
55 nm CMOS ROPUF ASIC (ceramic package), Hamming-distance criterion, Ea 0.67–0.76 eV, high-gate-field
accelerated test. Not an FPGA and not delay drift. Irrelevant to parameters.

### 2.26 Aguirre-Morales, Marc, Bensoussan, Durier 2018 (MR 88–90) and Aguirre-Morales & Marc 2021 (MR 117)
Simulation only: Naouss 65 nm per-LUT NBTI+HCI laws (rise/fall, duty, frequency) applied per LUT input from
ModelSim-extracted frequency and duty of a Quartus/Cyclone IV netlist (SDO back-annotation), bisection on
failure time, closed form Eq. 5; 2021 adds dispersion. Internal inconsistency: Eq. (1)–(2) HCI term (f·T)^q vs
Eq. (4) (ν f T)^{2m}. No silicon validation. **Implication:** direct prior art for our activity-aware variant
(per-net duty from simulation into an aged STA); the paper already cites it (l.163) — good; it should also be
named in the activity section as the precedent for per-pin duty weighting.

### 2.27 Kiamehr, Amouri, Tahoori 2011 (FPT)
SPICE with 22 nm HK/MG PTM on LG/PT/TG 2-LUTs; degradation depends on configuration (spread up to 67 % for
TG), input SP, and previous configuration; all-zero standby not best. No measurement, no routing, no pin data.
Does not support κ or r numerically.

### 2.28 Lanzieri et al. 2024 (DSD) — XFEL propagation delay
298 Virtex-6 XC6VLX130T-2 (40 nm), 7 years in field, 100 ROs each, shutdown measurement; used vs 7 unused
spares: 3–5 % slower per location (p.6, Fig. 6b); radiation-dose trend; ML MAPE ≈ 3 %. Not 28 nm; the paper's
§field treatment (l.1230) is accurate.

### 2.29 Lanzieri et al. 2024 (arXiv) — switching-frequency prognosis
Same fleet, continuous 8 ROs/device every 2 h for 280 days; median shift −0.064 % (EWMA) / −0.0496 %
(shutdown pair); 97 % of slopes negative. Paper's reproduction (l.1230) consistent.

### 2.30 Lanzieri et al. 2025 (ACM CSUR 57(1) 24) — review
Secondary; summarises Li 2022, Sobas, Bender. No new numbers.

### 2.31 Babaei, Powell, Koch 2026 (TCHES) — hotspot ageing, 16 nm (included as asked)
XCZU9EG and XCVU9P; power-waster hotspots (19–135 W), 2–3 weeks, per-edge per-PIP delay; DC0/DC1 rows in Exp.
2/3/5/6; recovery after two weeks: 27/40 % (Exp. 1, falling/rising), 16/20 %, 2.6/0.7 % (enhanced). In Exp. 2
"the effect of DC stress consistently exceeded that of AC stress"; in Exp. 3 HCI dominated falling edges.
16 nm; recovery figures quoted correctly in the paper.

---------------------------------------------------------------------------------------------------

## 3. Ranked findings that change the project

**F1 (high). The dynamic-stress weight 0.1 (WP224, 90 nm) is contradicted by all 28 nm measurements.**
Same-node evidence: Coutet Fig. 99 (1.10 V, 25 Hz/50 %: 0.95–1.0 × DC0 at RO-mean), Fig. 105 (worst-edge
0.65 × DC0), Fig. 103 (1.5 V: 50 MHz ≈ 25 Hz; 400/800 MHz 0.45–0.85), Fig. 114/103 (55 °C: no frequency
effect); Slimani XC7A35T (0.75–0.95 × DC0, RO mean); Li 2022 (≈ 0.95); Gehrer (all stress types within
0.19 pp of ~1 %); Cook ICFPT (≈ 0.6 at 500 MHz); Cook FPL 2024 (LUT targeted increment of a toggling RO ≈ 0.5 ×
const-0; routing ≈ 0); Bernstein (no frequency effect at 28 nm). Older nodes also give 0.55–1.0 (Stott FPL
0.61/0.56; Stott FPGA'10 ≈ 1.0 at worst edge). Recommended sourced range for the path-level weight at 28 nm:
**0.5–0.9, central ≈ 0.65 (Coutet Fig. 105)**, with the weight applied to κ·g (i.e. AC worst edge / DC worst
edge). Consequence: the "activity removes 33–90 % of the margin" result (paper l.1130, l.1375) shrinks to
roughly 10–50 %·(dynamic share) and the WP224 row should become a lower-bound sensitivity, not the headline.

**F2 (high). Absolute 28 nm drift: Coutet's model sits at the low end of independent data.** Measured/model:
Slimani (same XC7A35T die) ×1.4–1.5 at 35 °C and ×2.5 at 125 °C for DC0 (×2.3–4 for DC1); Li ×2.0; Gehrer
×0.55–0.7 (biased low by post-cool-down, all-stress medians); Cook (out of range) ×4.5–8. The paper's crosslab
table lists Slimani "×1.0 at 35 °C"; Slimani's DC0 curves (Figs. 6–7) give ×1.4–1.5 — correct the table and
the derived band (in-range band becomes ≈ ×0.55–2.0 with Slimani 35 °C at ×1.45 inside it; unchanged upper end).
Coutet's own DC1_exp also under-predicts his 1.1 V DC1 data by ~30–40 % (DC0 fine).

**F3 (high). κ applies to static stress only; the static bound holds at path level but not at RO-mean level.**
At 1.10 V the 25 Hz duty-cycled ROs drift as much as or more than the DC0 fit (Read −2.0…−2.3 % vs model DC0
−1.91 % at 115 °C) — the DC envelope is not an RO-level upper bound for duty-cycled stress — but their edges age
symmetrically (κ ≈ 1.0–1.1, Fig. 105; Stott 0.96–1.09), so the worst edge stays below the DC worst edge
(6.5 vs 10 ps). In `analyze_aged.py` a dynamic element gets w·κ·g; w must therefore be defined relative to the
DC worst edge (≈ 0.65), not as an RO-mean ratio (≈ 0.95), or κ must be set to ~1 for dynamic elements.

**F4 (medium). r ∈ [0.47, 0.67] has no 28 nm support; 28 nm data point lower.** Cook FPL 2024: local routing
adds 1.5 % (DC1) / 7.5 % (DC0) of the chain slowdown; toggling does not age routing measurably. The Stott value
in the YAML is a secondary reading; the primary gives 0.55–0.98 (FPGA'10) and 0.63–0.73 (FPL'10) for circuits
that include LUTs. Recommend: cite Stott primary figures, keep 0.47–0.67 as a 16/65 nm range, and add a
sensitivity with r ≈ 0.1–0.3 for 28 nm static routing (judgement; not computable from Cook's text).

**F5 (medium). No stress-frequency data near nominal voltage exists in Coutet.** Figs. 102–104 are 1.5 V only;
claims that Coutet's thesis "contains 28 nm stress-frequency data" relevant to nominal operation should say
"at Vnom+50 %". Near nominal, frequency independence rests on Slimani, Li, Bernstein (all 28 nm, ≤ 1.1–1.6 V).

**F6 (medium). Recovery statements in paper/main.tex need correction.** (a) Amouri "about 25 % after one day"
→ "up to ≈ 25 % for one sensor type (S1), 2–8 % for the others (Fig. 4)". (b) "Coutet observed recovery at
25–75 % duty and none under DC" misquotes MR 2023 p.5 (inference, and DC also recovers during the 96 s
hourly measurement). (c) "The 7-series measurements that looked for it found none" omits Slimani's own Fig. 8:
20–55 % recovery within 192 h unpowered on Artix-7 (Basys3); Cook/Gaskin/Gehrer measure only after cool-down,
so their "no recovery" concerns the slow component. (d) l.846 cites `cook2022` twice; the real-workload
recovery is Cook ICFPT 2022, a different paper.

**F7 (medium). Unused LUTs are DC0-stressed by default.** Cook PhD §4.1.3: Vivado writes INIT 0x00 into unused
LUTs and blank regions age like the shorted DC0 regions; Stott FPL: inactive LUTs age 0.41× DC0. Supports
counting non-SAIF elements as static; worth one sentence in the paper.

**F8 (medium). κ near nominal rests on a measurement the author deprecated.** Fig. 105 comes from the duty-cycle
extraction (Eqs. 96–98) which Coutet drops as imprecise (p.156–157); the 1.10 V curves are smooth and Stott's
65 nm DC0 value (1.56) corroborates, but this caveat belongs in the YAML/paper.

**F9 (low–medium). Bernstein 2017's 28 nm γ/Ea match Coutet's DC1/statistical values, not DC0's drift law.**
Supports the paper's existing argument (l.783) that DC0's γ = 1.23 V⁻¹ is suspiciously flat; add Bernstein as an
independent 28 nm data point (γ 17.2 V⁻¹, Ea 0.52 eV, Table 1, FIT basis, continuous-toggle stress).

**F10 (low). Cook FPL 2024 and Cook TRETS 2022 "nominal 0.95 V".** TRETS uses the XC7A35T −1L grade (0.95 V
nominal); FPL 2024's XC7S50 grade is not stated. Do not present either as 1.0 V-nominal data.

**F11 (low). Naouss 2026 text/figure inconsistency** (worst fall "near α = 50 %" vs Fig. 20a/Eq. 14 at α = 0);
our use follows Eq. 14, which matches the figure — fine; mention if Naouss is cited for "worst at 50 %".

**F12 (low). YAML `hours_per_device` vs >16,000 h.** Add a note that Coutet reports cold-bench data to
~16,000 h (p.159, p.178; Figs. 102–103, 114) although Table 22 prints 11,650 h.

**F13 (low). Prior art.** Aguirre-Morales 2018/2021 already combine per-LUT duty and frequency from simulation
with a measured (65 nm) law into a circuit failure time — name it as the precedent of the activity-aware
variant (currently cited only in the related-work paragraph).

---------------------------------------------------------------------------------------------------

## 4. Sources with unreadable/missing parts (for the owner)

* **coutet2020_thesis.pdf**: text layer fine; all data figures (Figs. 84, 95–105, 112–125) are raster images —
  numbers above are digitised readings (±0.15–0.3 pp, ±1 ps). Higher-resolution originals or the raw data would
  remove the reading uncertainty. pdfinfo reports a benign "Suspects object is wrong type" syntax warning.
* **bernstein2017_mr_mtol-28nm.pdf**: the HAL/OATAO deposit carries a **wrong cover page** (citation block for
  Montanelli et al., Journal of Turbomachinery 137(9)); the article text that follows is the correct MR paper.
  Figs. 8 and 10 (28 nm γ/Ea and FIT curves) are low-resolution; the 28 nm Zynq part number is not stated.
* **li2022_sensors_7series-aging.pdf**: Figs. 5–6 are small and lack a stated voltage per panel; Table 1
  (1.1 V, 373 K) and the figure labels (25/100 °C) conflict; part number not stated.
* **slimani2017_mr_artix7-ageing.pdf**: stress voltage and the exact part are not stated (Basys3 board only);
  Fig. 6 time axis ends ~240 h while durations elsewhere are 312/336 h.
* **gehrer2015_reconfig_ro-puf-aging-zynq.pdf**: Figs. 5 and 7 are low-resolution (y-range 0.988–1.0); only
  medians over all ROs are given.
* **zick2014_fpl_lut-burn-in.txt**: text layer has duplicated glyphs ("paaths", "simuultaneously") — readable;
  Fig. 6 values only via text.
* **babaei2026_tches_hotspot-aging-ultrascale.txt**: contains binary bytes (grep treats it as binary); text is
  readable with `grep -a`.
* **naouss2016_fpl_lut-nbti.txt**: figure axes garbled in the text layer; values read from text.
* **cook2024_fpl_lut-routing-aging-28nm.pdf**: fine; the total slowdown of the long stress ROs (needed to turn
  Table IV into a routing r) is not given anywhere in the paper or the PhD text.
* No source in my list was missing from `sources/`.
