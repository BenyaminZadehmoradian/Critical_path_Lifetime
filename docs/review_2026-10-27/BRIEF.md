# Brief for the deep review of 2026-10-27

Repository: /home/claude/critical_path_lifetime (branch restructure-and-verify). Read-only for reviewers
except your own report file in docs/review_2026-10-27/.

## The project in short
Goal: estimate the end-of-life timing margin (and lifetime) of the critical paths of real FPGA designs
under BTI/HCI ageing, for AMD Artix-7 (28 nm planar, xc7a35tcpg236-1) and Zynq UltraScale+ (16 nm FinFET,
xczu3eg-sbva484-1-i). Constraints set by the owner: only the owner's Vivado 2025.2.1 tools in the flow
(no open-source EDA), no FPGA board (no new silicon measurements), every number from an official
document, a cited paper or our own simulation; nothing guessed. One paper is the target.

Method: measured same-node drift models (Coutet 2020 thesis for Artix-7 28 nm, DC0/DC1 model with
voltage/temperature acceleration; Sobas 2023 thesis for Zynq UltraScale+ 16 nm) give the relative delay
drift g of a ring oscillator (RO) after 20 years at 100 degC and maximum supply. g is mapped to path
delays with kappa = 1.56 (edge asymmetry, from Coutet Fig. 105) and r = 0.57 (routing/logic degradation
ratio, range 0.47-0.67), plus f_RO (routing share of the RO) and the 7-series LUT-pin booking move. Path
element delays come from Vivado report_timing of implemented designs (11 designs, several studies).
Activity-aware variant: xsim functional simulation -> SAIF -> static probability per net; nets with
SP<=0.05 or >=0.95 are "static" (weight 1), others "dynamic" (weight 0.1 from Xilinx WP224, 90 nm);
study S2 adds weight models Sobas 1/3, Naouss 2026 duty law (65 nm). Results: static-bound margin about
4-5 % of the period at 28 nm and 1.2-1.6 % at 16 nm; activity removes 7-90 % of it depending on the
weight model; idle returns to the static bound. Studies S1-S12 (docs/STUDY_PLAN_2026-10-24.md, results
section) cover simulation length, seeds, mixes, mitigation, vectorless activity, self-heating, voltage
grades, clock tree (out of context: clock path is only an estimate), worst path beyond 100 paths.
Open: an unexplained 0.30 ns 7-series LUT arc class in Vivado; the dynamic-stress weight is the
dominant uncertainty; Coutet thesis Figs. 98-104 contain 28 nm duty-cycle and stress-frequency data
(not yet extracted); no silicon validation.

## Where things are
- Literature PDFs: sources/*.pdf (index with citations and planned use: sources/INDEX.md; the three
  theses: sources/coutet2020_thesis.pdf, naouss2016_thesis.pdf, sobas2023_thesis.pdf).
- Full text already extracted: sources/txt/<same name>.txt (pdftotext -layout; two scanned patents
  OCR'd). For figures and tables render the page: pdftoppm -f N -l N -r 150 -png file.pdf out, then view
  the PNG with the Read tool. Work in the scratchpad /tmp/claude-0/-home-claude/a84bc438-85ca-5379-a102-ef8f1a45f1e5/scratchpad.
- Earlier reviews: docs/LITERATURE_REVIEW_2026-10.md (51 papers), docs/review_2026-10-26/A_literature.md,
  B_code.md, C_ai_industry.md, docs/PUBLISHABILITY.md, docs/IDEA_AUDIT_2026-10.md, docs/VERIFICATION.md.
- Method and sources of every step: docs/OFFICIAL_METHOD_MAP.md; parameters: params/*.yaml (each with
  derivation and source); code: src/, scripts/, vivado/local_run/*.py and *.tcl; paper: paper/*.tex,
  paper/references.bib; book (Persian): book/*.md; results: results/, docs/STUDY_PLAN_2026-10-24.md.

## Rules for reviewers
- Read the full text, not the abstract: methods, tables, figure captions, equations, conclusions.
  Quote page/section/equation/table numbers for every number you report.
- Never invent a number, citation or URL. If a text layer is broken or a figure is unreadable, say so.
- Distinguish: what the source states / what you computed from it / your judgement.
- For every source say concretely what it means for THIS project: parameter, validation, counter-
  argument, new study, or irrelevant.
- No implementation, no changes to the repository other than your report file.
