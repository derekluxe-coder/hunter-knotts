import json, urllib.request, sys

def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.status, json.loads(r.read().decode("utf-8", "replace"))

st, j = get("https://catalog.archives.gov/proxy/records/search?naId=187020724")
print("HTTP", st)
hits = j["body"]["hits"]["hits"]
print("total hits:", j["body"]["hits"]["total"])
rec = hits[0]["_source"]["record"]
print("naId:", rec.get("naId"))
print("TITLE:", rec.get("title"))
print("level:", rec.get("levelOfDescription"))
print("scope:", str(rec.get("scopeAndContentNote"))[:600])
print("ancestors:", json.dumps(rec.get("ancestors"), indent=1)[:2000])
do = rec.get("digitalObjects") or []
print("digitalObjects count:", len(do))
for d in do[:3]:
    print("  ", d.get("objectId"), d.get("objectFileSize"), d.get("objectUrl"))
print("onlineResources:", rec.get("onlineResources"))
print("\nFULL KEYS:", sorted(rec.keys()))
open(r"scratch\_s22\nara_187020724.json", "w", encoding="utf-8").write(json.dumps(hits[0], indent=1))
