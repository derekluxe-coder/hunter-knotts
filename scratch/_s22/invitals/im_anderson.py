import json, os, time, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
H = {"User-Agent": "Mozilla/5.0 (research)"}
ROOT = "https://indianamemory.contentdm.oclc.org"


def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=H)
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except Exception as e:
            if i == tries - 1:
                return {"__error__": repr(e)}
            time.sleep(3)


# legacy dmQuery lets us target the title field
def dmq(coll, term, field="title", rows=100):
    q = "%s/digital/bl/dmwebservices/index.php?q=dmQuery/%s/%s^%s^all^and/title!date!descri!subjec/title/%d/0/1/0/0/0/json" % (
        ROOT, coll, field, urllib.parse.quote(term), rows)
    return get(q), q


for coll, term in [("p1819coll6", "diary of events"),
                   ("all", "diary of events")]:
    d, q = dmq(coll, term)
    print("### dmQuery coll=%s term=%r" % (coll, term))
    print("    " + q)
    if isinstance(d, dict) and "__error__" in d:
        print("    ERROR", d["__error__"][:200]); print(); continue
    pager = d.get("pager", {})
    print("    total=%s" % pager.get("total"))
    for r in (d.get("records") or [])[:60]:
        print("    %s/%s | %s | %s" % (r.get("collection"), r.get("pointer"), (r.get("title") or "")[:70],
                                       (r.get("date") or "")))
    print()
    time.sleep(1)
