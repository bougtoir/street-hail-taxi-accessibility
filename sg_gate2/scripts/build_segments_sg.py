#!/usr/bin/env python3
"""SG Gate 2, stage A: frozen Tokyo proxy (analysis/build_segments.py, run_ablation.py) ported to the
URA Central Area with the 2026-11-15 OSM attic snapshot (identical code path to nyc_gate1/scripts/build_segments_nyc.py). Weights, transforms, temporal profile, kernel sigma,
hail-feasibility rule and z-standardisation are copied verbatim. NO TAXI-AVAILABILITY OUTCOME INFORMATION IS READ HERE.
Port-specific choices (documented in SG_GATE2_FROZEN_PROXY_PORT.md):
  * LAT0 = 1.29 (local equirectangular metric constant; geometric, not a weight)
  * station attractor = OSM attic railway=station (Tokyo: NLNI N02 stations, unweighted presence)
  * POI category split (Tokyo split code not in repo; reconstructed from the frozen tag list):
      nightlife = amenity in {bar, nightclub}; hotel_hosp = tourism=hotel or amenity=hospital;
      transit = public_transport present; taxi_stands = amenity=taxi
  * graph downloaded on study polygon + ~500 m buffer; segment universe (z-standardisation, candidates,
    origins) = drive edges whose midpoint lies inside the study polygon (Tokyo: graph clipped to polygon)
  * coarse-geography analogue of Tokyo's 5 wards = URA Master Plan 2019 subzones (for the within-zone null)."""
import os, json, math, numpy as np, pandas as pd, geopandas as gpd
import osmnx as ox
from scipy.spatial import cKDTree
from shapely.geometry import Point
from shapely import contains_xy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW, PROC = f"{ROOT}/data/raw/sg_gate2/osm", f"{ROOT}/data/processed/sg_gate2"
os.makedirs(PROC, exist_ok=True)

HOURS6_5 = list(range(6, 24)) + list(range(0, 6))
COUNTS = [50, 17, 133, 161, 172, 157, 188, 203, 176, 178, 175, 223,
          166, 110, 103, 145, 86, 78, 69, 31, 18, 14, 5, 4]
BASE_P = {h: c / sum(COUNTS) for h, c in zip(HOURS6_5, COUNTS)}
NIGHT_P = {(h + 3) % 24: BASE_P[h] for h in BASE_P}
WKND_NIGHT_BOOST = 1.4
PERIODS = [{"id": f"{wd}_{h:02d}", "weekday": wd, "hour": h}
           for wd in ["weekday", "weekend"] for h in [8, 13, 17, 21, 23]]
CLASS_W = {"motorway": 1.0, "trunk": 1.0, "primary": 1.0, "secondary": 0.7,
           "tertiary": 0.5, "residential": 0.25, "unclassified": 0.25,
           "living_street": 0.10, "service": 0.10, "pedestrian": 0.0}
SIG = 300.0
LAT0 = math.radians(1.29)
def to_m(xy):
    xy = np.asarray(xy, float)
    return np.c_[xy[:, 0] * 111320 * math.cos(LAT0), xy[:, 1] * 110540]
z = lambda s: (s - s.mean()) / (s.std() + 1e-12)

def build():
    poly = gpd.read_file(f"{PROC}/study_polygon.geojson").geometry.iloc[0]
    G = ox.load_graphml(f"{RAW}/osm_drive_graph.graphml")
    edges = ox.graph_to_gdfs(G, nodes=False).reset_index()
    edges = edges[edges.geometry.notna()].copy()
    mid = edges.geometry.interpolate(0.5, normalized=True)
    edges["mx"], edges["my"] = mid.x.to_numpy(), mid.y.to_numpy()
    n_all = len(edges)
    edges = edges[contains_xy(poly, edges.mx.to_numpy(), edges.my.to_numpy())].reset_index(drop=True)
    edges["highway1"] = edges["highway"].apply(lambda h: h[0] if isinstance(h, list) else h)
    edges["w_road"] = edges["highway1"].map(CLASS_W).fillna(0.15)
    edges["hail_ok"] = ~edges["highway1"].isin(["motorway", "motorway_link", "trunk", "trunk_link", "pedestrian"])
    lanes = edges["lanes"] if "lanes" in edges else pd.Series(np.nan, index=edges.index)
    edges["lanes_n"] = pd.to_numeric(lanes, errors="coerce").fillna(1)
    deg = dict(G.out_degree())
    edges["deg"] = (edges["u"].map(deg).fillna(1) + edges["v"].map(deg).fillna(1)) / 2
    mid_m = to_m(np.c_[edges.mx, edges.my])

    def kernel(attr_xy, weight):
        if len(attr_xy) == 0:
            return np.zeros(len(edges))
        tree = cKDTree(to_m(np.asarray(attr_xy)))
        d, idx = tree.query(mid_m, k=min(8, len(attr_xy)), distance_upper_bound=3 * SIG)
        d = np.asarray(d); idx = np.asarray(idx)
        valid = idx < len(attr_xy)
        d = np.where(valid & np.isfinite(d), d, np.nan)
        w = np.where(valid, np.asarray(weight)[np.clip(idx, 0, len(attr_xy) - 1)], 0.0)
        return np.nansum(np.exp(-(d ** 2) / (2 * SIG ** 2)) * w, axis=1)

    pois = gpd.read_file(f"{RAW}/osm_pois.geojson")
    col = lambda c: pois[c].astype(str) if c in pois else pd.Series("nan", index=pois.index)
    cats = {
        "station": col("railway").eq("station"),
        "pois_nightlife": col("amenity").isin(["bar", "nightclub"]),
        "pois_hotel_hosp": col("tourism").eq("hotel") | col("amenity").eq("hospital"),
        "pois_transit": ~col("public_transport").isin(["nan", "None", ""]),
        "pois_taxi_stands": col("amenity").eq("taxi"),
    }
    counts = {}
    for name, w, buf in [("station", 1.0, 0.01), ("pois_nightlife", 1.0, 0.02), ("pois_hotel_hosp", 0.8, 0.02),
                         ("pois_transit", 0.5, 0.02), ("pois_taxi_stands", 1.5, 0.02)]:
        f = pois[cats[name]]
        f = f[f.intersects(poly.buffer(buf))]
        f.to_file(f"{PROC}/osm_{name}.geojson", driver="GeoJSON")
        counts[name] = int(len(f))
        c = f.geometry.centroid
        edges[f"k_{name}"] = kernel(np.c_[c.x, c.y], np.full(len(f), w))
    ts = pois[cats["pois_taxi_stands"]].geometry.centroid
    if len(ts):
        d, _ = cKDTree(to_m(np.c_[ts.x, ts.y])).query(mid_m)
        edges["stand100"] = (d <= 100).astype(float)
    else:
        edges["stand100"] = 0.0

    D = (np.log1p(edges.k_station) * 1.0 + np.log1p(edges.k_pois_nightlife) * 0.8
         + np.log1p(edges.k_pois_hotel_hosp) * 0.6 + np.log1p(edges.k_pois_transit) * 0.4
         + edges.w_road * 1.0 + np.log1p(edges.deg) * 0.3)
    edges["D"] = D
    edges["nl_share"] = 1 / (1 + np.exp(-z(np.log1p(edges.k_pois_nightlife))))
    mix = edges.nl_share.to_numpy()
    SUIT = z(edges.w_road) + 0.5 * z(np.log1p(edges.deg)) + 0.8 * edges.stand100
    CTX = z(np.log1p(edges.k_station)) + 0.6 * z(np.log1p(edges.k_pois_nightlife)) \
        + 0.5 * z(np.log1p(edges.k_pois_hotel_hosp))
    edges["suitability"], edges["context"] = SUIT, CTX
    for per in PERIODS:
        h = per["hour"]
        P = (1 - mix) * BASE_P[h] + mix * NIGHT_P[h]
        if per["weekday"] == "weekend":
            P = P * ((1 - mix) + mix * WKND_NIGHT_BOOST)
        F = edges.w_road.clip(lower=0.05) * (0.3 + edges.D) * P
        edges[f"F_{per['id']}"] = F
        edges[f"A_A_{per['id']}"] = z(np.log1p(F))
        edges[f"A_B_{per['id']}"] = z(z(np.log1p(F)) + 0.5 * SUIT)
        edges[f"A_C_{per['id']}"] = z(z(np.log1p(F)) + 0.5 * SUIT + 0.4 * CTX)
    edges["S_ROAD"] = z(z(edges.w_road) + 0.5 * z(np.log1p(edges.deg)) + 0.3 * z(np.log1p(edges.lanes_n)))
    edges["S_ATTR"] = z(z(np.log1p(edges.k_station)) + 0.6 * z(np.log1p(edges.k_pois_nightlife))
                        + 0.5 * z(np.log1p(edges.k_pois_hotel_hosp)) + 0.4 * z(np.log1p(edges.k_pois_transit))
                        + 0.8 * edges.stand100)
    score_cols = [c for c in edges.columns if c.startswith(("A_", "S_"))]
    edges.loc[~edges.hail_ok, score_cols] = np.nan

    # coarse geography: URA MP2019 subzone containing the segment midpoint (nearest subzone if on a boundary)
    sz = gpd.read_file(f"{PROC}/study_subzones.geojson").reset_index(drop=True)
    pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(edges.mx, edges.my), crs=4326).to_crs(3414)
    j = gpd.sjoin_nearest(pts, sz.to_crs(3414)[["SUBZONE_N", "geometry"]], how="left"); j = j[~j.index.duplicated(keep="first")]
    edges["band"] = pd.factorize(j["SUBZONE_N"].to_numpy(), sort=True)[0].astype(int)
    edges["subzone"] = j["SUBZONE_N"].to_numpy()
    edges["name1"] = edges["name"].apply(lambda n: n[0] if isinstance(n, list) else n) if "name" in edges else None
    # undirected street-segment id shared by the two directions of a two-way street
    edges["useg"] = [f"{min(a, b)}_{max(a, b)}_{round(L, 1)}" for a, b, L in zip(edges.u, edges.v, edges.length)]

    keep = ["u", "v", "key", "length", "highway1", "w_road", "hail_ok", "lanes_n", "deg", "mx", "my",
            "k_station", "k_pois_nightlife", "k_pois_hotel_hosp", "k_pois_transit", "k_pois_taxi_stands",
            "stand100", "D", "nl_share", "suitability", "context", "band", "subzone", "name1", "useg"] + \
           [c for c in edges.columns if c.startswith(("F_", "A_", "S_"))]
    edges[keep].to_parquet(f"{PROC}/segments_sg.parquet")
    edges[["u", "v", "key", "useg", "geometry"]].to_file(f"{PROC}/segments_sg_geom.geojson", driver="GeoJSON")
    info = {"n_edges_downloaded_buffered": int(n_all), "n_edges_in_study_area": int(len(edges)),
            "n_hail_ok": int(edges.hail_ok.sum()), "n_undirected_segments": int(edges.useg.nunique()),
            "attractor_counts": counts, "highway_counts": edges.highway1.value_counts().to_dict(),
            "stand100_share": float(edges.stand100.mean()), "lanes_mapped_share": float(pd.to_numeric(lanes, errors="coerce").notna().mean())}
    json.dump(info, open(f"{PROC}/segments_sg_info.json", "w"), indent=1)
    print(json.dumps(info, indent=1))

if __name__ == "__main__":
    build()
