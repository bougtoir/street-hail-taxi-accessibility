#!/usr/bin/env python3
"""Study area = union of TLC taxi zones with borough == Manhattan and service_zone == 'Yellow Zone'
(the area where only yellow taxis may answer street hails; TLC user guide), minus water-separated
island zones with no through street-hail traffic (pre-specified: names containing 'Island')."""
import os, zipfile, geopandas as gpd, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = f"{ROOT}/data/raw/nyc_gate1"; PROC = f"{ROOT}/data/processed/nyc_gate1"; os.makedirs(PROC, exist_ok=True)
z = gpd.read_file(f"zip://{RAW}/tlc/taxi_zones.zip!taxi_zones/taxi_zones.shp") if "taxi_zones/taxi_zones.shp" in zipfile.ZipFile(f"{RAW}/tlc/taxi_zones.zip").namelist() else gpd.read_file(f"zip://{RAW}/tlc/taxi_zones.zip")
lk = pd.read_csv(f"{RAW}/tlc/taxi_zone_lookup.csv")
yz = lk[(lk.Borough == "Manhattan") & (lk.service_zone == "Yellow Zone") & ~lk.Zone.fillna("").str.contains("Island", case=False)]
sel = z[z.LocationID.isin(yz.LocationID)].to_crs(4326)
sel[["LocationID", "zone", "borough", "geometry"]].to_file(f"{PROC}/study_zones.geojson", driver="GeoJSON")
poly = sel.geometry.union_all()
gpd.GeoSeries([poly], crs=4326).to_file(f"{PROC}/study_polygon.geojson", driver="GeoJSON")
print("zones", len(sel), "excluded islands:", lk[(lk.Borough == "Manhattan") & lk.Zone.fillna("").str.contains("Island", case=False)].Zone.tolist(),
      "area_km2", round(gpd.GeoSeries([poly], crs=4326).to_crs(32618).area.iloc[0] / 1e6, 2), "bounds", [round(b, 4) for b in poly.bounds])
