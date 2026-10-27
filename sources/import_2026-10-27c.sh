#!/usr/bin/env bash
# Move the PDFs supplied on 2026-10-27 (third batch, incl. the three theses) into sources/.
set -u
cd "$(dirname "$0")"
n=0
if [ -e "../COUTET_JULIEN_2020.pdf" ]; then if [ -e "coutet2020_thesis.pdf" ]; then echo "skip (exists): coutet2020_thesis.pdf"; else mv -n -- "../COUTET_JULIEN_2020.pdf" "coutet2020_thesis.pdf" && n=$((n+1)); fi; fi
if [ -e "../NAOUSS_MOHAMMAD_2016.pdf" ]; then if [ -e "naouss2016_thesis.pdf" ]; then echo "skip (exists): naouss2016_thesis.pdf"; else mv -n -- "../NAOUSS_MOHAMMAD_2016.pdf" "naouss2016_thesis.pdf" && n=$((n+1)); fi; fi
if [ -e "../SOBAS_JUSTIN_2023.pdf" ]; then if [ -e "sobas2023_thesis.pdf" ]; then echo "skip (exists): sobas2023_thesis.pdf"; else mv -n -- "../SOBAS_JUSTIN_2023.pdf" "sobas2023_thesis.pdf" && n=$((n+1)); fi; fi
if [ -e "../1-s2.0-S002627142030408X-main.pdf" ]; then if [ -e "bender2020_mr_finfet-fpga-mtol.pdf" ]; then echo "skip (exists): bender2020_mr_finfet-fpga-mtol.pdf"; else mv -n -- "../1-s2.0-S002627142030408X-main.pdf" "bender2020_mr_finfet-fpga-mtol.pdf" && n=$((n+1)); fi; fi
if [ -e "../Amouri_Abdulazim.pdf" ]; then if [ -e "amouri2015_phd-kit_fpga-degradation.pdf" ]; then echo "skip (exists): amouri2015_phd-kit_fpga-degradation.pdf"; else mv -n -- "../Amouri_Abdulazim.pdf" "amouri2015_phd-kit_fpga-degradation.pdf" && n=$((n+1)); fi; fi
if [ -e "../713583_780381.pdf" ]; then if [ -e "altera-an950-2026.02.03_temperature-excursions.pdf" ]; then echo "skip (exists): altera-an950-2026.02.03_temperature-excursions.pdf"; else mv -n -- "../713583_780381.pdf" "altera-an950-2026.02.03_temperature-excursions.pdf" && n=$((n+1)); fi; fi
if [ -e "../altera-2025-reliability-monitoring-report-RR69.pdf" ]; then if [ -e "altera-rr69-2025_reliability-monitoring-report.pdf" ]; then echo "skip (exists): altera-rr69-2025_reliability-monitoring-report.pdf"; else mv -n -- "../altera-2025-reliability-monitoring-report-RR69.pdf" "altera-rr69-2025_reliability-monitoring-report.pdf" && n=$((n+1)); fi; fi
if [ -e "../ds923-virtex-ultrascale-plus.pdf" ]; then if [ -e "amd-ds923-v1.20_virtexusp-datasheet.pdf" ]; then echo "skip (exists): amd-ds923-v1.20_virtexusp-datasheet.pdf"; else mv -n -- "../ds923-virtex-ultrascale-plus.pdf" "amd-ds923-v1.20_virtexusp-datasheet.pdf" && n=$((n+1)); fi; fi
if [ -e "../JEP122H.pdf" ]; then if [ -e "jedec2016_jep122h_failure-mechanisms.pdf" ]; then echo "skip (exists): jedec2016_jep122h_failure-mechanisms.pdf"; else mv -n -- "../JEP122H.pdf" "jedec2016_jep122h_failure-mechanisms.pdf" && n=$((n+1)); fi; fi
if [ -e "../ug905-vivado-hierarchical-design-en-us-2023.2.pdf" ]; then if [ -e "amd-ug905-v2023.2_hierarchical-design.pdf" ]; then echo "skip (exists): amd-ug905-v2023.2_hierarchical-design.pdf"; else mv -n -- "../ug905-vivado-hierarchical-design-en-us-2023.2.pdf" "amd-ug905-v2023.2_hierarchical-design.pdf" && n=$((n+1)); fi; fi
if [ -e "../ug906-vivado-design-analysis-en-us-2026.1.pdf" ]; then if [ -e "amd-ug906-v2026.1_design-analysis.pdf" ]; then echo "skip (exists): amd-ug906-v2026.1_design-analysis.pdf"; else mv -n -- "../ug906-vivado-design-analysis-en-us-2026.1.pdf" "amd-ug906-v2026.1_design-analysis.pdf" && n=$((n+1)); fi; fi
if [ -e "../wp-01139-timing-model.pdf" ]; then if [ -e "intel-wp01139_fpga-timing-models.pdf" ]; then echo "skip (exists): intel-wp01139_fpga-timing-models.pdf"; else mv -n -- "../wp-01139-timing-model.pdf" "intel-wp01139_fpga-timing-models.pdf" && n=$((n+1)); fi; fi
if [ -e "../wp256.pdf" ]; then if [ -e "xilinx-wp256-v1.2_sub-40nm.pdf" ]; then echo "skip (exists): xilinx-wp256-v1.2_sub-40nm.pdf"; else mv -n -- "../wp256.pdf" "xilinx-wp256-v1.2_sub-40nm.pdf" && n=$((n+1)); fi; fi
if [ -e "../wp517-excursion-temps.pdf" ]; then if [ -e "amd-wp517-v1.0_excursion-temperatures.pdf" ]; then echo "skip (exists): amd-wp517-v1.0_excursion-temperatures.pdf"; else mv -n -- "../wp517-excursion-temps.pdf" "amd-wp517-v1.0_excursion-temperatures.pdf" && n=$((n+1)); fi; fi
if [ -e "../wp532-mlcae-mlde.pdf" ]; then if [ -e "amd-wp532-v1.0_ml-routing-delay-estimation.pdf" ]; then echo "skip (exists): amd-wp532-v1.0_ml-routing-delay-estimation.pdf"; else mv -n -- "../wp532-mlcae-mlde.pdf" "amd-wp532-v1.0_ml-routing-delay-estimation.pdf" && n=$((n+1)); fi; fi
echo "moved: $n files"
bash verify_theses.sh
sha256sum -c --ignore-missing PDF_SHA256SUMS >/dev/null && echo "literature hashes OK"
