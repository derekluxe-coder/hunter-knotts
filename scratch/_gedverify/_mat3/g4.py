import collections
from ged4py.parser import GedcomReader
path = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
cnt = collections.Counter(); bad = []
with GedcomReader(path) as r:
    for rec in r.records0("INDI"):
        for ev in rec.sub_tags("BIRT","DEAT","BURI"):
            d = ev.sub_tag("DATE")
            if d is None: continue
            dv = d.value
            cnt[type(dv).__name__] += 1
            if type(dv).__name__ == "DateValuePhrase":
                bad.append((rec.xref_id, str(dv), dv.key()))
print("classes:", dict(cnt))
for b in bad: print("PHRASE:", b)
# contrast: what a correct BEF 1776 would give
from ged4py.date import DateValue
for s in ("/1776","BEF 1776","1776"):
    v = DateValue.parse(s)
    print(repr(s), "->", type(v).__name__, "str:", str(v), "key:", v.key())
