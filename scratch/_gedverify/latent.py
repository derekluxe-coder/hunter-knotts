#!/usr/bin/env python3
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
rows = {r["id"]: r for r in json.load(open(
    r"C:\users\derek\hunter-knotts\scratch\_gedverify\sex_rows.json", encoding="utf-8"))}
print("which tier actually settled the 7 metachar names (i.e. how close tier 4 came):")
for pid in ("P0010", "P0044", "P0045", "P0175", "P0176", "P0193", "P0196"):
    r = rows[pid]
    print("   %-6s %-32r tier=%-12s SEX=%-4s ahn=%s" % (pid, r["name"], r["tier"], r["ged"], r["ahn"]))
