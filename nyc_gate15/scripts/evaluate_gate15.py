#!/usr/bin/env python3
"""NYC Gate 1.5, stage D: external TLC evaluation of the outcome-blind Gate 1.5 selections (June 2016, Gate 1
outcome definition: cleaned pickups per hour per 100 m on the nearest undirected drive edge <= 50 m)."""
import os, json, hashlib, subprocess, datetime, platform, numpy as np, pandas as pd
from common15 import *
HOURS = [8, 13, 17, 21, 23]; PERIODS = [f"{wd}_{h:02d}" for wd in ["weekday", "weekend"] for h in HOURS]
B, SEED, WALK_M_PER_MIN, MONTH = 5000, 42, 75.0, os.environ.get("MONTH", "2016-06")
PRIMARY_MONTH = MONTH == "2016-06" and "CANON_OUT" not in os.environ
CANON = os.environ.get("CANON_OUT", f"{ROOT}/analysis/nyc_gate15_canonical_results.json" if MONTH == "2016-06" else f"{ROOT}/analysis/nyc_gate15_results_{MONTH}.json")
OUT = f"{ROOT}/nyc_gate15" if PRIMARY_MONTH else os.path.dirname(os.path.abspath(CANON)); CSV_SUF = "" if PRIMARY_MONTH else f"_{MONTH}"
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
g = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True).stdout.strip()
man = json.load(open(f"{PROC}/selection_manifest_gate15.json"))
bad = [f for f, h in man["sha256"].items() if sha(f"{PROC}/{f}") != h]; assert not bad, f"selections changed: {bad}"
pre = g("log", "--format=%H", "--grep=Gate 1.5 pre-registration lock", "-1")
pre_man = g("show", f"{pre}:{os.path.relpath(f'{PROC}/selection_manifest_gate15.json', g('rev-parse', '--show-toplevel'))}")
MATCH = bool(pre_man) and json.loads(pre_man)["sha256"] == man["sha256"]
assert MATCH or os.environ.get("ALLOW_UNREGISTERED_SELECTION") == "1", "Gate 1.5 selections differ from pre-registration"
dec = json.load(open(f"{PROC}/primary_decision_gate15.json")); PS = dec["primary_spacing_m"]
import pandas as pd
seg = pd.read_parquet(f"{P1}/segments_nyc.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True); nc = len(cand)
SC = np.stack([cand[f"A_C_{p}"].to_numpy() for p in PERIODS]); major = cand.w_road.to_numpy() >= 0.99
L100 = np.maximum(cand.length.to_numpy(), 25.0) / 100.0
ux = {u: i for i, u in enumerate(pd.unique(cand.useg))}; cu = cand.useg.map(ux).to_numpy()
c = pd.read_parquet(f"{P1}/counts_{MONTH}.parquet"); dates = sorted(pd.unique(c.date)); di = {d: i for i, d in enumerate(dates)}
wk = np.array([pd.Timestamp(d).dayofweek >= 5 for d in dates]); c = c[c.useg.isin(ux)]
A = np.zeros((len(ux), len(dates), len(HOURS)))
A[c.useg.map(ux).to_numpy(), c.date.map(di).to_numpy(), c.hour.map({h: i for i, h in enumerate(HOURS)}).to_numpy()] = c.n50.to_numpy()
Y = np.zeros((10, nc))
for a, p in enumerate(PERIODS):
    dm = wk if p.startswith("weekend") else ~wk; Y[a] = (A[:, :, HOURS.index(int(p[-2:]))] * dm).sum(1)[cu] / dm.sum() / L100
YO = Y[:, O]; rng = np.random.default_rng(SEED); BIX = rng.integers(0, NO, (B, NO))
def ci(num_o, den_o): return np.percentile(num_o[BIX].sum(1) / den_o[BIX].sum(1), [2.5, 97.5]).tolist()
def dYof(J): Jc = np.where(J >= 0, J, 0); return np.where(J >= 0, np.take_along_axis(Y, Jc, 1) - YO, np.nan)
def ends(d, boot=True):
    v = np.isfinite(d); pos, neg = ((d > 0) & v), ((d < 0) & v); n = v.sum(0).astype(float)
    o = {"n": int(v.sum()), "P_improve": pos.sum() / v.sum(), "P_worse": neg.sum() / v.sum(), "P_zero": 1 - (pos.sum() + neg.sum()) / v.sum(),
         "net_improve": (pos.sum() - neg.sum()) / v.sum(), "mean_dY": float(np.nanmean(d)), "median_dY": float(np.nanmedian(d))}
    if boot:
        o.update({"P_improve_ci": ci(pos.sum(0) * 1., n), "P_worse_ci": ci(neg.sum(0) * 1., n), "net_improve_ci": ci((pos.sum(0) - neg.sum(0)) * 1., n),
                  "mean_dY_ci": ci(np.where(v, d, 0).sum(0), n)})
    return {k: (float(x) if isinstance(x, (np.floating, float)) else x) for k, x in o.items()}
res = {"_provenance": {}, "primary_decision": dec, "representation": man["representation"], "results": {}, "forced_move": {}, "kcount": {},
       "search_space": {}, "topology": {}, "frontier": {}}
for s in SPACINGS:
    z = load(s); E, D = z["E"], z["D"]
    for tag in ("nostay", "stay"):
        boot = tag == "stay" or s == 0
        for b, r in enumerate(RADII):
            J = z[f"J_{tag}"][:, b]; d = dYof(J); e = ends(d, boot); v = J >= 0
            Dj = z[f"Dj_{tag}"][:, b]; k = z["k_alt"][b]
            e.update({"stay_share": float((J == O)[v].mean()), "relocate_share": float((J != O)[v].mean()), "no_choice_share": float((~v).mean()),
                      "walk_m_mean": float(np.nanmean(Dj)), "walk_min_mean": float(np.nanmean(Dj)) / WALK_M_PER_MIN,
                      "walk_m_mean_relocations": float(np.nanmean(np.where(v & (J != O), Dj, np.nan))),
                      "k_mean": float(k.mean()), "origin_in_C_share": float(z["origin_in_C"][b].mean()),
                      "proxy_self_improve": float(np.nanmean(np.where(v, np.take_along_axis(SC, np.where(v, J, 0), 1) > SC[:, O] + 1e-12, np.nan)))})
            NM = z[f"NM_{tag}"][b]; dn = dYof(np.broadcast_to(NM, (10, NO)).copy()); diff = d - dn; vv = np.isfinite(diff)
            e["nm_coverage"] = float((NM >= 0).mean()); e["nm"] = ends(dn, False)
            e["proxy_minus_nm_mean"] = float(np.nanmean(diff))
            if boot: e["proxy_minus_nm_ci"] = ci(np.where(vv, diff, 0).sum(0), vv.sum(0) * 1.)
            # random selector: exact expectation over the same decision set
            pr, ng = [], []
            for i in range(NO):
                m = (E[i] >= 0) & (D[i] <= r); js = E[i][m]
                if tag == "stay": js = np.union1d(js, [O[i]])
                if len(js) == 0: pr.append(np.full(10, np.nan)); ng.append(np.full(10, np.nan)); continue
                yj = Y[:, js]; pr.append((yj > YO[:, [i]]).mean(1)); ng.append((yj < YO[:, [i]]).mean(1))
            pr, ng = np.array(pr).T, np.array(ng).T
            e["random_P_improve"], e["random_P_worse"] = float(np.nanmean(pr)), float(np.nanmean(ng)); e["random_net"] = e["random_P_improve"] - e["random_P_worse"]
            e["theory_relocate_k_over_k1"] = float(np.mean(k / (k + 1.0)))
            if tag == "stay":
                JP = np.load(f"{PROC}/perm_stay_s{s}.npy", mmap_mode="r"); nul = []
                for p in range(JP.shape[0]):
                    dp = dYof(np.asarray(JP[p, :, b], dtype=np.int64)); vp = np.isfinite(dp); nul.append((((dp > 0) & vp).sum() - ((dp < 0) & vp).sum()) / vp.sum())
                nul = np.array(nul); e["perm_net_mean"] = float(nul.mean()); e["perm_net_q"] = np.percentile(nul, [2.5, 97.5]).tolist()
                e["perm_net_p"] = float((1 + (nul >= e["net_improve"]).sum()) / (1 + len(nul)))
                kq = np.quantile(k, [0, .25, .5, .75, 1]); qi = np.clip(np.searchsorted(kq, k, side="right") - 1, 0, 3)
                res["kcount"][f"{s}_{r}"] = {"k_quartile_edges": kq.tolist(), "by_quartile": [{"P_improve": float(np.nanmean(np.where(np.isfinite(d[:, qi == q]), d[:, qi == q] > 0, np.nan))),
                    "random_P_improve": float(np.nanmean(pr[:, qi == q])), "k_mean": float(k[qi == q].mean())} for q in range(4)],
                    "slope_dY_on_log_k1": float(np.polyfit(np.log1p(np.repeat(k[None], 10, 0)[np.isfinite(d)]), d[np.isfinite(d)], 1)[0])}
            if tag == "nostay":
                notin = ~z["origin_in_C"][b]; forced = notin[None] & v & (J != O); worse_proxy = forced & (np.take_along_axis(SC, np.where(v, J, 0), 1) < SC[:, O])
                maxY = np.full((10, NO), np.nan)
                for i in np.where(notin)[0]:
                    js = E[i][(E[i] >= 0) & (D[i] <= r)]
                    if len(js): maxY[:, i] = Y[:, js].max(1)
                allworse = forced & (maxY < YO)
                res["forced_move"][f"{s}_{r}"] = {"origin_absent_share": float(notin.mean()), "forced_share": float(forced[v].mean()),
                    "forced_proxy_worse_share": float(worse_proxy[v].mean()), "forced_all_moves_worse_Y_share": float(allworse[v].mean()), "forced_share_all_origin_periods": float(forced.mean()), "forced_all_moves_worse_Y_share_all_origin_periods": float(allworse.mean()), "evaluable_origin_period_share": float(v.mean()),
                    "n_forced_all_moves_worse_Y": int(allworse.sum()), "mean_dY_forced": float(np.nanmean(np.where(forced, d, np.nan))),
                    "mean_dY_forced_all_worse": float(np.nanmean(np.where(allworse, d, np.nan))) if allworse.any() else None,
                    "net_origin_in_C": ends(np.where(~notin[None], d, np.nan), False)["net_improve"], "net_origin_absent": ends(np.where(notin[None], d, np.nan), False)["net_improve"]}
            res["results"][f"{s}_{tag}_{r}"] = e
    print("done", s, flush=True)
# topology / overlap vs primary
zp = load(PS)
for s in SPACINGS:
    z = load(s); res["topology"][str(s)] = {}
    for b, r in enumerate(RADII):
        A_, B_ = sets(z, b), sets(zp, b)
        res["topology"][str(s)][str(r)] = {"jaccard_vs_primary": float(np.mean([len(a & c) / len(a | c) for a, c in zip(A_, B_)])),
            "same_choice_vs_primary": float((z["J_stay"][:, b] == zp["J_stay"][:, b]).mean()), "k_mean": float(z["k_alt"][b].mean())}
# frontier (primary)
R = lambda s, r, t="stay": res["results"][f"{s}_{t}_{r}"]
for i, r in enumerate(RADII):
    e = R(PS, r); f = {k: e[k] for k in ("walk_m_mean", "walk_min_mean", "stay_share", "P_improve", "net_improve", "mean_dY", "proxy_minus_nm_mean")}
    if i: p = R(PS, RADII[i - 1]); f["marginal_net_per_100m"] = (e["net_improve"] - p["net_improve"]) / ((r - RADII[i - 1]) / 100); f["marginal_mean_dY_per_100m"] = (e["mean_dY"] - p["mean_dY"]) / ((r - RADII[i - 1]) / 100)
    res["frontier"][str(r)] = f
for r in RADII:
    e = R(PS, r); res["search_space"][str(r)] = {"P_relocate": e["relocate_share"], "theory_k_over_k1": e["theory_relocate_k_over_k1"], "proxy_self_improve": e["proxy_self_improve"],
        "P_external_improve": e["P_improve"], "random_P_improve": e["random_P_improve"], "perm_net_mean": e["perm_net_mean"]}
# invariance (R3) over reasonable representations, stay-inclusive
RS = [s for s in SPACINGS if dec["reasonable"][str(s)]]
def knee(s):
    n = [R(s, r)["net_improve"] for r in RADII]; g0 = (n[1] - n[0]) / 1.0
    for j, rk in ((1, 200), (2, 300)):
        if (n[j + 1] - n[j]) / ((RADII[j + 1] - RADII[j]) / 100) < 0.5 * g0: return rk
    return None
def verdict(e): lo, hi = e["proxy_minus_nm_ci"]; return "better" if lo > 0 else "worse" if hi < 0 else "nd"
mag = lambda x: 0 if x < 0.10 else 1 if x < 0.30 else 2
inv = {}
pts = [R(s, r)["net_improve"] for s in RS for r in RADII]; cis = [R(s, r)["net_improve_ci"][0] for s in RS for r in RADII]
inv["1_sign_net"] = "STABLE" if min(cis) > 0 else "MODERATELY SENSITIVE" if min(pts) > 0 else "UNSTABLE"
viol = max(max(0, R(s, RADII[j])["net_improve"] - R(s, RADII[j + 1])["net_improve"]) for s in RS for j in range(3))
inv["2_radius_ordering"] = "STABLE" if viol == 0 else "MODERATELY SENSITIVE" if viol <= 0.02 else "UNSTABLE"
mp = [R(s, r)["mean_dY"] for s in RS for r in RADII]; mc = [R(s, r)["mean_dY_ci"][0] for s in RS for r in RADII]
inv["3_beats_no_relocation"] = "STABLE" if min(mc) > 0 else "MODERATELY SENSITIVE" if min(mp) > 0 else "UNSTABLE"
ndiff = sum(len({verdict(R(s, r)) for s in RS}) > 1 for r in RADII)
inv["4_vs_nearest_major"] = "STABLE" if ndiff == 0 else "MODERATELY SENSITIVE" if ndiff == 1 else "UNSTABLE"
md = max(max(mag(R(s, r)["net_improve"]) for s in RS) - min(mag(R(s, r)["net_improve"]) for s in RS) for r in RADII)
inv["5_magnitude_class"] = ["STABLE", "MODERATELY SENSITIVE", "UNSTABLE"][md]
ks = {str(s): knee(s) for s in RS}; kv = set(ks.values())
inv["6_frontier_knee"] = "STABLE" if len(kv) == 1 else "MODERATELY SENSITIVE" if (None not in kv and max(kv) - min(kv) <= 100) else "UNSTABLE"
case = ("C" if "UNSTABLE" in (inv["1_sign_net"], inv["3_beats_no_relocation"]) else
        "A" if inv["1_sign_net"] == inv["3_beats_no_relocation"] == "STABLE" and "UNSTABLE" not in inv.values() else "B")
res["invariance"] = {"reasonable_spacings": RS, "dimensions": inv, "knee_by_spacing": ks, "heuristic_verdicts": {str(r): {str(s): verdict(R(s, r)) for s in RS} for r in RADII},
                     "max_ordering_violation": viol, "case": case,
                     "case_label": {"A": "NYC EXTERNAL VALIDATION ROBUST TO CANDIDATE-SET REPRESENTATION", "B": "NYC EXTERNAL VALIDATION PARTIALLY ROBUST",
                                    "C": "NYC EXTERNAL VALIDATION IMPLEMENTATION-DEPENDENT"}[case]}
res["_provenance"] = {"generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "git_head": g("rev-parse", "HEAD"),
    "preregistration_commit": g("log", "--format=%H %cI", "--grep=Gate 1.5 pre-registration lock", "-1"), "selection_matches_preregistration": MATCH,
    "selection_manifest_sha256": man["sha256"], "month": MONTH, "counts_sha256": sha(f"{P1}/counts_{MONTH}.parquet"), "bootstrap_B": B, "seed": SEED,
    "python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [clean(v) for v in x]
    if isinstance(x, (float, np.floating)): return None if not np.isfinite(x) else float(x)
    if isinstance(x, np.integer): return int(x)
    return x
json.dump(clean(res), open(CANON, "w"), indent=1, allow_nan=False)
rows = [{"spacing_m": s, "stay_option": t == "stay", "radius_m": r, **{k: v for k, v in res["results"][f"{s}_{t}_{r}"].items() if not isinstance(v, (dict, list))},
         **{f"{k}_lo": v[0] for k, v in res["results"][f"{s}_{t}_{r}"].items() if isinstance(v, list)}, **{f"{k}_hi": v[1] for k, v in res["results"][f"{s}_{t}_{r}"].items() if isinstance(v, list)},
         **({f"fm_{k}": v for k, v in res["forced_move"][f"{s}_{r}"].items()} if t == "nostay" else {})}
        for s in SPACINGS for t in ("nostay", "stay") for r in RADII]
df = pd.DataFrame(rows); df["reasonable_representation"] = df.spacing_m.map(lambda s: dec["reasonable"][str(s)]); df["primary"] = (df.spacing_m == PS) & df.stay_option
df.to_csv(f"{OUT}/NYC_GATE15_DENSIFICATION_SENSITIVITY{CSV_SUF}.csv", index=False)
df[df.primary].to_csv(f"{OUT}/NYC_GATE15_STAY_INCLUSIVE_RESULTS{CSV_SUF}.csv", index=False)
df[((df.spacing_m == 0)) | (df.spacing_m == PS) & df.stay_option].assign(variant=lambda x: np.where(x.spacing_m == 0, np.where(x.stay_option, "B literal + stay", "A literal no stay"), f"C {PS} m + stay")).to_csv(f"{OUT}/NYC_GATE15_LITERAL_RULE_DECOMPOSITION{CSV_SUF}.csv", index=False)
print(json.dumps(res["invariance"], indent=1))
