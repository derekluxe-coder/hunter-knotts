import json, os, collections
OUT = os.path.dirname(os.path.abspath(__file__))
j = json.load(open(os.path.join(OUT, "jwm_loc_newalbany.json"), encoding="utf-8"))
print("keys:", list(j.keys()))
print("pagination:", json.dumps(j.get("pagination", {}))[:600])
res = j.get("results", [])
print("n:", len(res))
c = collections.Counter()
for r in res:
    for t in (r.get("partof_title") or []):
        c[t] += 1
for t, n in c.most_common(60):
    print(n, "|", t)
