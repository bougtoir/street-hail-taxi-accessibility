#!/usr/bin/env python3
"""Compare an SG Gate 2 clean-clone reproduction with the working copy; writes SG_GATE2_REPRODUCTION_CHECK.json."""
import sys, json, subprocess
from common_sg import ROOT
C = sys.argv[1] + "/street-hail-taxi"; P = "data/processed/sg_gate2/selection_manifest_sg.json"; K = "analysis/sg_gate2_canonical_results.json"
ld = lambda r, f: json.load(open(f"{r}/{f}"))
m1, m2, c1, c2 = ld(ROOT, P), ld(C, P), ld(ROOT, K), ld(C, K)
VOL = ("created_utc", "runtime_s", "seconds", "acquired_utc")
diffs, n = [], [0]
def walk(a, b, p):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if k not in VOL: walk(a.get(k), b.get(k), f"{p}/{k}")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)): walk(x, y, f"{p}[{i}]")
    else:
        n[0] += 1
        if a != b and not (isinstance(a, float) and isinstance(b, float) and a != a and b != b): diffs.append([p, a, b])
walk(c1, c2, "")
h1, h2 = m1.get("sha256", {}), m2.get("sha256", {})
match = sum(h1[k] == h2.get(k) for k in h1)
out = {"commit": subprocess.run(["git", "-C", C, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
       "stages": ["build_study_area_sg", "build_segments_sg", "select_sg (T = 10/15/25, 500 + 500 permutations)", "qc_sg", "evaluate_sg (B = 2000)", "render_docs_sg"],
       "selection_hash_match": match, "selection_hash_total": len(h1), "n_compared": n[0], "n_diff": len(diffs), "diffs": diffs[:20], "volatile": list(VOL),
       "status": "PASS" if match == len(h1) and not diffs else "FAIL"}
json.dump(out, open(f"{ROOT}/sg_gate2/SG_GATE2_REPRODUCTION_CHECK.json", "w"), indent=1); print(json.dumps(out, indent=1)[:1500])
