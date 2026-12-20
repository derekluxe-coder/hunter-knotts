import json

p = json.load(open(r"C:\users\derek\hunter-knotts\record\persons.json", encoding="utf-8"))
want = {"P0181", "P0185"}
for rec in p:
    if rec.get("id") in want:
        print("=" * 100)
        print(json.dumps(rec, indent=1, ensure_ascii=False))
