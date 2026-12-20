import sys, os, json, time, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nafc5

OUT = os.path.dirname(os.path.abspath(__file__))
NB = os.path.join(OUT, "nb1888")
os.makedirs(NB, exist_ok=True)


def val(e):
    v = e.get("value")
    if isinstance(v, list):
        return "; ".join(x.get("name", "") for x in v if isinstance(x, dict))
    if isinstance(v, dict):
        return v.get("name", "")
    return v


# 1. save the exact target record
P_TARGET = {"ps": 50, "pg": 0, "ip": 1, "op[q]": "and", "q[sf6]": "Stephens",
            "q[sf3][operator]": "within",
            "q[sf3][start]": "1888-01-01", "q[sf3][end]": "1888-12-31"}
url, code, js = nafc5.g(P_TARGET)
open(os.path.join(NB, "nafc_index_stephens_1888.json"), "w", encoding="utf-8").write(js)
d = json.loads(js)
print("TARGET URL:", url, "HTTP", code, "total", d.get("totalResults"))
for r in d.get("results", []):
    if r.get("id") == 1374595:
        open(os.path.join(NB, "nafc_index_record_1374595.json"), "w", encoding="utf-8").write(
            json.dumps(r, indent=1))
        print("SAVED record 1374595")
        print(json.dumps({k: r.get(k) for k in ("id", "name", "title", "date", "type", "groupName", "assets")}, indent=1))
        md = r.get("metadata", {})
        for k, lst in md.items():
            for e in lst:
                print("   FIELD %-20s = %s" % (e.get("fieldName"), val(e)))
time.sleep(2)

# 2. coverage tally for January 1888
tally = collections.Counter()
dates = collections.Counter()
allrows = []
pg = 0
while True:
    p = {"ps": 200, "pg": pg, "ip": 1, "op[q]": "and", "ob": "date", "o": "asc",
         "q[sf3][operator]": "within",
         "q[sf3][start]": "1888-01-01", "q[sf3][end]": "1888-01-31"}
    u2, c2, j2 = nafc5.g(p)
    dd = json.loads(j2)
    tot = dd.get("totalResults")
    res = dd.get("results", [])
    if not res:
        break
    for r in res:
        md = r.get("metadata", {})
        paper = ""
        for e in md.get("publisher", []):
            paper = val(e)
        tally[paper] += 1
        dates[r.get("date")] += 1
        allrows.append({"date": r.get("date"), "title": r.get("title"), "paper": paper,
                        "persons": "; ".join(val(e) for e in md.get("people_mentioned", [])),
                        "summary": "; ".join(str(val(e)) for e in md.get("description", []))})
    pg += 1
    if len(allrows) >= (tot or 0) or pg > 25:
        break
    time.sleep(2)

print()
print("JANUARY 1888 INDEX ENTRIES total reported:", tot, " collected:", len(allrows))
print("BY PAPER:")
for k, v in tally.most_common():
    print("   %-40s %d" % (k, v))
print("DISTINCT ISSUE DATES:", len(dates))
print("   ", sorted(dates.keys()))
json.dump(allrows, open(os.path.join(NB, "nafc_index_jan1888_all.json"), "w", encoding="utf-8"), indent=1)
