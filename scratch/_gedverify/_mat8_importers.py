# -*- coding: utf-8 -*-
import sys, io, traceback
G = 'scratch/_gedverify/_audited_59bd9eb.ged'

print("=== ged4py 0.4.4 ===")
try:
    from ged4py.parser import GedcomReader
    n_obje=0; n_file=0
    with GedcomReader(G) as r:
        for rec in r.records0():
            for sub in rec.sub_records:
                if sub.tag=='OBJE':
                    n_obje+=1
                    for s2 in sub.sub_records:
                        if s2.tag=='FILE': n_file+=1
    print("  parsed OK. OBJE=%d FILE=%d  errors=0" % (n_obje,n_file))
except Exception as e:
    print("  EXCEPTION:", type(e).__name__, e)

print("=== python-gedcom 1.1.0 ===")
try:
    from gedcom.parser import Parser
    p = Parser(); p.parse_file(G, False)
    els = p.get_root_child_elements()
    print("  parsed OK. root children=%d" % len(els))
    # its own spec validator, if any
    try:
        p.parse_file(G, True)   # strict=True
        print("  strict parse (strict=True): OK, no exception")
    except Exception as e:
        print("  strict parse RAISED:", type(e).__name__, e)
except Exception as e:
    print("  EXCEPTION:", type(e).__name__, e)

print("=== gedcompy 0.2.9 ===")
try:
    import gedcom as gc
    f = gc.parse(G)
    print("  parsed OK. individuals=%d families=%d" % (len(list(f.individuals)), len(list(f.families))))
except Exception as e:
    print("  EXCEPTION:", type(e).__name__, e)
