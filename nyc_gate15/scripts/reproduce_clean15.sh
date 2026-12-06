#!/usr/bin/env bash
# Clean-clone reproduction of NYC Gate 1.5 (stage B selection, R1/R2 decision, stage D evaluation, audits).
# Raw OSM snapshots are linked read-only; Gate 1 frozen inputs (proxy segments, June TLC surface) are copied from
# the working copy (their own clean reproduction is documented in nyc_gate1/NYC_GATE1_REPRODUCTION_AUDIT.md).
set -euo pipefail
SRC=$(cd "$(dirname "$0")/../.." && pwd); DST=${1:?target dir}; BR=${2:-$(git -C "$SRC" branch --show-current)}
PY=${PY:-$HOME/venv_nyc/bin/python}
[ -e "$DST" ] && [ -n "$(ls -A "$DST")" ] && { echo "refusing: $DST exists and is not empty" >&2; exit 1; }
git clone -q --branch "$BR" "$(git -C "$SRC" remote get-url origin)" "$DST"
R="$DST/street-hail-taxi"; mkdir -p "$R/data/raw" "$R/data/processed/nyc_gate1"
ln -s "$SRC/data/raw/nyc_gate1" "$R/data/raw/nyc_gate1"
for f in segments_nyc.parquet counts_2016-06.parquet; do cp "$SRC/data/processed/nyc_gate1/$f" "$R/data/processed/nyc_gate1/"; done
rm -f "$R"/data/processed/nyc_gate15/*.npz "$R"/data/processed/nyc_gate15/*.npy
cd "$R/nyc_gate15/scripts"
$PY select_gate15.py; $PY decide_primary_gate15.py; $PY evaluate_gate15.py; $PY audit_gate15.py
echo REPRO15_DONE
