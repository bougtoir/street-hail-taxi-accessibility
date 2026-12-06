#!/usr/bin/env python3
"""Write CITY_DATA_SOURCE_LEDGER.csv and CITY_COMPARABILITY_MATRIX.csv from the audit records below.
Every 'evidence' path is a raw snapshot under data/raw/city_selection/ (see acquisition_ledger.jsonl)."""
import csv, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = "2026-12-04"
LC = ["city", "dataset", "provider", "url", "access_date_utc", "spatial_unit", "temporal_coverage",
      "temporal_resolution", "update_frequency", "historical", "license", "format", "key_or_login",
      "bulk_download", "redistribution", "class", "reproduces_tokyo_component", "evidence", "verification"]
OSM = ["OpenStreetMap drive+walk graph, POIs (generic)", "OpenStreetMap contributors", "https://overpass-api.de/",
       D, "street segment / node / point", "current snapshot (history via planet/full-history dumps)", "n/a",
       "continuous", "full-history dump only", "ODbL 1.0", "Overpass JSON / OSMnx GraphML", "no", "yes",
       "yes (share-alike for derived DB)", "A", "road network, walk graph, POIs, taxi stands (same object as Tokyo)",
       "DATA_SOURCE_AUDIT.md (Tokyo build)", "same source as Tokyo; per-city OSM completeness not audited"]
R = []
def add(*a): R.append(dict(zip(LC, a)))
for c in ["tokyo", "osaka", "nyc", "london", "singapore", "seoul", "hong_kong", "paris", "chicago",
          "washington_dc", "san_francisco", "boston", "toronto", "sydney", "melbourne", "berlin",
          "vienna", "madrid", "barcelona", "amsterdam"]:
    add(c, *OSM)
add("tokyo", "MLIT NLNI N02 railway stations FY2023", "MLIT", "https://nlftp.mlit.go.jp/ksj/gml/data/N02/N02-23/N02-23_GML.zip", "2026-09-29",
    "station polyline/point", "FY2023", "annual", "annual", "yes (versioned)", "NLNI terms (attribution)", "GeoJSON/GML zip", "no", "yes", "attribution",
    "A", "station-presence kernel (Tokyo input)", "DATA_SOURCE_AUDIT.md", "used in Tokyo build")
add("tokyo", "Tokyo Taxi Center user-monitor survey FY2023 (hourly use histogram)", "Tokyo Taxi Center", "https://www.tokyo-tc.or.jp/center/uploads/monitor_2024.pdf", D,
    "none (citywide)", "FY2023", "hour of day (24 bins)", "annual report", "annual PDFs", "published report (no open licence)", "PDF", "no", "yes", "cite only",
    "A", "temporal multiplier P(h) (only taxi-specific Tokyo input)", "tokyo/tokyo_tc_monitor_2024_head.pdf", "re-downloaded 2026-12-04")
add("osaka", "MLIT NLNI N02 railway stations FY2023 (national file)", "MLIT", "https://nlftp.mlit.go.jp/ksj/gml/data/N02/N02-23/N02-23_GML.zip", D,
    "station polyline/point", "FY2023", "annual", "annual", "yes", "NLNI terms", "GeoJSON zip", "no", "yes", "attribution", "A",
    "identical station input (national coverage)", "DATA_SOURCE_AUDIT.md (same national file)", "same file as Tokyo")
add("osaka", "Osaka Taxi Center: Kita-Shinchi / Minami night taxi-stand restriction map", "Osaka Taxi Center", "https://www.osaka-tc.or.jp/take_place.html", D,
    "named stands", "current", "22:00-01:00 rule", "ad hoc", "no", "web page", "HTML", "no", "no", "cite only", "A",
    "hail-restriction rule (Tokyo analogue: none modelled)", "osaka/osaka_tc_take_place.html", "verified live")
add("osaka", "Hourly taxi-use profile equivalent to Tokyo monitor survey", "Osaka Taxi Association / Osaka Taxi Center / Kinki Transport Bureau", "https://www.osakataxi.or.jp/ ; https://www.osaka-tc.or.jp/ ; https://wwwtb.mlit.go.jp/kinki/", D,
    "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "A", "NOT FOUND on the three official sites screened", "osaka/osakataxi_top.html; osaka/taxi_center_osaka.html; osaka/kinki_tb_top.html", "not found (absence on screened pages only)")
add("nyc", "TLC Yellow Taxi Trip Records 2009-2016H1 (pickup/drop-off lat/lon)", "NYC TLC via NYC Open Data", "https://data.cityofnewyork.us/resource/2yzn-sicd.json (2015)", D,
    "GPS point (pickup & drop-off)", "2009-2016 (2016 file has lat/lon and zone IDs; 2017 onward zone IDs only)", "second timestamps", "closed historical years", "yes",
    "NYC Open Data Terms of Use", "Socrata API/CSV; TLC PARQUET", "no", "yes", "yes (public data, terms of use)", "C",
    "external outcome: realised street-hail+e-hail pickups at points", "nyc/socrata_view_2yzn-sicd.json; nyc/yellow_2015_sample5.json; nyc/socrata_view_uacg-pexx.json; nyc/socrata_view_biws-g3hs.json", "schema verified live")
add("nyc", "TLC Yellow/Green Trip Records 2017- (taxi zone IDs)", "NYC TLC", "https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page", D,
    "263 taxi zones", "2017-2026", "second timestamps", "monthly (~2-month lag)", "yes", "NYC Open Data Terms of Use", "PARQUET", "no", "yes", "yes", "B/C",
    "zone-level only (coarser than segment)", "nyc/wayback_tlc_trip_record_page.html; nyc/taxi_zone_lookup.csv; nyc/socrata_view_4b4i-vvec.json", "verified via Wayback (nyc.gov 403 from VM)")
add("nyc", "Green taxi trip_type field (1 = street-hail, 2 = dispatch)", "NYC TLC data dictionary", "https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_green.pdf", D,
    "trip attribute", "2013-", "trip", "-", "yes", "terms of use", "PDF", "no", "yes", "yes", "C", "separates street hail from dispatch (green only; outer boroughs)", "nyc/wayback_data_dictionary_green.pdf", "verified via Wayback")
add("nyc", "TLC Trip Record User Guide (regime: yellow = only street-hail vehicles citywide; green above W110/E96)", "NYC TLC", "https://www.nyc.gov/assets/tlc/downloads/pdf/trip_record_user_guide.pdf", D,
    "-", "-", "-", "-", "-", "terms of use", "PDF", "no", "yes", "cite", "regime", "taxi regime evidence", "nyc/wayback_trip_record_user_guide.pdf", "verified via Wayback")
add("nyc", "Taxi and FHV Relief Stands", "NYC TLC", "https://data.cityofnewyork.us/api/views/vqu8-xef9.json", D, "point", "current", "-", "ad hoc", "no", "terms of use", "Socrata", "no", "yes", "yes", "A", "taxi-stand analogue", "nyc/socrata_view_vqu8-xef9.json", "metadata verified")
add("london", "TfL Unified API Place/Type/TaxiRank", "Transport for London", "https://api.tfl.gov.uk/Place/Type/TaxiRank", D, "point (580 ranks; 545 working)", "current", "-", "ad hoc", "no",
    "TfL transport data terms (page 403 from VM; not captured)", "JSON", "no (optional app key)", "yes", "per TfL terms (not verified)", "A", "taxi-stand analogue (denser than OSM Tokyo)", "london/tfl_taxirank.json", "verified live")
add("london", "TfL taxi & private-hire licensing figures", "Transport for London", "https://tfl.gov.uk/info-for/taxis-and-private-hire/licensing/licensing-information", D, "London-wide", "2009/10-2026", "weekly/annual", "weekly", "page only",
    "TfL terms", "HTML", "no", "no", "cite", "regime", "fleet context (13,299 taxi vs 94,517 PHV vehicles, week to 4 Oct 2026)", "london/wayback_tfl_licensing_info.html", "verified via Wayback")
add("london", "Public taxi trip / GPS / hourly-use data", "TfL / data.gov.uk", "https://ckan.publishing.service.gov.uk/api/3/action/package_search?q=taxi%20london", D, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "C",
    "NOT FOUND (catalogue returned ranks, rest bays, parking, PHV survey only)", "london/datagovuk_search_taxi.json", "catalogue search only")
add("singapore", "data.gov.sg Taxi Availability (vacant taxi coordinates)", "LTA via data.gov.sg", "https://api.data.gov.sg/v1/transport/taxi-availability?date_time=YYYY-MM-DDTHH:MM:SS", D,
    "GPS point of every taxi available for hire", "historical queries verified for 2016-06-01, 2019-03-01, 2024-03-01, live 2026-12-05", "~1 min (timestamps 07:59:44 vs 08:00:44)", "real-time + historical by date_time", "yes (API back-query)",
    "Singapore Open Data Licence (use, copy, distribute, modify, commercial OK)", "GeoJSON API", "no", "per-minute calls (scripted)", "yes", "C",
    "external supply-side: vacant taxi density at points (Tokyo has none)", "singapore/taxi_availability_*.json; singapore/open_data_licence.html", "verified live")
add("singapore", "LTA DataMall Taxi Availability / Taxi Stands", "LTA", "https://datamall.lta.gov.sg/content/datamall/en/dynamic-data.html", D, "point", "real-time", "real-time", "real-time / ad hoc", "no (DataMall)",
    "LTA DataMall terms", "JSON API", "yes (AccountKey)", "no", "per terms", "A/C", "taxi stands; 'excludes Hired or Busy taxis'", "singapore/lta_datamall_dynamic.html; singapore/lta_datamall_api_user_guide.pdf", "verified live")
add("hong_kong", "Taxi Fleet Information (Big Boss Taxi) via data.gov.hk", "Big Boss Taxi (private fleet)", "https://data.bigboss.hk/api/opendata/get_data/all", D, "GPS point + op_status (V/N)", "current snapshot only", "real-time", "real-time", "no",
    "DATA.GOV.HK terms (free reuse with attribution)", "JSON", "no", "snapshot only", "yes w/ attribution", "C", "one fleet's vehicle positions only; not citywide", "hong_kong/bigboss_fleet_all.json; hong_kong/ckan_big-boss-taxi-tis_42-taxi-fleet-information-bbt.json", "verified live")
add("hong_kong", "TD Taxi Stands / Pick-up & Drop-off Points / Fleet Taxi Stopping Places", "Transport Department", "https://data.gov.hk/en-data/dataset/hk-td-tis_37-taxi-stands", D, "point", "current", "-", "ad hoc", "no",
    "DATA.GOV.HK terms", "CSDI API", "no", "yes", "yes w/ attribution", "A", "taxi-stand analogue", "hong_kong/ckan_search_taxi.json; hong_kong/ckan_hk-td-tis_38-taxi-pick-up-drop-off-points.json", "metadata verified")
add("hong_kong", "TD relaxation of taxi restricted zones (pick-up/set-down permitted on <=70 km/h roads in set hours)", "Transport Department", "https://www.td.gov.hk/en/publications_and_press_releases/press_releases/transport_department/index_id_3346.html", D,
    "zone rules", "2019-", "time windows", "-", "-", "gov web", "HTML", "no", "-", "cite", "regime", "hail-legality constraints", "hong_kong/td_press_relaxation_restricted_zones.html", "verified live")
add("seoul", "Seoul Open Data Plaza taxi datasets", "Seoul Metropolitan Government", "https://data.seoul.go.kr/dataList/datasetList.do?searchKeyword=택시", D, "-", "-", "-", "-", "-", "KOGL (not verified)", "-", "-", "-", "-", "C",
    "NOT VERIFIED: portal renders results by JavaScript; data.go.kr search returned only disabled-person call taxis, tunnel taxi counts, airport taxi waiting", "seoul/datalist_taxi.html; korea/datagokr_search_taxi_seoul.html", "unresolved")
add("chicago", "Taxi Trips 2013-2023 / 2024-", "City of Chicago", "https://data.cityofchicago.org/api/views/wrvz-psew.json", D, "census-tract centroid (suppressed in some cases) or community area", "2013-2026", "15 min (rounded)", "monthly", "yes",
    "City of Chicago Terms of Use", "Socrata", "no", "yes", "yes", "C", "pickups at tract centroids (coarser than segment)", "chicago/socrata_view_wrvz-psew.json; chicago/socrata_view_ajtu-isnz.json", "metadata verified")
add("washington_dc", "DFHV Taxi Trips 2015-2026", "DC DFHV / OCTO", "https://dcgov.app.box.com/v/TaxiTrips2024", D, "block (MAR, <=250 m tolerance)", "2015-2026", "hour (rounded)", "annual files", "yes",
    "DC disclaimer; Box download", "zip of CSV", "no", "yes (Box)", "not stated", "C", "pickups at block level, hourly", "washington_dc/arcgis_taxi_trips_2016.json; washington_dc/arcgis_hub_search_taxi.json", "metadata verified")
add("paris", "Bornes d'appel taxi", "Ville de Paris", "https://opendata.paris.fr/explore/dataset/bornes-dappel-taxi/", D, "point", "current", "-", "-", "no", "ODbL (portal default; not verified)", "ODS API", "no", "yes", "yes", "A", "taxi-stand analogue; no trip data found", "paris/ods_catalog_taxi.json; paris/ods_bornes_dappel_taxi.json", "catalogue verified")
for c, n, f, ev in [("toronto", "Taxicab Stand Locations", "Open Government Licence - Toronto", "toronto/ckan_search_taxi.json"),
                    ("sydney", "Taxi Rank Locations / Taxi Ranks API", "CC BY", "sydney/ckan_search_taxi.json"),
                    ("melbourne", "Taxi Ranks; Taxi Industry Statistics", "other-open / CC BY 4.0", "melbourne/ckan_search_taxi.json"),
                    ("barcelona", "Taxi stops in the city of Barcelona", "CC BY 4.0", "barcelona/ckan_search_taxi.json"),
                    ("berlin", "Statistik Taxen und Mietwagen 2025 (counts only)", "CC BY", "berlin/ckan_search_taxi.json; berlin/ckan_statistik_taxen.json"),
                    ("vienna", "Taxistandplaetze Standorte Wien", "see data.gv.at record", "vienna/datagvat_search_taxi.json")]:
    add(c, n, "municipal/state portal", "see evidence", D, "point (stands) or citywide counts", "current", "-", "-", "no", f, "CKAN", "no", "yes", "yes", "A",
        "stand/count data only; no trip, GPS or hourly taxi-use data in catalogue", ev, "catalogue verified")
for c, ev in [("san_francisco", "san_francisco/socrata_catalog_taxi.json"), ("boston", "boston/ckan_search_taxi.json")]:
    add(c, "Taxi datasets on official portal", "city portal", "see evidence", D, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "C", "NONE returned by catalogue search 'taxi'", ev, "catalogue verified (0 hits)")
for c in ["madrid", "amsterdam"]:
    add(c, "Taxi datasets on official portal", "city portal", "datos.madrid.es / data.amsterdam.nl", D, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "C", "NOT VERIFIED (catalogue API 404/502 from VM)", "acquisition_ledger.jsonl (FAILED rows)", "unresolved")

with open(f"{HERE}/CITY_DATA_SOURCE_LEDGER.csv", "w", newline="") as f:
    w = csv.DictWriter(f, LC); w.writeheader(); w.writerows(R)

MC = ["city", "country", "metro_scale", "street_hail_system", "road_network", "pedestrian_network", "road_hierarchy", "station_data", "poi_data",
      "taxi_public_data", "taxi_spatial_resolution", "taxi_temporal_resolution", "historical_data", "external_validation_data", "destination_data",
      "license", "archive_possible", "reproducibility", "proxy_equivalence", "taxi_regime_equivalence", "engineering_burden", "scientific_role",
      "overall_assessment", "notes"]
O = ["OSM STRONG", "OSM walk STRONG", "OSM highway STRONG"]
M = [
 ["Tokyo", "JP", "STRONG", "street hail legal; Ginza night stand rules", *O, "MLIT N02 STRONG", "OSM", "monitor-survey hourly histogram only", "none (citywide)", "hour", "annual PDFs", "UNAVAILABLE", "UNAVAILABLE", "ODbL+NLNI", "yes", "MODERATE (POI query not cached)", "REFERENCE", "REFERENCE", "-", "reference", "REFERENCE CITY", "Level 5 validation impossible with public data"],
 ["Osaka", "JP", "STRONG", "street hail legal; Kita-Shinchi/Minami 22-01h stand-only", *O, "MLIT N02 STRONG (same file)", "OSM", "stand rules only; no hourly profile found", "none", "UNAVAILABLE", "-", "UNAVAILABLE", "UNAVAILABLE", "ODbL+NLNI", "yes", "HIGH", "EQUIVALENT except temporal anchor (borrow Tokyo profile)", "EQUIVALENT", "LOW", "A replication / D search-space", "PARTIAL (replication only)", "adds no outcome data; same national data stack"],
 ["New York City", "US", "STRONG", "yellow: only street-hail vehicle citywide; green above W110/E96; e-hail apps", *O, "OSM / MTA (not audited)", "OSM", "TLC trip records", "GPS point 2009-2016; zones 2017-", "second", "2009-2026", "DERIVABLE pickup rate/hazard; PROXY ONLY vacancy", "YES (drop-off point)", "NYC Open Data ToU", "yes", "HIGH", "NEAR-EQUIVALENT (hourly profile from pickups changes anchor semantics)", "NEAR-EQUIVALENT", "MODERATE", "C external validation + B contrast + E destination", "PRIMARY", "pickups = matched demand x supply, not vacant supply; period 2015 vs OSM 2026"],
 ["Singapore", "SG", "STRONG (city-state)", "hail legal; CBD stand restrictions (not verified live)", *O, "OSM / LTA (not audited)", "OSM", "vacant-taxi coordinates (all available taxis)", "GPS point", "~1 min", "2016-2026 via API date_time", "DIRECT taxi vacancy/density; DERIVABLE idle/cruising", "UNAVAILABLE", "Singapore ODL", "yes (scripted snapshots)", "HIGH (if API back-query persists) else MODERATE", "NEAR-EQUIVALENT (temporal anchor from vacant counts)", "NEAR-EQUIVALENT (regime details not verified)", "MODERATE", "C external validation (supply side)", "SECONDARY", "vacant supply != hail success; no destinations"],
 ["London", "UK", "STRONG", "black cab hail; PHV pre-book (statutory, not captured live)", *O, "OSM / NaPTAN (not audited)", "OSM + TfL ranks", "ranks + licence counts", "point (ranks)", "-", "licence series", "UNAVAILABLE", "UNAVAILABLE", "TfL terms (not captured)", "partial", "MODERATE", "NEAR-EQUIVALENT (no hourly taxi-use profile found)", "NEAR-EQUIVALENT", "LOW-MODERATE", "B contrast only", "NOT SELECTED", "no outcome data; contrast without validation"],
 ["Hong Kong", "HK", "STRONG", "hail legal outside restricted zones; time-windowed relaxations", *O, "OSM / TD", "OSM", "one fleet's live positions; stands; pick-up points", "point (1 fleet)", "real-time", "none (current only)", "PROXY ONLY (single fleet)", "UNAVAILABLE", "DATA.GOV.HK ToU", "only self-archived", "EPHEMERAL", "NEAR-EQUIVALENT", "COARSER (complex zone rules)", "HIGH", "B contrast", "NOT SELECTED", "Big Boss Taxi feed is one operator"],
 ["Seoul", "KR", "STRONG", "hail legal (not verified live)", *O, "OSM", "OSM", "NOT VERIFIED", "NOT VERIFIED", "NOT VERIFIED", "NOT VERIFIED", "NOT VERIFIED", "NOT VERIFIED", "KOGL?", "?", "LOW (unverified)", "NOT ASSESSED", "NOT ASSESSED", "HIGH", "unknown", "UNRESOLVED", "JS-rendered portal; re-screen with browser if needed"],
 ["Chicago", "US", "MODERATE", "hail legal; downtown stands", *O, "OSM", "OSM", "taxi trips", "tract centroid / community area", "15 min", "2013-2026", "DERIVABLE pickup rate (tract)", "YES (tract)", "City ToU", "yes", "HIGH", "COARSER (tract)", "NEAR-EQUIVALENT", "MODERATE", "C (coarse)", "ALTERNATE", "tract suppression; centroid snapping"],
 ["Washington DC", "US", "MODERATE", "hail legal", *O, "OSM", "OSM", "DFHV taxi trips", "block (<=250 m)", "hour", "2015-2026", "DERIVABLE pickup rate (block)", "YES (block)", "disclaimer only", "yes", "MODERATE", "NEAR-EQUIVALENT", "NEAR-EQUIVALENT", "MODERATE", "C", "ALTERNATE", "block snapping; licence unclear"],
 ["Paris", "FR", "STRONG", "hail legal away from ranks (not verified live)", *O, "OSM", "OSM", "call points only", "point", "-", "-", "UNAVAILABLE", "UNAVAILABLE", "portal licence", "yes", "MODERATE", "NEAR-EQUIVALENT (no temporal anchor)", "NOT VERIFIED", "LOW", "B contrast", "NOT SELECTED", ""],
]
for c, cc in [("San Francisco", "US"), ("Boston", "US"), ("Toronto", "CA"), ("Sydney", "AU"), ("Melbourne", "AU"), ("Berlin", "DE"), ("Vienna", "AT"), ("Barcelona", "ES"), ("Madrid", "ES"), ("Amsterdam", "NL")]:
    M.append([c, cc, "MODERATE", "not audited", *O, "OSM", "OSM", "stands/counts or none", "point/none", "UNAVAILABLE", "UNAVAILABLE", "UNAVAILABLE", "UNAVAILABLE", "see ledger", "yes (OSM)", "MODERATE",
              "NEAR-EQUIVALENT (OSM only; no temporal anchor)", "NOT VERIFIED", "LOW", "none beyond OSM replication", "NOT SELECTED", "catalogue screen only (Madrid/Amsterdam catalogue unreachable)"])
with open(f"{HERE}/CITY_COMPARABILITY_MATRIX.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(MC); w.writerows(M)
print(len(R), "ledger rows;", len(M), "cities")
