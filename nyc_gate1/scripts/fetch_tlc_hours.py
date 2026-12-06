#!/usr/bin/env python3
"""Download TLC 2016 Yellow Taxi trip records (NYC Open Data Socrata uacg-pexx) for one-hour pickup windows
(all columns, no row filtering beyond the pickup-time window). One request per window, $limit far above the
largest hourly citywide volume; a window is complete only if returned rows < $limit. Each response is
persisted gzip-compressed under data/raw/nyc_gate1/tlc/socrata_hours/<date>/h<HH>.csv.gz and logged to
data/raw/nyc_gate1/acquisition_ledger.jsonl.
Usage: fetch_tlc_hours.py YYYY-MM-DD:YYYY-MM-DD HH[,HH...] [workers]"""
import datetime, gzip, hashlib, json, os, sys, time, threading, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = f"{ROOT}/data/raw/nyc_gate1"; LEDGER = f"{BASE}/acquisition_ledger.jsonl"
URL = "https://data.cityofnewyork.us/resource/uacg-pexx.csv"; LIMIT = 200000
lock = threading.Lock()

def get(url):
    err = ""
    for attempt in range(8):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "academic-research (street-hail external validation)"})
            with urllib.request.urlopen(req, timeout=900) as r:
                return r.status, r.read()
        except Exception as e:
            err = str(e); time.sleep(20 * (attempt + 1))
    raise RuntimeError(err)

def window(d, h):
    out = f"{BASE}/tlc/socrata_hours/{d}"; os.makedirs(out, exist_ok=True)
    p = f"{out}/h{h:02d}.csv.gz"
    if os.path.exists(p):
        return d, h, "exists"
    t0 = datetime.datetime.fromisoformat(f"{d}T{h:02d}:00:00"); t1 = t0 + datetime.timedelta(hours=1)
    where = f"tpep_pickup_datetime >= '{t0.isoformat()}' AND tpep_pickup_datetime < '{t1.isoformat()}'"
    url = f"{URL}?{urllib.parse.urlencode({'$where': where, '$limit': LIMIT})}"
    acc = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    st, data = get(url)
    n = data.count(b"\n") - 1
    tmp = p + ".part"
    with open(tmp, "wb") as f:
        f.write(gzip.compress(data, mtime=0))
    os.replace(tmp, p)
    row = {"source": "socrata uacg-pexx hourly window", "url": url, "accessed_utc": acc, "http_status": st,
           "path": os.path.relpath(p, ROOT), "rows": n, "limit": LIMIT, "complete": n < LIMIT,
           "bytes_uncompressed": len(data), "sha256_uncompressed": hashlib.sha256(data).hexdigest(),
           "bytes_gz": os.path.getsize(p), "terms": "NYC Open Data Terms of Use"}
    with lock, open(LEDGER, "a") as f:
        f.write(json.dumps(row) + "\n")
    print(d, h, n, flush=True)
    return d, h, n

if __name__ == "__main__":
    a, b = sys.argv[1].split(":"); hours = [int(x) for x in sys.argv[2].split(",")]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    d0, d1 = datetime.date.fromisoformat(a), datetime.date.fromisoformat(b)
    jobs = [((d0 + datetime.timedelta(days=i)).isoformat(), h) for i in range((d1 - d0).days + 1) for h in hours]
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(lambda j: window(*j), jobs))
    print("DONE", len(jobs))
