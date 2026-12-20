import json, sys
p = r"C:\users\derek\hunter-knotts\scratch\_s22\loc_floyd_titles.json"
d = json.load(open(p, encoding="utf-8"))
print("toplevel keys:", list(d.keys()))
r = d.get("results", [])
print("n results:", len(r))
for x in r[:40]:
    print("---")
    for k in ("title", "id", "date", "partof_title", "item"):
        v = x.get(k)
        if isinstance(v, dict):
            v = {kk: v.get(kk) for kk in ("title","date","newspaper_title","location_county","location_state") if kk in v}
        print("  ", k, "=", str(v)[:300])
