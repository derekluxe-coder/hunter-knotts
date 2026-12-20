import gedcom
print("gedcompy funcs:",[a for a in dir(gedcom) if not a.startswith('_')][:20])
try:
    f=gedcom.parse_filename("scratch/_gedverify/_audited_59bd9eb.ged")
    print("gedcompy parsed OK; records:",len(list(f)))
except Exception as e:
    print("gedcompy RAISED:",type(e).__name__,e)
