import json, os, time, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (research; genealogy scout)"


def get(url, timeout=90):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def meta(ident):
    d = json.loads(get("https://archive.org/metadata/" + ident))
    md = d.get("metadata", {})
    print("=" * 100)
    print("ITEM: https://archive.org/details/" + ident)
    for k in ("title", "creator", "date", "year", "publisher", "description", "subject",
              "collection", "language", "identifier", "licenseurl", "rights", "contributor",
              "volume", "call_number", "scanningcenter", "sponsor", "access-restricted-item"):
        v = md.get(k)
        if v:
            if isinstance(v, list):
                v = "; ".join(str(x) for x in v)
            print("  %-22s %s" % (k + ":", str(v)[:600]))
    files = d.get("files", [])
    print("  files: %d  |  formats: %s" % (len(files), sorted(set(f.get("format", "") for f in files))))
    txt = [f["name"] for f in files if f.get("name", "").endswith(("_djvu.txt", ".txt"))]
    print("  text files: %s" % txt[:6])
    pdfs = [f["name"] for f in files if f.get("name", "").lower().endswith(".pdf")]
    print("  pdfs: %s" % pdfs[:6])
    return d


def ia(q, rows=60, fl=("identifier", "title", "year", "collection")):
    p = {"q": q, "fl[]": list(fl), "rows": str(rows), "page": "1", "output": "json",
         "sort[]": "title asc"}
    url = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(p, doseq=True)
    d = json.loads(get(url))
    resp = d.get("response", {})
    print("### %-60s numFound=%s" % (q[:60], resp.get("numFound")))
    print("    " + url)
    for doc in resp.get("docs", []):
        print("    %-44s | %-6s | %s" % (doc.get("identifier", "")[:44], str(doc.get("year", ""))[:6],
                                         str(doc.get("title", ""))[:95]))
    print()


meta("index-death-records-1882-1920-combined")
time.sleep(1)
ia("collection:(nafcpubliclibrary)", rows=100)
