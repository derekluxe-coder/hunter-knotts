import json, os, time, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (research; genealogy scout)"


def ia(q, rows=25, save=None):
    p = {"q": q, "fl[]": ["identifier", "title", "year", "date", "creator", "collection", "mediatype"],
         "rows": str(rows), "page": "1", "output": "json"}
    url = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(p, doseq=True)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=90) as r:
            d = json.loads(r.read().decode("utf-8", "replace"))
    except Exception as e:
        print("### %-60s ERROR %r" % (q[:60], e)); print("    " + url); return
    resp = d.get("response", {})
    n = resp.get("numFound")
    print("### %-60s numFound=%s" % (q[:60], n))
    print("    " + url)
    for doc in resp.get("docs", [])[:rows]:
        print("    %-40s | %-8s | %s" % (doc.get("identifier", "")[:40], str(doc.get("year", ""))[:8],
                                         str(doc.get("title", ""))[:90]))
    print()
    time.sleep(1.5)


QS = [
    'title:("New Albany") AND title:(death)',
    '"New Albany" AND "death register"',
    'title:("Floyd County") AND (title:(death) OR title:(vital) OR title:(cemetery))',
    'title:("Floyd County, Indiana")',
    'title:(Indiana) AND title:("death records")',
    'title:("Madison County") AND title:(Indiana) AND title:(death)',
    'title:("Howard County") AND title:(Indiana)',
    'title:("Randolph County") AND title:(Indiana)',
    'title:("Tipton County") AND title:(Indiana)',
    'title:("Rush County") AND title:(Indiana) AND title:(marriage)',
    '"city health office" AND Indiana',
    'collection:(indianastatearchives)',
]
for q in QS:
    ia(q)
