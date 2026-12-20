import json, os

FILES = ["scratch/_s22/_adv_nafc_pg%d.json" % i for i in range(12)]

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

rows = []
seen = set()
for f in FILES:
    if not os.path.exists(f):
        print("MISSING", f); continue
    d = json.loads(open(f, encoding="utf-8", errors="replace").read())
    res = d.get("results", [])
    print(f, "n=", len(res), "first=", res[0].get("date") if res else None,
          "last=", res[-1].get("date") if res else None)
    for r in res:
        if r.get("id") in seen:
            continue
        seen.add(r.get("id"))
        m = meta(r)
        rows.append(dict(id=r.get("id"), date=r.get("date"), paper=g(m, "Newspaper"),
                         title=g(m, "Article Title"), datestr=g(m, "Date"),
                         page=g(m, "Page"), col=g(m, "Column"),
                         persons="; ".join([x for x in (m.get("Persons Mentioned") or []) if x]),
                         summary=g(m, "Summary"), uid=g(m, "Unique ID"),
                         doi=g(m, "Day of Issue")))

print("TOTAL UNIQUE ROWS:", len(rows))
json.dump(rows, open("scratch/_s22/_adv22_nafc_allrows.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

def show(r):
    print(json.dumps(r, ensure_ascii=False))

print()
print("### ROWS DATED 10/11/1910 (any person) ###")
for r in rows:
    if r["date"] == "10/11/1910":
        show(r)

print()
print("### ROWS IN 1910 MENTIONING Stephens/Stevens ###")
for r in rows:
    if r["date"] and r["date"].endswith("/1910"):
        b = json.dumps(r, ensure_ascii=False).lower()
        if "stephens" in b or "stevens" in b:
            show(r)

print()
print("### ALL ROWS 1900-1925 whose persons contain 'stephens' ###")
for r in rows:
    d = r["date"] or ""
    if len(d) == 10:
        y = int(d[-4:])
        if 1900 <= y <= 1925 and "stephens" in (r["persons"] or "").lower():
            show(r)

print()
print("### DISTINCT 'Stephens, William...' persons anywhere in result set ###")
import re
names = {}
for r in rows:
    for p in (r["persons"] or "").split("; "):
        if p.lower().startswith("stephens, w"):
            names.setdefault(p, []).append((r["date"], r["title"], r["paper"]))
for k in sorted(names):
    print(" ", k, "count=", len(names[k]))
    for it in sorted(names[k]):
        print("      ", it)
