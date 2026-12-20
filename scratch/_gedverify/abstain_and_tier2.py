#!/usr/bin/env python3
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
persons = json.load(open(ROOT + r"\record\persons_joined.json", encoding="utf-8"))
events  = json.load(open(ROOT + r"\record\events.json", encoding="utf-8"))
rows    = json.load(open(ROOT + r"\scratch\_gedverify\sex_rows.json", encoding="utf-8"))
P = {p["id"]: p for p in persons}

print("### 17 abstentions: did tier 4 actually RUN and find nothing? ###")
for r in rows:
    if r["tier"] != "none": continue
    g = r["given_token"]
    hits = [e["event_id"] for e in events if g and g in (e.get("quote") or "")]
    wordhit = []
    for e in events:
        q = e.get("quote") or ""
        if not g or g not in q: continue
        seg = q[max(0, q.find(g) - 70): q.find(g) + 40]
        if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b|\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", seg, re.I) \
           or re.search(re.escape(g) + r"in\b", q):
            wordhit.append(e["event_id"])
    print("  %-6s _given=%-14r quotes containing it: %-3d  register-word hits: %s   %r"
          % (r["id"], g, len(hits), wordhit or "none", r["name"]))

print()
print("### tier 2: is parents[0] ALWAYS the father? every 2-parent parentage event ###")
n = 0
for e in events:
    if e.get("type") != "parentage": continue
    pr = e.get("parents") or []
    if len(pr) != 2: continue
    n += 1
    print("  %s  [0]=%-52r [1]=%r" % (e["event_id"], pr[0], pr[1]))
print("  total 2-parent parentage events:", n)

print()
print("### which persons does tier 2 actually reach (name == parents[i] exactly)? ###")
names = {p["name"]: p["id"] for p in persons}
for e in events:
    if e.get("type") != "parentage": continue
    pr = e.get("parents") or []
    if len(pr) != 2: continue
    for i, nm in enumerate(pr):
        if nm in names:
            print("   %s parents[%d]=%r -> %s  assigned %s" % (e["event_id"], i, nm, names[nm], "M" if i == 0 else "F"))
