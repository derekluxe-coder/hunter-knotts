#!/usr/bin/env python3
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
ev = json.load(open(ROOT + r"\record\events.json", encoding="utf-8"))

print("### does '[James]in\\b' (P0193 'Elizabeth [James]') mis-match real words? ###")
for w in ("rain", "Spain", "cousin", "basin", "resin", "certain"):
    print("   %-10s -> %s" % (w, re.search(r"[James]in\b", w)))

print()
print("### does it mis-match inside the project's OWN event quotes? ###")
hits = []
for e in ev:
    q = e.get("quote") or ""
    for m in re.finditer(r"[James]in\b", q):
        hits.append((e["event_id"], m.group(0), q[max(0, m.start() - 40):m.end() + 20]))
print("   quotes matched by the bogus class pattern:", len(hits))
for h in hits[:8]:
    print("     %s  matched %r  in ...%s..." % (h[0], h[1], h[2].replace("\n", " ")))

print()
print("### and the correct literal pattern for that person, for comparison ###")
lit = re.escape("[James]") + r"in\b"
print("   escaped pattern %r matches in quotes:" % lit,
      sum(1 for e in ev if re.search(lit, e.get("quote") or "")))

print()
print("### 'Sr.in\\b' (P0010) — the '.' is a wildcard ###")
for w in ("Srain", "Srbin", "Sr in"):
    print("   %-8s -> %s" % (repr(w), re.search(r"Sr.in\b", w)))
