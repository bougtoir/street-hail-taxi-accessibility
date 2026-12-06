#!/usr/bin/env bash
# Build the anonymized JTG manuscript from jtg/src with the shared registry-driven builder.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$ROOT"
PY="${PY:-$HOME/venv_nyc/bin/python}"; [ -x "$PY" ] || PY=python3
mkdir -p jtg/build/figures
FIG_OUT="$ROOT/jtg/build/figures" FIG_DPI=600 FIG_UNREPAIRED_LABEL="unrepaired" "$PY" reconstruction/scripts/make_figures.py
MS_SRC_DIR="$ROOT/jtg/src" MS_OUT_DIR="$ROOT/jtg/build" MS_PREFIX="JTG" MS_CITE_STYLE=authordate \
MS_AUTHORDATE_META="$ROOT/jtg/lit/nondoi_authordate.json" MS_EXTRA_CV="$ROOT/jtg/lit/crossref_jtg.json" \
MS_CAPTIONS="$ROOT/jtg/lit/caption_overrides.json" MS_NYC_PERIOD_LABEL="June 2016 (April 2016 as second month)" MS_FIG_DIR="$ROOT/jtg/build/figures" MS_BLIND=1 "$PY" reconstruction/scripts/build_manuscript.py
# Non-anonymized reference copy (author records only; not for upload during review)
MS_SRC_DIR="$ROOT/jtg/src" MS_OUT_DIR="$ROOT/jtg/build/final" MS_PREFIX="JTG_FINAL" MS_CITE_STYLE=authordate \
MS_AUTHORDATE_META="$ROOT/jtg/lit/nondoi_authordate.json" MS_EXTRA_CV="$ROOT/jtg/lit/crossref_jtg.json" \
MS_CAPTIONS="$ROOT/jtg/lit/caption_overrides.json" MS_NYC_PERIOD_LABEL="June 2016 (April 2016 as second month)" MS_FIG_DIR="$ROOT/jtg/build/figures" MS_BLIND=0 "$PY" reconstruction/scripts/build_manuscript.py
"$PY" jtg/scripts/build_jtg_docs.py
