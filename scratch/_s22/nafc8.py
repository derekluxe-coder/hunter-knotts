import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nafc5

OUT = os.path.dirname(os.path.abspath(__file__))


def val(e):
    v = e.get("value")
    if isinstance(v, list):
        return "; ".join(x.get("name", "") for x in v if isinstance(x, dict))
    if isinstance(v, dict):
        return v.get("name", "")
    return v


def show(tag, params, limit=200):
    url, code, js = nafc5.g(params)
    open(os.path.join(OUT, "nafc8_%s.json" % tag), "w", encoding="utf-8").write(js)
    d = json.loads(js)
    print("=" * 76)
    print("TAG:", tag)
    print("URL:", url)
    print("TOTAL:", d.get("totalResults"))
    for r in d.get("results", [])[:limit]:
        md = r.get("metadata", {})
        rec = {}
        for k, lst in md.items():
            for e in lst:
                rec.setdefault(e.get("fieldName"), []).append(str(val(e)))
        j = lambda k: "; ".join(rec.get(k, []))
        print("  - %s | %s | %s | p%s c%s | P: %s | S: %s" % (
            r.get("date"), r.get("title"), j("Newspaper"), j("Page"), j("Column"),
            j("Persons Mentioned"), j("Summary")[:260]))
    time.sleep(2)
    return d


B = {"ps": 200, "pg": 0, "ip": 1, "op[q]": "and", "ob": "date", "o": "asc"}
W = {"q[sf3][operator]": "within"}

jobs = [
    ("obit_jan1888", dict(B, **W, **{"q[sf2]": "Obituaries",
                                     "q[sf3][start]": "1888-01-01", "q[sf3][end]": "1888-02-15"})),
    ("all_jan1888_deaths", dict(B, **W, **{"q[sf2]": "Deaths",
                                           "q[sf3][start]": "1888-01-01", "q[sf3][end]": "1888-02-15"})),
    ("burialpermit_1888", dict(B, **W, **{"q[sf2]": "Burial Permits",
                                          "q[sf3][start]": "1888-01-01", "q[sf3][end]": "1888-03-31"})),
    ("person_johnson_jan1888", dict(B, **W, **{"q[sf6]": "Johnson",
                                               "q[sf3][start]": "1888-01-01", "q[sf3][end]": "1888-02-15"})),
    ("desc_stephens_1886_1892", dict(B, **W, **{"q[sf4]": "Stephens",
                                                "q[sf3][start]": "1886-01-01", "q[sf3][end]": "1892-12-31"})),
    ("person_stevens_1886_1892", dict(B, **W, **{"q[sf6]": "Stevens",
                                                 "q[sf3][start]": "1886-01-01", "q[sf3][end]": "1892-12-31"})),
]

for tag, p in jobs:
    try:
        show(tag, p)
    except Exception as e:
        print("ERROR", tag, repr(e))
