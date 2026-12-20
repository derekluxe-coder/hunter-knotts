"""Enumerate EVERY title-matching file unit for each surname in each pension
series, paginated to exhaustion. This is the enumerable-coverage pass."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nara import fetch

P = os.path.dirname(os.path.abspath(__file__))

SERIES = [
    ("REV", "300022", "Case Files of Pension and Bounty-Land Warrant Applications Based on Revolutionary War Service"),
    ("1812", "564415", "War of 1812 Pension and Bounty Land Warrant Application Files"),
]

SURNAMES = ["Hunter", "Reynolds", "Garner", "Montgomery", "Bouse", "Bybee", "Crumpler", "Willis"]


def enumerate_title(surname, series_naid):
    rows = []
    offset = 0
    total = None
    while True:
        params = {"title": surname, "ancestorNaId": series_naid, "limit": 20}
        if offset:
            params["offset"] = offset
        d, url = fetch(params, tries=15)
        if "__error__" in d:
            return total, rows, "ERROR %s at offset %d" % (d["__error__"], offset)
        hits = d["body"]["hits"]
        total = hits["total"]["value"]
        got = hits["hits"]
        if not got:
            break
        for h in got:
            r = h["_source"]["record"]
            rows.append({
                "naId": r.get("naId"),
                "title": r.get("title"),
                "scope": r.get("scopeAndContentNote") or "",
                "objects": len(r.get("digitalObjects") or []),
                "url": "https://catalog.archives.gov/id/%s" % r.get("naId"),
            })
        offset += len(got)
        if offset >= total or offset >= 500:
            break
        time.sleep(0.4)
    return total, rows, None


out = {}
for skey, snaid, sname in SERIES:
    for sur in SURNAMES:
        total, rows, err = enumerate_title(sur, snaid)
        key = "%s|%s" % (skey, sur)
        out[key] = {"series": sname, "series_naid": snaid, "surname": sur,
                    "total": total, "retrieved": len(rows), "error": err,
                    "rows": rows}
        print("%-14s total=%-5s retrieved=%-5s %s" % (key, total, len(rows), err or ""))
        sys.stdout.flush()
        time.sleep(0.5)

with open(os.path.join(P, "titles.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("\nSAVED titles.json")
