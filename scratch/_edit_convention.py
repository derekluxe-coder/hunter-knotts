#!/usr/bin/env python3
"""Which convention does record/persons.json use for the 'id' key on ahn-bearing people?
Decides whether the fix should SET id to the canonical P-number or REMOVE it. READ-ONLY."""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ps = json.load(open(os.path.join(ROOT, "record/persons.json"), encoding="utf-8"))
im = json.load(open(os.path.join(ROOT, "record/idmap.json"), encoding="utf-8"))
ba = im["by_ahn"]

withahn = [p for p in ps if p.get("ahn")]
has_id = [p for p in withahn if "id" in p]
no_id = [p for p in withahn if "id" not in p]
print(f"ahn-bearing entries: {len(withahn)}   with an 'id' key: {len(has_id)}   without: {len(no_id)}")

pstyle = [p for p in has_id if str(p["id"]).startswith("P")]
istyle = [p for p in has_id if not str(p["id"]).startswith("P")]
print(f"   of those with id: P-style {len(pstyle)}, legacy I-style {len(istyle)}")

print()
print("P-style ids on ahn-bearing people vs idmap.by_ahn:")
for p in pstyle:
    a = str(p["ahn"][0])
    canon = ba.get(a)
    flag = "MATCH" if canon == p["id"] else f"*** MISMATCH (by_ahn={canon}) ***"
    print(f"   ahn {a:>4}  id={p['id']}  {p['name']!r}  {flag}")

print()
print("Sample of ahn-bearing entries with NO id key (the majority convention):")
for p in no_id[:6]:
    print(f"   ahn {p['ahn'][0]:>4}  {p['name']!r}  -> build mints {ba.get(str(p['ahn'][0]))}")

print()
print("Do Caspar/Anna's NEIGHBOURS in the same family carry an id key?")
for p in withahn:
    if p["ahn"][0] in (165, 330, 331, 662, 663):
        print(f"   ahn {p['ahn'][0]:>4}  id={p.get('id', '<none>')!r}  {p['name']!r}")

print()
print("What did they look like BEFORE commit 5d738831?")
import subprocess
raw = subprocess.run(["git", "show", "5d738831^:record/persons.json"],
                     cwd=ROOT, capture_output=True)
before = json.loads(raw.stdout.decode("utf-8"))
for p in before:
    if p.get("ahn") and p["ahn"][0] in (165, 330, 331):
        print(f"   ahn {p['ahn'][0]:>4}  id={p.get('id', '<none>')!r}  father={p.get('father_id')!r} mother={p.get('mother_id')!r}  {p['name']!r}")
