#!/usr/bin/env bash
# Full NYC Open Data export of "2016 Yellow Taxi Trip Data" (uacg-pexx; Jan-Jun rows carry pickup/drop-off
# coordinates). Streams the CSV once, stores it gzip-compressed, records SHA-256 of the uncompressed stream.
set -euo pipefail
D="$(cd "$(dirname "$0")/../.." && pwd)/data/raw/nyc_gate1/tlc"; mkdir -p "$D"
URL="https://data.cityofnewyork.us/api/views/uacg-pexx/rows.csv?accessType=DOWNLOAD"
T0=$(date -u +%Y-%m-%dT%H:%M:%SZ)
curl -sS --retry 3 "$URL" | tee >(sha256sum | cut -d' ' -f1 > "$D/uacg-pexx_rows.csv.sha256") >(wc -c > "$D/uacg-pexx_rows.csv.bytes") | gzip -1 > "$D/uacg-pexx_rows.csv.gz"
sleep 5
printf '{"source":"NYC Open Data export uacg-pexx (2016 Yellow Taxi Trip Data)","url":"%s","accessed_utc_start":"%s","accessed_utc_end":"%s","path":"data/raw/nyc_gate1/tlc/uacg-pexx_rows.csv.gz","bytes_uncompressed":%s,"sha256_uncompressed":"%s","terms":"NYC Open Data Terms of Use"}\n' "$URL" "$T0" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$(cat "$D/uacg-pexx_rows.csv.bytes")" "$(cat "$D/uacg-pexx_rows.csv.sha256")" >> "$D/../acquisition_ledger.jsonl"
echo DONE
