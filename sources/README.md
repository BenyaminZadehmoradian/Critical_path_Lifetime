# Primary sources

The PDFs are not committed (copyright). Run `scripts/fetch_sources.sh` to download
them into this folder, then check them with `bash sources/verify_theses.sh` (HAL re-stamps the cover page, see THESIS_HASHES).

| File | Source | URL |
|---|---|---|
| `coutet2020_thesis.pdf` | J. Coutet, PhD thesis, Univ. Bordeaux, 2020 (NNT 2020BORD0130) | https://theses.hal.science/tel-03352879 |
| `naouss2016_thesis.pdf` | M. Naouss, PhD thesis, Univ. Bordeaux, 2016 (NNT 2016BORD0159) | https://theses.hal.science/tel-01412351 |
| `sobas2023_thesis.pdf` | J. Sobas, PhD thesis, Univ. Bordeaux, 2023 | https://theses.hal.science/tel-04400829 |

Papers cited but not downloadable here (metadata verified on Crossref):

- Naouss & Marc, FPL 2016, doi:10.1109/FPL.2016.7577328
- Coutet, Marc & Clément, Microelectron. Reliab. 146:115007, 2023, doi:10.1016/j.microrel.2023.115007
- Sobas & Marc, Micromachines 15(1):19, 2024, doi:10.3390/mi15010019
- Sobas & Marc, Microelectron. Reliab. 150:115065, 2023, doi:10.1016/j.microrel.2023.115065
- Sobas & Marc, Microelectron. Reliab. 179:116048, 2026, doi:10.1016/j.microrel.2026.116048

Literature PDFs (local only): see `INDEX.md`. PDFs supplied on 2026-10-27 in the project root are moved here
with `bash sources/import_2026-10-27.sh`. Older ones: rename the files as supplied with
`bash sources/rename_sources.sh` and verify with `sha256sum -c PDF_SHA256SUMS` (inside `sources/`).
