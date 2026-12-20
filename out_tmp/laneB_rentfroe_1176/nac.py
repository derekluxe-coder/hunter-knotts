"""Free NARA Catalog search via the public SPA proxy endpoint.
Read-only. Writes nothing outside out_tmp/laneB.
"""
import json, sys, time, urllib.parse, urllib.request

BASE = "https://catalog.archives.gov/proxy/records/search"

def search(q, limit=20, offset=0, extra=None):
    p = {"q": q, "limit": limit, "offset": offset}
    if extra:
        p.update(extra)
    url = BASE + "?" + urllib.parse.urlencode(p)
    req = urllib.request.Request(url, headers={
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (research; single manual query)"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return url, json.loads(r.read().decode("utf-8", "replace"))

def rows(d):
    h = d["body"]["hits"]
    out = []
    for x in h["hits"]:
        rec = x["_source"].get("record", {})
        out.append({
            "naId": rec.get("naId"),
            "title": rec.get("title"),
            "level": rec.get("levelOfDescription"),
            "type": rec.get("recordType"),
            "dates": json.dumps(rec.get("coverageStartDate") or rec.get("productionDates") or "")[:60],
            "objects": len(rec.get("digitalObjects") or []),
            "parent": (rec.get("ancestors") or [{}])[-1].get("title") if rec.get("ancestors") else None,
        })
    return h["total"]["value"], out

if __name__ == "__main__":
    q = sys.argv[1]
    lim = int(sys.argv[2]) if len(sys.argv) > 2 else 50
    url, d = search(q, limit=lim)
    tot, rs = rows(d)
    print("QUERY:", q, "| TOTAL:", tot, "| URL:", url)
    for r in rs:
        print(f"  {r['naId']} [{r['level']}/{r['type']}] obj={r['objects']} :: {r['title']}")
        if r["parent"]:
            print(f"      in: {r['parent']}")
    time.sleep(1)
