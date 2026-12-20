import json, sys, io, urllib.request, urllib.parse, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)))

def get(url, tofile=None, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research; genealogy scout)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
        code = r.status
    if tofile:
        with open(tofile, "wb") as f:
            f.write(data)
    return code, data

p = os.path.join(OUT, "loc_in_titles.json")
j = json.load(open(p, encoding="utf-8"))
print("top keys:", list(j.keys())[:20])
res = j.get("results", [])
print("n results:", len(res))
if res:
    print("sample keys:", sorted(res[0].keys()))
    for r in res[:3]:
        print("---")
        for k in ("title", "id", "partof_title", "location", "date", "url"):
            print(" ", k, "=", str(r.get(k))[:200])
