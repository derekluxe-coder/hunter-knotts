import sys
from ged4py.parser import GedcomReader
path=r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
n=0; sexes={}
with GedcomReader(path) as r:
    for rec in r.records0("INDI"):
        n+=1
        s=rec.sub_tag_value("SEX")
        sexes[s]=sexes.get(s,0)+1
        if rec.xref_id in ("@P0001@","@P0002@","@P0003@","@P0005@"):
            print(" parsed",rec.xref_id,"SEX=",repr(s),"NAME=",rec.name.format() if rec.name else None)
print("INDI parsed:",n," SEX distribution:",sexes)
