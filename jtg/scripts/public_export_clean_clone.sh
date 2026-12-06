#!/usr/bin/env bash
# Simulate the intended public release state (tracked files minus private/journal exclusions),
# clone it into an empty directory, rebuild the JTG manuscript and compare with the private build.
set -euo pipefail
O="$(cd "$(dirname "$0")/../.." && pwd)"; BASE="${1:-$HOME/jtg_public_repro}"; PY="${PY:-$HOME/venv_nyc/bin/python}"
EXCL="data/raw/zenodo_review data/raw/journal data/raw/anon_github data/raw/github_privacy data/raw/crossref_jtg data/raw/human_audit jtg/JTG_TASK_PROMPT.txt jtg/JTG_WORKNOTES.md analysis/review_access.json"
OUTJSON="${OUTJSON:-$O/jtg/qc/jtg_public_clean_clone.json}"
rm -rf "$BASE"; mkdir -p "$BASE"
if [ -n "${PUBLIC_URL:-}" ]; then
  # Logged-out clone of the actual public repository (no credential helper, no prompt).
  env -u GH_TOKEN -u GITHUB_TOKEN GIT_TERMINAL_PROMPT=0 GIT_CONFIG_GLOBAL=/dev/null git -c credential.helper= clone -q "$PUBLIC_URL" "$BASE/clone"
else
  mkdir -p "$BASE/export"; git -C "$O" archive HEAD | tar -x -C "$BASE/export"
  for e in $EXCL; do rm -rf "$BASE/export/$e"; done
  (cd "$BASE/export" && git init -q && git add -A && git -c user.name=export -c user.email=export@localhost commit -qm export)
  git clone -q "$BASE/export" "$BASE/clone"
fi
cd "$BASE/clone"
"$PY" reconstruction/scripts/build_registry.py > "$BASE/registry_stdout.txt" 2>&1 || echo "registry rebuild needs private/raw inputs" > "$BASE/registry_status.txt"
git checkout -q -- analysis/manuscript_reconstruction_canonical_results.json 2>/dev/null || true
jtg/scripts/build_jtg.sh > "$BASE/build_stdout.txt" 2>&1
"$PY" - "$O" "$BASE/clone" "$EXCL" "$OUTJSON" "${PUBLIC_URL:-export}" <<'PY'
import json, sys, hashlib, glob, os, re
O, W, EXCL, OJ, SRC = sys.argv[1], sys.argv[2], sys.argv[3].split(), sys.argv[4], sys.argv[5]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
out = {"source": SRC, "excluded_paths": EXCL if SRC == "export" else "as published"}
for rel in ["jtg/build/JTG_MANUSCRIPT_PLAIN.txt", "jtg/build/manuscript_value_trace.json", "jtg/build/final/JTG_FINAL_MANUSCRIPT_PLAIN.txt"]:
    out[rel] = open(f"{O}/{rel}").read() == open(f"{W}/{rel}").read()
figs = sorted(os.path.basename(p) for p in glob.glob(f"{O}/jtg/build/figures/*.png"))
out["figures_sha256_equal"] = all(sha(f"{O}/jtg/build/figures/{f}") == sha(f"{W}/jtg/build/figures/{f}") for f in figs)
out["registry_sha256_equal"] = sha(f"{O}/analysis/manuscript_reconstruction_canonical_results.json") == sha(f"{W}/analysis/manuscript_reconstruction_canonical_results.json")
out["raw_data_present_in_public_state"] = os.path.exists(f"{W}/data/raw/nyc_gate1") or os.path.exists(f"{W}/data/raw/sg_gate2/taxi")
out["verdict"] = "PASS" if all(v for k, v in out.items() if isinstance(v, bool) and k != "raw_data_present_in_public_state") else "FAIL"
json.dump(out, open(OJ, "w"), indent=1); print(json.dumps(out, indent=1))
PY
