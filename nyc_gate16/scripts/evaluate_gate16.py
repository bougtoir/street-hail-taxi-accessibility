#!/usr/bin/env python3
"""NYC Gate 1.6, stage D: external TLC evaluation of the outcome-blind Gate 1.6 selections (June 2016).
Main analysis: every candidate/origin tolerance T with the frozen outcome attachment (<= 50 m). Factorial: T_c x T_y."""
import os, json, hashlib, subprocess, datetime, platform, numpy as np, pandas as pd, geopandas as gpd
from common16 import *
HOURS = [8, 13, 17, 21, 23]; B, WALK_M_PER_MIN, MONTH = 5000, 75.0, "2016-06"
TC_F, TY_F = [15, 25, 35], [15, 25, 35, 50, 75]
CANON = f"{ROOT}/analysis/nyc_gate16_canonical_results.json"; OUT = f"{ROOT}/nyc_gate16"
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
g = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True).stdout.strip()
man = json.load(open(f"{PROC}/selection_manifest_gate16.json"))
bad = [f for f, h in man["sha256"].items() if sha(f"{PROC}/{f}") != h]; assert not bad, f"selections changed: {bad}"
pre = g("log", "--format=%H", "--grep=Gate 1.6 pre-registration lock", "-1")
pre_man = g("show", f"{pre}:{os.path.relpath(f'{PROC}/selection_manifest_gate16.json', g('rev-parse', '--show-toplevel'))}") if pre else ""
MATCH = bool(pre_man) and json.loads(pre_man)["sha256"] == man["sha256"]
assert MATCH or os.environ.get("ALLOW_UNREGISTERED_SELECTION") == "1", "Gate 1.6 selections differ from pre-registration"
dec = json.load(open(f"{PROC}/primary_decision_gate16.json")); PT = dec["primary_tolerance_m"]; RS = dec["reasonable_tolerances"]
CS = np.load(f"{PROC}/common_sample.npy")
seg = pd.read_parquet(f"{P1}/segments_nyc.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True); nc = len(cand)
SC = np.stack([cand[f"A_C_{p}"].to_numpy() for p in PERIODS])
L100 = np.maximum(cand.length.to_numpy(), 25.0) / 100.0
ux = {u: i for i, u in enumerate(pd.unique(cand.useg))}; cu = cand.useg.map(ux).to_numpy()
# outcome surfaces by outcome-attachment tolerance T_y (nearest undirected drive edge, all classes)
pk = pd.read_parquet(f"{P1}/pickups_{MONTH}.parquet")
r75 = f"{PROC}/pickups_resnap75_{MONTH}.parquet"
if not os.path.exists(r75):
    u = pk[pk.useg.isna()]; gg = gpd.read_file(f"{P1}/segments_nyc_geom.geojson").drop_duplicates("useg").reset_index(drop=True)
    gg = gg.set_crs(4326, allow_override=True).to_crs(32618)
    pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(u.pickup_longitude, u.pickup_latitude), crs=4326).to_crs(32618)
    j = gpd.sjoin_nearest(pts, gg[["useg", "geometry"]], how="left", max_distance=75.0, distance_col="snap_d"); j = j[~j.index.duplicated(keep="first")]
    pd.DataFrame({"row": u.index.to_numpy(), "useg75": j["useg"].to_numpy(), "snap_d75": j["snap_d"].to_numpy()}).to_parquet(r75)
rs = pd.read_parquet(r75).set_index("row")
pk["useg_any"], pk["d_any"] = pk.useg, pk.snap_d
pk.loc[rs.index, "useg_any"], pk.loc[rs.index, "d_any"] = rs.useg75.to_numpy(), rs.snap_d75.to_numpy()
dates = sorted(pd.unique(pk.date)); wk = np.array([pd.Timestamp(d).dayofweek >= 5 for d in dates])
gcl = gpd.read_file(f"{P1}/segments_nyc_geom.geojson").drop_duplicates("useg"); hail_useg = set(cand.useg)
cnt0 = pd.read_parquet(f"{P1}/counts_{MONTH}.parquet")
def surface(ty):
    s = pk[pk.d_any <= ty]; s = s[s.useg_any.isin(ux)]
    A = np.zeros((len(ux), len(dates), len(HOURS)))
    c = s.groupby(["useg_any", "date", "hour"]).size().reset_index(name="n")
    A[c.useg_any.map(ux).to_numpy(), c.date.map({d: i for i, d in enumerate(dates)}).to_numpy(), c.hour.map({h: i for i, h in enumerate(HOURS)}).to_numpy()] = c.n
    Y = np.zeros((10, nc))
    for a, p in enumerate(PERIODS):
        dm = wk if p.startswith("weekend") else ~wk; Y[a] = (A[:, :, HOURS.index(int(p[-2:]))] * dm).sum(1)[cu] / dm.sum() / L100
    return Y
def ycov(ty):
    m = pk.d_any <= ty
    return {"pickups_in_study_area": int(len(pk)), "matched": int(m.sum()), "match_rate": float(m.mean()),
            "matched_to_hail_feasible_segment_share": float(pk.useg_any[m].isin(hail_useg).mean()),
            **{f"attach_m_{k}": float(np.percentile(pk.d_any[m], p)) for k, p in (("median", 50), ("p90", 90), ("p95", 95), ("max", 100))}}
YS = {ty: surface(ty) for ty in TY_F}
# reproduce the frozen Gate 1 surface counts exactly (n50 / n25)
chk = {}
for ty, col in ((50, "n50"), (25, "n25")):
    s = pk[pk.d_any <= ty].groupby(["useg_any", "date", "hour"]).size(); ref = cnt0.set_index(["useg", "date", "hour"])[col]; ref = ref[ref > 0]
    s.index.names = ref.index.names; chk[col] = bool(s.sort_index().astype(int).equals(ref.sort_index().astype(int)))
rng = np.random.default_rng(SEED); BIX = rng.integers(0, NO, (B, NO))
def ci(num_o, den_o): return np.percentile(num_o[BIX].sum(1) / np.maximum(den_o[BIX].sum(1), 1e-12), [2.5, 97.5]).tolist()
def dYof(J, Y): YO = Y[:, O]; Jc = np.where(J >= 0, J, 0); return np.where(J >= 0, np.take_along_axis(Y, Jc, 1) - YO, np.nan)
def ends(d, boot=True):
    v = np.isfinite(d); pos, neg = (d > 0) & v, (d < 0) & v; n = v.sum(0).astype(float)
    o = {"n": int(v.sum()), "P_improve": pos.sum() / v.sum(), "P_worse": neg.sum() / v.sum(), "P_zero": 1 - (pos.sum() + neg.sum()) / v.sum(),
         "net_improve": (pos.sum() - neg.sum()) / v.sum(), "mean_dY": float(np.nanmean(d)), "median_dY": float(np.nanmedian(d))}
    if boot:
        o.update({"net_improve_ci": ci((pos.sum(0) - neg.sum(0)) * 1., n), "mean_dY_ci": ci(np.where(v, d, 0).sum(0), n),
                  "P_improve_ci": ci(pos.sum(0) * 1., n), "P_worse_ci": ci(neg.sum(0) * 1., n)})
    return {k: (float(x) if isinstance(x, (np.floating, float)) else x) for k, x in o.items()}
def evaluate(z, Y, b, full=True, mask=None):
    r = RADII[b]; J = z["J_stay"][:, b].copy(); NM = z["NM_stay"][b].copy()
    if mask is not None: J[:, ~mask] = -1; NM[~mask] = -1
    d = dYof(J, Y); e = ends(d); v = J >= 0; Dj = np.where(v, z["Dj_stay"][:, b], np.nan)
    e.update({"stay_share": float((J == O)[v].mean()), "walk_m_mean": float(np.nanmean(Dj)), "walk_min_mean": float(np.nanmean(Dj)) / WALK_M_PER_MIN,
              "n_origins": int(v[0].sum())})
    dn = dYof(np.broadcast_to(NM, (10, NO)).copy(), Y); diff = d - dn; vv = np.isfinite(diff)
    e["nm"] = ends(dn, False); e["proxy_minus_nm_mean"] = float(np.nanmean(diff)); e["proxy_minus_nm_ci"] = ci(np.where(vv, diff, 0).sum(0), vv.sum(0) * 1.)
    if not full: return e
    E, D = z["E"], z["D"]; YO = Y[:, O]; pr, ng = np.full((10, NO), np.nan), np.full((10, NO), np.nan)
    for i in np.where(v[0])[0]:
        js = np.union1d(E[i][(E[i] >= 0) & (D[i] <= r)], [O[i]]); yj = Y[:, js]
        pr[:, i] = (yj > YO[:, [i]]).mean(1); ng[:, i] = (yj < YO[:, [i]]).mean(1)
    e["random_P_improve"], e["random_P_worse"] = float(np.nanmean(pr)), float(np.nanmean(ng)); e["random_net"] = e["random_P_improve"] - e["random_P_worse"]
    return e
res = {"_provenance": {}, "primary_decision": {k: v for k, v in dec.items() if k not in ("overlap", "stability")}, "representation": man["representation"],
       "worst_links": man["worst_implausible_selected_links"], "outcome_coverage": {str(t): ycov(t) for t in TY_F}, "outcome_count_reproduction": chk,
       "results": {}, "common": {}, "factorial": {}, "frontier": {}}
for t in TOLS:
    z = load(t); JP = np.load(f"{PROC}/perm_t{t}.npy", mmap_mode="r")
    for b, r in enumerate(RADII):
        e = evaluate(z, YS[50], b); nul = []
        for p in range(JP.shape[0]):
            dp = dYof(np.asarray(JP[p, :, b], dtype=np.int64), YS[50]); vp = np.isfinite(dp); nul.append((((dp > 0) & vp).sum() - ((dp < 0) & vp).sum()) / vp.sum())
        nul = np.array(nul); e["perm_net_mean"] = float(nul.mean()); e["perm_net_q"] = np.percentile(nul, [2.5, 97.5]).tolist()
        e["perm_net_p"] = float((1 + (nul >= e["net_improve"]).sum()) / (1 + len(nul)))
        res["results"][f"{t}_{r}"] = e
        res["common"][f"{t}_{r}"] = evaluate(z, YS[50], b, full=False, mask=CS)
    print("done", t, flush=True)
for tc in TC_F:
    z = load(tc)
    for ty in TY_F:
        for b, r in enumerate(RADII): res["factorial"][f"{tc}_{ty}_{r}"] = evaluate(z, YS[ty], b, full=False)
R = lambda t, r: res["results"][f"{t}_{r}"]
def knee(t):
    n = [R(t, r)["net_improve"] for r in RADII]; g0 = (n[1] - n[0]) / 1.0
    for j, rk in ((1, 200), (2, 300)):
        if (n[j + 1] - n[j]) / ((RADII[j + 1] - RADII[j]) / 100) < 0.5 * g0: return rk
    return None
for t in TOLS:
    n = [R(t, r)["net_improve"] for r in RADII]
    res["frontier"][str(t)] = {"net": n, "marginal_100_200": n[1] - n[0], "marginal_200_300": n[2] - n[1], "marginal_300_500": n[3] - n[2],
                               "walk_m_mean": [R(t, r)["walk_m_mean"] for r in RADII], "knee": knee(t)}
def verdict(e): lo, hi = e["proxy_minus_nm_ci"]; return "better" if lo > 0 else "worse" if hi < 0 else "nd"
cells = [(t, r) for t in RS for r in RADII]; inv = {}
nets = {c: R(*c)["net_improve"] for c in cells}
inv["1_net_positive"] = ("STABLE" if min(nets.values()) > 0 else "MODERATELY SENSITIVE" if all(nets[(t, r)] > 0 for t in RS for r in RADII[1:]) else "UNSTABLE")
ok_r = [sum(R(t, r)["net_improve_ci"][0] > 0 for r in RADII) for t in RS]
inv["2_ci_above_zero"] = "STABLE" if min(ok_r) == 4 else "MODERATELY SENSITIVE" if min(ok_r) >= 3 else "UNSTABLE"
fail = sum(not (R(*c)["perm_net_p"] < 0.05 and R(*c)["net_improve"] > R(*c)["random_net"]) for c in cells)
inv["3_beats_random_permuted"] = "STABLE" if fail == 0 else "MODERATELY SENSITIVE" if fail <= 0.10 * len(cells) else "UNSTABLE"
hv = {str(r): {str(t): verdict(R(t, r)) for t in RS} for r in RADII}
ndiff = sum(len(set(hv[str(r)].values())) > 1 for r in RADII); prim_v = {str(r): verdict(R(PT, r)) for r in RADII} if PT else {}
anyworse = any(v == "worse" and prim_v.get(r) != "worse" for r in hv for v in hv[r].values())
inv["4_heuristic"] = "STABLE" if ndiff == 0 else "MODERATELY SENSITIVE" if ndiff == 1 and not anyworse else "UNSTABLE"
ks = {str(t): res["frontier"][str(t)]["knee"] for t in RS}; kv = set(ks.values())
inv["5_frontier"] = "STABLE" if kv == {200} else "MODERATELY SENSITIVE" if None not in kv and max(kv) - min(kv) <= 100 else "UNSTABLE"
rng_r = {str(r): max(R(t, r)["net_improve"] for t in RS) - min(R(t, r)["net_improve"] for t in RS) for r in RADII}
inv["6_no_single_tolerance"] = "UNSTABLE" if inv["1_net_positive"] == "UNSTABLE" else "STABLE" if max(rng_r.values()) <= 0.10 else "MODERATELY SENSITIVE"
cd = {f"{t}_{r}": res["common"][f"{t}_{r}"]["net_improve"] - R(t, r)["net_improve"] for t, r in cells}
inv["7_common_sample"] = ("STABLE" if all(res["common"][f"{t}_{r}"]["net_improve_ci"][0] > 0 and abs(cd[f"{t}_{r}"]) <= 0.05 for t, r in cells)
                          else "MODERATELY SENSITIVE" if all(res["common"][f"{t}_{r}"]["net_improve"] > 0 for t, r in cells) else "UNSTABLE")
fac = [res["factorial"][k] for k in res["factorial"]]
res["factorial_summary"] = {
    "all_cells_ci_above_zero": bool(all(e["net_improve_ci"][0] > 0 for e in fac)),
    "range_over_outcome_tol_given_candidate_tol": {str(r): max(max(res["factorial"][f"{tc}_{ty}_{r}"]["net_improve"] for ty in TY_F) - min(res["factorial"][f"{tc}_{ty}_{r}"]["net_improve"] for ty in TY_F) for tc in TC_F) for r in RADII},
    "range_over_candidate_tol_given_outcome_tol": {str(r): max(max(res["factorial"][f"{tc}_{ty}_{r}"]["net_improve"] for tc in TC_F) - min(res["factorial"][f"{tc}_{ty}_{r}"]["net_improve"] for tc in TC_F) for ty in TY_F) for r in RADII}}
res["invariance"] = {"reasonable_tolerances": RS, "primary_tolerance_m": PT, "dimensions": inv, "knee_by_tolerance": ks,
                     "knee_label": "STABLE AT 200 m" if inv["5_frontier"] == "STABLE" else "SHIFTED BUT SIMILAR" if inv["5_frontier"] == "MODERATELY SENSITIVE" else "UNSTABLE",
                     "heuristic_verdicts": hv, "primary_heuristic_verdicts": prim_v, "net_range_by_radius": rng_r, "common_minus_full": cd, "perm_random_failures": fail}
g15 = json.load(open(f"{ROOT}/analysis/nyc_gate15_canonical_results.json"))
res["gate15_consistency_T25"] = {str(r): {k: [R(25, r)[k], g15["results"][f"10_stay_{r}"][k]] for k in ("net_improve", "mean_dY", "P_improve", "stay_share")} for r in RADII}
res["_provenance"] = {"generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "git_head": g("rev-parse", "HEAD"),
    "preregistration_commit": g("log", "--format=%H %cI", "--grep=Gate 1.6 pre-registration lock", "-1"), "selection_matches_preregistration": MATCH,
    "selection_manifest_sha256": man["sha256"], "month": MONTH, "pickups_sha256": sha(f"{P1}/pickups_{MONTH}.parquet"), "bootstrap_B": B, "seed": SEED,
    "python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}
def clean(x):
    if isinstance(x, dict): return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [clean(v) for v in x]
    if isinstance(x, (float, np.floating)): return None if not np.isfinite(x) else float(x)
    if isinstance(x, (np.integer,)): return int(x)
    if isinstance(x, np.bool_): return bool(x)
    return x
txt = json.dumps(clean(res), indent=1, allow_nan=False); open(CANON, "w").write(txt)
flat = lambda e: {**{k: v for k, v in e.items() if not isinstance(v, (dict, list))}, **{f"{k}_lo": v[0] for k, v in e.items() if isinstance(v, list) and len(v) == 2},
                  **{f"{k}_hi": v[1] for k, v in e.items() if isinstance(v, list) and len(v) == 2}}
pd.DataFrame([{"tolerance_m": t, "radius_m": r, "reasonable": t in RS, "primary": t == PT, **flat(R(t, r))} for t in TOLS for r in RADII]).to_csv(f"{OUT}/NYC_GATE16_EXTERNAL_VALIDATION_SENSITIVITY.csv", index=False)
pd.DataFrame([{"tolerance_m": t, "radius_m": r, "sample": s, **flat(e)} for t in TOLS for r in RADII for s, e in (("full", R(t, r)), ("common", res["common"][f"{t}_{r}"]))]).to_csv(f"{OUT}/NYC_GATE16_COMMON_SAMPLE_RESULTS.csv", index=False)
print(json.dumps(res["invariance"], indent=1)); print(json.dumps(chk))
