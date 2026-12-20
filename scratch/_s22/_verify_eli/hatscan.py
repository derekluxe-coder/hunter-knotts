import json, urllib.request, re, time

base = "https://indianamemory.contentdm.oclc.org/digital/api/collections/p1819coll6/items/%d/false"
hits = []
for pid in range(91923, 91975):
    try:
        with urllib.request.urlopen(base % pid, timeout=30) as r:
            d = json.load(r)
    except Exception as e:
        print(pid, "ERR", e)
        continue
    t = d.get("text") or ""
    for m in re.finditer(r"[Hh]att?on", t):
        a = max(0, m.start() - 90)
        b = min(len(t), m.end() + 90)
        hits.append((pid, d.get("pageNumber"), t[a:b].replace("\n", " ")))
    time.sleep(0.25)

print("TOTAL HATTON-ish HITS:", len(hits))
for pid, pg, ctx in hits:
    print("---", pid, "leaf", pg)
    print("   ", ctx)
