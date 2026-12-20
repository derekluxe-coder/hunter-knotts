import json, os, sys, urllib.parse, subprocess, time

BASE = "https://catalog.archives.gov/proxy/contributions/search"
P = os.path.dirname(os.path.abspath(__file__))

def get(params, tries=15):
    url = BASE + "?" + urllib.parse.urlencode(params)
    for i in range(tries):
        p = subprocess.run(["curl", "-s", "--max-time", "90", url], capture_output=True)
        if p.stdout[:1] == b"{":
            return json.loads(p.stdout.decode("utf-8", "replace")), url
        time.sleep(min(1.0 * (i + 1), 6.0))
    return {"__error__": "non-JSON"}, url


def dump(naid, label):
    allrows = []
    offset = 0
    while True:
        d, url = get({"naId": naid, "limit": 20, "offset": offset})
        if "__error__" in d:
            print("ERROR at offset", offset); break
        hits = d["body"]["hits"]
        total = hits["total"]["value"]
        got = hits["hits"]
        if not got:
            break
        for h in got:
            allrows.append(h["_source"]["record"])
        offset += len(got)
        if offset >= total:
            break
        time.sleep(0.5)
    out = os.path.join(P, "contrib_%s.json" % naid)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(allrows, f, indent=1)
    print("#" * 84)
    print("%s  naId=%s  -> %d contributions  (saved %s)" % (label, naid, len(allrows), out))
    tr = [r for r in allrows if r.get("contributionType") == "transcription"]
    tg = [r for r in allrows if r.get("contributionType") == "tag"]
    cm = [r for r in allrows if r.get("contributionType") == "comment"]
    print("   transcriptions=%d tags=%d comments=%d" % (len(tr), len(tg), len(cm)))
    print("   TAGS:", ", ".join(sorted(set((t.get("contribution") or "") for t in tg))))
    for r in cm:
        print("   COMMENT obj=%s: %s" % ((r.get("target") or {}).get("objectId"), r.get("contribution")))
    tr.sort(key=lambda r: str((r.get("target") or {}).get("objectId")))
    for r in tr:
        oid = (r.get("target") or {}).get("objectId")
        print("-" * 80)
        print("   TRANSCRIPTION objectId=%s  by=%s  at=%s" % (
            oid, (r.get("contributor") or {}).get("userName"), r.get("createdAt")))
        print(r.get("contribution"))
    return allrows


if __name__ == "__main__":
    for naid, label in [(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "")]:
        dump(naid, label)
