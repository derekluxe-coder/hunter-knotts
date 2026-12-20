import collections
from ged4py.parser import GedcomReader
path = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
cls = collections.Counter(); bad = []
with GedcomReader(path) as r:
    for rec in r.records0():
        for sub in rec.sub_records:
            for s2 in sub.sub_records:
                if s2.tag == "DATE":
                    dv = s2.value
                    n = type(dv).__name__
                    cls[n] += 1
                    if n == "DateValuePhrase":
                        bad.append((rec.xref_id, sub.tag, str(dv), repr(getattr(dv,'phrase',None))))
print("classes:", dict(cls), "total:", sum(cls.values()))
for b in bad: print("PHRASE:", b)
