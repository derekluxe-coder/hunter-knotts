import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_hit_search import prime, results

OUT = os.path.dirname(os.path.abspath(__file__))


def flat_meta(r):
    md = r.get("metadata")
    if isinstance(md, str):
        try:
            md = json.loads(md)
        except Exception:
            md = {}
    md = md or {}
    out = {}
    for group, entries in md.items():
        if not isinstance(entries, list):
            continue
        for e in entries:
            fn = e.get("fieldName") or group
            v = e.get("value")
            if isinstance(v, dict):
                v = v.get("name") or v.get("value") or ""
            elif isinstance(v, list):
                parts = []
                for x in v:
                    parts.append(x.get("name") or x.get("value") or "" if isinstance(x, dict) else str(x))
                v = "; ".join([p for p in parts if p])
            if v:
                out.setdefault(fn, []).append(str(v))
    import re as _re
    return {k: _re.sub(r"<[^>]+>", "", " | ".join(v)) for k, v in out.items()}


def brief(j, tag="", limit=40):
    if not isinstance(j, dict):
        print("    (bad payload)")
        return []
    print("    totalResults=%s returned=%d" % (j.get("totalResults"), len(j.get("results") or [])))
    rows = []
    for r in (j.get("results") or [])[:limit]:
        m = flat_meta(r)
        anc = r.get("ancestors")
        if isinstance(anc, dict):
            anc = " / ".join(anc.values())
        print("   * [%s] %-38s | %s" % (r.get("date"), str(r.get("name"))[:38], str(anc)[:70]))
        for k, v in m.items():
            if k in ("Article Title",):
                continue
            print("       %-20s %s" % (k + ":", v[:230]))
        print("       itemId:              %s" % r.get("id"))
        rows.append((r, m))
    return rows


BASE = {"op[q]": "and", "pg": "0"}


def Q(tag, person=None, title=None, desc=None, kw=None, start=None, end=None,
      limit=40, pg=0, exact_person=False, sleep=2.0):
    p = dict(BASE)
    p["pg"] = str(pg)
    if person:
        p["q[sf6]"] = person
        if exact_person:
            p["text-field-operator-sf6"] = "="
            p["op[sf6]"] = "="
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
    time.sleep(sleep)
    return url, j
