import json, sys, time, urllib.parse, urllib.request, os

BASE = "https://researchindiana.iara.in.gov/solr/DigitalRecords/DigitalRecords"
OUT = os.path.dirname(os.path.abspath(__file__))

def q(query, rows=25, extra=None, save=None, fl="id,nameFull,nameFirst,nameLast,recordType,recordSubType,county,city,birthDate,deathDate,description,notes,remarks,collection,seriesTitle,itemTitle,box,volume,page,bookNumber,certificateNumber"):
    p = {"q": query, "rows": str(rows), "wt": "json", "fl": "*", "facet": "false", "hl": "off"}
    if extra:
        p.update(extra)
    url = BASE + "?" + urllib.parse.urlencode(p)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research)"})
    with urllib.request.urlopen(req, timeout=90) as r:
        raw = r.read().decode("utf-8", "replace")
    d = json.loads(raw)
    if save:
        with open(os.path.join(OUT, save), "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
    return d, url

def show(d, url, label, limit=10):
    n = d["response"]["numFound"]
    print("### %s -> numFound=%d" % (label, n))
    print("    URL: " + url)
    for doc in d["response"]["docs"][:limit]:
        keep = {k: v for k, v in doc.items() if k not in ("All", "AllWords", "_version_", "searchSuggest", "searchSuggestNgram", "searchSuggestEdge", "nameSearch", "score")}
        print("    " + json.dumps(keep, ensure_ascii=False))
    print()

if __name__ == "__main__":
    query = sys.argv[1]
    rows = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    save = sys.argv[3] if len(sys.argv) > 3 else None
    d, url = q(query, rows=rows, save=save)
    show(d, url, query, limit=rows)
