import json, urllib.request, urllib.parse

def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.status, json.loads(r.read().decode("utf-8", "replace"))

base = "https://catalog.archives.gov/proxy/records/search?"

def run(label, params):
    url = base + urllib.parse.urlencode(params)
    st, j = get(url)
    tot = j["body"]["hits"]["total"]
    print("\n=== %s total=%s" % (label, tot))
    for h in j["body"]["hits"]["hits"]:
        r = h["_source"]["record"]
        anc = r.get("ancestors") or []
        ser = [a.get("title") for a in anc if a.get("levelOfDescription") == "series"]
        if ser and "War of 1812" in ser[0]:
            print("  naId=%s | %s" % (r.get("naId"), r.get("title")))

# every Montgomery case file in the 1812 pension series, Indiana
for q in ['"Montgomery" "Indiana"', 'Montgomery Archibald', '"Archibald Montgomery"']:
    run(q, {"q": q, "ancestorNaIds": "564415", "limit": "200"})

# the sibling record the scout named
st, j = get(base + urllib.parse.urlencode({"naId": "187020622"}))
r = j["body"]["hits"]["hits"][0]["_source"]["record"]
print("\n=== 187020622")
print("title:", r.get("title"))
print("scope:", r.get("scopeAndContentNote"))
