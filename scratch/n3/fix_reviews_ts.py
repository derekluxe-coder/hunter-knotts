# -*- coding: utf-8 -*-
"""6 Sep 2026, 05:10 ET: check L (cutoff lock) refused the publish because reviews carry a DATE ('2026-09-06') and the cutoff a
DATETIME ('2026-09-06T00:29:32'); compared at datetime precision the shorter string sorts as older. The tool that wrote the
reviews (tools/review_ingest.py) records the exact ingest time in each transcript's header line; this puts that recorded time into
reviews.json for RV001 and RV002 (no new information - the tool's own timestamp) and changes review_ingest.py to write the full
timestamp from now on (one line). Reported as a tool change (rule 8)."""
import json, os, re
WS = r"C:\Users\derek\hunter-knotts"
REC = os.path.join(WS, "record")
p = os.path.join(REC, "reviews.json"); rv = json.load(open(p, encoding="utf-8"))
for r in rv:
    t = os.path.join(WS, r["transcript"])
    head = open(t, encoding="utf-8").readline()
    m = re.search(r"ingested (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)", head)
    assert m, head
    assert m.group(1)[:10] == r["date"], (m.group(1), r["date"])
    r["date"] = m.group(1); print(r["review_id"], "->", r["date"])
json.dump(rv, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
q = os.path.join(WS, "tools", "review_ingest.py"); s = open(q, encoding="utf-8").read()
old = '"date": dt.date.today().isoformat()'
new = '"date": dt.datetime.now().isoformat(timespec="seconds")'
assert old in s; s = s.replace(old, new); open(q, "w", encoding="utf-8").write(s); print("review_ingest.py: date now a full timestamp (check L compares at the cutoff's datetime precision)")
