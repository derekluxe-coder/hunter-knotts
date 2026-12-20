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
    for r in rows[:150]:
        print("  -", r["date"], "|", r["title"], "|", r["paper"], "|", r["notes"])
        print("      P:", r["persons"])
    res[tag] = {"url": url, "total": total, "rows": rows}
    time.sleep(2)

# 1. every item tagged with person Moore, Harriet
show("person_moore_harriet", person="Moore, Harriet", ps=100, pages=3)
# 2. every item in the whole NAFC news collection dated 22 Jul 1889
show("date_1889_07_22", d1="1889-07-22", d2="1889-07-22", ps=100, pages=2)
# 3. every item dated 1 Aug 1889
show("date_1889_08_01", d1="1889-08-01", d2="1889-08-01", ps=100, pages=2)
# 4. any Moore person tag in 1889
show("person_moore_1889", person="Moore", d1="1889-01-01", d2="1889-12-31", ps=100, pages=3)

json.dump(res, open(os.path.join(OUT, "_adv_isl_harriet_verify.json"), "w", encoding="utf-8"), indent=1)
print("WROTE json")
