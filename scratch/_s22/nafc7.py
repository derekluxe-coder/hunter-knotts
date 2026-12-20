import json, os

OUT = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(OUT, "nafc_stephens_1887_1890.json"), encoding="utf-8"))
print("total:", d.get("totalResults"))


def val(e):
    v = e.get("value")
    if isinstance(v, list):
        return "; ".join(x.get("name", "") for x in v if isinstance(x, dict))
    if isinstance(v, dict):
        return v.get("name", "")
    return v


rows = []
for r in d.get("results", []):
    md = r.get("metadata", {})
    rec = {"id": r.get("id"), "date": r.get("date"), "title": r.get("title"),
           "assets": len(r.get("assets") or []),
           "iiif": r.get("iiifManifestUrl"),
           "thumb": (r.get("thumbnailFile") or "")}
    for k, lst in md.items():
        for e in lst:
            rec.setdefault(e.get("fieldName"), []).append(val(e))
    rows.append(rec)

rows.sort(key=lambda x: (x["date"][6:10], x["date"][0:2], x["date"][3:5]))
for rec in rows:
    print("-" * 70)
    print("DATE:", rec["date"], " id:", rec["id"], " assets:", rec["assets"], " thumb:", rec["thumb"])
    for k in ("Newspaper", "Article Title", "Date", "Day of Issue", "Page", "Section",
              "Column", "Persons Mentioned", "Summary", "Unique ID"):
        if k in rec:
            print("   %-18s %s" % (k + ":", "; ".join(str(x) for x in rec[k])))
    print("   iiif:", rec["iiif"])
