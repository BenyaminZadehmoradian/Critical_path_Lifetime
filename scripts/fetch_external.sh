#!/usr/bin/env bash
# Fetch the public code and data released with papers of our literature list
# (docs/CODE_AND_DATA.md) into external/ (git-ignored), at pinned commits / fixed files,
# and verify every downloaded data file against its SHA-256.
#
# Usage (repository root):
#   bash scripts/fetch_external.sh            # code repos + XFEL data (~40 MB) + Fraunhofer temperature data (4 x 84 MB, git-lfs)
#   bash scripts/fetch_external.sh --all      # also Fraunhofer evaluation-time data (4 x 653 MB) and the large repos (VTR, ManAge, Maiti CSVs)
#   bash scripts/fetch_external.sh --no-lfs   # skip every git-lfs download
#
# Nothing here is run by the studies; the files are inputs for docs/CODE_AND_DATA.md analyses.
set -euo pipefail

ALL=0; LFS=1
for a in "$@"; do
    case "$a" in
        --all) ALL=1 ;;
        --no-lfs) LFS=0 ;;
        *) echo "unknown option $a" >&2; exit 2 ;;
    esac
done

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
EXT="$ROOT/external"
mkdir -p "$EXT/repos" "$EXT/data"

# name | url | pinned commit | large (only with --all)
REPOS=(
"short_circuit_aging|https://github.com/byuccl/short_circuit_aging|977da8216c9114c4c42d576fae9a4c543e57dd4e|0"
"fpga-ro-data|https://github.com/Fraunhofer-AISEC/fpga-ro-data|f7ce26a1dcfef59c052a095cb33474853236dee6|0"
"ro-pr-fw|https://github.com/IFM-Ulm/ro-pr-fw|b091f035c1fdf0baa758894a89cf43aaea4cd68a|0"
"GoAhead|https://github.com/FPGA-Research-Manchester/GoAhead|25eb6374bfda5c6f87d3e82728477e55691f164b|0"
"COFFE|https://github.com/vaughnbetz/COFFE|098710234df938655ff3e9261434c46d4f5b3990|0"
"ManAge|https://github.com/FPGA-Research-Manchester/ManAge|7858997f5e534fe2e1d1b8b70ec896959c88536d|1"
"ropuf_host2010|https://github.com/patrickschaumont/ropuf_host2010|d3d8d3d02088673fd782f83c35d67c0e639f07ae|1"
"vtr-verilog-to-routing|https://github.com/verilog-to-routing/vtr-verilog-to-routing|8d2f38937c873df532ae855a31481704acdca08d|1"
"prjxray-db|https://github.com/f4pga/prjxray-db|0a0addedd73e7e4139d52a6d8db4258763e0f1f3|0"
)

# file | url | sha256
DATA=(
"xfel_winter_shutdown_2023.parquet|https://ndownloader.figshare.com/files/57315080|fa0e5275e49dd1d0a4f9000a11ade5d584a07c8899e4088cd68ec8c79e6f1545"
"xfel_summer_shutdown_2024.parquet|https://ndownloader.figshare.com/files/57315077|24a46cfacc9aa4fd08def7a08d0ddcfd745763a63a76d0a5343a5769fcfcf2b6"
"xfel_continuous_2024.parquet|https://ndownloader.figshare.com/files/57309296|e51a9de9af4a995fc918b0039a6bf2e9f46b1f9a0d41b63c70b2227dcc69d703"
)

# large data (only with --all): file | url | sha256 | unzip into
LARGE=(
"fraunhofer_s3/2018_fpga_ro_frequency.zip|https://s3.eu-central-1.amazonaws.com/aisecresearchdata/2018fpga-ro-data/2018_fpga_ro_frequency.zip|211efac4c8c83f47b020444afbf5da8da1cdb95a6262b12a428998c2d8cd0290"
"oparu14107/new_ro_csv.zip|https://oparu.uni-ulm.de/bitstreams/64ba82dd-1208-45a2-bae6-129137f460e1/download|91e47e17677330dd66af4d91a3a85ad686fcc1372302a7ca9cb014cee6a41d23"
)

for entry in "${REPOS[@]}"; do
    IFS='|' read -r name url commit large <<<"$entry"
    if [[ "$large" == 1 && "$ALL" == 0 ]]; then echo "skip  $name (large, use --all)"; continue; fi
    dir="$EXT/repos/$name"
    if [[ ! -d "$dir/.git" ]]; then
        GIT_LFS_SKIP_SMUDGE=1 git clone -q "$url" "$dir"
    fi
    git -C "$dir" fetch -q origin "$commit" 2>/dev/null || true
    GIT_LFS_SKIP_SMUDGE=1 git -C "$dir" -c advice.detachedHead=false checkout -q "$commit"
    echo "ok    $name @ ${commit:0:7}"
done

if [[ "$LFS" == 1 && -d "$EXT/repos/fpga-ro-data/.git" ]]; then
    if git lfs version >/dev/null 2>&1; then
        inc="2018_fpga_ro_frequency/ro_frequency_temperature/*"
        [[ "$ALL" == 1 ]] && inc="$inc,2018_fpga_ro_frequency/ro_frequency_evaluation_time/*"
        git -C "$EXT/repos/fpga-ro-data" lfs pull --include "$inc"
        echo "ok    fpga-ro-data lfs ($inc)"
    else
        echo "WARN  git-lfs not installed: fpga-ro-data HDF5 files stay as pointers" >&2
    fi
fi

for entry in "${DATA[@]}"; do
    IFS='|' read -r file url sha <<<"$entry"
    out="$EXT/data/$file"
    [[ -f "$out" ]] || curl -fsSL -o "$out" "$url"
    got="$(sha256sum "$out" | cut -d' ' -f1)"
    if [[ "$got" != "$sha" ]]; then echo "FAIL  $file sha256 $got != $sha" >&2; exit 1; fi
    echo "ok    $file"
done
if [[ "$ALL" == 1 ]]; then
    for entry in "${LARGE[@]}"; do
        IFS='|' read -r file url sha <<<"$entry"
        out="$EXT/data/$file"; mkdir -p "$(dirname "$out")"
        [[ -f "$out" ]] || curl -fsSL -o "$out" "$url"
        got="$(sha256sum "$out" | cut -d' ' -f1)"
        if [[ "$got" != "$sha" ]]; then echo "FAIL  $file sha256 $got != $sha" >&2; exit 1; fi
        (cd "$(dirname "$out")" && unzip -oq "$(basename "$out")")
        echo "ok    $file (unzipped)"
    done
else
    echo "skip  Fraunhofer full archive (3.0 GB) and OPARU new_ro_csv (0.56 GB): use --all"
fi
echo "done: $EXT"
