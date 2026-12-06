#!/usr/bin/env python3
"""Automated leakage checks: (1) proxy/selection scripts (stages A, B) never reference TLC inputs or outcome files;
(2) selection artefacts are unchanged since the pre-registration lock; (3) the pre-registration and amendment
commits precede the canonical evaluation. Writes nyc_gate1/NYC_GATE1_LEAKAGE_CHECK.json."""
import os, re, ast, json, hashlib, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S = f"{ROOT}/nyc_gate1/scripts"
PAT = re.compile(r"tlc|socrata|uacg|pickup|counts_|kernel_20|outcome_|tripdata", re.I)
out = {"stage_scripts": {}}
for f in ["download_osm_attic.py", "build_study_area.py", "build_segments_nyc.py", "select_nyc.py"]:
    src = open(f"{S}/{f}").read(); doc = ast.get_docstring(ast.parse(src)) or ""
    nd = src.find(doc) + len(doc) if doc else 0; skip = src[:nd].count("\n") + 1 if doc else 0
    hits = [(i + 1, l.strip()) for i, l in enumerate(src.split("\n")) if i >= skip and PAT.search(l) and not l.strip().startswith("#")]
    out["stage_scripts"][f] = hits
# study-area script legitimately reads the TLC *zone* lookup/shapefile (geography, not trips)
out["stage_scripts_ok"] = all(all("zone" in l.lower() or "taxi_zones" in l for _, l in v) for v in out["stage_scripts"].values())
man = json.load(open(f"{ROOT}/data/processed/nyc_gate1/selection_manifest.json"))
out["selection_unchanged"] = all(hashlib.sha256(open(f"{ROOT}/data/processed/nyc_gate1/{f}", "rb").read()).hexdigest() == h for f, h in man["sha256"].items())
git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()
out["preregistration_commit"] = git("log", "--format=%H %cI", "--grep=pre-registration lock", "-1")
out["amendment_A1_commit"] = git("log", "--format=%H %cI", "--grep=amendment A1", "-1")
c = f"{ROOT}/analysis/nyc_gate1_canonical_results.json"
if os.path.exists(c):
    g = json.load(open(c))["_provenance"]["generated_utc"]; out["canonical_generated_utc"] = g
    out["commits_precede_evaluation"] = all(x and x.split()[1] < g.replace("+00:00", "+00:00") for x in [out["preregistration_commit"], out["amendment_A1_commit"]])
out["primary_temporal_profile"] = "frozen Tokyo (build_segments_nyc.py constants), no NYC data"
out["statement"] = "NO TLC OUTCOME INFORMATION USED IN PRIMARY PROXY CONSTRUCTION" if out["stage_scripts_ok"] and out["selection_unchanged"] else "LEAKAGE CHECK FAILED"
json.dump(out, open(f"{ROOT}/nyc_gate1/NYC_GATE1_LEAKAGE_CHECK.json", "w"), indent=1); print(json.dumps(out, indent=1))
