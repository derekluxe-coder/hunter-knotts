import json
d = json.load(open("record/persons_joined.json", encoding="utf-8"))
for p in d:
    if p.get("id") in ("P0042", "P0043"):
        print("=========", p.get("id"), p.get("name"))
        for k, v in p.items():
            if k == "notes":
                continue
            print("  %-14s %s" % (k, json.dumps(v, ensure_ascii=False)[:2000]))
        print()
