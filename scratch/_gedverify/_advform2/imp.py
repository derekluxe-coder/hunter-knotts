import sys, io, warnings
src = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"

print("=== ged4py ===")
try:
    from ged4py.parser import GedcomReader
    n_obje=n_file=0
    with GedcomReader(src) as g:
        for rec in g.records0("SOUR"):
            for sub in rec.sub_records:
                if sub.tag=="OBJE":
                    n_obje+=1
                    for s2 in sub.sub_records:
                        if s2.tag=="FILE": n_file+=1
    print("  PARSED OK  SOUR/OBJE=%d  FILE=%d" % (n_obje,n_file))
except Exception as e:
    print("  FAILED:", type(e).__name__, e)

print("=== python-gedcom ===")
try:
    from gedcom.parser import Parser
    p=Parser(); p.parse_file(src, False)
    els=p.get_root_child_elements()
    print("  PARSED OK  top-level records =", len(els))
    # strict validation if available
    try:
        from gedcom.element.individual import IndividualElement
        ind=[e for e in els if isinstance(e,IndividualElement)]
        print("  INDI parsed =", len(ind))
    except Exception as e2: print("  (indi)",e2)
except Exception as e:
    print("  FAILED:", type(e).__name__, e)

print("=== gedcompy ===")
try:
    import gedcom as gc
    f=gc.parse(src)
    print("  PARSED OK  individuals =", len(list(f.individuals)))
except Exception as e:
    print("  FAILED:", type(e).__name__, e)
