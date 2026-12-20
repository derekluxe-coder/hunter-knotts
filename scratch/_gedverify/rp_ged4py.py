import warnings, traceback, sys
from collections import Counter
warnings.simplefilter("error")  # turn ged4py warnings into raised errors so none are silently swallowed
from ged4py.parser import GedcomReader

GED = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"

warnings.simplefilter("always")
caught = []
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    try:
        with GedcomReader(GED) as g:
            print("dialect:", g.dialect)
            print("header xref count:", len(g.xref0))
            c = Counter()
            names = 0
            for rec in g.records0():
                c[rec.tag] += 1
            print("records0 tags:", dict(c))
            n = 0
            for i in g.records0("INDI"):
                nm = i.name
                n += 1
                _ = i.sub_tag("BIRT")
                _ = i.sub_tag_value("SEX")
            print("INDI iterated w/ .name:", n)
            f = 0
            for fam in g.records0("FAM"):
                f += 1
                _ = fam.sub_tag("HUSB")
                _ = fam.sub_tag("WIFE")
            print("FAM iterated:", f)
            # date parsing of every DATE value
            from ged4py.date import DateValue
            bad = []
            import re
            for rec in g.records0():
                def walk(r, path):
                    if r.tag == "DATE":
                        try:
                            dv = DateValue.parse(r.value)
                            if dv is None or type(dv).__name__ == "DateValuePhrase":
                                bad.append((rec.xref_id, path, r.value, type(dv).__name__))
                        except Exception as e:
                            bad.append((rec.xref_id, path, r.value, "EXC:" + str(e)))
                    for s in (r.sub_records or []):
                        walk(s, path + "/" + r.tag)
                walk(rec, "")
            print("DATE values that ged4py could NOT parse as a real date (phrase fallback):", len(bad))
            for b in bad:
                print("   ", b)
    except Exception as e:
        print("ged4py RAISED:", type(e).__name__, e)
        traceback.print_exc()
    for ww in w:
        print("WARNING:", ww.category.__name__, ww.message)
