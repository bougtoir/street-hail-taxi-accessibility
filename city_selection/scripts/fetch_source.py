#!/usr/bin/env python3
"""Fetch a public source for the city-selection audit and persist it with a ledger row.

Usage: fetch_source.py CITY NAME URL [--terms TEXT] [--max-bytes N]
Saves data/raw/city_selection/<CITY>/<NAME> and appends to
data/raw/city_selection/acquisition_ledger.jsonl (URL, UTC time, HTTP status,
bytes, SHA-256, truncation flag, terms note). Never overwrites an existing file.
"""
import argparse, datetime, hashlib, json, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.environ.get("FETCH_BASE", os.path.join(ROOT, "data", "raw", "city_selection"))
LEDGER = os.path.join(BASE, "acquisition_ledger.jsonl")
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/120.0 Safari/537.36 (academic data-availability audit)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("city"); ap.add_argument("name"); ap.add_argument("url")
    ap.add_argument("--terms", default="")
    ap.add_argument("--max-bytes", type=int, default=30_000_000)
    a = ap.parse_args()
    d = os.path.join(BASE, a.city); os.makedirs(d, exist_ok=True)
    dest = os.path.join(d, a.name)
    if os.path.exists(dest):
        print("EXISTS", dest); return 0
    row = {"city": a.city, "name": a.name, "url": a.url,
           "accessed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           "terms": a.terms}
    req = urllib.request.Request(a.url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            data = r.read(a.max_bytes + 1); row["http_status"] = r.status
            row["content_type"] = r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        row.update(status="FAILED", http_status=e.code, error=str(e))
        open(LEDGER, "a").write(json.dumps(row, ensure_ascii=False) + "\n"); print("FAIL", e.code, a.url); return 1
    except Exception as e:
        row.update(status="FAILED", error=str(e))
        open(LEDGER, "a").write(json.dumps(row, ensure_ascii=False) + "\n"); print("FAIL", e, a.url); return 1
    trunc = len(data) > a.max_bytes
    data = data[:a.max_bytes]
    with open(dest, "wb") as f:
        f.write(data)
    row.update(status="OK", path=os.path.relpath(dest, ROOT), bytes=len(data),
               sha256=hashlib.sha256(data).hexdigest(), truncated=trunc)
    open(LEDGER, "a").write(json.dumps(row, ensure_ascii=False) + "\n")
    print("OK", len(data), dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
