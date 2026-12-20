import gedcom, traceback
for name,p in [("ORIGINAL (no FORM)","scratch/_gedverify/_audited_59bd9eb.ged"),
               ("CONTROL  (FORM added)","scratch/_gedverify/_adv9/withform.ged")]:
    try:
        f=gedcom.parse_filename(p); print(f"{name}: parsed OK, records={len(list(f))}")
    except Exception as e:
        tb=traceback.format_exc().strip().splitlines()
        print(f"{name}: RAISED {type(e).__name__} {e}")
        print("        last frame:", tb[-2].strip() if len(tb)>1 else "")
