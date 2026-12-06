#!/usr/bin/env python3
"""NYC Gate 1, stage C (outcome surface; proxy-blind): clean TLC pickups for one month (frozen period hours),
snap them to undirected study-area street segments, and store per-(segment, date, hour) counts and Gaussian
kernel sums. Reads only TLC files, the study polygon and segment geometry (no proxy score, no selection).
Usage: MONTH=2016-06 outcome_nyc.py"""
import os, glob, json, gzip, io, math, datetime, calendar, numpy as np, pandas as pd, geopandas as gpd
from shapely import contains_xy
from scipy.spatial import cKDTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW, PROC = f"{ROOT}/data/raw/nyc_gate1", f"{ROOT}/data/processed/nyc_gate1"
MONTH = os.environ.get("MONTH", "2016-06"); HOURS = [8, 13, 17, 21, 23]
SNAP, SNAP_S, SIGMAS = 50.0, 25.0, [50.0, 100.0]
BBOX = (-74.30, -73.65, 40.45, 40.95); LIMIT = 200000
LAT0 = math.radians(40.76)
def to_m(x, y): return np.c_[np.asarray(x) * 111320 * math.cos(LAT0), np.asarray(y) * 110540]

y, m = map(int, MONTH.split("-")); ndays = calendar.monthrange(y, m)[1]
dates = [datetime.date(y, m, d).isoformat() for d in range(1, ndays + 1)]
led = [json.loads(l) for l in open(f"{RAW}/acquisition_ledger.jsonl") if '"socrata uacg-pexx hourly window"' in l]
led = {r["path"]: r for r in led}
missing, frames = [], []
for d in dates:
    for h in HOURS:
        p = f"{RAW}/tlc/socrata_hours/{d}/h{h:02d}.csv.gz"; rel = os.path.relpath(p, ROOT)
        if not os.path.exists(p) or rel not in led or not led[rel]["complete"]:
            missing.append(f"{d} h{h:02d}"); continue
        f = pd.read_csv(p, dtype=str); f["_win_date"], f["_win_hour"] = d, h; frames.append(f)
cl = {"month": MONTH, "windows_expected": len(dates) * len(HOURS), "windows_missing": missing,
      "complete": not missing}
if missing:
    for stale in (f"{PROC}/counts_{MONTH}.parquet", f"{PROC}/kernel_{MONTH}.parquet", f"{PROC}/pickups_{MONTH}.parquet"):
        if os.path.exists(stale): os.remove(stale)
    json.dump(cl, open(f"{PROC}/outcome_{MONTH}_cleaning.json", "w"), indent=1)
    raise SystemExit(f"R0 incomplete month {MONTH}: {len(missing)} windows missing")
t = pd.concat(frames, ignore_index=True); cl["rows_raw"] = int(len(t))
def step(name, keep):
    global t
    cl[name] = int((~keep).sum()); t = t[keep].copy()
pu = pd.to_datetime(t.tpep_pickup_datetime, errors="coerce"); do = pd.to_datetime(t.tpep_dropoff_datetime, errors="coerce")
t["pu"], t["do"] = pu, do
step("R1_malformed_timestamp", t.pu.notna() & t.do.notna())
step("R2_outside_window", (t.pu.dt.strftime("%Y-%m-%d") == t._win_date) & (t.pu.dt.hour == t._win_hour))
for c in ["pickup_longitude", "pickup_latitude", "trip_distance", "fare_amount"]:
    t[c] = pd.to_numeric(t[c], errors="coerce")
step("R3_missing_or_zero_coord", t.pickup_longitude.notna() & t.pickup_latitude.notna()
     & (t.pickup_longitude != 0) & (t.pickup_latitude != 0))
step("R4_outside_nyc_bbox", t.pickup_longitude.between(BBOX[0], BBOX[1]) & t.pickup_latitude.between(BBOX[2], BBOX[3]))
raw_cols = [c for c in t.columns if not c.startswith("_") and c not in ("pu", "do")]
step("R5_exact_duplicate", ~t.duplicated(subset=raw_cols))
dur = (t["do"] - t["pu"]).dt.total_seconds()
step("R6_bad_duration", (dur > 0) & (dur <= 6 * 3600))
step("R7_bad_distance", (t.trip_distance > 0) & (t.trip_distance <= 100))
step("R8_negative_fare", t.fare_amount >= 0)
step("R9_bad_ratecode", t.ratecodeid.isin([str(i) for i in range(1, 7)]))
cl["rows_clean_nyc"] = int(len(t))
poly = gpd.read_file(f"{PROC}/study_polygon.geojson").geometry.iloc[0]
step("R10_outside_study_area", contains_xy(poly, t.pickup_longitude.to_numpy(), t.pickup_latitude.to_numpy()))
cl["rows_in_study_area"] = int(len(t))

# snapping to undirected study-area drive-edge geometry (all classes), metric frame
g = gpd.read_file(f"{PROC}/segments_nyc_geom.geojson").drop_duplicates("useg").reset_index(drop=True)
g = g.set_crs(4326, allow_override=True).to_crs(32618)
pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(t.pickup_longitude, t.pickup_latitude), crs=4326).to_crs(32618)
j = gpd.sjoin_nearest(pts, g[["useg", "geometry"]], how="left", max_distance=SNAP, distance_col="snap_d")
j = j[~j.index.duplicated(keep="first")]
t["useg"], t["snap_d"] = j["useg"].to_numpy(), j["snap_d"].to_numpy()
cl["R11_beyond_50m_of_drive_edge"] = int(t.useg.isna().sum())
cl["rows_snapped_50m"] = int(t.useg.notna().sum()); cl["rows_snapped_25m"] = int((t.snap_d <= SNAP_S).sum())
cl["snap_distance_quantiles_m"] = {str(q): float(t.snap_d.quantile(q)) for q in [0.5, 0.9, 0.99]}
t["date"], t["hour"] = t._win_date, t._win_hour
t[["date", "hour", "pickup_longitude", "pickup_latitude", "useg", "snap_d"]].to_parquet(f"{PROC}/pickups_{MONTH}.parquet")
s = t[t.useg.notna()]
cnt = s.groupby(["useg", "date", "hour"]).size().rename("n50").to_frame()
cnt["n25"] = s[s.snap_d <= SNAP_S].groupby(["useg", "date", "hour"]).size()
cnt = cnt.fillna(0).reset_index()
cnt.to_parquet(f"{PROC}/counts_{MONTH}.parquet")
# Gaussian kernel sums at segment midpoints (pickups/hour weighting, Euclidean), per date-hour
seg = pd.read_parquet(f"{PROC}/segments_nyc.parquet").drop_duplicates("useg").reset_index(drop=True)
mid = to_m(seg.mx, seg.my); P = to_m(t.pickup_longitude, t.pickup_latitude)
ker = []
for (d, h), idx in t.groupby(["date", "hour"]).indices.items():
    tree = cKDTree(P[idx])
    for sg in SIGMAS:
        nb = tree.query_ball_point(mid, r=3 * sg)
        v = np.array([np.exp(-((P[idx][b] - mid[i]) ** 2).sum(1) / (2 * sg ** 2)).sum() if b else 0.0
                      for i, b in enumerate(nb)])
        ker.append(pd.DataFrame({"useg": seg.useg, "date": d, "hour": h, "sigma": sg, "k": v}))
pd.concat(ker).to_parquet(f"{PROC}/kernel_{MONTH}.parquet")
json.dump(cl, open(f"{PROC}/outcome_{MONTH}_cleaning.json", "w"), indent=1)
print(json.dumps(cl, indent=1))
