#!/usr/bin/env bash
# Clean-clone reproduction of the manuscript reconstruction pipeline.
# Usage: reconstruction/scripts/reproduce_clean_clone.sh <repo_root_of_original_checkout> <empty_dir>
set -euo pipefail
SRC_REPO="$1"; DEST="$2"; PY="${PY:-$HOME/venv_nyc/bin/python}"
rm -rf "$DEST"; git clone -q "$SRC_REPO" "$DEST"
cd "$DEST"; git checkout -q "$(git -C "$SRC_REPO" rev-parse HEAD)"
W="$DEST/street-hail-taxi"; O="$SRC_REPO/street-hail-taxi"
# untracked large inputs are linked read-only from the original checkout (not regenerated here)
mkdir -p "$W/data"
for d in data/processed cache; do [ -e "$W/$d" ] || ln -s "$O/$d" "$W/$d"; done
for f in "$O"/data/raw/*; do b=$(basename "$f"); [ -e "$W/data/raw/$b" ] || { mkdir -p "$W/data/raw"; ln -s "$f" "$W/data/raw/$b"; }; done
cd "$W"
mv reconstruction/data/tokyo_kcount.json /tmp/tokyo_kcount.committed.json
"$PY" reconstruction/scripts/tokyo_kcount.py
"$PY" reconstruction/scripts/build_registry.py
"$PY" reconstruction/scripts/verify_refs.py
"$PY" reconstruction/scripts/build_manuscript.py
"$PY" reconstruction/scripts/qc_manuscript.py > reconstruction/qc_stdout.txt
"$PY" - "$O" "$W" <<'PY'
import json, sys
O, W = sys.argv[1], sys.argv[2]
def flat(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from flat(v, f"{p}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from flat(v, f"{p}/{i}")
    else: yield p, x
SKIP = ("_git_head", "generated_utc", "seconds", "runtime", "timestamp", "/outputs/")
out = {}
for rel in ["analysis/manuscript_reconstruction_canonical_results.json", "reconstruction/data/tokyo_kcount.json",
            "reconstruction/manuscript_value_trace.json", "reconstruction/lit/crossref_verified.json", "reconstruction/manuscript_qc_results.json"]:
    a = dict(flat(json.load(open(f"{O}/{rel}")))); b = dict(flat(json.load(open(f"{W}/{rel}"))))
    keys = [k for k in set(a) | set(b) if not any(s in k for s in SKIP)]
    diff = [k for k in keys if a.get(k) != b.get(k)]
    out[rel] = {"values_compared": len(keys), "differences": len(diff), "examples": diff[:10]}
ma = json.load(open(f"{O}/reconstruction/manuscript_build_manifest.json")); mb = json.load(open(f"{W}/reconstruction/manuscript_build_manifest.json"))
out["figures_sha256_equal"] = ma["figures"] == mb["figures"]
out["plain_text_identical"] = open(f"{O}/reconstruction/RECONSTRUCTED_MANUSCRIPT_PLAIN.txt").read() == open(f"{W}/reconstruction/RECONSTRUCTED_MANUSCRIPT_PLAIN.txt").read()
out["verdict"] = "PASS" if all(v["differences"] == 0 for v in out.values() if isinstance(v, dict)) and out["plain_text_identical"] else "FAIL"
json.dump(out, open(f"{O}/reconstruction/reproduction_check.json", "w"), indent=1)
print(json.dumps(out, indent=1))
PY
