import os, json, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"

print("-" * 70)

# 2) archive.org advanced search for Jessamine County items
qs = [
    'Jessamine AND collection:(americana OR allen_county OR genealogy)',
    'title:(Jessamine)',
    '"Jessamine County" AND mediatype:texts',
]
for q in qs:
    u = "https://archive.org/advancedsearch.php"
    params = {"q": q, "fl[]": ["identifier", "title", "year", "creator"],
              "rows": 60, "page": 1, "output": "json"}
    try:
        r = S.get(u, params=params, timeout=180)
        j = r.json()
        docs = j.get("response", {}).get("docs", [])
        print("QUERY: %s   -> numFound=%s returned=%d" % (q, j.get("response", {}).get("numFound"), len(docs)))
        for doc in docs:
            print("   %-46s %s" % (doc.get("identifier"), str(doc.get("title"))[:110]))
    except Exception as e:
        print("QUERY: %s ERROR %r" % (q, e))
    print("-" * 70)
