import json, sys, time, urllib.parse
import requests

BASE = "https://archive.org/advancedsearch.php"

QUERIES = [
    'title:("Madison County") AND title:(Kentucky)',
    '"Madison County" AND Kentucky AND ("order book" OR "court order")',
    'title:("Madison County, Kentucky")',
    'Madison County Kentucky guardian',
    'Madison County Kentucky "county court" order books abstracts',
    'Kentucky "county court order book" abstracts',
    '"Madison County" Kentucky will book',
    'Madison County Kentucky marriage records 1787 1850',
]

out = {}
for q in QUERIES:
    params = {
        "q": q,
        "fl[]": ["identifier", "title", "year", "mediatype", "creator", "publicdate"],
        "rows": 50,
        "page": 1,
        "output": "json",
    }
    url = BASE + "?" + urllib.parse.urlencode(params, doseq=True)
    try:
        r = requests.get(url, timeout=60, headers={"User-Agent": "research/1.0"})
        j = r.json()
        resp = j.get("response", {})
        docs = resp.get("docs", [])
        out[q] = {"numFound": resp.get("numFound"), "url": url, "docs": docs}
        print("=" * 80)
        print("QUERY:", q)
        print("numFound:", resp.get("numFound"), " returned:", len(docs))
        for d in docs:
            print("  ", d.get("identifier"), "|", str(d.get("title"))[:120], "|", d.get("year"), "|", d.get("mediatype"))
    except Exception as e:
        out[q] = {"error": repr(e), "url": url}
        print("=" * 80)
        print("QUERY:", q)
        print("  ERROR:", repr(e))
    time.sleep(1)

with open("scratch/_s22/ia_search_results.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("\nwrote scratch/_s22/ia_search_results.json")
