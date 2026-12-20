import collections
from ged4py.parser import GedcomReader
from ged4py.date import DateValue
path = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
cls = collections.Counter(); bad = []
with GedcomReader(path) as r:
    for rec in r.records0():
        for sub in rec.sub_records:
            for s2 in sub.sub_records:
                if s2.tag == "DATE":
                    dv = DateValue.parse(s2.value)
                    cls[type(dv).__name__] += 1
                    if type(dv).__name__ == "DateValuePhrase":
                        bad.append((rec.xref_id, sub.tag, s2.value, str(dv)))
print("classes:", dict(cls), "total:", sum(cls.values()))
print("phrases:", bad)
