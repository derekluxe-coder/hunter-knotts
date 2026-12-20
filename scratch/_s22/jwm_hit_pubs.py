import sys, os, json, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_hit_search import OP, UA, BASE, OUT
from jwm_hit_lib import flat_meta

url = BASE + "/search-interfaces/results/newspapers/0/3?" + urllib.parse.urlencode({"pg": "0"})
req = urllib.request.Request(url, headers=UA)
with OP.open(req, timeout=90) as r:
    body = r.read()
open(os.path.join(OUT, "jwm_hit_publications.json"), "wb").write(body)
j = json.loads(body.decode("utf-8", "replace"))
print("totalResults:", j.get("totalResults"), "pageSize:", j.get("resultsPageSize"))
tot = j.get("totalResults") or 0
allrows = list(j.get("results") or [])
pg = 1
while len(allrows) < tot and pg < 30:
    u2 = BASE + "/search-interfaces/results/newspapers/0/3?" + urllib.parse.urlencode({"pg": str(pg)})
    req = urllib.request.Request(u2, headers=UA)
    with OP.open(req, timeout=90) as r:
        b2 = r.read()
    j2 = json.loads(b2.decode("utf-8", "replace"))
    got = j2.get("results") or []
    if not got:
        break
    allrows += got
    pg += 1
    time.sleep(1.5)

print("collected:", len(allrows))
print()
print("%-46s %-28s %s" % ("PUBLICATION (as indexed)", "DATE FIELD", "itemId"))
for r in allrows:
    m = flat_meta(r)
    nm = r.get("name") or ""
    d = r.get("date") or ""
    extra = "; ".join("%s=%s" % (k, v) for k, v in m.items() if k.lower() != "article title")
    print("%-46s %-28s %s" % (nm[:46], str(d)[:28], r.get("id")))
    if extra:
        print("      ", extra[:230])
