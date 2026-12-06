#!/usr/bin/env python3
"""SG_GATE2_ACQUISITION_LEDGER.csv from the archived raw responses (one row per taxi/rainfall response)."""
import os, json, gzip, glob, hashlib, csv
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = f"{ROOT}/data/raw/sg_gate2/api"
log = {}
for l in open(f"{A}/acquisition_log.jsonl"):
    r = json.loads(l); log[r["path"]] = r
rows = []
for p in sorted(glob.glob(f"{A}/taxi/*.json.gz")) + sorted(glob.glob(f"{A}/rainfall/*.json.gz")):
    rel = os.path.relpath(p, ROOT); b = gzip.open(p).read(); L = log.get(rel, {})
    row = dict(kind=L.get("kind", "taxi" if "/taxi/" in rel else "rainfall"), requested=L.get("requested", ""), endpoint=L.get("url", ""),
               http_status=L.get("http_status", 200), acquired_utc=L.get("acquired_utc", ""), api_key_used=False,
               sha256_uncompressed=hashlib.sha256(b).hexdigest(), sha256_matches_log=hashlib.sha256(b).hexdigest() == L.get("sha256"),
               bytes_uncompressed=len(b), path=rel, returned_timestamp="", taxi_count="", coordinate_count="")
    if row["kind"] == "taxi":
        f = json.loads(b)["features"][0]
        row.update(returned_timestamp=f["properties"]["timestamp"], taxi_count=f["properties"]["taxi_count"], coordinate_count=len(f["geometry"]["coordinates"]))
    rows.append(row)
with open(f"{ROOT}/sg_gate2/SG_GATE2_ACQUISITION_LEDGER.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "rows;", sum(r["sha256_matches_log"] for r in rows), "hash matches")
