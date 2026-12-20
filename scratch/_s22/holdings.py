import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch import get

IDS = [
    ("sn85048082", "The New Albany Ledger 1881-1890"),
    ("sn84045481", "The New Albany Weekly Ledger 1881-1921"),
    ("sn84045479", "The Public Press 1881-1918"),
    ("sn84037969", "New-Albany Deutsche Zeitung 1875-1904"),
    ("sn86058076", "The Weekly Review 1881-188?"),
    ("sn85048076", "New Albany Evening Tribune 1888-1913"),
    ("sn85048077", "New Albany Weekly Tribune 1888-1937"),
    ("sn89099051", "The Saturday Herald 18??-1???"),
    ("sn89099052", "Home Organizer 18??-1???"),
]

out = {}
for lccn, label in IDS:
    url = "https://www.loc.gov/item/%s/?fo=json" % lccn
    try:
        code, data = get(url)
        d = json.loads(data.decode("utf-8", "replace"))
    except Exception as e:
        print(lccn, "ERROR", repr(e))
        continue
    item = d.get("item", {}) or {}
    print("=" * 70)
    print(label, "|", lccn, "|", url)
    for k in ("title", "date", "dates_of_publication", "frequency", "medium",
              "notes", "language", "place_of_publication", "other_title",
              "created_published", "repository", "location"):
        v = item.get(k)
        if v:
            print("  ", k, ":", str(v)[:600])
    res = d.get("resources") or []
    print("   resources:", len(res))
    hold = d.get("holdings") or item.get("holdings")
    if hold:
        print("   HOLDINGS:", json.dumps(hold)[:2500])
    out[lccn] = d
    time.sleep(1.5)

json.dump({k: {"keys": list(v.keys())} for k, v in out.items()},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "holdings_keys.json"), "w"), indent=1)
