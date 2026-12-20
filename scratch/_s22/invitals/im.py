import json, os, time, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
H = {"User-Agent": "Mozilla/5.0 (research)"}
ROOT = "https://indianamemory.contentdm.oclc.org"


def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=H)
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(2)


seen = {}
start = 1
tot = None
for _ in range(20):
    d = get(ROOT + "/digital/api/collections?startIndex=%d" % start)
    tot = d["totalCollections"]
    cards = d["cards"]
    if not cards:
        break
    newc = 0
    for c in cards:
        if c["alias"] not in seen:
            seen[c["alias"]] = c
            newc += 1
    start += len(cards)
    if newc == 0 or len(seen) >= tot:
        break
    time.sleep(0.4)

print("totalCollections reported:", tot, " distinct listed:", len(seen))
for a in sorted(seen, key=lambda x: seen[x].get("title") or ""):
    c = seen[a]
    print("  %-24s %s" % (a, (c.get("title") or "")[:90]))
json.dump(list(seen.values()), open(os.path.join(OUT, "im_collections_list.json"), "w", encoding="utf-8"), indent=1)
