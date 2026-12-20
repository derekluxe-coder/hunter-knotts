import traceback, warnings
import gedcom as gedcompy
GED = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    try:
        f = gedcompy.parse(GED)
        print("gedcompy parse: OK")
        inds = list(f.individuals)
        fams = list(f.families)
        print("individuals:", len(inds), "families:", len(fams))
        # exercise the API the way an importer would
        errs = []
        for i in inds:
            try:
                _ = i.name
            except Exception as e:
                errs.append((i.id, "name", type(e).__name__, str(e)))
            try:
                _ = i.gender
            except Exception as e:
                errs.append((i.id, "gender", type(e).__name__, str(e)))
            try:
                _ = i.birth
            except Exception as e:
                errs.append((i.id, "birth", type(e).__name__, str(e)))
            try:
                _ = i.parents
            except Exception as e:
                errs.append((i.id, "parents", type(e).__name__, str(e)))
        print("API errors:", len(errs))
        from collections import Counter
        print(Counter((e[1], e[2], e[3]) for e in errs).most_common(20))
        for e in errs[:10]:
            print("   ", e)
        # round trip
        out = r"C:\users\derek\hunter-knotts\scratch\_gedverify\roundtrip_gedcompy.ged"
        with open(out, "w", encoding="utf-8", newline="") as fh:
            fh.write(f.gedcom)
            fh.write("\n")
        print("round-trip written")
    except Exception as e:
        print("gedcompy RAISED:", type(e).__name__, e)
        traceback.print_exc()
    print("warnings:", len(w))
    for ww in w:
        print("  ", ww.category.__name__, ww.message)
