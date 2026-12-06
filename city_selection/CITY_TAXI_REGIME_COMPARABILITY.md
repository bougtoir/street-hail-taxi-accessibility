# Taxi regime comparability (Phase 5)

"Verified" means the rule was read from an official page captured under `data/raw/city_selection/`. "Not verified live" means it was not captured in this audit and is background knowledge only. It must not be cited before checking.

| City | Street hail legal | Where pickups are restricted | Licensing / supply | E-hail | Comparability to Tokyo | Evidence |
|---|---|---|---|---|---|---|
| Tokyo | yes | Ginza-area night stand rules (not modelled) | licensed hire taxis, ~46k vehicles (yearbook) | apps growing | reference | DATA_SOURCE_AUDIT.md |
| Osaka | yes | Kita-Shinchi and Minami: 22:00-01:00 pickups only at stands designated by the Kinki Transport Bureau Director | same national Road Transport Act regime | apps | EQUIVALENT (same national regime; local night-stand rule like Ginza) | osaka/osaka_tc_take_place.html (verified) |
| New York City | yes | yellow taxis are the only vehicles allowed to answer street hails in all five boroughs; green taxis only above W110 St / E96 St and in the outer boroughs; FHVs pre-arranged | medallion (yellow), SHL permit (green) | e-hail apps (Curb, Arro) on yellow taxis | NEAR-EQUIVALENT: hail-dominant core; TLC pickups mix hail and e-hail | nyc/wayback_trip_record_user_guide.pdf (verified); green `trip_type` 1 = street-hail, 2 = dispatch (nyc/wayback_data_dictionary_green.pdf) |
| London | black cabs: yes; PHVs: pre-booked only | ranks (580 in TfL API, 545 working) | 13,299 taxi vs 94,517 PHV vehicle licences (week to 4 Oct 2026) | apps | NEAR-EQUIVALENT for hail; PHVs, the much larger fleet, are not hailable | london/tfl_taxirank.json, london/wayback_tfl_licensing_info.html (verified); hail rule not verified live |
| Singapore | yes | CBD stand restrictions (not verified live) | taxi licences + private-hire cars | strong app share | NEAR-EQUIVALENT (unverified details) | LTA regime page 404 from VM |
| Hong Kong | yes | restricted zones; since 2019 pickups and set-downs are progressively allowed on roads with limits of 70 km/h or below in set time windows | urban/NT/Lantau colours | apps + 2026 ride-hailing regulation | COARSER: time-windowed zone rules change `hail_ok` by hour | hong_kong/td_press_relaxation_restricted_zones.html, hong_kong/td_taxi_page.html (verified) |
| Seoul | yes (not verified live) | - | - | dominant app (not verified) | NOT ASSESSED | - |
| Chicago, Washington DC | yes (not verified live) | downtown stands | medallion / DFHV licence | apps | NEAR-EQUIVALENT (unverified) | dataset metadata only |
| Paris, Berlin, Vienna, Madrid, Barcelona, Amsterdam, Toronto, Sydney, Melbourne, San Francisco, Boston | hail generally legal for licensed taxis (not verified live); rank-oriented in several European cities | - | - | - | NOT VERIFIED | stand datasets only |

Implications
- `hail_ok` in Tokyo excludes only motorway, trunk and pedestrian classes. Cities with legal time- or zone-specific pickup bans (Hong Kong; Osaka and Tokyo night stand areas; Singapore CBD) would need period-specific `hail_ok`. That changes the candidate set and is a methodological substitution, not a replication.
- A city may be used for methodological replication only. It must not be described as an operational replica of Tokyo street-hail conditions.
