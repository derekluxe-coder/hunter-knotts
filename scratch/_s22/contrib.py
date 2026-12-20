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

# 1. structure of one contribution
d, url = get({"q": "pension", "limit": 1})
src = d["body"]["hits"]["hits"][0]["_source"]
print("CONTRIB _source keys:", list(src.keys()))
print(json.dumps(src, indent=1)[:1800])
