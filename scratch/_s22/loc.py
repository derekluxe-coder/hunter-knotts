import sys, os, json, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch import get

OUT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://www.loc.gov/collections/chronicling-america/"

def search(q, dates=None, fa=None, c=25, start_date=None, end_date=None):
    p = {"q": q, "fo": "json", "c": str(c), "at": "results,pagination"}
    if dates:
        p["dates"] = dates
    if start_date:
        p["start_date"] = start_date
        p["end_date"] = end_date
        p["searchType"] = "advanced"
    url = BASE + "?" + urllib.parse.urlencode(p)
    if fa:
        url += "&fa=" + urllib.parse.quote(fa, safe=":|,()?")
    code, data = get(url)
    d = json.loads(data.decode("utf-8", "replace"))
    tot = d.get("pagination", {}).get("of")
    rows = []
    for r in d.get("results", []):
        rows.append({
            "date": r.get("date"),
            "title": str(r.get("title"))[:130],
            "id": r.get("id"),
        })
    return url, tot, rows

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    log = []
    for s in spec:
        try:
            url, tot, rows = search(**s)
        except Exception as e:
            print("ERROR", s, repr(e))
            log.append({"spec": s, "error": repr(e)})
            continue
        print("=" * 70)
        print("SPEC:", json.dumps(s))
        print("URL:", url)
        print("TOTAL:", tot)
        for r in rows[:25]:
            print("   ", r["date"], "|", r["title"], "|", r["id"])
        log.append({"spec": s, "url": url, "total": tot, "rows": rows})
        time.sleep(2)
    json.dump(log, open(os.path.join(OUT, sys.argv[2]), "w", encoding="utf-8"), indent=1)
