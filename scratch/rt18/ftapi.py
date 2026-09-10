"""FamilySearch FULL-TEXT search through its own JSON API, fetched in-page so the
signed-in session cookies go with it (the anc_capture pattern).

  python scratch/rt18/ftapi.py "<query>" [count]

This is the capability no previous session had: FamilySearch OCRs whole deed, court
and probate volumes, so a phrase can be searched across books that were only ever
browsable by film. Endpoint discovered from the results page's own performance
entries:
  /service/search/fulltext/search?count=..&m.defaultFacets=on&m.queryRequireDefault=on
  &offset=0&q.text=..

Prints, per hit: the volume, the place, the year range, the matched snippet and the
ark id of the image, so a route line can be written against a NAMED page before
anything is opened.
"""
import json
import re
import sys
import urllib.parse

sys.path.insert(0, "tools")
import browser_worker as bw


def search(q, count=25, place=None):
    bw.connect_to("familysearch.org")
    url = ("https://www.familysearch.org/service/search/fulltext/search"
           "?count=%d&m.defaultFacets=on&m.queryRequireDefault=on&offset=0&q.text=%s"
           % (count, urllib.parse.quote(q)))
    if place:
        url += "&q.place=" + urllib.parse.quote(place)
    js = ("fetch(%s,{credentials:'include',headers:{'Accept':'application/json'}})"
          ".then(function(r){return r.text();})" % json.dumps(url))
    raw = bw.evaluate_await(js, timeout=90)
    if not raw:
        return None
    try:
        return json.loads(raw)
    except Exception:
        print("NOT JSON:", str(raw)[:300])
        return None


def walk(o, key):
    """Yield every value under `key` anywhere in a nested structure."""
    if isinstance(o, dict):
        for k, v in o.items():
            if k == key:
                yield v
            yield from walk(v, key)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v, key)


def show(d, q):
    if not d:
        print("  (no response)")
        return
    ents = list(walk(d, "entries"))
    ents = ents[0] if ents else d.get("entries") or []
    print("  hits:", d.get("totalHits") or d.get("total") or len(ents))
    for e in ents[:25]:
        blob = json.dumps(e, ensure_ascii=False)
        title = (e.get("title") or e.get("collectionTitle")
                 or next(iter(walk(e, "title")), "") or "")
        ark = next((m for m in re.findall(r"ark:/[0-9]+/[A-Za-z0-9:\-]+", blob)), "")
        # the snippet lives under a few different keys depending on the response shape
        snip = ""
        for k in ("highlight", "snippet", "text", "textHighlight", "fullText"):
            v = next(iter(walk(e, k)), None)
            if isinstance(v, str) and len(v) > len(snip):
                snip = v
            elif isinstance(v, list) and v and isinstance(v[0], str):
                snip = max(v, key=len)
        snip = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", snip)).strip()
        print("  --", str(title)[:110])
        if ark:
            print("     ", ark)
        if snip:
            print("     ", snip[:400])


if __name__ == "__main__":
    q = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 25
    print("QUERY:", q)
    d = search(q, n)
    if d is not None and "--raw" in sys.argv:
        print(json.dumps(d, ensure_ascii=False)[:3000])
    show(d, q)
