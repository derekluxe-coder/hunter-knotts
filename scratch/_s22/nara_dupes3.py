import json, urllib.request, urllib.parse

def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        raw = r.read().decode("utf-8", "replace")
    if not raw.startswith("{"):
        return r.status, None
    return r.status, json.loads(raw)

base = "https://catalog.archives.gov/proxy/records/search?"

def run(label, params):
    url = base + urllib.parse.urlencode(params)
    st, j = get(url)
    if j is None:
        print("\n=== %s -> NON-JSON (rejected params)" % label); return
    tot = j["body"]["hits"]["total"]
    print("\n=== %s total=%s" % (label, tot))
    n = 0
    for h in j["body"]["hits"]["hits"]:
        r = h["_source"]["record"]
        anc = r.get("ancestors") or []
        ser = [a.get("title") for a in anc if a.get("levelOfDescription") == "series"]
        if ser and "War of 1812 Pension" in ser[0]:
            n += 1
            print("  naId=%s | %s" % (r.get("naId"), r.get("title")))
    print("  (1812-pension-series hits shown: %d)" % n)

run('Archibald Montgomery', {"q": '"Archibald Montgomery"', "limit": "50"})
run('Montgomery Tipton', {"q": 'Montgomery Tipton', "limit": "50"})
run('Archd Montgomery', {"q": '"Archd Montgomery"', "limit": "50"})
run('Arch Montgomery', {"q": '"Arch Montgomery"', "limit": "50"})
run('Montgomery John Owen', {"q": 'Montgomery "John Owen"', "limit": "50"})

st, j = get(base + urllib.parse.urlencode({"naId": "187020622"}))
r = j["body"]["hits"]["hits"][0]["_source"]["record"]
print("\n=== 187020622")
print("title:", r.get("title"))
print("scope:", r.get("scopeAndContentNote"))
