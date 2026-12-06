#!/usr/bin/env python3
"""SG Gate 2 stage C1: snapshot QC, completeness and anomaly flags (SG_GATE2_COMPLETENESS_RULE.md). Uses no proxy score.
Outputs SG_GATE2_SNAPSHOT_QC.csv, SG_GATE2_ACQUISITION_LEDGER.csv, data/processed/sg_gate2/blocks.csv and points.npz
(valid snapshots, SVY21 coordinates within the study polygon bounding box + 500 m)."""
import os, json, gzip, hashlib, csv, datetime, numpy as np, pandas as pd, geopandas as gpd
from scipy.stats import spearmanr
from common_sg import ROOT, API, PROC, MIN_SNAPS, STALE_S
sch = pd.read_csv(f"{ROOT}/sg_gate2/SG_GATE2_SNAPSHOT_SCHEDULE.csv")
log = {}
for l in open(f"{API}/acquisition_log.jsonl"):
    r = json.loads(l); log[r["path"]] = r
pa = gpd.read_file(f"{ROOT}/data/raw/sg_gate2/boundaries/d_4765db0e87b9c86336792efe8a1f7a66.geojson").to_crs(3414)
poly = gpd.read_file(f"{PROC}/study_polygon.geojson").to_crs(3414).geometry.iloc[0]
bx0, by0, bx1, by1 = poly.bounds; G2 = (bx0 - 2000, by0 - 2000, bx1 + 2000, by1 + 2000); BB = (bx0 - 500, by0 - 500, bx1 + 500, by1 + 500)
def grid(xy, box, c=500.0):
    m = (xy[:, 0] >= box[0]) & (xy[:, 0] < box[2]) & (xy[:, 1] >= box[1]) & (xy[:, 1] < box[3]); q = xy[m]
    nx, ny = int(np.ceil((box[2] - box[0]) / c)), int(np.ceil((box[3] - box[1]) / c))
    return np.bincount(((q[:, 0] - box[0]) // c).astype(int) * ny + ((q[:, 1] - box[1]) // c).astype(int), minlength=nx * ny)
ISL = (pa.total_bounds[0], pa.total_bounds[1], pa.total_bounds[2] + 1, pa.total_bounds[3] + 1)
rows, ledger, pts, offs = [], [], [], [0]
prev = {}
for _, s in sch.iterrows():
    q = s.api_date_time_param; rel = f"data/raw/sg_gate2/api/taxi/{q.replace(':', '')}.json.gz"; p = f"{ROOT}/{rel}"; L = log.get(rel, {})
    r = dict(date=s.date, anchor_hour=s.anchor_hour, day_class=s.day_class, requested_local=s.requested_local, api_date_time_param=q,
             requested_utc=s.requested_utc, http_status=L.get("http_status", "MISSING"), retries=L.get("retries", ""), acquired_utc=L.get("acquired_utc", ""),
             returned_timestamp="", returned_utc="", lag_s="", taxi_count="", coordinate_count="", sha256="", coordset_sha256="",
             prev_count_diff="", rel_count_change="", grid_spearman_prev="", occupied_cell_retention="", region_shift_class="",
             technical_invalid="", A1="", A2="", A3="", A4="", technically_valid=False)
    reason = []
    if not os.path.exists(p): reason.append("no_response")
    else:
        b = gzip.open(p).read(); r["sha256"] = hashlib.sha256(b).hexdigest()
        try:
            f = json.loads(b)["features"][0]; g = f["geometry"]; c = np.asarray(g["coordinates"], float)
            ts = datetime.datetime.fromisoformat(f["properties"]["timestamp"]); rq = datetime.datetime.fromisoformat(s.requested_local)
            r.update(returned_timestamp=ts.isoformat(), returned_utc=ts.astimezone(datetime.timezone.utc).isoformat(), lag_s=(rq - ts).total_seconds(),
                     taxi_count=f["properties"]["taxi_count"], coordinate_count=len(c),
                     coordset_sha256=hashlib.sha256(np.round(c[np.lexsort(c.T[::-1])], 6).tobytes()).hexdigest())
            if g["type"] != "MultiPoint" or not len(c) or (c[:, 0] < 103.5).any() or (c[:, 0] > 104.2).any() or (c[:, 1] < 1.1).any() or (c[:, 1] > 1.5).any(): reason.append("malformed")
            if int(r["taxi_count"]) != len(c): reason.append("count_mismatch")
            if r["lag_s"] < 0 or r["lag_s"] > STALE_S: reason.append("stale_or_future")
        except Exception:
            reason.append("unparseable")
        ledger.append(dict(requested_local=s.requested_local, api_date_time_param=q, endpoint=L.get("url", ""), http_status=r["http_status"],
                           returned_timestamp=r["returned_timestamp"], sha256=r["sha256"], sha256_matches_log=r["sha256"] == L.get("sha256"),
                           taxi_count=r["taxi_count"], coordinate_count=r["coordinate_count"], acquired_utc=r["acquired_utc"], api_key_used=False,
                           bytes=len(b), raw_path=rel))
    key = (s.date, s.anchor_hour); pv = prev.get(key)
    if not reason and pv is not None and r["returned_timestamp"] == pv["ts"]: reason.append("duplicate_timestamp")
    r["technical_invalid"] = ";".join(reason); r["technically_valid"] = not reason
    if r["technically_valid"]:
        xy = gpd.GeoSeries(gpd.points_from_xy(c[:, 0], c[:, 1]), crs=4326).to_crs(3414); xy = np.c_[xy.x, xy.y]
        gl, gi = grid(xy, G2), grid(xy, ISL)
        reg = gpd.sjoin(gpd.GeoDataFrame(geometry=gpd.points_from_xy(xy[:, 0], xy[:, 1]), crs=3414), pa[["REGION_N", "geometry"]], how="left", predicate="within")
        rc = reg.REGION_N.value_counts().reindex(sorted(pa.REGION_N.unique()), fill_value=0).to_numpy()
        if pv is not None:
            d = len(xy) - pv["n"]; r.update(prev_count_diff=d, rel_count_change=d / pv["n"],
                                            grid_spearman_prev=spearmanr(gl, pv["gl"]).statistic,
                                            occupied_cell_retention=((gi > 0) & (pv["gi"] > 0)).sum() / max((pv["gi"] > 0).sum(), 1))
            r["A1"] = abs(r["rel_count_change"]) > 0.25; r["A2"] = r["grid_spearman_prev"] < 0.6; r["A3"] = r["occupied_cell_retention"] < 0.8
            r["A4"] = r["coordset_sha256"] == pv["ch"]
            if r["A1"]:
                dr = rc - pv["rc"]; share = np.abs(dr) / max(np.abs(dr).sum(), 1); rr = dr / np.maximum(pv["rc"], 1)
                r["region_shift_class"] = ("concentrated" if share.max() > 0.5 else
                                           "near-uniform" if (np.sign(dr) == np.sign(d)).all() and np.ptp(rr) <= 0.10 else "diffuse")
        else:
            r.update(A1=False, A2=False, A3=False, A4=False)
        prev[key] = dict(ts=r["returned_timestamp"], n=len(xy), gl=gl, gi=gi, ch=r["coordset_sha256"], rc=rc)
        m = (xy[:, 0] >= BB[0]) & (xy[:, 0] <= BB[2]) & (xy[:, 1] >= BB[1]) & (xy[:, 1] <= BB[3]); pts.append(xy[m]); offs.append(offs[-1] + int(m.sum()))
        r["_k"] = len(pts) - 1
    rows.append(r)
qc = pd.DataFrame(rows); qc["anomaly_any"] = qc[["A1", "A2", "A3", "A4"]].apply(lambda x: bool(any(v is True for v in x)), axis=1)
qc.drop(columns="_k").to_csv(f"{ROOT}/sg_gate2/SG_GATE2_SNAPSHOT_QC.csv", index=False)
pd.DataFrame(ledger).to_csv(f"{ROOT}/sg_gate2/SG_GATE2_ACQUISITION_LEDGER.csv", index=False)
v = qc[qc.technically_valid]
np.savez_compressed(f"{PROC}/points.npz", xy=np.concatenate(pts), off=np.array(offs), date=v.date.to_numpy(str), hour=v.anchor_hour.str[:2].astype(int).to_numpy(),
                    anomaly=v.anomaly_any.to_numpy(bool), island_count=v.coordinate_count.astype(int).to_numpy())
bl = qc.groupby(["date", "anchor_hour", "day_class"]).agg(n_valid=("technically_valid", "sum"), n_anomaly=("anomaly_any", "sum")).reset_index()
bl["complete"] = bl.n_valid >= 9; bl.to_csv(f"{PROC}/blocks.csv", index=False)
print("requests", len(qc), "ok", int((qc.http_status == 200).sum()), "valid", int(qc.technically_valid.sum()), "anomaly", int(qc.anomaly_any.sum()),
      "complete blocks", int(bl.complete.sum()), "/", len(bl), json.dumps(qc.technical_invalid.value_counts().to_dict()))
