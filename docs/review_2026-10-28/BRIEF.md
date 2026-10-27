# Brief for the reviewers of 2026-10-28

Repository: /home/claude/critical_path_lifetime (read-only for you, except your own report file).
Paper under review: paper/main.tex (LaTeX source; compiled PDF paper/main.pdf, 28 pages). It claims an
activity-aware end-of-life timing margin for FPGA paths (Artix-7 28 nm xc7a35t, Zynq UltraScale+ 16 nm xczu3eg)
from measured ring-oscillator BTI data (Coutet 2020 thesis, Sobas 2023 thesis and papers) applied to Vivado
static timing, with a Monte Carlo/Sobol uncertainty budget. Study records behind every number:
studies/<ID>_<slug>/REPORT.md + CSV (index: studies/INDEX.csv). Analysis code: scripts/s1[3-9]*.py,
scripts/s2[01]*.py, src/fpga_aging/, vivado/local_run/*.py and *.tcl. Parameters: params/*.yaml.
Sources: sources/txt/*.txt (text extractions of the PDFs in sources/*.pdf; sources/INDEX.md has the metadata).
Tables or figures that are images in the PDF are missing from the .txt: render the PDF page
(pdftoppm -f N -l N -r 150 -png <pdf> <scratch prefix>) and look at it with the Read tool when a number matters.

Rules (from the owner):
- Do not guess or estimate. Every statement in your report must rest on a quote with file and line number
  (sources/txt/<file>:<line>) or page, or on a computation you ran (give the command/code).
- Read your assigned sources line by line, completely. For very long reference manuals, read every section that
  bears on the paper's method or claims, and say which sections you read.
- Do not read docs/review_2026-10-27/ (earlier reviews) - form your own view.
- Write only your own report file: docs/review_2026-10-28/<your file name>.md. English. Do not edit anything else,
  do not commit.

Your report must contain:
1. Per source: one paragraph with the facts relevant to this work (numbers with units, conditions, page/line).
2. Claim check: every sentence of paper/main.tex that cites or relies on one of your sources - quote the sentence,
   quote the source, verdict (correct / imprecise / wrong / unsupported) and the fix.
3. Missing: results in your sources that the paper should use or answer and does not (with quotes).
4. Simulation/analysis needs: is further work needed for the paper's claims to stand? For each item: what exactly,
   whether it can be done with Vivado/xsim alone (no board) or only analytically, and what it would change.
   Say explicitly when you find that nothing more is needed.
5. Referee verdict from your angle: novelty, correctness, significance; major and minor issues.
Return to the caller a summary of at most 400 words with the most important findings.
