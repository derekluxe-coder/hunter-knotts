import json
p = json.load(open("record/persons.json", encoding="utf-8"))
byid = {x["id"]: x for x in p}
for x in p:
    nm = (x.get("name") or "")
    if "Archibald" in nm or "ynthia" in nm or "Synthia" in nm or ("Montgomery" in nm):
        print("ahn", x.get("ahn"), "|", x.get("id"), "|", nm, "|", x.get("life_string"),
              "| conf", x.get("confidence"))
        print("   father_id", x.get("father_id"), "mother_id", x.get("mother_id"))
        for n in (x.get("notes") or []):
            print("   NOTE:", n)
        pg = x.get("page") or {}
        print("   page.src:", pg.get("src"), "| page.t:", pg.get("t"), "| yr:", pg.get("yr"))
        if pg.get("kin"):
            for k in pg["kin"]:
                print("     KIN:", k)
        print("-" * 70)
