#!/usr/bin/env python3
"""Orchestrator's own spot-check of the decision brief's load-bearing claims. READ-ONLY."""
import json, re, subprocess, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

im = json.load(open("record/idmap.json", encoding="utf-8"))
ba = im["by_ahn"]
print("=== 1. THE IMMINENT ONE: next vs highest id already issued ===")
issued = sorted({int(v[1:]) for v in list(ba.values()) + list(im["by_label"].values())})
print("   idmap next          :", im["next"])
print("   highest id issued   : P%04d" % issued[-1])
print("   ids next will re-issue before it exceeds the max:",
      ["P%04d" % n for n in range(im["next"], issued[-1] + 1) if n in issued])
for a in ("98", "99", "120", "121", "122", "330", "331"):
    pid = ba.get(a)
    nm = None
    for p in json.load(open("record/persons.json", encoding="utf-8")):
        if p.get("ahn") and str(p["ahn"][0]) == a:
            nm = p.get("name")
    print(f"   by_ahn[{a:>3}] = {pid}  -> {nm}")

print()
print("=== 2. the mint code that will do it ===")
src = open("build.py", encoding="utf-8").read().splitlines()
for i, l in enumerate(src, 1):
    if "idmap['next']" in l or 'idmap["next"]' in l:
        print(f"   build.py:{i}: {l.strip()}")

print()
print("=== 3. the tier legend, from the DEPLOYED page ===")
h = open("deploy/main/index.html", encoding="utf-8", errors="replace").read()
m = re.search(r"var TT=\{.*?\};", h, re.S)
print("   ", (m.group(0)[:300] if m else "NOT FOUND"))

print()
print("=== 4. what actually grades ahn 331 ===")
ev = json.load(open("record/events.json", encoding="utf-8"))
for e in ev:
    if e.get("person_ahn") == 331 or (e.get("id") in ("E0096", "E0098", "E0070", "E0065", "E0069")):
        print(f"   {e.get('id')}  ahn={e.get('person_ahn')}  type={e.get('type')}  conf={e.get('confidence')}  parents={e.get('parents')}")

print()
print("=== 5. Dorothea's parent ids as the RECORD holds them ===")
ps = json.load(open("record/persons.json", encoding="utf-8"))
for p in ps:
    if p.get("ahn") and p["ahn"][0] == 165:
        print("   ", p.get("id"), p.get("name"), "father_id=", p.get("father_id"), "mother_id=", p.get("mother_id"))
        print("    -> father_id resolves via by_ahn to:",
              [q.get("name") for q in ps if q.get("ahn") and ba.get(str(q["ahn"][0])) == p.get("father_id")])
        print("    -> mother_id resolves via by_ahn to:",
              [q.get("name") for q in ps if q.get("ahn") and ba.get(str(q["ahn"][0])) == p.get("mother_id")])

print()
print("=== 6. the GEDCOM already published with those ids ===")
g = open("record/hunter-knotts.ged", encoding="utf-8", errors="replace").read().splitlines()
for i, l in enumerate(g):
    if "@P0195@" in l or "@P0196@" in l:
        print(f"   ged:{i+1}: {l.strip()}  | next: {g[i+1].strip() if i+1 < len(g) else ''}")

print()
print("=== 7. does any guard check this? ===")
for f in ("integrity.py", "build.py", "publish.py"):
    t = open(f, encoding="utf-8").read()
    hits = [k for k in ("by_label", "father_id", "collision", "duplicate id") if k in t]
    print(f"   {f:14} mentions: {hits or 'none of by_label/father_id/collision'}")
