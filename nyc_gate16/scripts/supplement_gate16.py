#!/usr/bin/env python3
"""NYC Gate 1.6 supplements written into the canonical registry: attachment coverage, positional-uncertainty facts from the raw
June 2016 TLC files and the archived TLC documentation, candidate-set overlap and selected-location stability CSVs."""
import os, glob, json, math, hashlib, subprocess, numpy as np, pandas as pd
from common16 import *
CANON = f"{ROOT}/analysis/nyc_gate16_canonical_results.json"; OUT = f"{ROOT}/nyc_gate16"; res = json.load(open(CANON))
man = json.load(open(f"{PROC}/selection_manifest_gate16.json")); dec = json.load(open(f"{PROC}/primary_decision_gate16.json"))
q = lambda x: {k: float(np.percentile(x, p)) for k, p in (("median", 50), ("p90", 90), ("p95", 95), ("max", 100))}
rows = []
for t in TOLS:
    z = load(t); r = man["representation"][str(t)]; att = z["attached"]; E, ND = z["E"], z["NODE"]; dup, tot = 0, 0
    for i in np.where(att)[0]:
        n = ND[i][E[i] >= 0]; u, c = np.unique(n, return_counts=True); dup += int(c[c > 1].sum()); tot += len(n)
    rows.append({"attachment": "candidate/origin", "tolerance_m": t, "origins_total": NO, "origins_attached": int(att.sum()), "origins_unattached": int((~att).sum()),
                 "origin_attach_rate": float(att.mean()), "candidates_total": r["n_candidates"], "candidates_attached": r["candidate_ever_eligible"],
                 "candidate_attach_rate": r["candidate_ever_eligible_share"], "road_segments_represented": r["useg_represented"], "road_segments_total": r["useg_total"],
                 "duplicate_attachment_rate": dup / tot, "origin_attach_median_m": r["origin_attach_m"]["median"], "origin_attach_max_m": r["origin_attach_m"]["max"],
                 **{f"link_{k}_m": v for k, v in r["decision_link_leg_m"].items()}, "tlc_points_matched": None, "tlc_match_rate": None})
for ty, c in res["outcome_coverage"].items():
    rows.append({"attachment": "TLC outcome", "tolerance_m": int(ty), "tlc_points_matched": c["matched"], "tlc_match_rate": c["match_rate"], "tlc_points_total": c["pickups_in_study_area"],
                 "tlc_matched_to_hail_feasible_share": c["matched_to_hail_feasible_segment_share"], **{f"link_{k}_m": c[f"attach_m_{k}"] for k in ("median", "p90", "p95", "max")}})
cov = pd.DataFrame(rows); cov.to_csv(f"{OUT}/NYC_GATE16_ATTACHMENT_COVERAGE.csv", index=False)
pd.DataFrame(dec["overlap"]).to_csv(f"{OUT}/NYC_GATE16_CANDIDATE_SET_OVERLAP.csv", index=False)
pd.DataFrame(dec["stability"]).to_csv(f"{OUT}/NYC_GATE16_SELECTED_LOCATION_STABILITY.csv", index=False)
# positional facts from the raw hour files (June 2016, frozen hours)
files = sorted(glob.glob(f"{RAW}/tlc/socrata_hours/2016-06-*/h*.csv.gz")); n = f32 = zero = 0; dec_digits = []
for f in files:
    d = pd.read_csv(f, usecols=["pickup_longitude", "pickup_latitude"], dtype=str).dropna()
    x, y = d.pickup_longitude.astype(float).to_numpy(), d.pickup_latitude.astype(float).to_numpy()
    n += len(d); f32 += int(((x.astype(np.float32).astype(float) == x) & (y.astype(np.float32).astype(float) == y)).sum()); zero += int(((x == 0) | (y == 0)).sum())
ulp_lon = float(np.spacing(np.float32(74.0))) * 111320 * math.cos(LAT0); ulp_lat = float(np.spacing(np.float32(40.76))) * 110540
docs = {}
for fn in sorted(glob.glob(f"{ROOT}/data/raw/nyc_gate16/docs/*.pdf")):
    t = subprocess.run(["pdftotext", "-layout", fn, "-"], capture_output=True, text=True).stdout
    keep = [" ".join(l.split()) for l in t.splitlines() if any(k in l for k in ("Pickup_longitude", "Pickup_latitude", "cannot", "guarantee their accuracy"))]
    docs[os.path.basename(fn)] = {"sha256": hashlib.sha256(open(fn, "rb").read()).hexdigest(), "quoted_lines": keep}
res["supplement"] = {"coverage_rows": json.loads(cov.to_json(orient="records")),
    "positional": {"raw_files": len(files), "rows": n, "float32_exact_share": f32 / n, "zero_coordinate_rows": zero, "float32_step_lon_m": ulp_lon, "float32_step_lat_m": ulp_lat, "docs": docs}}
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list): return [clean(v) for v in x]
    if isinstance(x, float) and not math.isfinite(x): return None
    return x
txt = json.dumps(clean(res), indent=1, allow_nan=False); open(CANON, "w").write(txt)
print(json.dumps(res["supplement"]["positional"], indent=0)); print(cov.to_string())
