import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_hit_search import prime, results

OUT = os.path.dirname(os.path.abspath(__file__))


def flat_meta(r):
    """Pull the human-meaningful metadata out of a HistoryIT result row."""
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
                v = v.get("name") or v.get("value") or json.dumps(v)[:120]
            elif isinstance(v, list):
                parts = []
                for x in v:
                    if isinstance(x, dict):
                        parts.append(x.get("name") or x.get("value") or "")
                    else:
                        parts.append(str(x))
                v = "; ".join([p for p in parts if p])
            out.setdefault(fn, [])
            if v:
                out[fn].append(str(v))
    return {k: " | ".join(v) for k, v in out.items() if v}


def brief(j, tag, limit=40):
    if not isinstance(j, dict):
        print("    (bad payload)")
        return []
    tot = j.get("totalResults")
    res = j.get("results") or []
    print("    totalResults=%s returned=%d" % (tot, len(res)))
    rows = []
    for r in res[:limit]:
        m = flat_meta(r)
        row = {
            "id": r.get("id"),
            "date": r.get("date"),
            "name": r.get("name"),
            "ancestors": r.get("ancestors"),
            "meta": m,
        }
        rows.append(row)
        anc = r.get("ancestors")
        if isinstance(anc, dict):
            anc = " / ".join(anc.values())
        print("   * [%s] %s | %s" % (r.get("date"), str(r.get("name"))[:90], str(anc)[:90]))
        for k, v in m.items():
            print("       %-22s %s" % (k + ":", v[:220]))
    return rows


base = {"op[q]": "and", "pg": "0"}
prime()

trials = []
# figure out the date parameter format by trying several
for fmt_tag, start, end in [
    ("iso", "1875-01-01", "1875-12-31"),
    ("us", "01/01/1875", "12/31/1875"),
    ("year", "1875", "1875"),
]:
    p = dict(base)
    p["q[sf6]"] = "Moore"
    p["q[sf3][operator]"] = "between"
    p["q[sf3][start]"] = start
    p["q[sf3][end]"] = end
    url, j = results(p, "datefmt_" + fmt_tag)
    if j is not None:
        brief(j, "datefmt_" + fmt_tag, limit=6)
    print()
    time.sleep(2)
