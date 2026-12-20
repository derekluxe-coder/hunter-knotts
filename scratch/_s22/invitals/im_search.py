import json, os, time, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
H = {"User-Agent": "Mozilla/5.0 (research)"}
ROOT = "https://indianamemory.contentdm.oclc.org"


def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=H)
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode("utf-8", "replace")), url
        except Exception as e:
            if i == tries - 1:
                return {"__error__": repr(e)}, url
            time.sleep(3)


def search(term, coll="all", rows=40):
    t = urllib.parse.quote(term.replace("/", " "), safe="")
    url = "%s/digital/api/search/collection/%s/searchterm/%s/maxRecords/%d" % (ROOT, coll, t, rows)
    d, url = get(url)
    if "__error__" in d:
        print("### %-46s ERROR %s" % (term, d["__error__"][:160]))
        print("    " + url)
        return
    n = d.get("totalResults", d.get("totalRecs", "?"))
    print("### %-46s totalResults=%s" % (term, n))
    print("    " + url)
    for it in (d.get("items") or [])[:rows]:
        meta = {}
        for f in it.get("metadataFields", []) or []:
            v = f.get("value")
            if v:
                meta[f.get("field")] = v[:120]
        print("    %s | %s | %s" % (it.get("collectionAlias"), (it.get("title") or "")[:80],
                                    json.dumps(meta, ensure_ascii=False)[:280]))
    print()
    time.sleep(1.0)


TERMS = [
    "New Albany death register",
    "death register",
    "city health office",
    "board of health death",
    "Felinda Stephens",
    "Stephens New Albany 1888",
    "Enos Hutson",
    "Malvina Garner",
    "Eli Hatton",
    "Myra McDermott",
    "Mattie Ray",
    "Floyd County death",
    "Madison County death record",
    "Tipton County death",
    "Howard County death record",
    "Randolph County death record",
    "marriage record Rush County",
    "death certificate",
]

for t in TERMS:
    search(t)
