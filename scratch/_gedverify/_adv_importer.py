import sys, warnings, traceback
G = r"C:\users\derek\hunter-knotts\scratch\_gedverify\_audited_59bd9eb.ged"
warnings.simplefilter("error")   # make any parser warning a hard failure
print("=== ged4py ===")
try:
    from ged4py import GedcomReader
    with GedcomReader(G) as r:
        n_i=len(list(r.records0("INDI"))); n_s=len(list(r.records0("SOUR")))
        n_f=len(list(r.records0("FAM")))
    print("  OK  INDI=%d FAM=%d SOUR=%d  -> no exception, no warning"%(n_i,n_f,n_s))
except Exception as e:
    print("  FAIL", type(e).__name__, e); traceback.print_exc()
print("=== python-gedcom ===")
try:
    from gedcom.parser import Parser
    p=Parser(); p.parse_file(G, False)
    root=p.get_root_child_elements()
    from gedcom.element.individual import IndividualElement
    ind=[e for e in root if isinstance(e,IndividualElement)]
    sour=[e for e in root if e.get_tag()=="SOUR"]
    print("  OK  INDI=%d SOUR=%d"%(len(ind),len(sour)))
    # strict tag/value validation
    try:
        p.parse_file(G, True)   # strict=True
        print("  OK  strict parse passed")
    except Exception as e2:
        print("  strict parse FAIL:", type(e2).__name__, e2)
except Exception as e:
    print("  FAIL", type(e).__name__, e); traceback.print_exc()
print("=== gedcompy ===")
try:
    import gedcom as gc
    f=gc.parse(G)
    print("  OK  INDI=%d FAM=%d"%(len(list(f.individuals)),len(list(f.families))))
except Exception as e:
    print("  FAIL", type(e).__name__, e)
