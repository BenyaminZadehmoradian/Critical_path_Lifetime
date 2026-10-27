#!/usr/bin/env bash
# Move the three patents supplied on 2026-10-27 into sources/.
set -u
cd "$(dirname "$0")"
n=0
mvp() { if [ -e "../$1" ]; then if [ -e "$2" ]; then echo "skip (exists): $2"; else mv -n -- "../$1" "$2" && n=$((n+1)); fi; fi; }
mvp US8977998.pdf azizi2015_patent-us8977998_eol-pessimism-removal.pdf
mvp US12216150.pdf subbareddy2025_patent-us12216150_on-die-aging-timing.pdf
mvp US7979834.pdf duong2011_patent-us7979834_timing-degradation-prediction.pdf
echo "moved: $n files"
sha256sum -c --ignore-missing PDF_SHA256SUMS >/dev/null && echo "literature hashes OK"
