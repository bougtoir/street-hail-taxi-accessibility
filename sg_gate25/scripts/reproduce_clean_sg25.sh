#!/usr/bin/env bash
# Clean-clone reproduction of SG Gate 2.5. Raw inputs (Gate 2 API archive + OSM, Gate 2.5 barrier layers) are linked read-only.
# Gate 2 processed inputs are rebuilt from raw (study area, segments, outcome-blind selection, QC), then every Gate 2.5 stage runs.
set -euo pipefail
SRC=$(cd "$(dirname "$0")/../.." && pwd); DST=${1:?target dir}; BR=${2:-$(git -C "$SRC" branch --show-current)}
PY=${PY:-$HOME/venv_nyc/bin/python}
[ -e "$DST" ] && [ -n "$(ls -A "$DST")" ] && { echo "refusing: $DST exists and is not empty" >&2; exit 1; }
git clone -q --branch "$BR" "$(git -C "$SRC" remote get-url origin)" "$DST"
R="$DST/street-hail-taxi"; mkdir -p "$R/data/raw"
for d in sg_gate2 sg_gate25; do rm -rf "$R/data/raw/$d"; ln -s "$SRC/data/raw/$d" "$R/data/raw/$d"; done
mkdir -p "$R/data/processed/nyc_gate1"; cp -r "$SRC/data/processed/nyc_gate1/." "$R/data/processed/nyc_gate1/" 2>/dev/null || true
rm -f "$R"/data/processed/sg_gate2/*.npz "$R"/data/processed/sg_gate2/*.npy "$R"/data/processed/sg_gate2/*.parquet
rm -f "$R"/data/processed/sg_gate25/*.npz "$R"/data/processed/sg_gate25/*.npy "$R"/data/processed/sg_gate25/*.parquet
cd "$R/sg_gate2/scripts"; $PY build_study_area_sg.py; $PY build_segments_sg.py; $PY select_sg.py; $PY qc_sg.py
cd "$R/sg_gate25/scripts"; $PY diagnose_sg25.py; $PY audit_sample_sg25.py; $PY repair_sg25.py; $PY audit_summary_sg25.py; $PY pedestrian_sg25.py
$PY evaluate_sg25.py; $PY render_sg25.py
echo REPRO_SG25_DONE
