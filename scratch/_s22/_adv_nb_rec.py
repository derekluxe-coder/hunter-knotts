import json, re, io

d = json.load(open("record/persons_joined.json", encoding="utf-8"))
print("persons:", len(d))
hits = []
for p in d:
    s = json.dumps(p)
    if re.search(r"James", s) and re.search(r"Moore", s):
        hits.append(p)
print("persons matching James+Moore:", len(hits))
for p in hits[:12]:
    keys = {k: p.get(k) for k in ("id", "ahn", "name", "given", "surname", "sex",
                                  "birth", "death", "father", "mother", "notes")
            if k in p}
    print(json.dumps(keys, ensure_ascii=False)[:1200])
    print("  ALLKEYS:", list(p.keys()))
    print()
