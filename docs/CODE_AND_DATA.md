# Public code and data of the papers in our list (search of 2026-10-17)

Purpose: for every paper we rely on, record whether the authors released code or measurement
data, where (pinned commit / DOI / file hash), under which license, and what it can do for our
model. `bash scripts/fetch_external.sh` downloads everything below into `external/`
(git-ignored); nothing here is an input of the studies until an analysis script says so.

Search method: the GitHub search API is not reachable from this session, so repositories were
found through the papers themselves (code links in the text), the authors' group pages, Exa web
search (queries per paper and per group) and figshare/arXiv; every repository was then checked
with `git ls-remote` and a clone. "Not found" means not found by this search, not "does not
exist"; where a paper states its data policy, the statement is quoted.

## 1. Released code or data

| Paper (our list / related) | Repository or dataset | Pinned | License | Content | Use for us |
|---|---|---|---|---|---|
| Lanzieri et al., arXiv:2412.15720 and 2407.06643 (XFEL, 298 XC6VLX130T, 40 nm, field-aged since 2017); cited in PUBLISHABILITY §3b | figshare 10.6084/m9.figshare.29950100.v1 (winter 2023 / summer 2024 shutdown campaigns); 10.6084/m9.figshare.29949176.v1 (continuous monitoring 2024) | sha256 in `fetch_external.sh` | CC BY 4.0 | RO counts: 285 devices x 100 ROs x 100 samples per campaign; continuous: 300 devices, 2352 ROs, 2024-01-20..2024-10-28 | **Reproduced** (§2): our weak independent field check now rests on raw data, not on paper numbers |
| Cook et al., TRETS 2022 (`cook2022_trets_nonuniform-aging-short-circuits.pdf`), also basis of Gaskin FPL 2020 | github.com/byuccl/short_circuit_aging | 977da82 | MIT | RapidWright library that writes Vivado checkpoints with configuration short circuits (Vivado 2018.3) | Method only; needs a board to age. Confirms the paper's XC7A35T flow; no measurement data |
| Hesselbarth et al., HOST 2018, "Large Scale RO PUF Analysis over Slice Type, Evaluation Time and Temperature on 28nm Xilinx FPGAs" (related, not in `sources/`) | github.com/Fraunhofer-AISEC/fpga-ro-data | f7ce26a | not stated in README | HDF5 (git-lfs): 217 **XC7A35T-1CPG236C** (our part), 1600 ROs, 4 placements; temperature set 50 devices 5-55 degC (4 x 84 MB); evaluation-time set (4 x 653 MB); placement CSVs with slice type (SLICEL/SLICEM) and X/Y | Fresh (unaged) silicon on our exact part: die-to-die and within-die spread of RO delay (population factor, finding A4) and temperature coefficient; to compare with the Vivado delay of the same RO (needs a Vivado run, see §3) |
| HOST 2019 (IEEE Xplore 8740832), Ulm University, 20 Zybo boards XC7Z010-1CLG400C (28 nm 7-series fabric) (related) | github.com/IFM-Ulm/ro-pr-fw; data: OPARU 10.18725/OPARU-14107 | b091f03 | GPL-3.0 | Vivado Tcl partial-reconfiguration flow, `fw8_extract_delays` (Vivado net delays of every RO), MATLAB `import_netdelays.m`; data on OPARU (not downloaded yet) | Only public set found that pairs **Vivado-reported** RO delays with measured silicon on a 28 nm Xilinx part - the "Vivado vs silicon" gap Sobas reports for 16 nm (50-70 %) |
| Babaei & Koch, FCCM 2024 (ManAge); same group as `babaei2026_tches_hotspot-aging-ultrascale.pdf` | github.com/FPGA-Research-Manchester/ManAge | 7858997 | Apache-2.0 | Vivado-Tcl + Python flow for fine-grained delay characterisation of UltraScale+ (xczu3eg/7eg/9eg architecture models, 131 MB); no measurement data | Uses Vivado only (fits our tool rule); needs a board to measure. Reference for how per-PIP/LUT delays are isolated on 16 nm |
| GoAhead (Koch group) | github.com/FPGA-Research-Manchester/GoAhead | 25eb637 | see repo | placement/routing constraint tool used by the group | method only |
| Maiti et al., HOST 2010 (Spartan-3E, 90 nm) (related) | github.com/patrickschaumont/ropuf_host2010 | d3d8d3d | not stated | 193 chips x 512 ROs x 100 samples (Hz), fixed CLB map | Old node; only for spread statistics method, not for parameters |
| Khaleghi 2019 (`khaleghi2019_tvlsi_routing-aging.pdf`), Ghavami 2021 MAPLE (`ghavami2021_fpl_maple.pdf`) | COFFE github.com/vaughnbetz/COFFE (0987102); VTR github.com/verilog-to-routing/vtr-verilog-to-routing (8d2f389) | pinned | see each repo | the open-source tools these simulation papers built on; the papers' own aging extensions and DNN models were not found | Open-source tools: **not used in our flow** (Vivado-only rule); listed only so that the papers' numbers can be traced |

## 1b. Added 2026-10-17 (second review, details in `docs/RELATED_CODE_REVIEW_2026-10.md`)

| Source | Pinned / hash | License | Content | Use |
|---|---|---|---|---|
| f4pga/prjxray-db | 0a0added | CC0 | Vivado 2017.2 (-1) timing export for 7 series: per-PIP and per-site-pin delays (4 corners), SDF cell arcs | `scripts/analyze_prjxray_pins.py`: LUT pin delay is a site-pin attribute of Vivado's model |
| Fraunhofer full archive (S3) | sha256 211efac4...0290, 3.0 GB | not stated | both campaigns incl. 217-device evaluation-time set | `scripts/analyze_fraunhofer_campaigns.py` |
| OPARU-14107 `new_ro_csv.zip` | sha256 91e47e17...1d23 | CC BY 4.0 | counts + reference counts + slice X/Y, 19 usable Zybo boards x 3800 ROs; **no Vivado delays** (correction of §3 item 2) | `scripts/analyze_oparu.py` |
| Xilinx WP224, WP256; UG116 rev 10.20; Altera 2025 reliability report | URLs in `paper/references.bib` | vendor copyright | vendor ageing / HTOL statements | vendor paragraph of the paper |

Correction to §1: the ManAge "architecture models" contain routing graphs only, no delays.

## 2. Analysis done here: XFEL field data (`scripts/analyze_xfel.py`)

| Quantity | Paper | Recomputed from raw data | Note |
|---|---|---|---|
| Shutdown pair winter 2023 -> summer 2024, median over ROs | -0.0496 % (arXiv:2412.15720 p.4) | **-0.0496 %** (28 500 ROs, 285 devices) | exact match |
| same, per-device median, 5-95 % | - | -0.068 .. -0.031 %; 100 % of devices slower | every device degraded |
| repeatability (sd of 100 samples / median) | - | 0.015 % | the shift is ~3x the single-RO noise, ~200x the noise of a device median |
| Continuous, first vs last 30 of 281 days | -0.064 % (p.6, EWMA trend) | -0.0705 % (2352 ROs, 300 devices; plain medians) | same magnitude; method differs (no EWMA), mean -0.25 % is pulled by a few outliers |

Conclusion for the paper: the "independent field check" of PUBLISHABILITY §3b is reproducible
from the published raw data; its limits (40 nm Virtex-6, no temperature/voltage record in the
files, increments only) are unchanged. The data contain no temperature column, so a
temperature correction cannot be done from them.

## 2b. Analysis done here: Fraunhofer fresh-RO data on XC7A35T (`scripts/analyze_fraunhofer.py`)

Input: the four `ro_frequency_temperature/*.hdf5` files fetched by the user (git-lfs; SHA-256 of
LEFT-LOWER = the LFS oid ab958e84...). 50 devices per bitstream, 1600-1696 ROs, ambient
5-55 degC, 101 repetitions. Relative quantities only (the RO and counter are the paper's).

| quantity | LEFT-LOWER | LEFT-UPPER | RIGHT-LOWER | RIGHT-UPPER |
|---|---|---|---|---|
| repeatability (SD of 101 repetitions) | 0.013 % | 0.013 % | 0.013 % | 0.013 % |
| within-die SD of RO frequency, 25 degC | 1.23 % | 0.91 % | 1.09 % | 0.94 % |
| die-to-die SD of the device mean, 25 degC | 3.69 % | 3.62 % | 3.68 % | 3.61 % |
| device mean, 95 % / 5 % quantile | 1.125 | 1.124 | 1.124 | 1.123 |
| d ln f / dT, median (5-95 %), %/degC | +0.0056 (-0.005..+0.017) | +0.0063 | +0.0052 | +0.0065 |
| f(55 degC) / f(5 degC), median | 1.003 | 1.003 | 1.002 | 1.003 |
| SLICEM / SLICEL frequency in one device | 0.986 | - (SLICEL only) | 0.992 | - |

What this gives the paper:
- **Fresh process spread vs ageing margin.** Between devices of our part the fresh RO speed
  spreads by 12 % (5-95 %), i.e. +-6 % around the median, against an ageing margin of 3-7 %
  (20 y, 100 degC, 1.05 V). Vivado's Slow corner already covers the process spread; the
  ageing margin comes on top of it. The paper can cite this as measured context for the size
  of the margin (one RO design, 50 devices, one lot is not stated).
- **Temperature.** At ambient 5-55 degC the frequency is almost flat and slightly *rises* with
  temperature (+0.3 % over 50 K): no evidence of a strong fresh-delay temperature term at
  these temperatures on this part. Caveat: ambient, not junction temperature, and nominal
  voltage; it says nothing about the ageing activation energy.
- **Within-die spread** (0.9-1.2 % SD) is small against die-to-die (3.6 %), so the choice of
  path location within one die matters less than the device.
- Not usable for: ageing (fresh devices only), and for a Vivado-vs-silicon ratio until the RO
  of the paper is rebuilt in Vivado (section 3, item 1).

## 3. Analyses that need the user's Vivado (proposed, not run)

1. **Vivado delay of the Fraunhofer ROs on XC7A35T.** The placement CSVs give slice and X/Y of
   all 1600 ROs. Re-implementing the RO (structure from HOST 2018) at those sites and reading
   `report_timing` gives the Vivado delay per RO; with the measured frequencies this yields the
   Vivado-vs-silicon ratio on our part (Sobas found 50-70 % of Vivado's best case on 16 nm) and
   the within-die spread to compare with our population factor (x1.31 for 90 %). Requires the
   RO netlist of the paper (not in the repository: to be built from the paper's description).
2. **Ulm data (OPARU).** Download the OPARU archive; it already contains Vivado net delays and
   measured RO frequencies for 20 XC7Z010 devices, so the same ratio can be computed without a
   new Vivado run. To be done once the archive is fetched (size unknown).

## 4. Searched, no code or data found

| Paper | Finding |
|---|---|
| Coutet thesis 2020, Coutet et al. MR 2023 (model source) | no repository or data set found |
| Sobas & Marc, Micromachines 15(1) 19, 2024 | "Data are contained within the article. For reasons of confidentiality, we cannot provide any further details on the data." |
| Naouss et al. MR 2026 | data confidential (statement in the paper) |
| Li et al., Micromachines 2022 (PMC9227486), 24 7-series devices | no data availability statement, no repository |
| Slimani et al. MR 2017; Gehrer; Amouri 2012/2014; Kiamehr; Ebrahimi; Kobayashi; Stott; Mahapatra; Babaei TCHES 2026 | not found (for Babaei the group's public tool is ManAge above) |
| Ghavami 2021 (MAPLE) | DNN models / SPICE data not released; built on COFFE + VTR (above) |

Related but outside our list, found during the search: GNN4REL (Alrahis et al., TCAD 2022,
github.com/lilasrahis/GNN4REL, f836fc1) - ASIC 14 nm FinFET path degradation, not FPGA; not used.

## 5. Re-running

```
bash scripts/fetch_external.sh            # code + XFEL + Fraunhofer temperature HDF5 (git-lfs)
bash scripts/fetch_external.sh --all      # + 2.6 GB Fraunhofer evaluation-time set, ManAge, Maiti, VTR
pip install pandas pyarrow h5py           # analysis only
python3 scripts/analyze_xfel.py
python3 scripts/analyze_fraunhofer.py
```
The Fraunhofer HDF5 files are git-lfs objects; the cloud session could not download them
(proxy refuses LFS for repositories outside the session), so they have to be fetched on the
user's machine.
