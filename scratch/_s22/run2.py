"""Series-scoped sweep of the two pension series, printing the structured
scopeAndContentNote abstract for every fileUnit hit."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nara import fetch

SERIES = {
    "1812": ("564415", "War of 1812 Pension and Bounty Land Warrant Application Files"),
    "REV": ("300022", "Case Files of Pension and Bounty-Land Warrant Applications Based on Revolutionary War Service"),
}

# (label, query, which series)
PLAN = [
    ("bouse_adam", '"Adam Bouse"', "1812"),
    ("bouse_any", 'Bouse', "1812"),
    ("bouse_bowse", 'Bowse', "1812"),
    ("bouse_bause", 'Bause', "1812"),
    ("montgomery_arch", '"Archibald Montgomery"', "1812"),
    ("montgomery_ind", 'Montgomery Indiana', "1812"),
    ("garner_enoch", '"Enoch Garner"', "1812"),
    ("garner_any", 'Garner Indiana', "1812"),
    ("jones_matthew_rev", '"Matthew Jones"', "REV"),
    ("jones_matthew_1812", '"Matthew Jones"', "1812"),
    ("reynolds_thomas_rev", '"Thomas Reynolds"', "REV"),
    ("reynolds_thomas_1812", '"Thomas Reynolds"', "1812"),
    ("hunter_rev_ky", 'Hunter Kentucky', "REV"),
    ("hunter_1812_ky", 'Hunter Kentucky', "1812"),
    ("bybee_rev", 'Bybee', "REV"),
    ("crumpler_rev", 'Crumpler', "REV"),
    ("willis_jessamine", 'Willis Jessamine', "REV"),
]

results = []
for label, q, skey in PLAN:
    naid, sname = SERIES[skey]
    d, url = fetch({"q": q, "ancestorNaId": naid, "limit": 20})
    if "__error__" in d:
        print("!! %-24s ERROR %s" % (label, d["__error__"]))
        results.append({"label": label, "query": q, "series": sname,
                        "series_naid": naid, "url": url, "error": d["__error__"],
                        "total": None, "rows": []})
        continue
    hits = d["body"]["hits"]
    total = hits["total"]["value"]
    rows = []
    for h in hits["hits"]:
        r = h["_source"].get("record", {}) or {}
        rows.append({
            "naId": r.get("naId"),
            "title": r.get("title"),
            "scope": r.get("scopeAndContentNote") or "",
            "objects": len(r.get("digitalObjects") or []),
            "url": "https://catalog.archives.gov/id/%s" % r.get("naId"),
        })
    results.append({"label": label, "query": q, "series": sname,
                    "series_naid": naid, "url": url, "total": total,
                    "rows": rows, "error": None})
    print("=" * 80)
    print("%s :: q=%s :: series=%s :: TOTAL=%d (showing %d)" % (label, q, skey, total, len(rows)))
    for row in rows:
        print("  [%s] obj=%-4s %s" % (row["naId"], row["objects"], (row["title"] or "")[:104]))
        if row["scope"]:
            print("        SCOPE: %s" % row["scope"][:480])
    sys.stdout.flush()
    time.sleep(1.0)

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run2.json")
with open(p, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=1)
print("\nSAVED", p)
