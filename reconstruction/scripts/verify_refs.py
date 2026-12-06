#!/usr/bin/env python3
"""Crossref verification of every DOI cited in the reconstructed manuscript.
Raw responses are saved under data/raw/crossref_reconstruction/ with a ledger."""
import os, re, json, time, hashlib, datetime, urllib.request, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = f"{ROOT}/data/raw/crossref_reconstruction"
os.makedirs(RAW, exist_ok=True)
old = json.load(open(f"{ROOT}/analysis/tgis_bib.json"))
new = json.load(open(f"{ROOT}/reconstruction/lit/new_candidates.json"))
dois = {}
for k, v in old.items():
    m = re.search(r"doi\.org/(\S+?)\.?$", v["ref"])
    if m:
        dois[k] = m.group(1)
for k, (d, _) in new.items():
    dois[k] = d
ledger, out = [], {}
for k, d in dois.items():
    fn = f"{RAW}/{k}.json"
    url = "https://api.crossref.org/works/" + urllib.parse.quote(d, safe="")
    if not os.path.exists(fn):
        req = urllib.request.Request(url + "?mailto=bougtoir@gmail.com", headers={"User-Agent": "street-hail-reconstruction (mailto:bougtoir@gmail.com)"})
        try:
            body = urllib.request.urlopen(req, timeout=30).read(); status = 200
        except Exception as e:
            body = json.dumps({"error": str(e)}).encode(); status = getattr(e, "code", -1)
        open(fn, "wb").write(body)
        ledger.append({"key": k, "doi": d, "url": url, "status": status, "retrieved_utc": datetime.datetime.utcnow().isoformat() + "Z",
                       "path": os.path.relpath(fn, ROOT), "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
                       "license": "Crossref metadata (CC0)"})
        time.sleep(0.3)
    j = json.load(open(fn))
    if "message" in j:
        m = j["message"]
        a = m.get("author", [{}])
        out[k] = {"doi": d, "ok": True, "title": (m.get("title") or [""])[0], "container": (m.get("container-title") or [""])[0],
                  "year": (m.get("issued", {}).get("date-parts") or [[None]])[0][0],
                  "first_author": a[0].get("family", a[0].get("name", "")) if a else "", "n_authors": len(a),
                  "volume": m.get("volume"), "issue": m.get("issue"), "page": m.get("page"), "article": m.get("article-number"),
                  "authors": [(x.get("family", x.get("name", "")), x.get("given", "")) for x in a], "type": m.get("type"),
                  "publisher": m.get("publisher")}
    else:
        out[k] = {"doi": d, "ok": False, "error": j.get("error")}
lp = f"{RAW}/LEDGER.jsonl"
with open(lp, "a") as f:
    for r in ledger:
        f.write(json.dumps(r) + "\n")
json.dump(out, open(f"{ROOT}/reconstruction/lit/crossref_verified.json", "w"), indent=1, ensure_ascii=False)
for k, v in out.items():
    print(k, "|", v.get("ok"), "|", v.get("year"), "|", v.get("first_author"), "|", (v.get("title") or v.get("error") or "")[:70], "|", (v.get("container") or "")[:40])
