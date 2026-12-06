#!/usr/bin/env python3
"""SG Gate 2 primary acquisition (design fixed in SG_GATE2_TEMPORAL_DESIGN.md before any outcome analysis):
2026-11-01 .. 2026-11-30 (SGT), frozen proxy hours 08/13/17/21/23, requested date_time at hh:00, hh:05 .. hh:55
(12 per hour) -> 1,800 queries. data.gov.sg v1 taxi-availability (no API key). Raw bytes kept gzip-compressed,
SHA-256 of the uncompressed response recorded. Also NEA rainfall (v1 environment/rainfall?date=) per day for the
pre-specified context audit. Resumable: existing files are not re-requested. No outcome is analysed here."""
import os, json, time, gzip, hashlib, datetime, urllib.request, csv
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = f"{ROOT}/data/raw/sg_gate2/api"; os.makedirs(f"{A}/taxi", exist_ok=True); os.makedirs(f"{A}/rainfall", exist_ok=True)
TAXI = "https://api.data.gov.sg/v1/transport/taxi-availability"; RAIN = "https://api.data.gov.sg/v1/environment/rainfall"
DAYS = [datetime.date(2026, 11, 1) + datetime.timedelta(days=i) for i in range(30)]
if os.environ.get("REVERSE") == "1": DAYS = DAYS[::-1]  # second sequential worker from the end (combined rate < 6 calls / 10 s)
HOURS, MINS = [8, 13, 17, 21, 23], list(range(0, 60, 5))
def get(q):
    err = None
    for k in range(8):
        t0 = datetime.datetime.now(datetime.timezone.utc)
        try:
            with urllib.request.urlopen(urllib.request.Request(q, headers={"User-Agent": "research"}), timeout=60) as r:
                return r.status, r.read(), t0, k
        except urllib.error.HTTPError as e:
            err = e; time.sleep(5 * (k + 1) if e.code == 429 else 2 * (k + 1))
        except Exception as e:
            err = e; time.sleep(2 * (k + 1))
    return -1, str(err).encode(), t0, 8
def fetch(q, p):
    if os.path.exists(p): return None
    st, b, t0, retries = get(q)
    if st == 200: gzip.open(p, "wb").write(b)
    time.sleep(1.0)
    return dict(url=q, http_status=st, sha256=hashlib.sha256(b).hexdigest(), bytes=len(b), acquired_utc=t0.isoformat(timespec="seconds"),
                retries=retries, api_key_used=False, path=os.path.relpath(p, ROOT), request_param_repr=q.split("?", 1)[1])
log = open(f"{A}/acquisition_log.jsonl", "a")
for d in DAYS:
    r = fetch(f"{RAIN}?date={d}", f"{A}/rainfall/rainfall_{d}.json.gz")
    if r: log.write(json.dumps(dict(r, kind="rainfall", requested=str(d))) + "\n"); log.flush()
    for h in HOURS:
        for m in MINS:
            dt = f"{d}T{h:02d}:{m:02d}:00"
            r = fetch(f"{TAXI}?date_time={dt}", f"{A}/taxi/{dt.replace(':', '')}.json.gz")
            if r: log.write(json.dumps(dict(r, kind="taxi", requested=dt, requested_local=dt + "+08:00", requested_utc=(datetime.datetime.fromisoformat(dt + "+08:00").astimezone(datetime.timezone.utc).isoformat()))) + "\n"); log.flush()
print("ACQ_DONE", flush=True)
