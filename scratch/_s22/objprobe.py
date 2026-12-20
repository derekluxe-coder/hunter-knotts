import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nara import fetch

naid = sys.argv[1] if len(sys.argv) > 1 else "127528586"
d, url = fetch({"naId": naid, "limit": 10})
h = d["body"]["hits"]["hits"][0]["_source"]
print("TOP-LEVEL _source keys:", list(h.keys()))
for k, v in h.items():
    if k != "record":
        print("  %s = %s" % (k, json.dumps(v)[:400]))
rec = h["record"]
print("\nRECORD keys:", list(rec.keys()))
objs = rec.get("digitalObjects") or []
print("\nN digitalObjects:", len(objs))
if objs:
    print("OBJ[0] full:")
    print(json.dumps(objs[0], indent=1))
    keys = set()
    for o in objs:
        keys |= set(o.keys())
    print("\nUNION of object keys:", sorted(keys))
