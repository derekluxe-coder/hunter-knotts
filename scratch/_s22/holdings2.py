import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch import get

IDS = [
    ("sn85048082", "New Albany Ledger (daily) 1881-1890"),
    ("sn84045479", "The Public Press 1881-1918"),
    ("sn84037969", "New-Albany Deutsche Zeitung 1875-1904"),
    ("sn86058076", "The Weekly Review 1881-188?"),
    ("sn85048076", "New Albany Evening Tribune 1888-1913"),
]

for lccn, label in IDS:
    url = "https://www.loc.gov/item/%s/?fo=json" % lccn
    try:
        code, data = get(url, tries=3, timeout=90)
        d = json.loads(data.decode("utf-8", "replace"))
    except Exception as e:
        print("=" * 70)
        print(label, "|", lccn, "-> ERROR", repr(e))
        time.sleep(25)
        continue
    item = d.get("item", {}) or {}
    print("=" * 70)
    print(label, "|", lccn, "|", url)
    for k in ("title", "dates_of_publication", "frequency", "medium", "notes",
              "language", "created_published", "location", "online_format"):
        v = item.get(k)
        if v:
            print("  ", k, ":", str(v)[:800])
    print("   resources:", len(d.get("resources") or []))
    time.sleep(25)
