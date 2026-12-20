import json, collections
pj = json.load(open("record/persons_joined.json", encoding="utf-8"))
srcs = json.load(open("record/sources.json", encoding="utf-8"))
sids = set(s["id"] for s in srcs)
print("sources.json records:", len(srcs))
by = {p["id"]: p for p in pj}
for t in ("P0087","P0085","P0086","P0044","P0160","P0042","P0035"):
    p = by[t]
    got = p["source_ids"]
    real = [s for s in got if s in sids]
    print("%s %-30.30s source_ids=%d of which exist in sources.json=%d  birth=%s death=%s buri=%s events=%d" % (
        t, p["name"], len(got), len(real),
        bool(p.get("birth")), bool(p.get("death")), bool(p.get("burial")), len(p.get("events") or [])))
    print("     event types:", collections.Counter(e.get("type") for e in (p.get("events") or [])))
# global: how many of the 97 have sources that all exist
