import json, os, sys, urllib.parse, subprocess, time

BASE = "https://catalog.archives.gov/proxy/contributions/search"

def get(params, tries=5):
    url = BASE + "?" + urllib.parse.urlencode(params)
    for i in range(tries):
        p = subprocess.run(["curl", "-s", "--max-time", "90", url], capture_output=True)
        if p.stdout[:1] == b"{":
            return json.loads(p.stdout.decode("utf-8", "replace")), url
        time.sleep(1.0 * (i + 1))
    return {"__error__": "non-JSON"}, url

TARGETS = [
    ("CONTROL known-good", "53787761"),
    ("Adam Bouse 1812", "127528586"),
    ("Archibald Montgomery 1812 Ind", "187020724"),
    ("Archibald Montgomery 1812 Navy", "187020622"),
    ("Enoch Garner 1812 Ohio", "186445135"),
    ("Matthew Jones 1812 Ohio", "187192848"),
    ("Matthew Jones RevWar R.5728 NC", "144082879"),
    ("Matthew Jones RevWar R.5729 NC", "144082900"),
    ("Matthew Jones RevWar S.32348 Va", "144083340"),
    ("Neilly Bybee W.8184", "54133232"),
    ("Pleasant Bybee W.18687", "54133297"),
]

for label, naid in TARGETS:
    d, url = get({"naId": naid, "limit": 10})
    if "__error__" in d:
        print("%-32s ERROR" % label); continue
    hits = d["body"]["hits"]
    total = hits["total"]["value"]
    print("%-32s naId=%-10s contributions=%d" % (label, naid, total))
    for h in hits["hits"][:10]:
        r = h["_source"]["record"]
        print("    [%s] obj=%s :: %s" % (r.get("contributionType"),
              (r.get("target") or {}).get("objectId"),
              (r.get("contribution") or "")[:220].replace("\n", " / ")))
    time.sleep(0.6)
