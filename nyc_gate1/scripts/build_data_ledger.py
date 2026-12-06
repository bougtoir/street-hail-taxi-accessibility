#!/usr/bin/env python3
"""Build NYC_GATE1_DATA_LEDGER.csv: one row per source (descriptors) with file inventory verified on disk
(existence, bytes, SHA-256 against data/raw/nyc_gate1/acquisition_ledger.jsonl)."""
import gzip, os, json, glob, hashlib, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); RAW = f"{ROOT}/data/raw/nyc_gate1"
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
SRC = [
 dict(key="tlc_hours", dataset="2016 Yellow Taxi Trip Data (uacg-pexx), hourly windows", provider="NYC TLC via NYC Open Data (Socrata)",
      url="https://data.cityofnewyork.us/resource/uacg-pexx.csv", glob="tlc/socrata_hours/*/*.csv.gz", period="2016-06 and 2016-04, hours 08/13/17/21/23",
      spatial="GPS point", temporal="trip timestamp (s)", fmt="CSV (gz)", license="NYC Open Data Terms of Use (public, attribution)",
      historical="yes (archived 2016 release)", redistribution="permitted (public open data)", proxy_role="none", outcome_role="PRIMARY outcome (pickup points)", leakage="none for proxy (never read by stages A/B)"),
 dict(key="tlc_days", dataset="2016 Yellow Taxi Trip Data (uacg-pexx), day pages (feasibility probes)", provider="NYC TLC via NYC Open Data", url="https://data.cityofnewyork.us/resource/uacg-pexx.csv",
      glob="tlc/socrata_uacg-pexx/*/*", period="2016 sample days", spatial="GPS point", temporal="s", fmt="CSV (gz)", license="NYC Open Data ToU",
      historical="yes", redistribution="permitted", proxy_role="none", outcome_role="feasibility only", leakage="none"),
 dict(key="tlc_export", dataset="2016 Yellow Taxi Trip Data full export (uacg-pexx rows.csv)", provider="NYC Open Data", url="https://data.cityofnewyork.us/api/views/uacg-pexx/rows.csv?accessType=DOWNLOAD",
      glob="tlc/uacg-pexx_rows.csv.gz", period="2016-01..2016-06", spatial="GPS point", temporal="s", fmt="CSV (gz)", license="NYC Open Data ToU",
      historical="yes", redistribution="permitted", proxy_role="none", outcome_role="none (archival; see completeness)", leakage="none"),
 dict(key="tlc_meta", dataset="uacg-pexx view metadata, yellow data dictionary (Wayback)", provider="NYC Open Data / TLC", url="https://data.cityofnewyork.us/api/views/uacg-pexx.json",
      glob="tlc/socrata_view_uacg-pexx.json|tlc/wayback_data_dictionary_yellow.pdf", period="2016", spatial="-", temporal="-", fmt="JSON/PDF", license="NYC Open Data ToU",
      historical="yes", redistribution="permitted", proxy_role="none", outcome_role="field semantics for cleaning", leakage="none"),
 dict(key="tlc_2015", dataset="Yellow trip records 2015-06 (TLC CloudFront Parquet)", provider="NYC TLC", url="https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2015-06.parquet",
      glob="tlc/yellow_tripdata_2015-06.parquet", period="2015-06", spatial="taxi zone (no GPS)", temporal="s", fmt="Parquet", license="TLC public data",
      historical="yes", redistribution="permitted", proxy_role="none", outcome_role="rejected (no GPS coordinates)", leakage="none"),
 dict(key="taxi_zones", dataset="TLC taxi zones (shapefile) and lookup", provider="NYC TLC", url="https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip",
      glob="tlc/taxi_zones.zip|tlc/taxi_zone_lookup.csv", period="current (zone geometry stable since 2017; covers 2016 Manhattan)", spatial="263 zones", temporal="-", fmt="SHP/CSV",
      license="TLC public data", historical="no (current, stable)", redistribution="permitted", proxy_role="study-area polygon only", outcome_role="study-area restriction", leakage="none"),
 dict(key="osm", dataset="OpenStreetMap attic snapshot 2016-06-15 (drive, walk, POIs, stations)", provider="OSM contributors via Overpass (maps.mail.ru)",
      url="https://maps.mail.ru/osm/tools/overpass/api/interpreter", glob="osm_drive_graph.graphml|osm_walk_graph.graphml|osm_pois.geojson|osm_overpass_cache/*",
      period="2016-06-15", spatial="vector", temporal="snapshot", fmt="GraphML/GeoJSON/JSON", license="ODbL 1.0", historical="yes (attic, verified)",
      redistribution="permitted under ODbL (attribution, share-alike)", proxy_role="ALL proxy inputs", outcome_role="segment geometry for snapping", leakage="none"),
 dict(key="osm_attic_check", dataset="Overpass attic verification responses", provider="OSM via Overpass", url="https://maps.mail.ru/osm/tools/overpass/api/interpreter",
      glob="osm_attic_check/*.json", period="2016-06-15 vs current", spatial="vector", temporal="snapshot", fmt="JSON", license="ODbL 1.0", historical="yes",
      redistribution="ODbL", proxy_role="audit", outcome_role="none", leakage="none"),
 dict(key="mta", dataset="MTA Subway Stations (39hk-dx4f)", provider="MTA via data.ny.gov", url="https://data.ny.gov/api/views/39hk-dx4f/rows.csv?accessType=DOWNLOAD",
      glob="mta/*", period="current (includes 2017 stations)", spatial="point", temporal="-", fmt="CSV/JSON", license="NY Open Data ToU",
      historical="no", redistribution="permitted", proxy_role="audit only (not used)", outcome_role="none", leakage="none"),
]
led = {}
for l in open(f"{RAW}/acquisition_ledger.jsonl"):
    r = json.loads(l); p = r.get("path") or r.get("saved_path") or r.get("file")
    if p: led[os.path.normpath(os.path.join(ROOT, p)) if not os.path.isabs(p) else p] = r
rows = []
for s in SRC:
    files = sorted(set(f for g in s.pop("glob").split("|") for f in glob.glob(f"{RAW}/{g}") if os.path.isfile(f)))
    nb = sum(os.path.getsize(f) for f in files); inled = [f for f in files if f in led]
    def bad(f):
        r = led[f]
        if r.get("sha256") and r["sha256"] != sha(f): return True
        if not r.get("sha256_uncompressed"): return False
        try: return r["sha256_uncompressed"] != hashlib.sha256(gzip.open(f).read()).hexdigest()
        except (OSError, EOFError): return True
    mism = [f for f in inled if bad(f)]
    nver = sum(bool(led[f].get("sha256") or led[f].get("sha256_uncompressed")) for f in inled)
    incomplete = [f for f in inled if led[f].get("complete") is False]
    acc = sorted(led[f].get("acquired_utc") or led[f].get("accessed_utc") or "" for f in inled)
    rows.append({**s, "n_files": len(files), "bytes_total": nb, "n_in_acquisition_ledger": len(inled), "n_hash_verified": nver, "sha256_mismatch": len(mism),
                 "n_marked_incomplete": len(incomplete), "access_utc_first": acc[0] if acc else "", "access_utc_last": acc[-1] if acc else "",
                 "saved_path": os.path.relpath(RAW, ROOT), "fingerprint_sha256": hashlib.sha256("".join(sha(f) for f in files).encode()).hexdigest()})
pd.DataFrame(rows).to_csv(f"{ROOT}/nyc_gate1/NYC_GATE1_DATA_LEDGER.csv", index=False)
print(pd.DataFrame(rows)[["key", "n_files", "bytes_total", "n_in_acquisition_ledger", "n_hash_verified", "sha256_mismatch", "n_marked_incomplete"]].to_string())
