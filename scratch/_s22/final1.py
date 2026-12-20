import sys, os, json, time, datetime, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nafc5

OUT = os.path.dirname(os.path.abspath(__file__))
NB = os.path.join(OUT, "nb1888")

print("16 Jan 1888 weekday:", datetime.date(1888, 1, 16).strftime("%A"))
print("15 Jan 1888 weekday:", datetime.date(1888, 1, 15).strftime("%A"))

# Public Press entries in Jan 1888
rows = json.load(open(os.path.join(NB, "nafc_index_jan1888_all.json"), encoding="utf-8"))
print("\n-- Public Press entries Jan 1888 --")
for r in rows:
    if "Public Press" in (r["paper"] or ""):
        print("  ", r["date"], "|", r["title"], "|", r["persons"], "|", r["summary"][:200])

print("\n-- every Jan 1888 entry on 01/16 and 01/17 --")
for r in rows:
    if r["date"] in ("01/16/1888", "01/17/1888", "01/18/1888", "01/19/1888"):
        print("  ", r["date"], "|", r["title"], "|", r["paper"], "|", r["persons"], "|", r["summary"][:160])


def val(e):
    v = e.get("value")
    if isinstance(v, list):
        return "; ".join(x.get("name", "") for x in v if isinstance(x, dict))
    if isinstance(v, dict):
        return v.get("name", "")
    return v


# all index entries whose Persons Mentioned contains W. H. Stephens / William Stephens
print("\n-- scan: persons containing 'Stephens' with W/William, all years --")
seen = 0
for pg in range(0, 25):
    p = {"ps": 200, "pg": pg, "ip": 1, "op[q]": "and", "ob": "date", "o": "asc",
         "q[sf6]": "Stephens"}
    try:
        u, c, js = nafc5.g(p)
    except Exception as e:
        print("  fetch error page", pg, repr(e)); break
    d = json.loads(js)
    res = d.get("results", [])
    if not res:
        break
    tot = d.get("totalResults")
    for r in res:
        md = r.get("metadata", {})
        persons = "; ".join(str(val(e)) for e in md.get("people_mentioned", []))
        if re.search(r"Stephens,\s*(Mrs\.?\s*)?(W\.?\s*H|William|Wm)", persons, re.I):
            paper = "; ".join(str(val(e)) for e in md.get("publisher", []))
            notes = "; ".join("%s=%s" % (e.get("fieldName"), e.get("value")) for e in md.get("notes", []))
            summ = "; ".join(str(val(e)) for e in md.get("description", []))
            print("  *", r.get("date"), "|", r.get("title"), "|", paper, "|", notes, "| P:", persons, "| S:", summ[:220])
            seen += 1
    if (pg + 1) * 200 >= (tot or 0):
        break
    time.sleep(2)
print("  matches:", seen, " of total", tot)
