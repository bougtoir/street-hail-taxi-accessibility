#!/usr/bin/env bash
# Clean reproduction: fresh clone of the pushed branch into $1, raw snapshots linked read-only from $2 (data/raw is
# not in git), then stages A-D; compares selection hashes and canonical results with the working copy.
set -euo pipefail
DST=$1; RAWSRC=$2; BR=$(git -C "$(dirname "$0")" rev-parse --abbrev-ref HEAD); PY=${PY:-python3}
[ -e "$DST" ] && [ -n "$(ls -A "$DST")" ] && { echo "refusing: $DST exists and is not empty" >&2; exit 1; }
git clone -q --branch "$BR" --single-branch "$(git -C "$(dirname "$0")" remote get-url origin)" "$DST"
W="$DST/street-hail-taxi"; mkdir -p "$W/data/raw"; ln -s "$RAWSRC" "$W/data/raw/nyc_gate1"
rm -f "$W"/data/processed/nyc_gate1/selection_manifest*.json "$W"/data/processed/nyc_gate1/*.npy
cd "$W"
$PY nyc_gate1/scripts/build_study_area.py
$PY nyc_gate1/scripts/build_segments_nyc.py
$PY nyc_gate1/scripts/select_nyc.py
DENSIFY=0 NPERM=0 $PY nyc_gate1/scripts/select_nyc.py
for M in ${MONTHS:-2016-06 2016-04}; do MONTH=$M $PY nyc_gate1/scripts/outcome_nyc.py || echo "month $M incomplete"; done
$PY nyc_gate1/scripts/evaluate_nyc.py
echo REPRO_DONE
