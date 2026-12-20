import json, os, time, urllib.parse, urllib.request

UA = "Mozilla/5.0 (research; genealogy scout)"


def get(url, timeout=90):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def ia(q, rows=40, sort="titleSorter asc"):
    p = {"q": q, "fl[]": ["identifier", "title", "year", "description", "uploader"],
         "rows": str(rows), "page": "1", "output": "json"}
    url = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(p, doseq=True)
    try:
        d = json.loads(get(url))
    except Exception as e:
        print("### %-62s ERROR %r" % (q[:62], e)); print("    " + url); return
    resp = d.get("response", {})
    print("### %-62s numFound=%s" % (q[:62], resp.get("numFound")))
    print("    " + url)
    for doc in resp.get("docs", [])[:rows]:
        desc = doc.get("description") or ""
        if isinstance(desc, list):
            desc = " ".join(desc)
        print("    %-44s | %-6s | %-52s | %s" % (doc.get("identifier", "")[:44],
                                                 str(doc.get("year", ""))[:6],
                                                 str(doc.get("title", ""))[:52],
                                                 str(desc)[:70]))
    print()
    time.sleep(1.5)


ia('"Works Projects Administration" AND Indiana AND (death OR deaths)', rows=40)
ia('"Works Progress Administration" AND Indiana AND title:(index) AND (death OR deaths)', rows=40)
ia('uploader:(bjdukes422@gmail.com)', rows=60)
ia('description:("Floyd County, Indiana")', rows=40)
ia('(subject:"death records" OR subject:"Death records") AND subject:Indiana', rows=50)
