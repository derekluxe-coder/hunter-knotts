import json, time, urllib.parse, requests

UA = {"User-Agent": "Mozilla/5.0 research/1.0"}
BASE = "https://archive.org/advancedsearch.php"

QUERIES = [
    'title:("Kentucky pioneer and court records")',
    'title:("pioneer and court records")',
    'title:(Kentucky) AND title:("court records")',
    'title:(Kentucky) AND title:(genealogist)',
    'title:("Kentucky Genealogist")',
    'title:("inventory of the county archives of Kentucky")',
    'title:("county archives of Kentucky")',
    '"Historical Records Survey" AND Kentucky AND title:(inventory)',
    'title:(Madison) AND title:(Kentucky) AND mediatype:texts',
    'title:("history of Madison County")',
    'title:(Kentucky) AND title:(marriages) AND title:(Madison)',
    'title:("Kentucky court and other records")',
    'title:(Kentucky) AND title:("order book")',
    'title:("Kentucky records")',
    'creator:("Historical Records Survey") AND Kentucky',
    'title:(Kentucky) AND title:(wills)',
]

allrows = {}
for q in QUERIES:
    params = {"q": q, "fl[]": ["identifier", "title", "year", "mediatype", "creator"],
              "rows": 100, "page": 1, "output": "json"}
    url = BASE + "?" + urllib.parse.urlencode(params, doseq=True)
    try:
        j = requests.get(url, headers=UA, timeout=60).json()
        resp = j.get("response", {})
        docs = resp.get("docs", [])
        allrows[q] = {"numFound": resp.get("numFound"), "docs": docs, "url": url}
        print("=" * 78)
        print("Q:", q, "-> numFound", resp.get("numFound"), "shown", len(docs))
        for d in docs:
            if d.get("mediatype") != "texts":
                continue
            print("   ", d.get("identifier"), "|", str(d.get("title"))[:110], "|", d.get("year"))
    except Exception as e:
        allrows[q] = {"error": repr(e), "url": url}
        print("=" * 78); print("Q:", q, "ERROR", repr(e)[:160])
    time.sleep(0.8)

with open("scratch/_s22/ia_cands.json", "w", encoding="utf-8") as f:
    json.dump(allrows, f, indent=1)
print("\nwrote scratch/_s22/ia_cands.json")
