#!/usr/bin/env python3
"""Compare a clean-clone reproduction ($1 = clone root) with the working copy: selection-manifest hashes and every
canonical value except _provenance. Writes nyc_gate1/NYC_GATE1_REPRODUCTION_CHECK.json."""
import os, sys, json, math
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); W2 = f"{sys.argv[1]}/street-hail-taxi"
P = "data/processed/nyc_gate1"
m1, m2 = (json.load(open(f"{x}/{P}/selection_manifest.json"))["sha256"] for x in (ROOT, W2))
c1, c2 = (json.load(open(f"{x}/analysis/nyc_gate1_canonical_results.json")) for x in (ROOT, W2))
diffs = []
def walk(a, b, path):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if path == "" and k == "_provenance": continue
            if k not in a or k not in b: diffs.append((path + "/" + k, "missing")); continue
            walk(a[k], b[k], path + "/" + k)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)): walk(x, y, f"{path}[{i}]")
    elif isinstance(a, float) and isinstance(b, float):
        if not (a == b or (math.isnan(a) and math.isnan(b)) or abs(a - b) <= 1e-9 * max(1, abs(a))): diffs.append((path, a, b))
    elif a != b: diffs.append((path, str(a)[:80], str(b)[:80]))
walk(c1, c2, "")
ts = [d for d in diffs if d[0].endswith("created_utc")]; diffs = [d for d in diffs if d not in ts]
out = {"selection_hashes_identical": m1 == m2, "n_selection_files": len(m1), "scope": sys.argv[2] if len(sys.argv) > 2 else "full rerun of stages A-D", "canonical_values_differing": len(diffs), "diffs": diffs[:50],
       "timestamp_fields_differing": ts,
       "clone_head": c2["_provenance"]["git_head"], "working_head": c1["_provenance"]["git_head"]}
json.dump(out, open(f"{ROOT}/nyc_gate1/NYC_GATE1_REPRODUCTION_CHECK.json", "w"), indent=1); print(json.dumps(out, indent=1)[:1500])
