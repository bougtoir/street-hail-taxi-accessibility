"""Shared loaders for NYC Gate 1.5 (no outcome data here)."""
import os, json, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P1, PROC = f"{ROOT}/data/processed/nyc_gate1", f"{ROOT}/data/processed/nyc_gate15"
SPACINGS, RADII = [0, 5, 10, 20, 25, 50], [100, 200, 300, 500]
O = np.load(f"{P1}/origin_eid.npy"); NO = len(O)
def load(s): return dict(np.load(f"{PROC}/sel_s{s}.npz"))
def sets(z, b, stay=True):
    r = RADII[b]; E, D = z["E"], z["D"]
    return [set(E[i][(E[i] >= 0) & (D[i] <= r)].tolist()) | ({int(O[i])} if stay else set()) for i in range(NO)]
