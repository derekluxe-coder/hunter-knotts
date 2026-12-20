import sys, io
P='record/hunter-knotts.ged'
print('--- ged4py ---')
try:
    from ged4py import GedcomReader
    n=0; obje=0
    with GedcomReader(P) as r:
        for rec in r.records0():
            n+=1
            for s in (rec.sub_records or []):
                if s.tag=='OBJE': obje+=1
    print('  parsed OK, level0 records:',n,'OBJE subs seen:',obje)
except Exception as e:
    print('  FAILED:',type(e).__name__,e)

print('--- python-gedcom ---')
try:
    from gedcom.parser import Parser
    p=Parser(); p.parse_file(P, False)
    els=p.get_root_child_elements()
    print('  parsed OK, level0 elements:',len(els))
    try:
        p2=Parser(); p2.parse_file(P, True)   # strict=True
        print('  STRICT parse OK')
    except Exception as e:
        print('  STRICT parse FAILED:',type(e).__name__,e)
except Exception as e:
    print('  FAILED:',type(e).__name__,e)

print('--- gedcompy ---')
try:
    import gedcom as gc
    f=gc.parse(P)
    print('  parsed OK, individuals:',len(list(f.individuals)))
except Exception as e:
    print('  FAILED:',type(e).__name__,e)
