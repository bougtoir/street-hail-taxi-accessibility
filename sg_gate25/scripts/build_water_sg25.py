#!/usr/bin/env python3
"""SG Gate 2.5: water polygons from raw Overpass JSON. natural=water relations: attic 2026-11-15 (maps.mail.ru).
natural=water ways: the attic query ran out of Overpass memory (raw error responses retained), so the CURRENT snapshot
(timestamp_osm_base 2026-12-05) is used; water bodies are treated as static over 3 weeks (disclosed)."""
import os, json, hashlib, datetime, glob, shapely, geopandas as gpd
from shapely.geometry import Polygon, LineString
from shapely.ops import polygonize, unary_union
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); RAW = f"{ROOT}/data/raw/sg_gate25/osm"
geoms, recs = [], []
for e in json.load(open(f"{RAW}/overpass_water_way_current_raw.json"))["elements"]:
    c = [(p["lon"], p["lat"]) for p in e.get("geometry", [])]
    if len(c) >= 4 and c[0] == c[-1]: geoms.append(Polygon(c)); recs.append(("way", e["id"], "current-2026-12-05"))
for e in json.load(open(f"{RAW}/overpass_water_relation_raw.json"))["elements"]:
    outer = [LineString([(p["lon"], p["lat"]) for p in (m.get("geometry") or []) if p]) for m in e.get("members", []) if m.get("role") == "outer" and len([p for p in (m.get("geometry") or []) if p]) >= 2]
    inner = [LineString([(p["lon"], p["lat"]) for p in (m.get("geometry") or []) if p]) for m in e.get("members", []) if m.get("role") == "inner" and len([p for p in (m.get("geometry") or []) if p]) >= 2]
    po = unary_union(list(polygonize(unary_union(outer)))) if outer else None
    if po is None or po.is_empty: continue
    if inner: po = po.difference(unary_union(list(polygonize(unary_union(inner)))))
    geoms.append(po); recs.append(("relation", e["id"], "attic-2026-11-15"))
g = gpd.GeoDataFrame({"element": [r[0] for r in recs], "osmid": [r[1] for r in recs], "snapshot": [r[2] for r in recs]}, geometry=geoms, crs=4326)
g.to_file(f"{RAW}/osm_water.geojson", driver="GeoJSON"); print("water polygons", len(g), g.snapshot.value_counts().to_dict())
with open(f"{RAW}/acquisition_ledger.jsonl", "a") as L:
    for p in sorted(glob.glob(f"{RAW}/overpass_water_*raw.json")) + [f"{RAW}/osm_water.geojson"]:
        b = open(p, "rb").read(); cur = "current" in p
        L.write(json.dumps({"source": "OSM Overpass" + ("" if cur else " attic"), "url": "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
                            "osm_date": "current (timestamp_osm_base 2026-12-05T06:29:35Z)" if cur else "2026-11-15T00:00:00Z",
                            "query": "natural=water in bbox 1.2587,103.8166,1.3234,103.8871", "complete": not (b.startswith(b"{") and b"run out of memory" in b),
                            "accessed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                            "path": os.path.relpath(p, ROOT), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "terms": "ODbL 1.0"}) + "\n")
