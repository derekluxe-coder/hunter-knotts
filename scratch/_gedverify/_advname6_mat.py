# -*- coding: utf-8 -*-
import shutil,os,re
from collections import defaultdict
from ged4py.parser import GedcomReader
rows=[]
with GedcomReader("scratch/_gedverify/_n6/copy.ged") as g:
    for rec in g.records0("INDI"):
        nm=rec.sub_tag("NAME"); v=nm.value
        rows.append((rec.xref_id.strip("@"), v[0], v[1]))
idx=defaultdict(list)
for xr,gi,su in rows: idx[su].append((xr,gi))

print("=== MATERIALITY: the surname index an importer actually builds ===")
print("Bruenner family filed under 'Brunner'/'Bruenner':")
for s in sorted(idx):
    if "rünner" in s or "runner" in s.lower():
        print(f"  SURNAME {s!r}: {len(idx[s])} people")
print()
print("Bruenner-family members NOT filed under Bruenner (their true surname is in the GIVEN field):")
for xr,gi,su in rows:
    if "Brünner" in gi and "Brünner" not in su:
        print(f"  {xr}: filed under SURNAME={su!r}, true surname 'Brünner' buried in given={gi!r}")
print()
print("Hunter people NOT filed under 'Hunter':")
for xr,gi,su in rows:
    if "Hunter" in gi and su!="Hunter":
        print(f"  {xr}: filed under SURNAME={su!r}  given={gi!r}")
print()
print("Search for surname 'Walker' -> matches:", len(idx.get("Walker",[])),
      "| 'Walker)' is a SEPARATE index entry with", len(idx.get("Walker)",[])), "people")
for xr,gi in idx.get("Walker)",[]): print("   stranded:",xr,gi)
print()
print("Single-person surname buckets created by junk surnames (fragmentation):")
junk=[s for s in idx if s and (any(c.isdigit() for c in s) or re.search(r"[()\[\]?/]",s) or s[:1].islower())]
print("  ", len(junk), "junk surname buckets:", sorted(junk))
