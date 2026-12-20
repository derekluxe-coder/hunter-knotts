import sys, io
SRC="scratch/_gedverify/_audited_59bd9eb.ged"

print("### ged4py 0.4.4")
try:
    from ged4py.parser import GedcomReader
    n_obje=n_file=0; errs=[]
    with GedcomReader(SRC) as g:
        for rec in g.records0("SOUR"):
            for o in rec.sub_tags("OBJE"):
                n_obje+=1
                f=o.sub_tag("FILE")
                if f is not None and f.value: n_file+=1
    print("  parsed OK; OBJE under SOUR:",n_obje," with FILE value:",n_file)
except Exception as e:
    print("  RAISED:",type(e).__name__,e)

print("### python-gedcom 1.1.0")
try:
    from gedcom.parser import Parser
    p=Parser(); p.parse_file(SRC, False)
    els=p.get_root_child_elements()
    obje=0; fil=0
    def walk(e):
        global obje,fil
        for c in e.get_child_elements():
            if c.get_tag()=="OBJE": obje+=1
            if c.get_tag()=="FILE" and c.get_value(): fil+=1
            walk(c)
    for e in els: walk(e)
    print("  parsed OK; OBJE:",obje," FILE w/ value:",fil)
except Exception as e:
    print("  RAISED:",type(e).__name__,e)

print("### gedcompy 0.2.9")
try:
    import gedcom as gcpy
    f=gcpy.parse(SRC)
    print("  parsed OK; top-level elements:",len(list(f)))
except Exception as e:
    print("  RAISED:",type(e).__name__,e)
