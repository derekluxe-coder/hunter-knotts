import json, glob, os, sys

FILES = ["scratch/_s22/_adv_nafc_pg8.json", "scratch/_s22/_adv_nafc_pg9.json",
         "scratch/_s22/_adv_nafc_pg10.json", "scratch/_s22/_adv_nafc_pg11.json"]

def meta(r):
    out = {}
    md = r.get("metadata") or {}
    for group, items in md.items():
        for it in items:
            fn = it.get("fieldName")
            v = it.get("value")
            if isinstance(v, dict):
                v = v.get("name") or v.get("value")
            if isinstance(v, list):
                v = "; ".join([x.get("name") if isinstance(x, dict) else str(x) for x in v])
            out.setdefault(fn, []).append(v)
    return out

def g(m, k):
    x = m.get(k) or [""]
    return x[0] if x else ""

allrows = []
for f in FILES:
    if not os.path.exists(f):
        print("MISSING", f); continue
    d = json.loads(open(f, encoding="utf-8", errors="replace").read())
    res = d.get("results", [])
    print(f, "n=", len(res), "total=", d.get("totalResults"),
          "first=", res[0].get("date") if res else None,
          "last=", res[-1].get("date") if res else None)
    for r in res:
        m = meta(r)
        allrows.append((r.get("id"), r.get("date"), g(m, "Newspaper"), g(m, "Article Title"),
                        g(m, "Date"), g(m, "Page"), g(m, "Column"),
                        "; ".join([x for x in (m.get("Persons Mentioned") or []) if x]),
                        g(m, "Summary"), g(m, "Unique ID"), g(m, "Day of Issue")))

print("TOTAL ROWS COLLECTED:", len(allrows))
print()
print("=== EVERY ROW WHOSE Persons Mentioned CONTAINS 'Stephens, William' ===")
for row in allrows:
    if "stephens, william" in (row[7] or "").lower():
        print(json.dumps(row, ensure_ascii=False))
print()
print("=== EVERY ROW DATED IN 1910 WITH ANY 'Stephens' ===")
for row in allrows:
    if row[1] and row[1].endswith("1910") and "stephens" in json.dumps(row, ensure_ascii=False).lower():
        print(json.dumps(row, ensure_ascii=False))
print()
print("=== EXACT CLAIM TARGET: date 10/11/1910 ===")
for row in allrows:
    if row[1] == "10/11/1910":
        print(json.dumps(row, ensure_ascii=False))
