#!/usr/bin/env python3
"""SG Gate 2 phase 1: historical behaviour of data.gov.sg /v1/transport/taxi-availability?date_time=.
Grid of reference dates x two clock times; each query twice (immutability); one 10-minute window at 30 s
steps per era (cadence / nearest-available semantics). Every raw response is archived and ledgered.
No analysis of taxi locations against any proxy is done here."""
import os, json, time, hashlib, datetime, urllib.request, csv
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = f"{ROOT}/data/raw/sg_gate2/api/feasibility"; os.makedirs(OUT, exist_ok=True)
URL = "https://api.data.gov.sg/v1/transport/taxi-availability"
LEDGER = f"{ROOT}/data/raw/sg_gate2/api/feasibility_ledger.csv"
def get(dt):
    q = f"{URL}?date_time={dt}"
    for k in range(5):
        try:
            t0 = datetime.datetime.now(datetime.timezone.utc)
            with urllib.request.urlopen(urllib.request.Request(q, headers={"User-Agent": "research"}), timeout=60) as r:
                b = r.read(); return q, r.status, b, t0
        except Exception as e:
            time.sleep(2 * (k + 1)); err = e
    return q, -1, str(err).encode(), t0
rows = []
def run(dt, tag):
    q, st, b, t0 = get(dt); h = hashlib.sha256(b).hexdigest()
    p = f"{OUT}/{dt.replace(':', '')}_{tag}.json"; open(p, "wb").write(b)
    ts = cnt = ncoord = ""
    try:
        f = json.loads(b)["features"][0]; ts = f["properties"]["timestamp"]; cnt = f["properties"]["taxi_count"]; ncoord = len(f["geometry"]["coordinates"])
    except Exception: pass
    rows.append(dict(requested_date_time=dt, tag=tag, url=q, http_status=st, returned_timestamp=ts, taxi_count=cnt,
                     coordinate_count=ncoord, sha256=h, bytes=len(b), acquired_utc=t0.isoformat(timespec="seconds"),
                     api_key_used=False, path=os.path.relpath(p, ROOT)))
    time.sleep(1.0)
ref = datetime.date(2026, 12, 4)
dates = [ref, ref - datetime.timedelta(days=7), ref - datetime.timedelta(days=30), ref - datetime.timedelta(days=182),
         ref - datetime.timedelta(days=365), datetime.date(2024, 6, 5), datetime.date(2019, 6, 5), datetime.date(2016, 6, 1),
         datetime.date(2016, 4, 15), datetime.date(2016, 3, 1)]
for d in dates:
    for hm in ["08:00:00", "23:00:00"]:
        dt = f"{d}T{hm}"; run(dt, "a"); run(dt, "b")
for d in [datetime.date(2026, 11, 10), datetime.date(2019, 6, 5), datetime.date(2016, 6, 1)]:
    base = datetime.datetime.combine(d, datetime.time(13, 0))
    for s in range(0, 600, 30):
        run((base + datetime.timedelta(seconds=s)).strftime("%Y-%m-%dT%H:%M:%S"), "w")
with open(LEDGER, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "queries;", sum(r["http_status"] == 200 for r in rows), "ok")
