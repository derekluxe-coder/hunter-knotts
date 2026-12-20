import collections, sys
from ged4py.parser import GedcomReader
from ged4py.date import DateValue
path = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
cnt = collections.Counter(); bad=[]
with GedcomReader(path) as g:
    for rec in g.records0():
        xref = rec.xref_id
        def walk(n):
            if n.tag == "DATE" and n.value:
                dv = DateValue.parse(n.value)
                cnt[type(dv).__name__] += 1
                if type(dv).__name__ == "DateValuePhrase":
                    bad.append((xref, n.value, str(dv)))
            for s in (n.sub_tags_all() if hasattr(n,'sub_tags_all') else []):
                walk(s)
        walk(rec)
print("DATE value classes:", dict(cnt))
print("unparseable (DateValuePhrase):", len(bad), bad)
