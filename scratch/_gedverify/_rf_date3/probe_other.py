path = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
print("--- python-gedcom 1.1.0 ---")
try:
    from gedcom.parser import Parser
    p = Parser(); p.parse_file(path, False)
    els = p.get_root_child_elements()
    print("  parsed OK, level-0 records:", len(els))
    from gedcom.element.individual import IndividualElement
    for e in els:
        if isinstance(e, IndividualElement) and e.get_pointer() in ("@P0151@","@P0152@"):
            print("  ", e.get_pointer(), "death =", e.get_death_data())
except Exception as ex:
    print("  CRASH:", type(ex).__name__, ex)

print("--- gedcompy 0.2.9 ---")
try:
    import gedcom as gc
    f = gc.parse(path)
    print("  parsed OK, elements:", len(list(f)))
    for i in f.individuals:
        if i.id in ("@P0151@","@P0152@"):
            d = [c for c in i.child_elements if c.tag=="DEAT"]
            for dd in d:
                print("  ", i.id, [(c.tag, c.value) for c in dd.child_elements])
except Exception as ex:
    print("  CRASH:", type(ex).__name__, ex)
