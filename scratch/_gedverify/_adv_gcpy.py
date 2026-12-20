import warnings, gedcom
warnings.simplefilter("error")
f=gedcom.parse(r"C:\users\derek\hunter-knotts\scratch\_gedverify\_audited_59bd9eb.ged")
print("gedcompy OK  INDI=%d FAM=%d"%(len(list(f.individuals)),len(list(f.families))))
print("orphan SOUR records did not stop the parse")
