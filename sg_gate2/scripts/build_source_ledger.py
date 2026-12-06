#!/usr/bin/env python3
"""SG_GATE2_SOURCE_LEDGER.csv: every archived non-API-snapshot source (docs, boundaries, OSM, feasibility) with bytes and SHA-256."""
import os, glob, hashlib, csv, datetime
from common_sg import ROOT
URL = {"datagovsg_guide_real_time_apis.html": "https://guide.data.gov.sg/developer-guide/real-time-apis",
       "datagovsg_taxi_availability_dataset_view.html": "https://data.gov.sg/datasets/d_e25662f1a062dd046453926aa284ba64/view",
       "datagovsg_taxi_availability_metadata.json": "https://api-production.data.gov.sg/v2/public/api/datasets/d_e25662f1a062dd046453926aa284ba64/metadata",
       "mom_public_holidays.html": "https://www.mom.gov.sg/employment-practices/public-holidays",
       "open_data_licence.html": "https://data.gov.sg/open-data-licence",
       "lta_datamall_api_user_guide.pdf": "https://datamall.lta.gov.sg/content/dam/datamall/datasets/LTA_DataMall_API_User_Guide.pdf",
       "lta_datamall_dynamic.html": "https://datamall.lta.gov.sg/content/datamall/en/dynamic-data.html",
       "lta_getting_a_ride.html": "https://www.lta.gov.sg/content/ltagov/en/getting_around/taxis_and_private_hire_cars/getting_a_ride.html",
       "lta_cbd_taxi_stands_bus_lane_map.pdf": "https://www.lta.gov.sg/content/dam/ltagov/getting_around/taxi_private_hire_cars/pdf/CBD_Map.pdf",
       "onemotoring_driving_rules.html": "https://onemotoring.lta.gov.sg (driving rules page)",
       "onemotoring_motorist_brochure.pdf": "https://onemotoring.lta.gov.sg (motorist brochure)",
       "d_4765db0e87b9c86336792efe8a1f7a66.geojson": "data.gov.sg dataset d_4765db0e87b9c86336792efe8a1f7a66 (MP2019 Planning Area Boundary, No Sea)",
       "d_8594ae9ff96d0c708bc2af633048edfb.geojson": "data.gov.sg dataset d_8594ae9ff96d0c708bc2af633048edfb (MP2019 Subzone Boundary, No Sea)"}
TERMS = {"docs": "Singapore Open Data Licence v1.0 (data.gov.sg) / LTA website terms", "boundaries": "Singapore Open Data Licence v1.0",
         "osm": "ODbL (OpenStreetMap contributors)", "api": "Singapore Open Data Licence v1.0"}
rows = []
for sub in ("docs", "boundaries", "osm", "api/feasibility"):
    for p in sorted(glob.glob(f"{ROOT}/data/raw/sg_gate2/{sub}/**/*", recursive=True)):
        if not os.path.isfile(p): continue
        b = open(p, "rb").read(); n = os.path.basename(p)
        rows.append(dict(path=os.path.relpath(p, ROOT), source=URL.get(n, "Overpass attic [date:2026-11-15] (OSMnx cache)" if "osm" in sub else
                         ("data.gov.sg v1 taxi-availability (see feasibility_ledger.csv)" if "api" in sub else "")), bytes=len(b),
                         sha256=hashlib.sha256(b).hexdigest(), file_mtime_utc=datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.timezone.utc).isoformat(timespec="seconds"),
                         terms=TERMS[sub.split("/")[0]], complete="yes"))
with open(f"{ROOT}/sg_gate2/SG_GATE2_SOURCE_LEDGER.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "files")
