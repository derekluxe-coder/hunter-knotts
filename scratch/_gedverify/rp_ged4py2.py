import warnings, traceback
from collections import Counter
from ged4py.parser import GedcomReader

GED = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"

with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    with GedcomReader(GED) as g:
        print("dialect:", g.dialect)
        kinds = Counter()
        phrase = []
        allvals = []
        for rec in g.records0():
            def walk(r):
                if r.tag == "DATE":
                    dv = r.value
                    kinds[type(dv).__name__] += 1
                    allvals.append((rec.xref_id, type(dv).__name__, str(dv)))
                    if type(dv).__name__ == "DateValuePhrase":
                        phrase.append((rec.xref_id, str(dv)))
                for s in (r.sub_records or []):
                    walk(s)
            walk(rec)
        print("DATE value classes:", dict(kinds))
        print("unparseable (DateValuePhrase):", len(phrase), phrase)
        # show the non-simple ones verbatim
        for x in allvals:
            if x[1] not in ("DateValueSimple",):
                print("   NONSIMPLE", x)
    print("ged4py warnings emitted:", len(w))
    for ww in w:
        print("  WARNING:", ww.category.__name__, ww.message)
