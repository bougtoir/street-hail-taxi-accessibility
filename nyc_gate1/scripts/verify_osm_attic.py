#!/usr/bin/env python3
"""Verify that the Overpass endpoint applies [date:] (attic) semantics: query the same objects with and without
the 2016-06-15 date and compare. Overpass reports timestamp_osm_base = database base time even for attic queries,
so the test is object content, not that header. Raw responses are saved with ledger entries."""
import os, json, hashlib, datetime, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = f"{ROOT}/data/raw/nyc_gate1/osm_attic_check"; URL = "https://maps.mail.ru/osm/tools/overpass/api/interpreter"
os.makedirs(D, exist_ok=True)
Q = {"second_ave_stations": 'node[railway=station](40.765,-73.962,40.790,-73.940);out meta;',
     "hudson_yards_station": 'node[railway=station](40.752,-74.006,40.758,-73.998);out meta;'}
DATES = {"2016-06-15": '[date:"2016-06-15T00:00:00Z"]', "current": ""}
out = {}
for qn, q in Q.items():
    for dn, dd in DATES.items():
        body = f"[out:json][timeout:120]{dd};{q}"
        for a in range(6):
            try:
                raw = urllib.request.urlopen(urllib.request.Request(URL, urllib.parse.urlencode({"data": body}).encode()), timeout=180).read()
                j = json.loads(raw); break
            except Exception as e:
                print("retry", qn, dn, e); time.sleep(20)
        p = f"{D}/{qn}_{dn}.json"; open(p, "wb").write(raw)
        ts = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        rec = {"source": "overpass attic verification", "url": URL, "query": body, "acquired_utc": ts,
               "path": os.path.relpath(p, ROOT), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
               "complete": True, "terms": "ODbL 1.0 (OpenStreetMap contributors)"}
        open(f"{ROOT}/data/raw/nyc_gate1/acquisition_ledger.jsonl", "a").write(json.dumps(rec) + "\n")
        out[f"{qn}|{dn}"] = sorted((e["tags"].get("name", ""), e.get("timestamp", "")) for e in j["elements"])
        print(qn, dn, j["osm3s"]["timestamp_osm_base"], out[f"{qn}|{dn}"])
json.dump(out, open(f"{ROOT}/nyc_gate1/NYC_GATE1_OSM_ATTIC_CHECK.json", "w"), indent=1)
