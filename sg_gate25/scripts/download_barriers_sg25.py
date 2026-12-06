#!/usr/bin/env python3
"""SG Gate 2.5: barrier layers for the geometric-validity audit (outcome-blind). Same Overpass attic date (2026-11-15) and
study-area buffer as sg_gate2/scripts/download_osm_sg.py. Raw Overpass responses persist in data/raw/sg_gate25/osm/osm_overpass_cache/."""
import os, json, hashlib, datetime, glob
import osmnx as ox, geopandas as gpd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = f"{ROOT}/data/raw/sg_gate25/osm"; os.makedirs(RAW, exist_ok=True)
DATE = os.environ.get("OSM_DATE", "2026-11-15T00:00:00Z")
URL = os.environ.get("OVERPASS_URL", "https://maps.mail.ru/osm/tools/overpass/api")
ox.settings.overpass_url = URL
ox.settings.overpass_settings = '[out:json][timeout:{timeout}]{maxsize}[date:"' + DATE + '"]'
ox.settings.requests_timeout = 900; ox.settings.cache_folder = f"{RAW}/osm_overpass_cache"; ox.settings.use_cache = True
ox.settings.overpass_rate_limit = False
poly = gpd.read_file(f"{ROOT}/data/processed/sg_gate2/study_polygon.geojson").geometry.iloc[0]; buf = poly.buffer(0.006)
LAYERS = {"water": {"natural": "water"}, "waterway": {"waterway": True},
          "rail": {"railway": ["rail", "light_rail", "subway", "monorail"]},
          "barrier": {"barrier": ["fence", "wall", "guard_rail", "retaining_wall", "hedge", "kerb", "jersey_barrier"]},
          "building": {"building": True}}
for name, tags in LAYERS.items():
    try: f = ox.features_from_polygon(buf, tags=tags).reset_index()
    except ox._errors.InsufficientResponseError: print(name, 0, "no matching features", flush=True); continue
    keep = [c for c in ["element", "osmid", "id", "natural", "waterway", "water", "railway", "barrier", "building", "tunnel", "bridge", "layer", "level", "location", "covered", "name", "geometry"] if c in f]
    f = f[keep]
    for c in keep:
        if c != "geometry": f[c] = f[c].astype(str)
    f.to_file(f"{RAW}/osm_{name}.geojson", driver="GeoJSON"); print(name, len(f), flush=True)
with open(f"{RAW}/acquisition_ledger.jsonl", "a") as L:
    for p in sorted(glob.glob(f"{RAW}/osm_overpass_cache/*.json")) + sorted(glob.glob(f"{RAW}/osm_*.geojson")):
        b = open(p, "rb").read()
        L.write(json.dumps({"source": "OSM Overpass attic", "url": URL, "osm_date": DATE, "layers": list(LAYERS),
                            "accessed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                            "path": os.path.relpath(p, ROOT), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
                            "terms": "ODbL 1.0", "osmnx": ox.__version__}) + "\n")
