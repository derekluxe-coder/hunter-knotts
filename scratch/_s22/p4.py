import json, sys
p = sys.argv[1]
want = sys.argv[2] if len(sys.argv) > 2 else None
d = json.load(open(p, encoding="utf-8"))
print("pagination total:", d.get("pagination", {}).get("of"))
for f in d.get("facets", []):
    t = f.get("type")
    if want and t != want:
        continue
    print("== FACET:", t)
    for fl in f.get("filters", [])[:200]:
        print("   ", fl.get("count"), "|", str(fl.get("title"))[:160])
