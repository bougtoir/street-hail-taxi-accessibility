#!/usr/bin/env python3
"""SG Gate 2 study area = URA Master Plan 2019 Central Area (planning areas with CA_IND == 'Y'),
the government-predefined urban core (option C). Fixed before any taxi-availability outcome is analysed."""
import os, geopandas as gpd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW, PROC = f"{ROOT}/data/raw/sg_gate2/boundaries", f"{ROOT}/data/processed/sg_gate2"; os.makedirs(PROC, exist_ok=True)
pa = gpd.read_file(f"{RAW}/d_4765db0e87b9c86336792efe8a1f7a66.geojson")
ca = pa[pa.CA_IND == "Y"].to_crs(4326)
ca[["PLN_AREA_N", "PLN_AREA_C", "REGION_N", "geometry"]].to_file(f"{PROC}/study_planning_areas.geojson", driver="GeoJSON")
poly = ca.geometry.union_all()
gpd.GeoSeries([poly], crs=4326).to_file(f"{PROC}/study_polygon.geojson", driver="GeoJSON")
sz = gpd.read_file(f"{RAW}/d_8594ae9ff96d0c708bc2af633048edfb.geojson").to_crs(4326)
sz = sz[sz.CA_IND == "Y"] if "CA_IND" in sz else sz[sz.PLN_AREA_N.isin(ca.PLN_AREA_N)]
sz[["SUBZONE_N", "PLN_AREA_N", "geometry"]].to_file(f"{PROC}/study_subzones.geojson", driver="GeoJSON")
print("planning areas", sorted(ca.PLN_AREA_N), "subzones", len(sz),
      "area_km2", round(gpd.GeoSeries([poly], crs=4326).to_crs(3414).area.iloc[0] / 1e6, 2), "bounds", [round(b, 4) for b in poly.bounds])
