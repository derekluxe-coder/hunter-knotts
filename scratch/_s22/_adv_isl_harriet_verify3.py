import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nafc5

OUT = os.path.dirname(os.path.abspath(__file__))
res = {}

def val(e):
    v = e.get("value")
    if isinstance(v, list):
        return "; ".join(x.get("name", "") for x in v if isinstance(x, dict))
    if isinstance(v, dict):
        return v.get("name", "")
    return v

def show(tag, params, limit=250):
    url, code, js = nafc5.g(params)
    open(os.path.join(OUT, "_adv_isl_%s.json" % tag), "w", encoding="utf-8").write(js)
    d = json.loads(js)
    print("=" * 76)
    print("TAG:", tag, " HTTP", code)
    print("URL:", url)
    print("TOTAL:", d.get("totalResults"))
    for r in d.get("results", [])[:limit]:
        md = r.get("metadata", {})
        rec = {}
        for k, lst in md.items():
            for e in lst:
                rec.setdefault(e.get("fieldName"), []).append(str(val(e)))
        j = lambda k: "; ".join(rec.get(k, []))
        print("  - %s | id=%s | %s | %s | p%s c%s" % (
            r.get("date"), r.get("id"), r.get("title"), j("Newspaper"), j("Page"), j("Column")))
        print("      P: %s" % j("Persons Mentioned"))
        s = j("Summary") or j("Description")
        if s:
            print("      S: %s" % s[:400])
    time.sleep(3)
    return d

B = {"ps": 200, "pg": 0, "ip": 1, "op[q]": "and", "ob": "date", "o": "asc"}
W = {"q[sf3][operator]": "within"}

jobs = [
    ("jul_aug_1889_all_obit", dict(B, **W, **{"q[sf2]": "Obituaries",
        "q[sf3][start]": "1889-07-01", "q[sf3][end]": "1889-08-15"})),
    ("jul_aug_1889_burial", dict(B, **W, **{"q[sf2]": "Burial Permits",
        "q[sf3][start]": "1889-07-01", "q[sf3][end]": "1889-08-15"})),
    ("jul_aug_1889_deaths", dict(B, **W, **{"q[sf2]": "Deaths",
        "q[sf3][start]": "1889-07-01", "q[sf3][end]": "1889-08-15"})),
    ("person_moore_1888_1890", dict(B, **W, **{"q[sf6]": "Moore",
        "q[sf3][start]": "1888-01-01", "q[sf3][end]": "1890-12-31"})),
]
for tag, p in jobs:
    try:
        show(tag, p)
    except Exception as e:
        print("ERROR", tag, repr(e))
print("DONE")
