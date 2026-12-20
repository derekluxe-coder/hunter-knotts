import json, os, re

OUT = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(OUT, "loc_dir_floyd.json"), encoding="utf-8"))
want = ["sn85048082", "sn84045481", "sn84045479", "sn84037969", "sn86058076",
        "sn85048076", "sn85048077", "sn89099051", "sn89099052"]
for r in d.get("results", []):
    rid = r.get("id") or ""
    m = re.search(r"/item/([^/]+)/", rid)
    lccn = m.group(1) if m else ""
    if lccn in want:
        print("=" * 70)
        print(r.get("title"))
        print("  id:", rid)
        for k in ("date", "dates", "description", "medium", "notes", "language",
                  "location", "online_format", "partof", "subject", "type", "item"):
            v = r.get(k)
            if v:
                print("  %-14s %s" % (k + ":", str(v)[:700]))
