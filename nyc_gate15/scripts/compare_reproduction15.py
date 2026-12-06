#!/usr/bin/env python3
"""Compare a Gate 1.5 clean-clone reproduction with the working copy; writes NYC_GATE15_REPRODUCTION_CHECK.json."""
import sys, os, json, subprocess, hashlib
from common15 import ROOT
C = sys.argv[1] + "/street-hail-taxi"; P = "data/processed/nyc_gate15/"
ld = lambda r, f: json.load(open(f"{r}/{f}"))
m1, m2 = ld(ROOT, P + "selection_manifest_gate15.json"), ld(C, P + "selection_manifest_gate15.json")
c1, c2 = ld(ROOT, "analysis/nyc_gate15_canonical_results.json"), ld(C, "analysis/nyc_gate15_canonical_results.json")
diffs = []
def walk(a, b, p):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if p == "" and k == "_provenance": continue
            walk(a.get(k), b.get(k), f"{p}/{k}")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)): walk(x, y, f"{p}[{i}]")
    elif a != b and not (isinstance(a, float) and isinstance(b, float) and a != a and b != b): diffs.append([p, a, b])
walk(c1, c2, "")
rt = [d for d in diffs if d[0].endswith("/seconds")]; diffs = [d for d in diffs if d not in rt]
h = lambda r: subprocess.run(["git", "-C", r, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
gs = lambda r, f: subprocess.run(["git", "-C", r, "show", f"HEAD:street-hail-taxi/{f}"], capture_output=True, text=True).stdout
committed_c, committed_m = json.loads(gs(C, "analysis/nyc_gate15_canonical_results.json")), json.loads(gs(C, P + "selection_manifest_gate15.json"))
regen = c2["_provenance"]["generated_utc"] != committed_c["_provenance"]["generated_utc"] and m2["created_utc"] != committed_m["created_utc"]
out = {"clone_regenerated": regen, "working_canonical_sha256": hashlib.sha256(open(f"{ROOT}/analysis/nyc_gate15_canonical_results.json", "rb").read()).hexdigest(),
       "selection_hashes_identical": m1["sha256"] == m2["sha256"], "n_selection_files": len(m1["sha256"]),
       "representation_metrics_identical":
           {k: {kk: vv for kk, vv in v.items() if kk != "seconds"} for k, v in m1["representation"].items()} ==
           {k: {kk: vv for kk, vv in v.items() if kk != "seconds"} for k, v in m2["representation"].items()},
       "primary_decision_identical": ld(ROOT, P + "primary_decision_gate15.json") == ld(C, P + "primary_decision_gate15.json"),
       "clone_selection_matches_preregistration": c2["_provenance"]["selection_matches_preregistration"],
       "canonical_values_differing": len(diffs), "diffs": diffs[:20], "runtime_fields_differing": len(rt), "clone_head": h(C), "working_head": h(ROOT),
       "scope": "full stage B (all 6 representations, 500 permutations), R1/R2 decision, stage D evaluation and audits rerun in an empty clone"}
json.dump(out, open(f"{ROOT}/nyc_gate15/NYC_GATE15_REPRODUCTION_CHECK.json", "w"), indent=1); print(json.dumps(out, indent=1))
