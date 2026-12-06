#!/usr/bin/env python3
"""SG Gate 2 stage D: external supply validation of the frozen, hashed, outcome-blind selections.
Rules: SG_GATE2_PREREGISTRATION.md (commit fdb9aa8). Writes analysis/sg_gate2_canonical_results.json and the result CSVs."""
import os, json, gzip, glob, hashlib, datetime, time, numpy as np, pandas as pd, geopandas as gpd, shapely
from scipy.spatial import cKDTree
from common_sg import *
t0 = time.time(); sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
man = json.load(open(f"{PROC}/selection_manifest_sg.json"))
for f, h in man["sha256"].items(): assert sha(f"{PROC}/{f}") == h, f"selection changed: {f}"
for f, h in man["inputs_sha256"].items(): assert sha(f"{PROC}/{f}") == h, f"input changed: {f}"
seg = pd.read_parquet(f"{PROC}/segments_sg.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True); nc = len(cand)
O = np.load(f"{PROC}/origin_eid.npy"); NO = len(O)
SC = np.stack([cand[f"A_C_{p}"].to_numpy() for p in PERIODS]); SROAD = cand.S_ROAD.to_numpy(); major = cand.w_road.to_numpy() >= 0.99
cxy = gpd.GeoSeries(gpd.points_from_xy(cand.mx, cand.my), crs=4326).to_crs(3414); cxy = np.c_[cxy.x, cxy.y]
restricted = cand.name1.map(norm_name).isin({norm_name(n) for n in CBD_NO_PICKUP}).to_numpy()

# ---------- snapshot metrics ----------
SYNTH = os.environ.get("SYNTH") == "1"  # pipeline check: outcome = noise unrelated to the proxy (expected: no support)
if SYNTH:
    sch = pd.read_csv(f"{ROOT}/sg_gate2/SG_GATE2_SNAPSHOT_SCHEDULE.csv"); ns = len(sch); g = np.random.default_rng(7)
    sdate, shour, sanom = sch.date.to_numpy(str), sch.anchor_hour.str[:2].astype(int).to_numpy(), np.zeros(ns, bool)
    lam = g.gamma(1.0, 2.0, nc); M = {f"cnt{b}": g.poisson(lam * (b / 100) ** 2, (ns, nc)).astype(np.float32) for b in BUFFERS}
    M["near"] = g.exponential(100, (ns, nc)).astype(np.float32); M["edge"] = g.poisson(lam, (ns, nc)).astype(np.float32)
    P = {"island_count": np.full(ns, 3000)}; off = np.arange(ns + 1)
else:
    P = np.load(f"{PROC}/points.npz"); xy, off = P["xy"], P["off"]; ns = len(off) - 1
    sdate, shour, sanom = P["date"], P["hour"], P["anomaly"]
    geom = gpd.read_file(f"{PROC}/segments_sg_geom.geojson").drop_duplicates("useg").to_crs(3414).reset_index(drop=True)
    gtree = shapely.STRtree(geom.geometry.values); glen = geom.length.to_numpy(); u2g = {u: i for i, u in enumerate(geom.useg)}
    cg = np.array([u2g[u] for u in cand.useg])
    M = {f"cnt{b}": np.zeros((ns, nc), np.float32) for b in BUFFERS}; M["near"] = np.zeros((ns, nc), np.float32); M["edge"] = np.zeros((ns, nc), np.float32)
    for k in range(ns):
        q = xy[off[k]:off[k + 1]]; t = cKDTree(q)
        for b in BUFFERS: M[f"cnt{b}"][k] = t.query_ball_point(cxy, r=b, return_length=True)
        M["near"][k] = t.query(cxy)[0]
        pi, gi = gtree.query_nearest(shapely.points(q), max_distance=15.0, all_matches=False)
        M["edge"][k] = (np.bincount(gi, minlength=len(geom)) / glen * 100.0)[cg]
print("snapshot metrics", ns, round(time.time() - t0, 1), flush=True)

# ---------- blocks ----------
cal = pd.read_csv(f"{ROOT}/sg_gate2/SG_GATE2_CALENDAR_CLASSIFICATION.csv"); dcls = dict(zip(cal.date, cal.day_class))
rain = {}
for p in sorted(glob.glob(f"{API}/rainfall/rainfall_*.json.gz")):
    j = json.loads(gzip.open(p).read()); d = os.path.basename(p)[9:19]; tot = {}
    for it in j.get("items", []):
        for r in it.get("readings", []):
            if r.get("value") is not None: tot[r["station_id"]] = tot.get(r["station_id"], 0.0) + float(r["value"])
    rain[d] = float(np.mean(list(tot.values()))) if tot else None
heavy = {d for d, v in rain.items() if v is not None and v >= RAIN_MM}
DATES = sorted(set(sdate)); STRATA = {"weekday": "WEEKDAY", "weekend": "WEEKEND"}
def blocks(metric, agg="mean", minn=9, excl_anom=False, days_excl=(), classes=("WEEKDAY", "WEEKEND")):
    rows, BS = [], []
    for d in DATES:
        if dcls[d] not in classes or d in days_excl: continue
        for h in HOURS:
            k = np.where((sdate == d) & (shour == h) & (~sanom if excl_anom else True))[0]
            if len(k) < minn: continue
            X = M[metric][k].astype(np.float64); BS.append(X.mean(0) if agg == "mean" else np.median(X, 0)); rows.append((d, h, dcls[d]))
    return pd.DataFrame(rows, columns=["date", "hour", "cls"]), np.array(BS)
def surfaces(meta, BS, w=None, hol_as="WEEKEND"):
    """Period surface = weighted mean of the period's blocks; w = per-date weight (bootstrap multiplicity)."""
    S = np.full((len(PERIODS), nc), np.nan); ww = np.ones(len(meta)) if w is None else meta.date.map(w).fillna(0).to_numpy()
    for a, p in enumerate(PERIODS):
        st, h = p.split("_"); cls = meta.cls.replace({"PUBLIC_HOLIDAY": hol_as}).to_numpy()
        m = (cls == STRATA[st]) & (meta.hour.to_numpy() == int(h)) & (ww > 0)
        if m.any(): S[a] = (ww[m, None] * BS[m]).sum(0) / ww[m].sum()
    return S

# ---------- selections ----------
SEL = {T: np.load(f"{PROC}/sel_t{T}.npz") for T in TOLS}
def stay_sets(T):
    z = SEL[T]; E, D = z["E"], z["D"]; dup = E == O[:, None]; E, D = np.where(dup, -1, E), np.where(dup, np.inf, D)
    return np.concatenate([O[:, None].astype(np.int32), E], 1), np.concatenate([np.zeros((NO, 1)), D], 1)
def choose(score, Es, Ds, r, allowed=None):
    m = (Es >= 0) & (Ds <= r)
    if allowed is not None: m &= allowed[np.clip(Es, 0, None)]
    S = np.where(m, score[np.clip(Es, 0, None)], -np.inf); b = S.argmax(1); ix = np.arange(len(Es)); ok = np.isfinite(S[ix, b])
    return np.where(ok, Es[ix, b], -1), np.where(ok, Ds[ix, b], np.nan)
def road_sel(T, allowed=None):
    Es, Ds = stay_sets(T); J = np.full((4, NO), -1, np.int32); Dj = np.full((4, NO), np.nan)
    for b, r in enumerate(RADII): J[b], Dj[b] = choose(SROAD, Es, Ds, r, allowed)
    J[:, ~SEL[T]["attached"]] = -1; return np.broadcast_to(J, (10, 4, NO)).copy(), np.broadcast_to(Dj, (10, 4, NO)).copy()
def comb_sel_R(T):
    Es, Ds = stay_sets(T); J = np.full((10, 4, NO), -1, np.int32); Dj = np.full((10, 4, NO), np.nan); ok_o = ~restricted[O] & SEL[T]["attached"]
    for a in range(10):
        for b, r in enumerate(RADII): J[a, b], Dj[a, b] = choose(SC[a], Es, Ds, r, ~restricted)
    J[:, :, ~ok_o] = -1; return J, Dj

# ---------- statistics ----------
def dA(S, J, sign=1.0):
    a = np.arange(10)[:, None, None]; Sj = S[a, np.clip(J, 0, None)]; So = S[np.arange(10)[:, None], O][:, None, :]
    v = (J >= 0) & np.isfinite(Sj) & np.isfinite(So)
    d = np.where(v, sign * (Sj - So), np.nan); d[np.abs(d) < 1e-9] = 0.0; return d
def summ(d, wo=None):
    """d: (10,4,NO). wo: origin weights (NO,). Returns per-radius dict."""
    out = []
    for b in range(4):
        x = d[:, b, :]; w = np.broadcast_to(np.ones(NO) if wo is None else wo, x.shape); v = np.isfinite(x) & (w > 0); W = w[v].sum()
        pp, pm = (w[v] * (x[v] > 0)).sum() / W, (w[v] * (x[v] < 0)).sum() / W
        out.append(dict(p_improve=pp, p_worse=pm, p_zero=1 - pp - pm, net=pp - pm, mean=(w[v] * x[v]).sum() / W, n=int(v.sum())))
    return out
def random_net(S, T, sign=1.0, wo=None):
    Es, Ds = stay_sets(T); att = SEL[T]["attached"]; res = []
    for b, r in enumerate(RADII):
        m = (Es >= 0) & (Ds <= r); num = np.zeros(4)
        tot = np.zeros(NO); pp = np.zeros(NO); pm = np.zeros(NO); md = np.zeros(NO); cnt = 0
        for a in range(10):
            dd = sign * (S[a][np.clip(Es, 0, None)] - S[a][O][:, None]); dd[np.abs(dd) < 1e-9] = 0; mm = m & np.isfinite(dd); k = mm.sum(1)
            ok = att & (k > 0) & np.isfinite(S[a][O])
            pp += np.where(ok, (mm & (dd > 0)).sum(1) / np.maximum(k, 1), 0); pm += np.where(ok, (mm & (dd < 0)).sum(1) / np.maximum(k, 1), 0)
            md += np.where(ok, np.where(mm, dd, 0).sum(1) / np.maximum(k, 1), 0); tot += ok
        w = (np.ones(NO) if wo is None else wo) * (tot > 0); W = (w * tot).sum()
        res.append(dict(p_improve=(w * pp).sum() / W, p_worse=(w * pm).sum() / W, net=(w * (pp - pm)).sum() / W, mean=(w * md).sum() / W))
    return res
def perm_nets(S, JP, sign=1.0):
    out = np.zeros((len(JP), 4))
    for p in range(len(JP)):
        out[p] = [s["net"] for s in summ(dA(S, JP[p].astype(np.int32), sign))]
    return out

# ---------- configurations ----------
CFG = {"primary": dict(T=15, metric="cnt100"), "buffer50": dict(T=15, metric="cnt50"), "buffer200": dict(T=15, metric="cnt200"),
       "tol10": dict(T=10, metric="cnt100"), "tol25": dict(T=25, metric="cnt100"), "cbd_restriction_R": dict(T=15, metric="cnt100", R=True),
       "median_aggregation": dict(T=15, metric="cnt100", agg="median"), "heavy_rain_excluded": dict(T=15, metric="cnt100", days_excl=tuple(sorted(heavy))),
       "completeness_6": dict(T=15, metric="cnt100", minn=6), "completeness_12": dict(T=15, metric="cnt100", minn=12),
       "anomaly_excluded": dict(T=15, metric="cnt100", excl_anom=True), "secondary_nearest_distance": dict(T=15, metric="near", sign=-1.0),
       "secondary_edge_density": dict(T=15, metric="edge")}
SELS = {}
for name, c in CFG.items():
    T = c["T"]; z = SEL[T]
    if c.get("R"): J, Dj = comb_sel_R(T)
    else: J, Dj = z["J_stay"].astype(np.int32), z["Dj_stay"]
    c["J"], c["Dj"] = J, Dj
    c["meta"], c["BS"] = blocks(c["metric"], c.get("agg", "mean"), c.get("minn", 9), c.get("excl_anom", False), c.get("days_excl", ()))
    c["S"] = surfaces(c["meta"], c["BS"]); c["sign"] = c.get("sign", 1.0)
NM = {T: np.broadcast_to(SEL[T]["NM_stay"][None], (10, 4, NO)).astype(np.int32) for T in TOLS}
ROAD = {T: road_sel(T)[0] for T in TOLS}
print("configs ready", round(time.time() - t0, 1), flush=True)

# ---------- point estimates ----------
res = {}
for name, c in CFG.items():
    T, S, sg = c["T"], c["S"], c["sign"]; d = dA(S, c["J"], sg); s = summ(d)
    for b in range(4):
        x = d[:, b, :]; s[b]["median"] = float(np.nanmedian(x))
        Jb = c["J"][:, b, :]; v = Jb >= 0
        s[b]["stay_fraction"] = float((Jb[v] == np.broadcast_to(O, Jb.shape)[v]).mean())
        dist = c["Dj"][:, b, :][v]; s[b]["mean_walk_m"] = float(np.nanmean(dist)); s[b]["mean_walk_min"] = s[b]["mean_walk_m"] / (WALK_SPEED * 60)
        mv = dist > 0; s[b]["mean_walk_m_movers"] = float(dist[mv].mean()) if mv.any() else 0.0
        a = np.broadcast_to(np.arange(10)[:, None], Jb.shape)[v]; s[b]["proxy_gain_mean"] = float((SC[a, Jb[v]] - SC[a, np.broadcast_to(O, Jb.shape)[v]]).mean())
        s[b]["mean_candidates"] = float(SEL[T]["k_alt"][b][SEL[T]["attached"]].mean())
    r = {"selector_COMB": s, "nearest_major": summ(dA(S, NM[T], sg)), "ROAD": summ(dA(S, ROAD[T], sg))}
    if name in ("primary", "buffer50", "buffer200", "tol10", "tol25", "secondary_nearest_distance", "secondary_edge_density"):
        r["random_expectation"] = random_net(S, T, sg)
        if not c.get("R"):
            pg = perm_nets(S, np.load(f"{PROC}/perm_t{T}.npy"), sg); pz = perm_nets(S, np.load(f"{PROC}/permzone_t{T}.npy"), sg)
            r["perm_global"] = [dict(null_mean=float(pg[:, b].mean()), null_p95=float(np.percentile(pg[:, b], 95)), p=float((1 + (pg[:, b] >= s[b]["net"]).sum()) / (1 + len(pg)))) for b in range(4)]
            r["perm_zone"] = [dict(null_mean=float(pz[:, b].mean()), null_p95=float(np.percentile(pz[:, b], 95)), p=float((1 + (pz[:, b] >= s[b]["net"]).sum()) / (1 + len(pz)))) for b in range(4)]
    r["support"] = dict(n_blocks=int(len(c["meta"])), n_days=int(c["meta"].date.nunique()),
                        days_by_class={k: int(v) for k, v in c["meta"].groupby("cls").date.nunique().items()})
    res[name] = r
    print(name, [round(x["net"], 3) for x in s], flush=True)

# holiday sensitivity (descriptive): holiday blocks matched to weekend proxy periods
hm, hb = blocks("cnt100", classes=("PUBLIC_HOLIDAY",))
if len(hm):
    Sh = surfaces(hm, hb, hol_as="WEEKEND"); res["holiday_descriptive"] = {"selector_COMB": summ(dA(Sh, SEL[15]["J_stay"].astype(np.int32))), "n_blocks": int(len(hm)), "days": sorted(hm.date.unique().tolist())}

# ---------- crossed day x origin bootstrap ----------
rng = np.random.default_rng(20261130); att15 = np.where(SEL[15]["attached"])[0]
boot = {n: np.zeros((B_BOOT, 4)) for n in CFG}; bmean = {n: np.zeros((B_BOOT, 4)) for n in CFG}
bc = {k: np.zeros((B_BOOT, 4)) for k in ("minus_random", "minus_nearest_major", "minus_ROAD")}; empty_periods = 0
days_by = {cls: sorted(set(CFG["primary"]["meta"].date[CFG["primary"]["meta"].cls == cls])) for cls in ("WEEKDAY", "WEEKEND")}
NB = int(os.environ.get("NBOOT", B_BOOT))
boot = {n: np.zeros((NB, 4)) for n in CFG}; bmean = {n: np.zeros((NB, 4)) for n in CFG}
bc = {k: np.zeros((NB, 4)) for k in ("minus_random", "minus_nearest_major", "minus_ROAD")}
for i in range(NB):
    w = {}
    for cls, ds in days_by.items():
        for d in rng.choice(ds, len(ds), replace=True): w[d] = w.get(d, 0) + 1
    wo = np.bincount(rng.choice(att15, len(att15), replace=True), minlength=NO).astype(float)
    for n, c in CFG.items():
        S = surfaces(c["meta"], c["BS"], w); empty_periods += int(np.isnan(S).all(1).sum()) if n == "primary" else 0
        woc = wo if c["T"] == 15 else np.bincount(rng.choice(np.where(SEL[c["T"]]["attached"])[0], int(SEL[c["T"]]["attached"].sum()), replace=True), minlength=NO).astype(float)
        s = summ(dA(S, c["J"], c["sign"]), woc); boot[n][i] = [x["net"] for x in s]; bmean[n][i] = [x["mean"] for x in s]
        if n == "primary":
            rn = random_net(S, 15, 1.0, wo); bc["minus_random"][i] = boot[n][i] - [x["net"] for x in rn]
            bc["minus_nearest_major"][i] = boot[n][i] - [x["net"] for x in summ(dA(S, NM[15]), wo)]
            bc["minus_ROAD"][i] = boot[n][i] - [x["net"] for x in summ(dA(S, ROAD[15]), wo)]
    if i % 200 == 0: print("boot", i, round(time.time() - t0, 1), flush=True)
ci = lambda a: [[float(np.percentile(a[:, b], 2.5)), float(np.percentile(a[:, b], 97.5))] for b in range(4)]
for n in CFG:
    for b in range(4):
        res[n]["selector_COMB"][b]["net_ci"] = ci(boot[n])[b]; res[n]["selector_COMB"][b]["mean_ci"] = ci(bmean[n])[b]
        res[n]["selector_COMB"][b]["p_improve_ci"] = None
for k, a in bc.items(): res["primary"][f"contrast_{k}"] = [dict(point=None, ci=ci(a)[b]) for b in range(4)]
res["primary"]["bootstrap_empty_periods"] = empty_periods

# ---------- autocorrelation audit (primary metric, no proxy) ----------
X = M["cnt100"]; lag = {}
for L in range(1, 12):
    cs = []
    for d in DATES:
        for h in HOURS:
            k = np.where((sdate == d) & (shour == h))[0]
            for t in range(len(k) - L):
                a_, b_ = X[k[t]], X[k[t + L]]
                if a_.std() > 0 and b_.std() > 0: cs.append(np.corrcoef(a_, b_)[0, 1])
    lag[str(5 * L)] = float(np.mean(cs)) if cs else None
pm_, pb_ = CFG["primary"]["meta"], CFG["primary"]["BS"]; between = []
for p in PERIODS:
    st, h = p.split("_"); m = np.where((pm_.cls == STRATA[st]).to_numpy() & (pm_.hour == int(h)).to_numpy())[0]
    for i1 in range(len(m)):
        for i2 in range(i1 + 1, len(m)): between.append(np.corrcoef(pb_[m[i1]], pb_[m[i2]])[0, 1])
within_var = float(np.mean([X[np.where((sdate == d) & (shour == h))[0]].var(0).mean() for d in DATES for h in HOURS if ((sdate == d) & (shour == h)).sum() > 1]))
between_var = float(np.mean([pb_[np.where((pm_.cls == STRATA[p.split('_')[0]]).to_numpy() & (pm_.hour == int(p.split('_')[1])).to_numpy())[0]].var(0).mean() for p in PERIODS]))
pr = res["primary"]["selector_COMB"]
naive_n = [pr[b]["n"] * 12 * max(1, len(days_by["WEEKDAY"]) // 2) for b in range(4)]
auto = {"snapshot_lag_corr_cnt100": lag, "between_day_block_corr_mean": float(np.mean(between)), "within_block_snapshot_var": within_var,
        "between_day_block_var": between_var, "bootstrap_se_net": [float(boot["primary"][:, b].std()) for b in range(4)],
        "naive_se_net_origin_period": [float(np.sqrt(max(1e-12, (pr[b]["p_improve"] + pr[b]["p_worse"]) - pr[b]["net"] ** 2) / pr[b]["n"])) for b in range(4)]}
auto["design_effect_vs_origin_period"] = [(auto["bootstrap_se_net"][b] / auto["naive_se_net_origin_period"][b]) ** 2 for b in range(4)]

# ---------- classification and decision ----------
def cls_sens(n):
    p, s = res["primary"]["selector_COMB"], res[n]["selector_COMB"]
    if res[n]["support"]["n_blocks"] == 0 or not all(np.isfinite(s[b]["net"]) for b in range(4)): return "NOT EVALUABLE"
    flip = any(np.sign(s[b]["net"]) != np.sign(p[b]["net"]) and abs(p[b]["net"]) > 1e-9 for b in range(4))
    lost = any(p[b]["net_ci"][0] > 0 and not s[b]["net_ci"][0] > 0 for b in range(4))
    return "UNSTABLE" if flip else ("MODERATELY SENSITIVE" if lost else "STABLE")
rob = {n: cls_sens(n) for n in CFG if n != "primary"}
def worst(*ns):
    order = ["STABLE", "MODERATELY SENSITIVE", "UNSTABLE", "NOT EVALUABLE"]; return max((rob[n] for n in ns), key=order.index)
buf_cls, tol_cls = worst("buffer50", "buffer200"), worst("tol10", "tol25")
beats = [pr[b]["net"] > res["primary"]["random_expectation"][b]["net"] and res["primary"]["perm_global"][b]["p"] < 0.05 and res["primary"]["perm_zone"][b]["p"] < 0.05 for b in range(4)]
any_perm = any(res["primary"]["perm_global"][b]["p"] < 0.05 or res["primary"]["perm_zone"][b]["p"] < 0.05 for b in range(4))
ci_pos = [pr[b]["net_ci"][0] > 0 for b in range(4)]
blk = pd.read_csv(f"{PROC}/blocks.csv") if not SYNTH else CFG["primary"]["meta"].rename(columns={"cls": "day_class"}).assign(complete=True); dd = blk[blk.complete].groupby(["date", "day_class"]).size().reset_index(name="nb")
wk_ok, we_ok = int(((dd.day_class == "WEEKDAY") & (dd.nb >= 4)).sum()), int(((dd.day_class == "WEEKEND") & (dd.nb >= 4)).sum())
if wk_ok < 15 or we_ok < 6: interp, decision = "DATA INSUFFICIENT", "SINGAPORE GATE 2 DATA COLLECTION REQUIRED"
elif all(ci_pos) and sum(beats) >= 3 and buf_cls == "STABLE" and tol_cls == "STABLE": interp, decision = "SUPPLY EXTERNAL VALIDATION SUPPORTED", "SINGAPORE GATE 2 GO"
elif not any_perm or not any(ci_pos): interp, decision = "SUPPLY EXTERNAL VALIDATION NOT SUPPORTED", "SINGAPORE GATE 2 NO-GO"
else: interp, decision = "SUPPLY EXTERNAL VALIDATION PARTIAL", "SINGAPORE GATE 2 PARTIAL GO"
gains = [pr[b]["net"] for b in range(4)]; marg = [(gains[b] - gains[b - 1]) / ((RADII[b] - RADII[b - 1]) / 100) for b in range(1, 4)]
front = "no meaningful frontier" if not any(ci_pos) else ("diminishing returns" if all(marg[i] > marg[i + 1] for i in range(len(marg) - 1)) else "non-monotone")
qc = pd.read_csv(f"{ROOT}/sg_gate2/SG_GATE2_SNAPSHOT_QC.csv") if not SYNTH else pd.DataFrame(dict(http_status=[200], technically_valid=[True], technical_invalid=[""], anomaly_any=[False], A1=[False], A2=[False], A3=[False], A4=[False], region_shift_class=[""]))
canon = {"created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "preregistration_commit": "fdb9aa8070d712c0cda66c4259f4a09462f8a93a",
         "decision": decision, "interpretation": interp, "rules": {"beats_nulls_by_radius": beats, "net_ci_positive_by_radius": ci_pos, "buffer_class": buf_cls,
         "attachment_class": tol_cls, "any_permutation_beaten": any_perm, "weekday_days_ge4_blocks": wk_ok, "weekend_days_ge4_blocks": we_ok},
         "robustness": rob, "frontier": {"marginal_net_per_100m": marg, "class": front}, "results": res, "autocorrelation": auto,
         "acquisition": {"planned_requests": int(len(qc)), "http_ok": int((qc.http_status.astype(str) == "200").sum()), "technically_valid": int(qc.technically_valid.sum()),
                         "technically_excluded": int((~qc.technically_valid).sum()), "excluded_reasons": qc.technical_invalid.fillna("").value_counts().to_dict(),
                         "anomaly_flagged_retained": int((qc.technically_valid & qc.anomaly_any).sum()),
                         "anomaly_counts": {a: int((qc[a].astype(str) == "True").sum()) for a in ("A1", "A2", "A3", "A4")},
                         "A1_region_shift": qc.region_shift_class.fillna("").value_counts().to_dict(),
                         "complete_blocks": int(blk.complete.sum()), "incomplete_blocks": int((~blk.complete).sum()),
                         "complete_blocks_by_class": blk[blk.complete].groupby("day_class").size().to_dict(),
                         "days_by_class": cal.day_class.value_counts().to_dict(), "island_count_mean": float(P["island_count"].mean()),
                         "island_count_min": int(P["island_count"].min()), "island_count_max": int(P["island_count"].max()),
                         "study_bbox_points_per_snapshot_mean": float(np.diff(off).mean()), "synthetic": SYNTH, "rain_mm_by_day": rain, "heavy_rain_days": sorted(heavy)},
         "selection": {"n_origins": int(NO), "n_candidates": int(nc), "representation": man["representation"], "restricted_candidates_R": int(restricted.sum()),
                       "restricted_origins_R": int(restricted[O].sum())},
         "constants": {"radii": RADII, "buffers": BUFFERS, "tols": TOLS, "primary_tol": PRIMARY_TOL, "walk_speed_m_per_min": WALK_SPEED * 60, "B": B_BOOT,
                       "boot_seed": 20261130, "seed": SEED, "rain_mm": RAIN_MM}, "runtime_s": round(time.time() - t0, 1)}
os.makedirs(f"{ROOT}/analysis", exist_ok=True)
json.dump(canon, open(f"{ROOT}/analysis/sg_gate2_canonical_results.json" if not SYNTH else f"{PROC}/synthetic_null_check.json", "w"), indent=1, default=float)
print(decision, interp, round(time.time() - t0, 1))
