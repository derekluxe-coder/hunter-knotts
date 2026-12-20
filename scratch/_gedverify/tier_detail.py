#!/usr/bin/env python3
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
rows = json.load(open(ROOT + r"\scratch\_gedverify\sex_rows.json", encoding="utf-8"))
which = sys.argv[1]
for r in rows:
    if r["tier"] != which: continue
    print("=" * 100)
    print("%s  ged line %s  SEX %s   name=%r  ahn=%s" % (r["id"], r["gedline"], r["ged"], r["name"], r["ahn"]))
    print("  tier:", r["tier"], "|", r["why"])
    if r.get("given_token") is not None: print("  _given token used: %r" % r["given_token"])
    if r.get("seg"): print("  WINDOW: ...%s..." % r["seg"].replace("\n", " "))
