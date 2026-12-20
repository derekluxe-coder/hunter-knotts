import json
p = r"C:\users\derek\hunter-knotts\scratch\_s22\loc_weeklyreview_issues.json"
d = json.load(open(p, encoding="utf-8"))
print("pagination:", json.dumps(d.get("pagination", {}))[:600])
r = d.get("results", [])
print("n:", len(r))
for x in r:
    print(x.get("date"), "|", x.get("id"), "|", str(x.get("title"))[:90])
