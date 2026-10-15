#!/usr/bin/env bash
# Download the three primary-source theses from HAL and verify their hashes.
set -euo pipefail
cd "$(dirname "$0")/.."
curl -sSL -o sources/coutet2020_thesis.pdf https://theses.hal.science/tel-03352879/document
curl -sSL -o sources/naouss2016_thesis.pdf https://theses.hal.science/tel-01412351/document
curl -sSL -o sources/sobas2023_thesis.pdf  https://theses.hal.science/tel-04400829/document
sha256sum -c sources/SHA256SUMS
