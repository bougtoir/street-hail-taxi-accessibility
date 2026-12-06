#!/usr/bin/env python3
"""OSM snapshot for SG Gate 2 (attic date 2026-11-15, mid observation month) via Overpass attic queries ([date:...]) with the frozen Tokyo
download rules (analysis/download_data.py): drive + walk graphs (simplify=True, retain_all=False),
POIs with the same tag dictionary. Raw Overpass JSON responses are kept in the OSMnx cache folder
data/raw/sg_gate2/osm_overpass_cache/ (persisted, hashed in the ledger)."""
import os, sys, json, hashlib, datetime, glob
import osmnx as ox, geopandas as gpd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = f"{ROOT}/data/raw/sg_gate2/osm"; PROC = f"{ROOT}/data/processed/sg_gate2"
DATE = os.environ.get("OSM_DATE", "2026-11-15T00:00:00Z")
URL = os.environ.get("OVERPASS_URL", "https://maps.mail.ru/osm/tools/overpass/api")
ox.settings.overpass_url = URL
ox.settings.overpass_settings = '[out:json][timeout:{timeout}]{maxsize}[date:"' + DATE + '"]'
ox.settings.requests_timeout = 900
ox.settings.cache_folder = f"{RAW}/osm_overpass_cache"; ox.settings.use_cache = True
ox.settings.overpass_rate_limit = False
poly = gpd.read_file(f"{PROC}/study_polygon.geojson").geometry.iloc[0]
buf = poly.buffer(0.006)  # ~500 m so walk paths/candidates at the edge are not truncated
what = sys.argv[1:] or ["drive", "walk", "pois"]
if "drive" in what:
    G = ox.graph_from_polygon(buf, network_type="drive", retain_all=False, simplify=True)
    ox.save_graphml(G, f"{RAW}/osm_drive_graph.graphml"); print("drive", len(G), G.size(), flush=True)
if "walk" in what:
    W = ox.graph_from_polygon(buf, network_type="walk", retain_all=False, simplify=True)
    ox.save_graphml(W, f"{RAW}/osm_walk_graph.graphml"); print("walk", len(W), W.size(), flush=True)
if "pois" in what:
    tags = {"railway": ["station"], "public_transport": True,
            "amenity": ["taxi", "bar", "nightclub", "hospital"],
            "tourism": ["hotel", "attraction"], "shop": True, "office": True,
            "aeroway": ["aerodrome"]}
    f = ox.features_from_polygon(buf, tags=tags)
    f[f.geometry.geom_type.isin(["Point", "Polygon", "MultiPolygon"])].to_file(f"{RAW}/osm_pois.geojson", driver="GeoJSON")
    print("pois", len(f), flush=True)
with open(f"{RAW}/acquisition_ledger.jsonl", "a") as L:
    for p in sorted(glob.glob(f"{RAW}/osm_overpass_cache/*.json")):
        b = open(p, "rb").read()
        L.write(json.dumps({"source": "OSM Overpass attic", "url": URL, "osm_date": DATE, "parts": what,
                            "accessed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                            "path": os.path.relpath(p, ROOT), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
                            "terms": "ODbL 1.0", "osmnx": ox.__version__}) + "\n")
