#!/usr/bin/env python3
"""Materiality test: for each of the 10 tier-4 SEX lines, is the EMITTED value
right or wrong against the record? And is _given ever a given name?"""
import json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
R = r"C:\users\derek\hunter-knotts\record"
persons = json.load(open(R + r"\persons_joined.json", encoding="utf-8"))
events  = json.load(open(R + r"\events.json", encoding="utf-8"))
tiers   = json.load(open(r"C:\users\derek\hunter-knotts\scratch\_gedverify\tiers.json", encoding="utf-8"))
P = {p["id"]: p for p in persons}

print("== A. is _given ever an actual GIVEN name? ==")
single = [p["name"] for p in persons if len(p["name"].split(",")[0].split()) == 1]
print("persons whose pre-comma name is a single token:", len(single), single[:5])
mismatch_surn = []
for p in persons:
    n = p["name"]
    g = n.split(",")[0].split()[-1]
    surn_emitted = n.split()[-1] if len(n.split()) > 1 else n   # what ged_name() slashes
    if g != surn_emitted:
        mismatch_surn.append((p["id"], n, g, surn_emitted))
print("persons where _given != the token ged_name() wraps in //:", len(mismatch_surn))
for m in mismatch_surn[:6]: print("   ", m)

print("\n== B. event ordering: which event wins for _given='Brünner' / 'Klöffel' ==")
order = [e["event_id"] for e in events]
for tok in ("Br\u00fcnner", "Kl\u00f6ffel", "Werb"):
    hits = [e["event_id"] for e in events if tok in (e.get("quote") or "")]
    print(f"  events whose quote contains {tok!r}: {hits}  -> first wins: {hits[0] if hits else None}")
print("  index(E0070) =", order.index("E0070"), " index(E0077) =", order.index("E0077"),
      " index(E0101) =", order.index("E0101"))

print("\n== C. the 10 emitted tier-4 SEX values, with the deciding window ==")
for t in tiers:
    if t["tier"] != "4-latin": continue
    print(f"\n  {t['id']} {t['name']!r} -> SEX {t['sex']}  via {t['event']}")
    print(f"     window: {t['seg']!r}")

print("\n== D. does the record independently state the sex of each? ==")
for t in tiers:
    if t["tier"] != "4-latin": continue
    nm = t["name"].split(",")[0]
    ind = []
    for e in events:
        q = e.get("quote") or ""
        for pat in (nm, nm.split()[0] + " " + nm.split()[-1]):
            if pat in q:
                ind.append((e["event_id"], q[max(0, q.find(pat) - 60): q.find(pat) + 60]))
                break
    print(f"\n  {t['id']} {t['name']} (emitted {t['sex']}):")
    for eid, w in ind[:3]:
        print(f"     {eid}: ...{w}...")

print("\n== E. FAM roles: is any tier-4 person placed in a role that contradicts SEX? ==")
ged = open(r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged", encoding="utf-8").read().split("\n")
cur = None; roles = {}
for i, ln in enumerate(ged, 1):
    if ln.startswith("0 @F"): cur = ln.split("@")[1]
    elif ln.startswith("0 "): cur = None
    elif cur and (ln.startswith("1 HUSB") or ln.startswith("1 WIFE")):
        roles.setdefault(ln.split("@")[1], []).append((cur, ln.split()[1], i))
sexmap = {}
cur = None
for i, ln in enumerate(ged, 1):
    if ln.startswith("0 @P"): cur = ln.split("@")[1]
    elif ln.startswith("1 SEX") and cur: sexmap[cur] = (ln.split()[2], i)
bad = 0
for pid, (sx, ln) in sexmap.items():
    for fid, role, rl in roles.get(pid, []):
        if (role == "HUSB" and sx == "F") or (role == "WIFE" and sx == "M"):
            print(f"  CONTRADICTION {pid} SEX {sx} (line {ln}) is {role} in {fid} (line {rl})"); bad += 1
print("  role/SEX contradictions across the WHOLE file:", bad)
for t in tiers:
    if t["tier"] == "4-latin":
        print(f"  {t['id']} FAM roles: {roles.get(t['id'], 'none')}")
