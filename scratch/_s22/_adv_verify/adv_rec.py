import json
p = r"C:\users\derek\hunter-knotts\record\sources.json"
d = json.load(open(p, encoding="utf8"))
if isinstance(d, dict):
    items = d.get("sources") or d.get("items") or list(d.values())
else:
    items = d
print("type", type(d), "n", len(items))
hits = []
for s in items:
    if not isinstance(s, dict):
        continue
    blob = json.dumps(s, ensure_ascii=False)
    if "General_Index_Wills_H" in blob or "General Index to Wills" in blob or "A304" in blob or "A-304" in blob or "A-345" in blob:
        hits.append(s)
print("hits", len(hits))
for s in hits:
    print("=" * 70)
    print(json.dumps(s, ensure_ascii=False, indent=1)[:2600])
