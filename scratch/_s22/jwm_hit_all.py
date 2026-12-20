import sys, os, time, json, urllib.parse, urllib.request, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_hit_search import OP, UA, BASE, OUT, prime
from jwm_hit_lib import flat_meta

prime()


def search_all(tag, person=None, title=None, desc=None, kw=None,
               start=None, end=None, maxpages=40, sleep=1.5, exact=False):
    rows, pg, tot = [], 0, None
    url0 = None
    while pg < maxpages:
        p = {"op[q]": "and", "pg": str(pg)}
        if person:
            p["q[sf6]"] = person
            if exact:
                p["text-field-operator-sf6"] = "="
        if title:
            p["q[sf2]"] = title
        if desc:
            p["q[sf4]"] = desc
        if kw:
            p["q[sf5]"] = kw
        if start:
            p["q[sf3][operator]"] = "within"
            p["q[sf3][start]"] = start
            p["q[sf3][end]"] = end
        url = BASE + "/search-interfaces/results/newspapers/0/2?" + urllib.parse.urlencode(p)
        if url0 is None:
            url0 = url
        try:
            req = urllib.request.Request(url, headers=UA)
            with OP.open(req, timeout=90) as r:
                body = r.read()
        except Exception as e:
            print("   ERROR page %d: %s" % (pg, repr(e)[:150]))
            break
        j = json.loads(body.decode("utf-8", "replace"))
        if tot is None:
            tot = j.get("totalResults")
        got = j.get("results") or []
        rows += got
        if len(rows) >= (tot or 0) or not got:
            break
        pg += 1
        time.sleep(sleep)
    open(os.path.join(OUT, "jwm_all_%s.json" % tag), "w", encoding="utf-8").write(
        json.dumps(rows, indent=1))
    print("== %-22s total=%s collected=%d" % (tag, tot, len(rows)))
    print("    URL:", url0)
    return tot, rows, url0


def dump(rows, only=None):
    for r in rows:
        m = flat_meta(r)
        anc = r.get("ancestors")
        if isinstance(anc, dict):
            anc = [v for k, v in anc.items() if not k.startswith("0_")]
            anc = anc[0] if anc else ""
        pm = m.get("Persons Mentioned", "")
        if only and only.lower() not in (pm + " " + (r.get("name") or "")).lower():
            continue
        print("   * %s  %-30s  [%s] p.%s c.%s" % (
            r.get("date"), str(r.get("name"))[:30], anc,
            m.get("Page", "?"), m.get("Column", "?")))
        print("       persons: %s" % pm[:260])
        if m.get("Summary"):
            print("       summary: %s" % m["Summary"][:260])
        if m.get("Subjects"):
            print("       subjects: %s" % m["Subjects"][:200])
        print("       uniqueID=%s itemId=%s" % (m.get("Unique ID", "?"), r.get("id")))


if __name__ == "__main__":
    jobs = [
        ("moore_73_77", dict(person="Moore", start="1873-01-01", end="1877-12-31")),
        ("moore_87_91", dict(person="Moore", start="1887-01-01", end="1891-12-31")),
        ("barnaby_all", dict(person="Barnaby")),
        ("moore_05_09", dict(person="Moore", start="1905-01-01", end="1909-12-31")),
    ]
    for tag, kw in jobs:
        tot, rows, u = search_all(tag, **kw)
        dump(rows)
        print()
        time.sleep(2)
