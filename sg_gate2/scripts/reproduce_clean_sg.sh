#!/usr/bin/env bash
# Clean-clone reproduction of SG Gate 2: study area, segments, outcome-blind selection, QC, evaluation, reports.
# Raw inputs (API archive, OSM, boundaries, docs) are linked read-only from the working copy.
set -euo pipefail
SRC=$(cd "$(dirname "$0")/../.." && pwd); DST=${1:?target dir}; BR=${2:-$(git -C "$SRC" branch --show-current)}
PY=${PY:-$HOME/venv_nyc/bin/python}
[ -e "$DST" ] && [ -n "$(ls -A "$DST")" ] && { echo "refusing: $DST exists and is not empty" >&2; exit 1; }
git clone -q --branch "$BR" "$(git -C "$SRC" remote get-url origin)" "$DST"
R="$DST/street-hail-taxi"; mkdir -p "$R/data/raw"; rm -rf "$R/data/raw/sg_gate2"; ln -s "$SRC/data/raw/sg_gate2" "$R/data/raw/sg_gate2"
mkdir -p "$R/data/processed/nyc_gate1"; cp -r "$SRC/data/processed/nyc_gate1/." "$R/data/processed/nyc_gate1/" 2>/dev/null || true
rm -f "$R"/data/processed/sg_gate2/*.npz "$R"/data/processed/sg_gate2/*.npy "$R"/data/processed/sg_gate2/*.parquet
cd "$R/sg_gate2/scripts"
$PY build_study_area_sg.py; $PY build_segments_sg.py; $PY select_sg.py; $PY qc_sg.py; $PY evaluate_sg.py; $PY render_docs_sg.py
echo REPRO_SG_DONE
