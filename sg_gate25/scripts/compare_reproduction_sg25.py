#!/usr/bin/env python3
"""Compare an SG Gate 2.5 clean-clone reproduction with the working copy; writes sg_gate25/SG_GATE25_REPRODUCTION_CHECK.json."""
import os, sys, json, hashlib, subprocess
from common25 import ROOT
C = sys.argv[1] + "/street-hail-taxi"; ld = lambda r, f: json.load(open(f"{r}/{f}")); sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
VOL = ("created_utc", "runtime_s", "seconds", "acquired_utc", "reproduction", "commit", "decision", "manuscript", "C8_clean_reproduction",
       "selection_manifest_sha256")  # manifest-file hash embeds created_utc; the selection files themselves are hashed below  # decision_if_reproduction_passes is compared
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
walk(ld(ROOT, "analysis/sg_gate25_canonical_results.json"), ld(C, "analysis/sg_gate25_canonical_results.json"), "")
hs = {}
for man in ("data/processed/sg_gate2/selection_manifest_sg.json", "data/processed/sg_gate25/selection_manifest_sg25.json"):
    # hash the selection files the clone actually generated (not the clone's manifest), against the working-copy manifest
    h1 = ld(ROOT, man)["sha256"]; d = os.path.dirname(f"{C}/{man}")
    hs[man] = [sum(os.path.exists(f"{d}/{k}") and sha(f"{d}/{k}") == v for k, v in h1.items()), len(h1)]
ran = os.path.exists(f"{C}/data/processed/sg_gate25/eval_sg25.json") and os.path.exists(f"{C}/data/processed/sg_gate25/sel25_t15.npz")
files = ["sg_gate25/SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv", "sg_gate25/SG_GATE25_FAILURE_MODE_SUMMARY.csv", "sg_gate25/SG_GATE25_PEDESTRIAN_FEASIBILITY.csv",
         "data/processed/sg_gate25/audit_sample_t15.csv"]
fm = {f: sha(f"{ROOT}/{f}") == sha(f"{C}/{f}") for f in files}
ok = ran and all(a == b for a, b in hs.values()) and all(fm.values()) and not diffs
out = {"commit": subprocess.run(["git", "-C", C, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
       "stages": ["sg_gate2: build_study_area_sg, build_segments_sg, select_sg (T = 10/15/25, 500 + 500 permutations), qc_sg",
                  "sg_gate25: diagnose_sg25, audit_sample_sg25, repair_sg25 (T = 10/15/25 + H0, 500 + 500 permutations), audit_summary_sg25, pedestrian_sg25, evaluate_sg25 (B = 2000), render_sg25"],
       "pipeline_outputs_present": ran, "selection_hash_match": hs, "file_sha256_match": fm, "n_compared": n[0], "n_diff": len(diffs), "diffs": diffs[:20], "volatile": list(VOL), "status": "PASS" if ok else "FAIL"}
json.dump(out, open(f"{ROOT}/sg_gate25/SG_GATE25_REPRODUCTION_CHECK.json", "w"), indent=1); print(json.dumps(out, indent=1)[:1500])
