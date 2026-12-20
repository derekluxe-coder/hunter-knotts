import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nafc5

OUT = os.path.dirname(os.path.abspath(__file__))

p = {"ps": 50, "pg": 0, "ip": 1, "op[q]": "and",
     "q[sf6]": "Stephens",
     "q[sf3][operator]": "within",
     "q[sf3][start]": "1887-01-01", "q[sf3][end]": "1890-12-31"}
url, code, js = nafc5.g(p)
open(os.path.join(OUT, "nafc_stephens_1887_1890.json"), "w", encoding="utf-8").write(js)
d = json.loads(js)
print("URL:", url)
print("total:", d.get("totalResults"))
for r in d.get("results", []):
    print("=" * 70)
    print(json.dumps(r, indent=1)[:4000])
