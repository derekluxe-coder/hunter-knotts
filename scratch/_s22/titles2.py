"""Enumerate EVERY title-matching file unit per surname per series, using the
ONLY pagination param that actually advances the cursor: page= (measured;
offset/from/start all silently re-serve page 1)."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nara import fetch

P = os.path.dirname(os.path.abspath(__file__))

SERIES = [
    ("REV", "300022"),
    ("1812", "564415"),
]
SURNAMES = ["Hunter", "Reynolds", "Garner", "Montgomery", "Bouse", "Bybee",
            "Crumpler", "Willis", "Jones"]


def enum_title(surname, series_naid, cap_pages=40):
    seen = {}
    total = None
    page = 1
    err = None
    while page <= cap_pages:
        params = {"title": surname, "ancestorNaId": series_naid, "limit": 20}
        if page > 1:
            params["page"] = page
        d, url = fetch(params, tries=15)
        if "__error__" in d:
            err = "ERROR %s at page %d" % (d["__error__"], page)
            break
        hits = d["body"]["hits"]
        total = hits["total"]["value"]
        got = hits["hits"]
        if not got:
            break
        new = 0
        for h in got:
            r = h["_source"]["record"]
            nid = r.get("naId")
            if nid in seen:
                continue
            new += 1
            seen[nid] = {
                "naId": nid,
                "title": r.get("title"),
                "scope": r.get("scopeAndContentNote") or "",
                "objects": len(r.get("digitalObjects") or []),
                "url": "https://catalog.archives.gov/id/%s" % nid,
            }
        if new == 0:
            break
        if len(seen) >= (total or 0):
            break
        page += 1
        time.sleep(0.4)
    return total, list(seen.values()), err


out = {}
for skey, snaid in SERIES:
    for sur in SURNAMES:
        total, rows, err = enum_title(sur, snaid)
        key = "%s|%s" % (skey, sur)
        out[key] = {"series_naid": snaid, "surname": sur, "total": total,
                    "unique": len(rows), "error": err, "rows": rows}
        print("%-16s total=%-5s unique=%-5s %s" % (key, total, len(rows), err or ""))
        sys.stdout.flush()
        time.sleep(0.4)

with open(os.path.join(P, "titles2.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("\nSAVED titles2.json")
