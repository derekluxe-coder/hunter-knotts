import json, os, time, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (research; genealogy scout)"


def ia(q, rows=30):
    p = {"q": q, "fl[]": ["identifier", "title", "year", "collection", "mediatype"],
         "rows": str(rows), "page": "1", "output": "json"}
    url = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(p, doseq=True)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=90) as r:
            d = json.loads(r.read().decode("utf-8", "replace"))
    except Exception as e:
        print("### %-66s ERROR %r" % (q[:66], e)); return
    resp = d.get("response", {})
    print("### %-66s numFound=%s" % (q[:66], resp.get("numFound")))
    print("    " + url)
    for doc in resp.get("docs", [])[:rows]:
        colls = doc.get("collection")
        if isinstance(colls, list):
            colls = ",".join(colls[:4])
        print("    %-42s | %-6s | %-58s | %s" % (doc.get("identifier", "")[:42],
                                                 str(doc.get("year", ""))[:6],
                                                 str(doc.get("title", ""))[:58], str(colls)[:40]))
    print()
    time.sleep(1.5)


COUNTIES = ["Floyd", "Madison", "Tipton", "Howard", "Randolph", "Rush"]
for c in COUNTIES:
    ia('title:("%s County") AND Indiana AND (death OR deaths OR mortality OR "vital records")' % c)
for c in COUNTIES:
    ia('"%s County" AND Indiana AND title:("index to death records")' % c)
ia('title:("index to death records") AND Indiana')
ia('title:("New Albany")')
ia('"New Albany" AND Indiana AND (obituary OR obituaries OR "death notices")')
ia('Indiana AND title:(marriage) AND title:("Rush County")')
