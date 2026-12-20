# -*- coding: utf-8 -*-
import shutil, os, re
os.makedirs("scratch/_gedverify/_n6", exist_ok=True)
shutil.copy("record/hunter-knotts.ged","scratch/_gedverify/_n6/copy.ged")
from ged4py.parser import GedcomReader
targets=["P0155","P0156","P0127","P0175","P0176","P0044","P0194","P0193","P0096","P0115","P0140","P0170"]
rows=[]
with GedcomReader("scratch/_gedverify/_n6/copy.ged") as g:
    for rec in g.records0("INDI"):
        xr=rec.xref_id.strip("@")
        nm=rec.sub_tag("NAME")
        rows.append((xr, nm.value, getattr(rec,"name",None)))
d=dict((r[0],r) for r in rows)
print("--- ged4py NameRec.value == (given, surname, suffix) ---")
for t in targets:
    xr,v,nmobj=d[t]
    print(f"{xr}: value={v!r}")
    try: print(f"      format('surname')={nmobj.format()!r}  surname={nmobj.surname!r}  given={nmobj.given!r}")
    except Exception as e: print("      ",e)
print()
print("total INDI parsed:", len(rows))
print()
print("--- surname index entries a real importer would create that are NOT surnames ---")
n=0
for xr,v,nmobj in rows:
    s = v[1] if isinstance(v,tuple) and len(v)>1 else None
    if s is None or s!=str(s).strip() or any(ch.isdigit() for ch in str(s)) or re.search(r"[()\[\]?/,]",str(s)) or str(s)[:1].islower():
        n+=1; print(f"  {xr}: SURNAME={s!r}   given={v[0]!r}")
print("count:",n)
