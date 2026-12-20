#!/usr/bin/env python3
import json, re, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
L = open(ROOT + r"\record\hunter-knotts.ged", encoding="utf-8").read().split("\n")
persons = json.load(open(ROOT + r"\record\persons_joined.json", encoding="utf-8"))
events  = json.load(open(ROOT + r"\record\events.json", encoding="utf-8"))
P = {p["id"]: p for p in persons}

print("### SPEC HYGIENE of the SEX lines themselves ###")
blocks, cur = {}, None
for i, l in enumerate(L, 1):
    m = re.fullmatch(r"0 @(P\d{4})@ INDI", l)
    if m: cur = m.group(1); blocks[cur] = []
    elif l.startswith("0 "): cur = None
    elif cur: blocks[cur].append((i, l))
vals = collections.Counter()
multi, misplaced, level = [], [], []
for pid, b in blocks.items():
    sx = [(i, l) for i, l in b if l.startswith("1 SEX")]
    if len(sx) > 1: multi.append(pid)
    for i, l in sx:
        vals[l[6:]] += 1
        if not re.fullmatch(r"1 SEX [MFU]", l): level.append((pid, i, l))
        idx = b.index((i, l))
        if idx == 0 or not b[idx - 1][1].startswith("1 NAME"): misplaced.append((pid, i, l))
print("  distinct SEX values:", dict(vals))
print("  INDI with >1 SEX line:", multi or "none")
print("  SEX lines not matching '1 SEX [MFU]':", level or "none")
print("  SEX lines not immediately after 1 NAME:", misplaced or "none")
print("  total SEX lines:", sum(vals.values()))

print()
print("### tier-3 ('nee') six: does a document quote independently say female? ###")
for pid in ("P0143", "P0144", "P0157", "P0163", "P0175", "P0176"):
    p = P[pid]
    print("  %-6s %r" % (pid, p["name"]))
    for e in p.get("events", []):
        q = (e.get("quote") or "")[:220]
        print("      %s (%s) %r" % (e["event_id"], e.get("type"), q))
    if not p.get("events"): print("      NO EVENTS AT ALL")

print()
print("### tier-2 seven: the Latin that backs each ###")
for pid, eid in (("P0139", "E0077"), ("P0140", "E0077"), ("P0141", "E0079"),
                 ("P0142", "E0079"), ("P0145", "E0043"), ("P0155", "E0102"), ("P0156", "E0102")):
    e = next(x for x in events if x["event_id"] == eid)
    print("  %-6s %-46r <- %s %r" % (pid, P[pid]["name"], eid, e["quote"][:200]))
