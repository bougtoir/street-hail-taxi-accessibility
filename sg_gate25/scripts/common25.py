"""SG Gate 2.5 shared geometry (outcome-blind). Rebuilds the Gate 2 densified walk graph with the identical node order
(sg_gate2/scripts/select_sg.py::build) and records, for every walk node, the grade/indoor status of the walk ways it lies on."""
import os, sys, numpy as np, pandas as pd, networkx as nx, osmnx as ox, shapely, geopandas as gpd
from shapely.geometry import LineString
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "sg_gate2", "scripts"))
from common_sg import ROOT, RAW, PROC, TOLS, PRIMARY_TOL, RADII, PERIODS, SEED, CUTOFF, SPACING, N_ORIGINS, to_m, CBD_NO_PICKUP, norm_name
RAW25, PROC25 = f"{ROOT}/data/raw/sg_gate25/osm", f"{ROOT}/data/processed/sg_gate25"
os.makedirs(PROC25, exist_ok=True)
UNDERGROUND = {"yes"}  # tunnel=building_passage is an at-grade passage through a building (OSM wiki), not a grade change
first = lambda x: (x[0] if isinstance(x, list) else x)
def s_(x): return "|".join(sorted(map(str, x))) if isinstance(x, list) else ("" if x is None or (isinstance(x, float) and np.isnan(x)) else str(x))

UNDERGROUND_SAMPLING = {"yes", "building_passage", "covered"}  # pre-correction rule, used only to reproduce the frozen audit sample (S-BAR stratum)
LEGACY = {}
def way_grade(d, legacy=False):
    """'tunnel' (underground / indoor), 'bridge' (elevated) or 'surface' for one walk/drive way."""
    t, b, h = s_(d.get("tunnel")), s_(d.get("bridge")), s_(d.get("highway"))
    if any(v in (UNDERGROUND_SAMPLING if legacy else UNDERGROUND) for v in t.split("|")) or "corridor" in h.split("|"): return "tunnel"
    if any(v in {"yes", "viaduct"} for v in b.split("|")): return "bridge"
    return "surface"

def load_walk():
    W0 = ox.load_graphml(f"{RAW}/osm_walk_graph.graphml"); Wund = W0.to_undirected()
    X0 = {n: (d["x"], d["y"]) for n, d in W0.nodes(data=True)}
    G = nx.Graph(); X = dict(X0); nid = -1; grade = {}; hw = {}; gleg = {}
    add = lambda n, g, h, gl: (grade.setdefault(n, set()).add(g), hw.setdefault(n, set()).add(h), gleg.setdefault(n, set()).add(gl))
    for u, v, d in Wund.edges(data=True):
        L = float(d["length"]); n = int(np.ceil(L / SPACING)) if SPACING > 0 else 1; g_ = way_grade(d); h_ = s_(d.get("highway")); gl_ = way_grade(d, legacy=True)
        add(u, g_, h_, gl_); add(v, g_, h_, gl_)
        if n <= 1:
            if not G.has_edge(u, v) or G[u][v]["length"] > L: G.add_edge(u, v, length=L, hw=h_, gr=g_)
            continue
        g = d.get("geometry") or LineString([X0[u], X0[v]])
        if g.coords[0] != X0[u]: g = LineString(list(g.coords)[::-1])
        prev = u
        for t in range(1, n):
            q = g.interpolate(t / n, normalized=True); X[nid] = (q.x, q.y); add(nid, g_, h_, gl_)
            G.add_edge(prev, nid, length=L / n, hw=h_, gr=g_); prev = nid; nid -= 1
        G.add_edge(prev, v, length=L / n, hw=h_, gr=g_)
    ids = np.array(list(G.nodes())); wm = to_m(np.array([X[n] for n in ids]))
    gset = [grade.get(n, {"surface"}) for n in ids]
    ngrade = np.array(["surface" if "surface" in s else ("tunnel" if "tunnel" in s else "bridge") for s in gset])
    nmixed = np.array([len(s) > 1 for s in gset])
    nhw = np.array(["|".join(sorted(hw.get(n, {""}))) for n in ids])
    gl = [gleg.get(n, {"surface"}) for n in ids]
    LEGACY["ngrade"] = np.array(["surface" if "surface" in s else ("tunnel" if "tunnel" in s else "bridge") for s in gl]); LEGACY["nmixed"] = np.array([len(s) > 1 for s in gl])
    wedges = [(u, v, d) for u, v, d in Wund.edges(data=True)]
    return G, X, ids, wm, ngrade, nmixed, nhw, Wund, X0, wedges

def load_drive():
    Gd = ox.load_graphml(f"{RAW}/osm_drive_graph.graphml"); de = ox.graph_to_gdfs(Gd, nodes=False).reset_index()
    de["geom_m"] = shapely.transform(de.geometry.values, lambda a: to_m(a))
    de["nm"] = de["name"].map(lambda x: "|".join(sorted(map(str, x))) if isinstance(x, list) else (str(x) if isinstance(x, str) else ""))
    de["hw"] = de["highway"].map(first)
    de["useg"] = [f"{min(u, v)}_{max(u, v)}_{float(k)}" for u, v, k in zip(de.u, de.v, de.key)]
    de["grade"] = [way_grade({"tunnel": t, "bridge": b, "highway": h}) for t, b, h in zip(de.get("tunnel"), de.get("bridge"), de.highway)]
    de["grade_sampling"] = [way_grade({"tunnel": t, "bridge": b, "highway": h}, legacy=True) for t, b, h in zip(de.get("tunnel"), de.get("bridge"), de.highway)]
    de["access1"] = de["access"].map(s_) if "access" in de else ""
    return de

def load_barriers():
    """Metric-frame barrier geometries: water polygons/lines, at-grade rail, mapped barriers (fence/wall/...)."""
    out = {}
    for name in ["water", "waterway", "rail", "barrier", "building"]:
        p = f"{RAW25}/osm_{name}.geojson"
        if not os.path.exists(p): out[name] = np.array([], dtype=object); continue
        f = gpd.read_file(p)
        if name == "rail":
            tn = f.get("tunnel", pd.Series("nan", index=f.index)).astype(str); br = f.get("bridge", pd.Series("nan", index=f.index)).astype(str)
            f = f[~tn.isin(["yes", "building_passage"]) & ~br.isin(["yes", "viaduct"]) & ~f.railway.astype(str).isin(["subway"])]
        if name == "waterway":
            tn = f.get("tunnel", pd.Series("nan", index=f.index)).astype(str); f = f[~tn.isin(["yes", "culvert"])]
            f = f[f.geometry.geom_type.isin(["LineString", "MultiLineString", "Polygon", "MultiPolygon"])]
        if name == "barrier":
            f = f[~f.barrier.astype(str).isin(["kerb"])]
        out[name] = shapely.transform(f.geometry.values, lambda a: to_m(a)) if len(f) else np.array([], dtype=object)
    return out

PED_WAYS = {"footway", "pedestrian", "path", "steps", "corridor", "living_street", "cycleway", "track", "bridleway"}

def access_pairs(cgeom, cgrade, cus, wm, ngrade, nmixed, de, bar, T, mids, on_tol=1.0):
    """Gate 2.5 barrier-aware access rule (frozen in SG_GATE25_BARRIER_AWARE_METHOD.md). Returns (cand, node, leg_m, mode) arrays.
    mode 0 'on-segment': walk nodes within on_tol of the candidate's own geometry (the street itself is in the walk graph).
    mode 1 'sidewalk' (only for candidates whose on-segment nodes all lie within 1 m of a segment end, i.e. the street itself is
      not in the walk graph, typically because OSM maps its sidewalks separately (sidewalk=separate is excluded by the osmnx walk filter)): walk nodes within T of the segment geometry such that
      (i) the node projects onto the segment interior (>= 0.5 m from both ends), (ii) the perpendicular access line from the
      projection point to the node intersects no other drive edge and no water/waterway/at-grade rail/mapped barrier,
      (iii) node grade is compatible with the candidate grade (equal, or node joins two grades), (iv) the candidate is
      (one of) the node's nearest drive edge(s). Tolerance T applies to mode 1 only."""
    pts = shapely.points(wm); ptree = shapely.STRtree(pts); dtree = shapely.STRtree(de.geom_m.values); de_us = de.useg.to_numpy()
    a, b = ptree.query(cgeom, predicate="dwithin", distance=on_tol)
    leg0 = shapely.distance(cgeom[a], pts[b]); la = shapely.line_locate_point(cgeom[a], pts[b]); interior = (la > on_tol) & (la < shapely.length(cgeom[a]) - on_tol)
    has_on = np.zeros(len(cgeom), bool); has_on[a[interior]] = True
    off = np.where(~has_on)[0]; q = ptree.query(cgeom[off], predicate="dwithin", distance=T); c1, n1 = off[q[0]], q[1]
    g = cgeom[c1]; loc = shapely.line_locate_point(g, pts[n1]); Lg = shapely.length(g)
    ok = (loc >= 0.5) & (loc <= Lg - 0.5)
    pp = shapely.line_interpolate_point(g, loc); lines = shapely.linestrings(np.stack([shapely.get_coordinates(pp), wm[n1]], 1))
    li, ei = dtree.query(lines, predicate="intersects"); hit = de_us[ei] != cus[c1[li]]; ok[np.unique(li[hit])] = False
    for k in ("water", "waterway", "rail", "barrier"):
        if len(bar.get(k, [])): ok[np.unique(shapely.STRtree(bar[k]).query(lines, predicate="intersects")[0])] = False
    ok &= (ngrade[n1] == cgrade[c1]) | nmixed[n1]
    pi, ej = dtree.query_nearest(pts[n1], all_matches=True); near = np.zeros(len(n1), bool)
    np.logical_or.at(near, pi, de_us[ej] == cus[c1[pi]]); ok &= near
    leg1 = shapely.length(lines)
    C = np.r_[a, c1[ok]]; N = np.r_[b, n1[ok]]; Lg_ = np.r_[leg0, leg1[ok]]; M = np.r_[np.zeros(len(a), np.int8), np.ones(ok.sum(), np.int8)]
    # along-segment walk from the node's projection to the segment midpoint (the outcome location)
    along = np.abs(shapely.line_locate_point(cgeom[C], pts[N]) - shapely.line_locate_point(cgeom[C], shapely.points(mids[C])))
    return C.astype(np.int64), N.astype(np.int64), Lg_, M, along
