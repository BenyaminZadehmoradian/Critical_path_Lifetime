# Manifest copies of the Vivado studies on the user's machine

`<run id>.json` is a byte-for-byte copy of `vivado/local_run/runs/<run id>/MANIFEST.json` from the
user's machine (staged 2026-10-27 for the retroactive study records, scripts/retro_records.py). The
study directories themselves (Vivado outputs, SAIFs) stay on the user's machine; these copies carry the
code commit, the input and output SHA-256, the tool version and the status of each study.
