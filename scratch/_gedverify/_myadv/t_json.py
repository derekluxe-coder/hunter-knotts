import json, io, os
R = r"C:\users\derek\hunter-knotts\record"
for f in ("persons.json", "persons_joined.json"):
    path = os.path.join(R, f)
    d = json.load(io.open(path, encoding="utf-8"))
    rows = d if isinstance(d, list) else d.get("persons", d)
    if isinstance(rows, dict):
        rows = list(rows.values())
    for r in rows:
        s = json.dumps(r, ensure_ascii=False)
        if "Kilgore" in s and "ilbert" in s:
            print(f, "->", s[:800])
            print()
