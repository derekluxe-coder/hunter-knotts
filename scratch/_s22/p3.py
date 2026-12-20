import json
p = r"C:\users\derek\hunter-knotts\scratch\_s22\loc_in_1888_facets.json"
d = json.load(open(p, encoding="utf-8"))
print("pagination total:", d.get("pagination", {}).get("of"))
for f in d.get("facets", []):
    print("== FACET:", f.get("type"))
    for fl in f.get("filters", [])[:60]:
        print("   ", fl.get("count"), "|", str(fl.get("title"))[:120])
