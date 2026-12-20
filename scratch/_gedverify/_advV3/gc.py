import gedcom
f = gedcom.parse(r"record/hunter-knotts.ged")
ok = 0
for ind in f.individuals:
    ok += 1
print("gedcompy parsed individuals:", ok, "(no exception = file accepted)")
for ind in f.individuals:
    if ind.id in ("@P0151@","@P0152@"):
        d = [e for e in ind.children if e.tag=="DEAT"]
        for e in d:
            print(ind.id, "DEAT subs:", [(c.tag, c.value) for c in e.children])
