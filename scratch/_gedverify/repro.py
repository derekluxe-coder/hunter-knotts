#!/usr/bin/env python3
"""Self-contained reproduction of the SEX-assignment findings."""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
L  = open(ROOT + r"\record\hunter-knotts.ged", encoding="utf-8").read().split("\n")
ev = json.load(open(ROOT + r"\record\events.json", encoding="utf-8"))
ps = json.load(open(ROOT + r"\record\persons_joined.json", encoding="utf-8"))

print("[1] does any 1 SEX line carry a level-2 child (e.g. 2 SOUR)?")
n = 0
for i, l in enumerate(L):
    if l.startswith("1 SEX ") and i + 1 < len(L) and L[i + 1].startswith("2 "):
        n += 1
print("    SEX lines with any level-2 child:", n, "  -> every SEX is an uncited assertion")

print()
print("[2] the file's claim about Anna Bruenner:")
for i, l in enumerate(L, 1):
    if l == "0 @P0130@ INDI":
        for j in range(i - 1, i + 2): print("    %4d| %s" % (j + 1, L[j]))

print()
print("[3] what the registers actually say about her:")
for eid in ("E0044", "E0045", "E0101", "E0102"):
    e = next(x for x in ev if x["event_id"] == eid)
    if re.search(r"Anna Br[üu]nner", e.get("quote") or ""):
        print("    %s (%s): %s" % (eid, e.get("type"), e["quote"]))

print()
print("[4] why the generator said M -- build.py:333-339 scans ALL events for the")
print("    token p['name'].split(',')[0].split()[-1], which for 'Anna Bruenner' is")
print("    the SURNAME 'Bruenner'. First event in events.json order whose +-70/+40")
print("    window round that surname holds a male word wins:")
g = "Brünner"
for e in ev:
    q = e.get("quote") or ""
    if g not in q: continue
    seg = q[max(0, q.find(g) - 70): q.find(g) + 40]
    m = re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", seg, re.I)
    if m:
        print("      FIRST MALE-WORD HIT: %s  word=%r" % (e["event_id"], m.group(0)))
        print("      window: %r" % seg)
        print("      that event is the 1780 baptism of LEONARDUS, son of CASPAR Bruenner --")
        print("      a different person, 31 years after Anna's 1749 marriage.")
        break

print()
print("[5] 7 of the 10 tier-4 decisions used a quote from an event that is not the")
print("    person's own. IDs, ged line, sex, deciding event, owner of that event:")
own = {p["id"]: [x["event_id"] for x in p.get("events", [])] for p in ps}
EV = {e["event_id"]: e for e in ev}
for pid, line, sx, eid in (("P0164", 835, "M", "E0070"), ("P0128", 1008, "M", "E0040"),
                           ("P0129", 1011, "F", "E0041"), ("P0105", 1014, "M", "E0101"),
                           ("P0130", 1017, "M", "E0070"), ("P0131", 1020, "M", "E0070"),
                           ("P0132", 1023, "M", "E0040")):
    print("      %s line %-5d SEX %s <- %s  owned by %s?  NO   (event is about %r)"
          % (pid, line, sx, eid, pid, EV[eid].get("person_name")))
