#!/usr/bin/env python3
import json, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
ev = json.load(open(ROOT + r"\record\events.json", encoding="utf-8"))
e = next(x for x in ev if x["event_id"] == "E0079")
print("E0079 quote:", repr(e.get("quote")))
print()
ps = json.load(open(ROOT + r"\record\persons_joined.json", encoding="utf-8"))
rows = json.load(open(ROOT + r"\scratch\_gedverify\sex_rows.json", encoding="utf-8"))
byid = {r["id"]: r for r in rows}
c = collections.Counter(p["name"] for p in ps)
print("DUPLICATE NAMES among the 167 INDI:")
for n, k in c.items():
    if k != 1:
        for p in ps:
            if p["name"] == n:
                r = byid[p["id"]]
                print("   %-6s %-52r SEX=%-5s tier=%-12s gedline=%s"
                      % (p["id"], n, r["ged"], r["tier"], r["gedline"]))
        print()
