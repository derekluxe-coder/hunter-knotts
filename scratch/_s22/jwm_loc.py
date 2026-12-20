import urllib.request, urllib.parse, os, json, time, sys, collections

OUT = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research genealogy"}
CA = "https://www.loc.gov/collections/chronicling-america/"


def get(url, timeout=120, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read()
        except Exception as e:
            last = e
            time.sleep(4)
    raise last


def loc_search(tag, params, show=15, save=True):
    p = dict(params)
    p.setdefault("fo", "json")
    p.setdefault("c", "40")
    p.setdefault("at", "results,pagination")
    url = CA + "?" + urllib.parse.urlencode(p)
    try:
        code, body = get(url)
    except Exception as e:
        print("== %-26s ERROR %s" % (tag, repr(e)[:180]))
        print("    URL:", url)
        return url, -1, []
    if save:
        open(os.path.join(OUT, "jwm_loc_%s.json" % tag), "wb").write(body)
    try:
        j = json.loads(body.decode("utf-8", "replace"))
    except Exception as e:
        print("== %-26s BADJSON %s" % (tag, repr(e)[:120]))
        return url, -1, []
    pag = j.get("pagination") or {}
    total = pag.get("of")
    res = j.get("results") or []
    print("== %-26s HTTP %s | total=%s | returned=%d" % (tag, code, total, len(res)))
    print("    URL:", url)
    for r in res[:show]:
        print("   *", (r.get("date") or "?"), "|", (r.get("title") or "")[:130])
        print("     ", r.get("id"))
    return url, total, res


def titles_for(state, city=None, year=None):
    """List distinct partof_title values seen for a state/city/year slice."""
    p = {"fa": "location_state:%s" % state}
    if city:
        p["fa"] += "|location_city:%s" % city
    if year:
        p["dates"] = "%d/%d" % (year, year)
    p["c"] = "200"
    p["at"] = "results,pagination"
    p["fo"] = "json"
    url = CA + "?" + urllib.parse.urlencode(p)
    code, body = get(url)
    j = json.loads(body.decode("utf-8", "replace"))
    c = collections.Counter()
    for r in j.get("results", []):
        for t in (r.get("partof_title") or []):
            c[t] += 1
    return url, (j.get("pagination") or {}).get("of"), c
