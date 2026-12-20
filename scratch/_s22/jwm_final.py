import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_isl_get import harvest, url_for, get, rows_of, totals
from jwm_hit_search import prime, OP, UA, BASE, OUT
from jwm_hit_lib import flat_meta
import urllib.parse, urllib.request

print("################ A. ISL index - spelling variants, New Albany only ################")
for search, tag in [("MOOR", "moor"), ("MORE", "more_"), ("HARRIET", "harriet"),
                    ("BARNABEE", "barnabee"), ("BARNABAY", "barnabay")]:
    try:
        tot, rows, u = harvest(search, tag, limit=100, maxpages=12)
        na = [r for r in rows if r[-1].strip().lower() == "new albany"]
        print("   New Albany rows: %d" % len(na))
        for r in na[:40]:
            print("     ", " | ".join(r)[:260])
    except Exception as e:
        print("   ERROR %s: %s" % (tag, repr(e)[:160]))
    print()
    time.sleep(2)

print("################ B. ISL targeted retrievable URLs for the two key rows ################")
for search, tag in [("MOORE James Death New Albany", "tgt_james"),
                    ("MOORE Harriet Death New Albany", "tgt_harriet")]:
    u = url_for(search, 1, 100)
    s = get(u)
    t, p = totals(s)
    rows = [r for r in rows_of(s) if r[-1].strip().lower() == "new albany"]
    print("   %s -> total=%s" % (tag, t))
    print("   URL: %s" % u)
    for r in rows[:25]:
        if "MOORE, James" in r[1] or "MOORE, Mrs. Harriet" in r[1] or "MOORE, James" in r[0] or "Harriet" in " ".join(r):
            print("     HIT> ", " | ".join(r)[:280])
    print()
    time.sleep(2)

print("################ C. HistoryIT - does it have anything on 22 Jul 1889? ################")
prime()


def hit(params, tag):
    u = BASE + "/search-interfaces/results/newspapers/0/2?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(u, headers=UA)
    with OP.open(req, timeout=90) as r:
        j = json.loads(r.read().decode("utf-8", "replace"))
    print("   %-30s total=%s" % (tag, j.get("totalResults")))
    print("   URL: %s" % u)
    for r in (j.get("results") or []):
        m = flat_meta(r)
        anc = r.get("ancestors")
        if isinstance(anc, dict):
            anc = " / ".join(v for k, v in anc.items() if not k.startswith("0_"))
        print("     * [%s] %-24s %s p.%s c.%s" % (r.get("date"), str(r.get("name"))[:24], anc,
                                                  m.get("Page", "?"), m.get("Column", "?")))
        print("        persons: %s" % m.get("Persons Mentioned", "")[:240])
        if m.get("Summary"):
            print("        summary: %s" % m["Summary"][:240])
    print()
    time.sleep(1.5)
    return j


B = {"op[q]": "and", "pg": "0"}


def dq(d1, d2, **ex):
    p = dict(B)
    p["q[sf3][operator]"] = "within"
    p["q[sf3][start]"] = d1
    p["q[sf3][end]"] = d2
    p.update(ex)
    return p


hit(dq("1889-07-22", "1889-07-22"), "all items 22 Jul 1889")
hit(dq("1889-07-20", "1889-08-05", **{"q[sf6]": "Moore"}), "Moore 20 Jul-5 Aug 1889")
hit(dq("1875-02-01", "1875-07-01", **{"q[sf6]": "Moore"}), "Moore Feb-Jul 1875 (estate?)")
hit(dq("1875-02-06", "1875-02-20"), "all items 6-20 Feb 1875")
