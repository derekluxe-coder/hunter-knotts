# -*- coding: utf-8 -*-
import io,json,re
lines=io.open("record/hunter-knotts.ged",encoding="utf-8-sig").read().split("\n")
persons=json.load(io.open("record/persons.json",encoding="utf-8"))
P={p.get("id"):p for p in persons}
def ged_name(n):           # verbatim copy of build.py 260-262
    t=(n or "").split()
    return f"{' '.join(t[:-1])} /{t[-1]}/" if len(t)>1 else f"/{n}/"
# does the emitter round-trip every persons.json name?
bad=0
for p in persons:
    nm=p.get("name") or ""
    out=ged_name(nm)
    if out.replace("/","")!=nm and out.replace("/","").strip()!=nm:
        bad+=1; print("ROUNDTRIP-LOSS",p.get("id"),repr(nm),"->",repr(out))
print("roundtrip losses:",bad,"of",len(persons))
# the finding's 16
want=[384,388,814,817,823,834,864,868,949,953,961,1005,1036,1038,1040,1042]
print("\nthe 16 lines the finding names, as they actually read:")
for n in want: print("  %d: %s"%(n,lines[n-1]))
