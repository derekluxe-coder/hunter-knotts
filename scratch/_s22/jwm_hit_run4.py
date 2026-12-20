import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_hit_search import prime, results
from jwm_hit_run2 import brief, flat_meta

OUT = os.path.dirname(os.path.abspath(__file__))
prime()
base = {"op[q]": "and", "pg": "0"}


def Q(tag, person=None, title=None, desc=None, kw=None, start=None, end=None, limit=40, pg=0):
    p = dict(base)
    p["pg"] = str(pg)
    if person:
        p["q[sf6]"] = person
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
    url, j = results(p, tag)
    if j is not None:
        brief(j, tag, limit=limit)
    print()
    time.sleep(2)
    return j


print("########## 1. FACETS: what newspapers does this index cover? ##########")
j = Q("facet_probe", person="Moore", limit=0)
if j:
    fc = j.get("facetCounts")
    fa = j.get("facets")
    print("facetCounts type:", type(fc))
    print(json.dumps(fc, indent=1)[:2500] if fc else "(none)")
    print("facets:")
    print(json.dumps(fa, indent=1)[:2500] if fa else "(none)")
