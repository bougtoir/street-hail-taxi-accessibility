"""Shared constants for SG Gate 2 (no outcome data here)."""
import os, math, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW, PROC, API = f"{ROOT}/data/raw/sg_gate2/osm", f"{ROOT}/data/processed/sg_gate2", f"{ROOT}/data/raw/sg_gate2/api"
TOLS, PRIMARY_TOL = [10, 15, 25], 15
RADII = [100, 200, 300, 500]
PERIODS = [f"{wd}_{h:02d}" for wd in ["weekday", "weekend"] for h in [8, 13, 17, 21, 23]]
HOURS = [8, 13, 17, 21, 23]
SEED, CUTOFF, SPACING, N_ORIGINS = 42, 500, 10, 2000
BUFFERS, PRIMARY_BUFFER = [50, 100, 200], 100
WALK_SPEED = 1.25  # m/s, the conventional speed used in the NYC reports (75 m/min)
LAT0 = math.radians(1.29)
to_m = lambda xy: np.c_[np.asarray(xy, float)[:, 0] * 111320 * math.cos(LAT0), np.asarray(xy, float)[:, 1] * 110540]
# LTA "Travelling by taxi in the CBD" (CBD_Map.pdf): roads where taxis may not pick up / drop off
# (33 full-day 07:30-20:00 Mon-Sat entries + 8 weekday-peak entries) plus the named roads on the current LTA page.
CBD_NO_PICKUP = sorted({
    "Anson Road", "Bencoolen Street", "Bras Basah Road", "Buyong Road", "Collyer Quay", "Esplanade Drive", "Eu Tong Sen Street",
    "Finlayson Green", "Fullerton Road", "Grange Road", "High Street", "Hill Street", "New Bridge Road", "Nicoll Highway",
    "North Bridge Road", "Orchard Link", "Orchard Road", "Orchard Turn", "Penang Lane", "Penang Road", "Raffles Avenue",
    "Raffles Boulevard", "Raffles Quay", "Robinson Road", "Saint Andrew's Road", "Shenton Way", "Somerset Road",
    "South Bridge Road", "Stamford Road", "Temasek Avenue", "Temasek Boulevard", "Victoria Street",
    "Cecil Street", "Cross Street", "Selegie Road", "Upper Cross Street"})
norm_name = lambda s: (s or "").lower().replace("\u2019", "'").replace("saint ", "st ").strip()
RAIN_MM, MIN_SNAPS, STALE_S, EXCLUDED_DAYS = 20.0, 6, 600, ["2026-11-09"]
B_BOOT = 2000
