#!/usr/bin/env python3
"""For every parity-assigned person, look in their OWN events for a sex-marked
word and see whether it agrees with the arithmetic."""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
pj   = json.load(open(ROOT + r"\record\persons_joined.json", encoding="utf-8"))
rows = {r["id"]: r for r in json.load(open(ROOT + r"\scratch\_gedverify\sex_rows.json", encoding="utf-8"))}
P = {p["id"]: p for p in pj}

M = r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b|\bSon\b|\bHusband\b|\bmale\b"
F = r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b|\bDaughter\b|\bWife\b|\bfemale\b|\bnata\b"

agree = disagree = silent = 0
for pid, r in rows.items():
    if r["tier"] != "1-parity": continue
    evs = P[pid].get("events", [])
    votes = set()
    hits = []
    for e in evs:
        q = e.get("quote") or ""
        for m in re.finditer(M, q, re.I):
            votes.add("M"); hits.append((e["event_id"], "M", m.group(0), q[max(0, m.start()-50):m.end()+30]))
        for m in re.finditer(F, q, re.I):
            votes.add("F"); hits.append((e["event_id"], "F", m.group(0), q[max(0, m.start()-50):m.end()+30]))
    if not votes: silent += 1; continue
    if votes == {r["ged"]}: agree += 1
    else:
        disagree += 1
        print("  MIXED/CONTRARY %s %r  ged=%s  votes=%s" % (pid, r["name"], r["ged"], sorted(votes)))
        for h in hits[:4]:
            print("       %s [%s] %r  ...%s..." % (h[0], h[1], h[2], h[3].replace("\n", " ")))
print()
print("parity-assigned people: agree=%d  mixed/contrary=%d  no sex-marked word in own events=%d"
      % (agree, disagree, silent))
