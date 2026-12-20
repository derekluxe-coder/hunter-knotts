import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nafc5

OUT = os.path.dirname(os.path.abspath(__file__))
res = {}

def show(tag, **kw):
    try:
        url, total, rows = nafc5.query(tag, **kw)
    except Exception as e:
        print("ERROR", tag, repr(e)); return
    print("=" * 78)
    print("JOB:", tag, kw)
    print("URL:", url)
    print("TOTAL:", total, " shown:", len(rows))
    for r in rows[:200]:
        print("  -", r["date"], "|", r["title"], "|", r["paper"], "|", r["notes"])
        print("      P:", r["persons"])
    res[tag] = {"url": url, "total": total, "rows": rows}
    time.sleep(2)

# title-based, narrow date window around the two cited dates
show("title_obit_jul1889", title="Obituaries", d1="1889-07-01", d2="1889-08-15", ps=100, pages=2)
show("title_burial_jul1889", title="Burial Permits", d1="1889-07-01", d2="1889-08-15", ps=100, pages=2)
show("title_deaths_jul1889", title="Deaths", d1="1889-07-01", d2="1889-08-15", ps=100, pages=2)
# exact person phrase Harriet across whole collection 1885-1895 to size the base rate
show("person_harriet_1885_1895", person="Harriet", d1="1885-01-01", d2="1895-12-31", ps=100, pages=3)

json.dump(res, open(os.path.join(OUT, "_adv_isl_harriet_verify2.json"), "w", encoding="utf-8"), indent=1)
print("WROTE json")
