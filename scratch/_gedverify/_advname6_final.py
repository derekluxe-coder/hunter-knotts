# -*- coding: utf-8 -*-
import re, shutil, os
os.makedirs("scratch/_gedverify/_n6", exist_ok=True)
shutil.copy("record/hunter-knotts.ged","scratch/_gedverify/_n6/copy.ged")
from ged4py.parser import GedcomReader
rows=[]
with GedcomReader("scratch/_gedverify/_n6/copy.ged") as g:
    for rec in g.records0("INDI"):
        nm=rec.sub_tag("NAME"); v=nm.value
        rows.append((rec.xref_id.strip("@"), v[0], v[1]))
print("INDI parsed by ged4py:", len(rows))
print("\nSURNAMEs a real parser extracts that are not surnames:")
bad=[r for r in rows if r[2] is None or r[2]!=str(r[2]).strip()
     or any(c.isdigit() for c in str(r[2])) or re.search(r"[()\[\]?/]",str(r[2]))
     or str(r[2])[:1].islower()]
for xr,gi,su in bad: print(f"  {xr}  SURNAME={su!r}  given={gi!r}")
print("count:", len(bad))
print("\nPLUS place/occupation surnames that look plausible but are not surnames:")
for xr,gi,su in rows:
    if su=="Humprechtshausen": print(f"  {xr}  SURNAME={su!r} (a Bavarian village)  given={gi!r}")
print("\nBruenner family split across the surname index:")
print("  under 'Brünner':", sum(1 for _,_,s in rows if s=="Brünner"))
for xr,gi,su in rows:
    if "Brünner" in gi and "Brünner" not in su: print(f"  {xr} filed under {su!r}")
