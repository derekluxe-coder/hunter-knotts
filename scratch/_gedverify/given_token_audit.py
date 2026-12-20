#!/usr/bin/env python3
"""Is build.py's _given actually the given name, or the surname?"""
import json, re, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
persons = json.load(open(ROOT + r"\record\persons_joined.json", encoding="utf-8"))
rows = json.load(open(ROOT + r"\scratch\_gedverify\sex_rows.json", encoding="utf-8"))
byid = {r["id"]: r for r in rows}

def ged_name(n):
    t = (n or "").split()
    return f"{' '.join(t[:-1])} /{t[-1]}/" if len(t) > 1 else f"/{n}/"

surname_tok = 0; given_tok = 0; single = 0
examples = []
for p in persons:
    n = p["name"]
    if not n: continue
    _given = n.split(",")[0].split()[-1]
    toks = n.split(",")[0].split()
    if len(toks) == 1:
        single += 1; cls = "SINGLE-TOKEN"
    elif _given == toks[-1] and len(toks) > 1:
        # GEDCOM surname per ged_name() is the last token of the WHOLE name
        cls = "SURNAME" if _given == n.split()[-1] or "," in n else "SURNAME"
        surname_tok += 1
    examples.append((p["id"], n, _given, ged_name(n), cls))

print("persons with >1 token before any comma -> _given == LAST token (the surname): %d" % surname_tok)
print("persons with exactly 1 token before comma (_given == the only token): %d" % single)
print()
print("First 25 name -> _given pairs:")
for e in examples[:25]:
    print("   %-6s %-45r -> _given=%-18r  GED NAME %r" % (e[0], e[1], e[2], e[3]))
print()
# How many of the 17 tier-4-eligible (tier 'none' + tier '4-register') used a surname token
elig = [r for r in rows if r["tier"] in ("4-register", "none")]
print("Individuals that REACHED tier 4 (fired or abstained): %d" % len(elig))
sur = [r for r in elig if r.get("given_token") and r["name"].split(",")[0].split()[-1] == r.get("given_token")
       and len(r["name"].split(",")[0].split()) > 1]
print("  ...of which _given was the SURNAME (multi-token name): %d" % len(sur))
print("  ...of which _given was a true given name (single-token name): %d"
      % len([r for r in elig if len(r["name"].split(",")[0].split()) == 1]))
print()
for r in elig:
    toks = r["name"].split(",")[0].split()
    kind = "SURNAME" if len(toks) > 1 else "given(single-token)"
    print("   %-6s tier=%-12s _given=%-16r [%s]  name=%r" % (r["id"], r["tier"], r.get("given_token"), kind, r["name"]))
