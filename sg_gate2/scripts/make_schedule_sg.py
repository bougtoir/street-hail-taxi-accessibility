#!/usr/bin/env python3
"""SG_GATE2_SNAPSHOT_SCHEDULE.csv and SG_GATE2_CALENDAR_CLASSIFICATION.csv (Asia/Singapore).
Public holidays: MOM 'Public holidays' page (data/raw/sg_gate2/docs/mom_public_holidays.html): Deepavali Sun 8 Nov 2026;
Mon 9 Nov 2026 is the public holiday for the Sunday holiday. Acquisition status is filled from acquisition_log.jsonl if present."""
import os, csv, json, datetime
from zoneinfo import ZoneInfo
from common_sg import ROOT, API, HOURS
TZ = ZoneInfo("Asia/Singapore"); HOL = {"2026-11-08": "Deepavali", "2026-11-09": "Day after Deepavali (Sunday holiday)"}
status = {}
p = f"{API}/acquisition_log.jsonl"
if os.path.exists(p):
    for l in open(p):
        r = json.loads(l)
        if r.get("kind") == "taxi": status[r["requested"]] = "OK" if r["http_status"] == 200 else f"FAILED_{r['http_status']}"
cal, sch = [], []
for i in range(30):
    d = datetime.date(2026, 11, 1) + datetime.timedelta(days=i); ds = str(d)
    cls = "PUBLIC_HOLIDAY" if ds in HOL else ("WEEKEND" if d.weekday() >= 5 else "WEEKDAY")
    cal.append(dict(date=ds, local_weekday=d.strftime("%A"), day_class=cls, holiday_name=HOL.get(ds, ""),
                    primary_stratum={"WEEKDAY": "weekday", "WEEKEND": "weekend"}.get(cls, "excluded (holiday sensitivity)")))
    for h in HOURS:
        for m in range(0, 60, 5):
            loc = datetime.datetime(d.year, d.month, d.day, h, m, tzinfo=TZ); q = loc.strftime("%Y-%m-%dT%H:%M:%S")
            sch.append(dict(date=ds, local_weekday=d.strftime("%A"), holiday_flag=ds in HOL, day_class=cls, anchor_hour=f"{h:02d}:00",
                            requested_local=loc.isoformat(), api_date_time_param=q, requested_utc=loc.astimezone(datetime.timezone.utc).isoformat(),
                            planned_inclusion=("PRIMARY_" + cls) if cls != "PUBLIC_HOLIDAY" else "HOLIDAY_SENSITIVITY",
                            acquisition_status=status.get(q, "PLANNED")))
for name, rows in (("SG_GATE2_CALENDAR_CLASSIFICATION.csv", cal), ("SG_GATE2_SNAPSHOT_SCHEDULE.csv", sch)):
    with open(f"{ROOT}/sg_gate2/{name}", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(cal), "days", {c: sum(r["day_class"] == c for r in cal) for c in ("WEEKDAY", "WEEKEND", "PUBLIC_HOLIDAY")}, len(sch), "planned requests")
