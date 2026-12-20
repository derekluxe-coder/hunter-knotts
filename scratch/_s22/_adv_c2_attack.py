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


def flat(r):
    md = r.get("metadata", {})
    rec = {}
    for k, lst in md.items():
        for e in lst:
            rec.setdefault(e.get("fieldName"), []).append(str(val(e)))
    return rec


def show(tag, params, limit=400):
    url, code, js = nafc5.g(params)
    open(os.path.join(OUT, "_adv_c2_%s.json" % tag), "w", encoding="utf-8").write(js)
    d = json.loads(js)
    print("=" * 78)
    print("TAG:", tag, " HTTP:", code)
    print("URL:", url)
    print("TOTAL:", d.get("totalResults"))
    allfields = set()
    for r in d.get("results", [])[:limit]:
        rec = flat(r)
        allfields |= set(rec.keys())
        j = lambda k: "; ".join(rec.get(k, []))
        print("  id=%s | %s | %s | p%s c%s | P: %s" % (
            r.get("id"), r.get("date"), j("Article Title"), j("Page"), j("Column"),
            j("Persons Mentioned")[:220]))
        for extra in ("Summary", "Description", "Abstract", "Notes", "Text"):
            if rec.get(extra):
                print("        %s: %s" % (extra, "; ".join(rec[extra])[:300]))
    print("  FIELDS SEEN IN THIS RESULT SET:", sorted(allfields))
    time.sleep(2)
    return d


B = {"ps": 200, "pg": 0, "ip": 1, "op[q]": "and", "ob": "date", "o": "asc"}
W = {"q[sf3][operator]": "within"}

jobs = [
    # A. base rate: every index entry naming a person "Moore, Harriet"-ish, ALL years
    ("A_harriet_moore_allyears", dict(B, **{"q[sf6]": "Moore, Harriet"})),
    ("A_moore_harriett_allyears", dict(B, **{"q[sf6]": "Moore, Harriett"})),
    # B. every "Moore" person entry in 1889 (does more than one Moore die/appear?)
    ("B_moore_1889", dict(B, **W, **{"q[sf6]": "Moore",
                                     "q[sf3][start]": "1889-01-01", "q[sf3][end]": "1889-12-31"})),
    # C. do burial permit entries in 1889 carry a Summary with age/cause?
    ("C_burialpermits_1889", dict(B, **W, **{"q[sf2]": "Burial Permits",
                                             "q[sf3][start]": "1889-01-01", "q[sf3][end]": "1889-12-31"})),
    # D. the claimed 22 Jul 1889 chaining entry: Cobb
    ("D_cobb_jul1889", dict(B, **W, **{"q[sf6]": "Cobb",
                                       "q[sf3][start]": "1889-07-01", "q[sf3][end]": "1889-08-31"})),
    # E. everything indexed on 1 Aug 1889 (what else is on p4 c5?)
    ("E_all_1889_08_01", dict(B, **W, **{"q[sf3][start]": "1889-08-01", "q[sf3][end]": "1889-08-01"})),
    # F. deaths/obits naming Moore 1889 - is there an obituary at all?
    ("F_moore_deaths_1889", dict(B, **W, **{"q[sf2]": "Deaths",
                                            "q[sf3][start]": "1889-01-01", "q[sf3][end]": "1889-12-31"})),
]

for tag, p in jobs:
    try:
        show(tag, p)
    except Exception as e:
        print("ERROR", tag, repr(e))
