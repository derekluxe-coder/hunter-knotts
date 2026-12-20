import json, urllib.request, urllib.parse

def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.status, json.loads(r.read().decode("utf-8", "replace"))

base = "https://catalog.archives.gov/proxy/records/search?"

def run(label, params):
    url = base + urllib.parse.urlencode(params)
    try:
        st, j = get(url)
    except Exception as e:
        print(label, "ERR", e); return
    tot = j["body"]["hits"]["total"]
    print("\n=== %s  total=%s" % (label, tot))
    for h in j["body"]["hits"]["hits"]:
        r = h["_source"]["record"]
        anc = r.get("ancestors") or []
        ser = [a.get("title") for a in anc if a.get("levelOfDescription") == "series"]
        print("  naId=%s | %s | series=%s" % (r.get("naId"), r.get("title"), ser))

# All Archibald Montgomery in the War of 1812 pension series (naId 564415)
run("Archibald Montgomery in 1812 pension series",
    {"q": '"Archibald Montgomery"', "ancestorNaIds": "564415", "limit": "50"})

run("Montgomery, Archibald anywhere",
    {"q": '"Archibald Montgomery"', "limit": "50"})
