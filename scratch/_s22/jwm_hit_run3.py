import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_hit_search import prime, results
from jwm_hit_run2 import brief

prime()
base = {"op[q]": "and", "pg": "0"}

for tag, start, end in [
    ("w_iso", "1875-01-01", "1875-12-31"),
    ("w_us", "01/01/1875", "12/31/1875"),
    ("w_ts", "-2998944000", "-2967321600"),
    ("w_isoT", "1875-01-01T00:00:00", "1875-12-31T23:59:59"),
]:
    p = dict(base)
    p["q[sf6]"] = "Moore"
    p["q[sf3][operator]"] = "within"
    p["q[sf3][start]"] = start
    p["q[sf3][end]"] = end
    url, j = results(p, "d_" + tag)
    if j is not None:
        brief(j, tag, limit=8)
    print()
    time.sleep(2)
