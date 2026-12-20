import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nara import fetch

P = os.path.dirname(os.path.abspath(__file__))

PLAN = [
    ("rev_john_hunter", '"John Hunter"', "300022"),
    ("rev_hunter_madison", 'Hunter Madison', "300022"),
    ("rev_thomas_hunter", '"Thomas Hunter"', "300022"),
    ("1812_hunter_madison_ky", 'Hunter Madison Kentucky', "564415"),
    ("rev_reynolds_kentucky", 'Reynolds Kentucky', "300022"),
    ("rev_reynolds_jessamine", 'Reynolds Jessamine', "300022"),
    ("1812_reynolds_kentucky", 'Reynolds Kentucky', "564415"),
    ("1812_garner_ohio", 'Garner Ohio', "564415"),
    ("1812_jones_indiana", 'Jones Indiana', "564415"),
    ("rev_jones_northcarolina", 'Jones "North Carolina"', "300022"),
]

out = []
for label, q, series in PLAN:
    d, url = fetch({"q": q, "ancestorNaId": series, "limit": 20})
    if "__error__" in d:
        print("!! %s ERROR %s" % (label, d["__error__"]))
        continue
    hits = d["body"]["hits"]
    total = hits["total"]["value"]
    rows = []
    for h in hits["hits"]:
        r = h["_source"]["record"]
        rows.append({"naId": r.get("naId"), "title": r.get("title"),
                     "scope": r.get("scopeAndContentNote") or "",
                     "objects": len(r.get("digitalObjects") or []),
                     "url": "https://catalog.archives.gov/id/%s" % r.get("naId")})
    out.append({"label": label, "query": q, "series": series, "url": url,
                "total": total, "rows": rows})
    print("=" * 84)
    print("%s :: q=%s :: series=%s :: TOTAL=%s" % (label, q, series, total))
    for row in rows:
        print("  [%s] obj=%-4s %s" % (row["naId"], row["objects"], (row["title"] or "")[:110]))
        if row["scope"]:
            print("        SCOPE: %s" % row["scope"][:300])
    sys.stdout.flush()
    time.sleep(0.8)

with open(os.path.join(P, "hunter.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("\nSAVED hunter.json")
