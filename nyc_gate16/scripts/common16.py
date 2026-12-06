"""Shared constants and loaders for NYC Gate 1.6 (no outcome data here)."""
import os, json, math, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW, P1, P15, PROC = (f"{ROOT}/data/raw/nyc_gate1", f"{ROOT}/data/processed/nyc_gate1", f"{ROOT}/data/processed/nyc_gate15",
                      f"{ROOT}/data/processed/nyc_gate16")
TOLS = [5, 10, 15, 25, 35, 50, 75]          # attachment tolerances (m); 5 and 75 are boundary sensitivities
PRIMARY_RANGE = [10, 15, 25, 35, 50]        # pre-specified range of candidate primary / "reasonable" tolerances
RADII = [100, 200, 300, 500]
PERIODS = [f"{wd}_{h:02d}" for wd in ["weekday", "weekend"] for h in [8, 13, 17, 21, 23]]
SEED, CUTOFF, SPACING, FROZEN_TOL = 42, 500, 10, 25
LAT0 = math.radians(40.76)
to_m = lambda xy: np.c_[np.asarray(xy, float)[:, 0] * 111320 * math.cos(LAT0), np.asarray(xy, float)[:, 1] * 110540]
O = np.load(f"{P1}/origin_eid.npy"); NO = len(O)
def load(t): return dict(np.load(f"{PROC}/sel_t{t}.npz"))
def sets(z, b):
    """Stay-inclusive decision sets J_r(o) for attached origins (None for unattached)."""
    r = RADII[b]; E, D, att = z["E"], z["D"], z["attached"]
    return [set(E[i][(E[i] >= 0) & (D[i] <= r)].tolist()) | {int(O[i])} if att[i] else None for i in range(NO)]
