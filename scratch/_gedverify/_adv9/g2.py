import gedcom
print([a for a in dir(gedcom) if 'pars' in a.lower() or 'read' in a.lower()])
try:
    f=gedcom.parse_filename("scratch/_gedverify/_audited_59bd9eb.ged")
    els=list(f)
    print("gedcompy parsed OK; top-level records:",len(els))
except Exception as e:
    print("gedcompy RAISED:",type(e).__name__,e)
