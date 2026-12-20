import json, urllib.parse, requests, urllib3, time
urllib3.disable_warnings()

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126 Safari/537.36",
      "Accept": "application/json, text/plain, */*"}
S = requests.Session(); S.headers.update(UA); S.verify = False
B = "https://kdl.kyvl.org"

cols = S.get(B + "/digital/bl/dmwebservices/index.php?q=dmGetCollectionList/json", timeout=90).json()
print("---- ALL %d KDL COLLECTIONS ----" % len(cols))
for c in cols:
    print("  %-22s %s" % (c["secondary_alias"], c["name"]))

QUERIES = [
    "Madison County court order book",
    "Madison County Kentucky guardian",
    "Thomas Hunter Madison",
    "Rentfroe",
    "Renfro Madison Kentucky",
    "county court order book Kentucky",
    "Historical Records Survey inventory county archives",
    "Richmond Kentucky 1822 marriage",
]
out = {}
for q in QUERIES:
    url = B + "/digital/api/search/searchterm/" + urllib.parse.quote(q) + "/maxRecords/50"
    try:
        j = S.get(url, timeout=120).json()
        items = j.get("items", []) or []
        print("=" * 76)
        print("Q:", q, "| totalResults:", j.get("totalResults"), "| items returned:", len(items))
        for it in items[:25]:
            t = it.get("title")
            coll = it.get("collectionAlias")
            pk = it.get("itemId") or it.get("pointer")
            print("   [%s/%s] %s" % (coll, pk, str(t)[:110]))
        out[q] = {"total": j.get("totalResults"), "url": url,
                  "items": [{"title": i.get("title"), "coll": i.get("collectionAlias"),
                             "id": i.get("itemId") or i.get("pointer")} for i in items]}
    except Exception as e:
        print("=" * 76); print("Q:", q, "ERROR", repr(e)[:200])
        out[q] = {"error": repr(e), "url": url}
    time.sleep(1)

with open("scratch/_s22/kdl_results.json", "w", encoding="utf-8") as f:
    json.dump({"collections": cols, "searches": out}, f, indent=1)
print("\nwrote scratch/_s22/kdl_results.json")
