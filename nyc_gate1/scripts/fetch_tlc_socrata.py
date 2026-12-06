#!/usr/bin/env python3
"""Download TLC 2016 Yellow Taxi trip records (NYC Open Data Socrata uacg-pexx, which retains
pickup/drop-off coordinates for Jan-Jun 2016) one day at a time, in pages of 50,000 rows ordered by :id.
Every page is persisted gzip-compressed under data/raw/nyc_gate1/tlc/socrata_uacg-pexx/<date>/ and
logged to data/raw/nyc_gate1/acquisition_ledger.jsonl. No row filtering is applied at download.
Usage: fetch_tlc_socrata.py 2016-06-01 [2016-06-02 ...]"""
import datetime, gzip, hashlib, json, os, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = f"{ROOT}/data/raw/nyc_gate1"
LEDGER = f"{BASE}/acquisition_ledger.jsonl"
COLS = ("vendorid,tpep_pickup_datetime,tpep_dropoff_datetime,passenger_count,trip_distance,"
        "pickup_longitude,pickup_latitude,ratecodeid,store_and_fwd_flag,dropoff_longitude,dropoff_latitude,"
        "payment_type,fare_amount,extra,mta_tax,tip_amount,tolls_amount,improvement_surcharge,total_amount")
URL = "https://data.cityofnewyork.us/resource/uacg-pexx.csv"
PAGE = 50000

def log(row):
    with open(LEDGER, "a") as f:
        f.write(json.dumps(row) + "\n")

def get(url):
    for attempt in range(8):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "academic-research (street-hail external validation)"})
            with urllib.request.urlopen(req, timeout=600) as r:
                return r.status, r.read()
        except Exception as e:
            err = str(e); time.sleep(30 * (attempt + 1))
    raise RuntimeError(err)

def day(d):
    out = f"{BASE}/tlc/socrata_uacg-pexx/{d}"; os.makedirs(out, exist_ok=True)
    done = f"{out}/_COMPLETE.json"
    if os.path.exists(done):
        return
    nxt = (datetime.date.fromisoformat(d) + datetime.timedelta(days=1)).isoformat()
    where = f"tpep_pickup_datetime >= '{d}T00:00:00' AND tpep_pickup_datetime < '{nxt}T00:00:00'"
    off, page, rows = 0, 0, 0
    while True:
        q = urllib.parse.urlencode({"$select": COLS, "$where": where, "$order": ":id", "$limit": PAGE, "$offset": off})
        url = f"{URL}?{q}"
        st, data = get(url)
        n = data.count(b"\n") - 1
        p = f"{out}/page_{page:04d}.csv.gz"
        with open(p, "wb") as f:
            f.write(gzip.compress(data, mtime=0))
        log({"source": "socrata uacg-pexx", "url": url, "accessed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
             "http_status": st, "path": os.path.relpath(p, ROOT), "rows": n, "bytes_uncompressed": len(data),
             "sha256_uncompressed": hashlib.sha256(data).hexdigest(), "terms": "NYC Open Data Terms of Use"})
        rows += n; page += 1; off += PAGE
        if n < PAGE:
            break
    json.dump({"date": d, "pages": page, "rows": rows}, open(done, "w"))
    print(d, page, rows, flush=True)

if __name__ == "__main__":
    for d in sys.argv[1:]:
        day(d)
