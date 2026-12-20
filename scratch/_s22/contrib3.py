import json, os, sys, urllib.parse, subprocess, time

BASE = "https://catalog.archives.gov/proxy/contributions/search"

def get(params, tries=15):
    url = BASE + "?" + urllib.parse.urlencode(params)
    for i in range(tries):
        p = subprocess.run(["curl", "-s", "--max-time", "90", url], capture_output=True)
        if p.stdout[:1] == b"{":
            return json.loads(p.stdout.decode("utf-8", "replace")), url
        time.sleep(min(1.0 * (i + 1), 6.0))
    return {"__error__": "non-JSON"}, url

TARGETS = [
    ("John Hunter S.15897 Va", "144030762"),
    ("John Hunter R.5404 Va", "144030911"),
    ("John Hunter W.432 Va (Ann)", "144030820"),
    ("John Hunter W.8957 Va (Ruth)", "144030857"),
    ("Thomas Hunter S.4411 NC", "196076110"),
    ("Thomas Hunter S.2639 NC", "196076097"),
    ("Thomas Reynolds R.9077 Va", "196481341"),
    ("Thomas Reynolds W.6104 Md", "196482033"),
    ("Thomas Reynolds W.17524 RI", "196481533"),
    ("Matthew Jones R.5728 NC", "144082879"),
    ("Matthew Jones S.32348 Va", "144083340"),
    ("Isham Lane S.13705 (JHunter wit)", "196147500"),
    ("Mathias Lambert W.1784 (JHunter wit)", "196142788"),
    ("Oswald Townsend W.605 (Madison KY)", "111409034"),
]

for label, naid in TARGETS:
    d, url = get({"naId": naid, "limit": 20})
    if "__error__" in d:
        print("%-38s ERROR" % label); continue
    hits = d["body"]["hits"]
    total = hits["total"]["value"]
    types = {}
    for h in hits["hits"]:
        t = h["_source"]["record"].get("contributionType")
        types[t] = types.get(t, 0) + 1
    print("%-38s naId=%-11s contributions=%-4d %s" % (label, naid, total, types))
    time.sleep(0.5)
