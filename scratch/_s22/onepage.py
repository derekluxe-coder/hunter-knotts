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

q = sys.argv[1]
want_obj = sys.argv[2] if len(sys.argv) > 2 else None
d, url = get({"q": q, "limit": 20})
print("URL:", url)
hits = d["body"]["hits"]
print("TOTAL:", hits["total"]["value"])
for h in hits["hits"]:
    r = h["_source"]["record"]
    oid = str((r.get("target") or {}).get("objectId"))
    if want_obj and oid != want_obj:
        continue
    print("=" * 80)
    print("type=%s naId=%s objectId=%s" % (r.get("contributionType"),
          (r.get("target") or {}).get("naId"), oid))
    print(r.get("contribution"))
