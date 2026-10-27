#!/usr/bin/env bash
# Verify the three theses against sources/THESIS_HASHES (byte hash, or text hash from page 2 on).
set -u
cd "$(dirname "$0")"
rc=0
for f in coutet2020_thesis.pdf naouss2016_thesis.pdf sobas2023_thesis.pdf; do
  if [ ! -e "$f" ]; then echo "$f: MISSING"; rc=1; continue; fi
  b=$(sha256sum "$f" | cut -d' ' -f1)
  if grep -q "^bytes  $b  $f$" THESIS_HASHES; then echo "$f: OK (bytes)"; continue; fi
  if command -v pdftotext >/dev/null; then
    t=$(pdftotext -f 2 "$f" - | sha256sum | cut -d' ' -f1)
    if grep -q "^text  $t  $f$" THESIS_HASHES; then echo "$f: OK (text from page 2; cover page re-stamped by HAL)"; continue; fi
  fi
  echo "$f: FAILED"; rc=1
done
exit $rc
