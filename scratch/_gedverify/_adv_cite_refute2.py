import json, collections, re
R="record"
ev=json.load(open(f"{R}/events.json",encoding="utf-8"))
src=json.load(open(f"{R}/sources.json",encoding="utf-8"))
pj=json.load(open(f"{R}/persons_joined.json",encoding="utf-8"))
new=[s for s in src if s["id"].startswith("media/394")] or src[-1:]
print("newest source record:", src[-1]["id"])
nid=src[-1]["id"]
hits=[(e["event_id"],e["type"],e.get("person_id")) for e in ev if nid in (e.get("source_ids") or [])]
print("events citing it:",hits)

# reproduce best() exactly
RANK={"CONFIRMED":3,"CONFIRMED (as written on the certificate)":3,"PROBABLE":2,"UNVERIFIED":1}
def best(evs,kind):
    c=[e for e in evs if e["type"]==kind and e.get("date")]
    if not c: return None
    c.sort(key=lambda e:(RANK.get(e.get("confidence"),0),
        {"day":3,"month":2,"year":1,"range":0}.get(e.get("date_precision"),0)),reverse=True)
    return c[0]
by=collections.defaultdict(list)
for e in ev: by[e.get("person_id")].append(e)
pids={p["id"] for p in pj}
lost_rival=[];lost_nodate=[];lost_noperson=[];kept=0
for e in ev:
    if e["type"] not in ("birth","death","burial"): continue
    n=len(e.get("source_ids") or [])
    if not n: continue
    pid=e.get("person_id")
    if pid not in pids: lost_noperson.append((e["event_id"],pid,n)); continue
    b=best(by[pid],e["type"])
    if b is None: lost_nodate.append((e["event_id"],pid,e["type"],n))
    elif b["event_id"]!=e["event_id"]: lost_rival.append((e["event_id"],pid,e["type"],n,b["event_id"]))
    else: kept+=n
print("\nkept instances:",kept)
print("lost to best() RIVAL:",sum(x[3] for x in lost_rival),lost_rival)
print("lost to NO-DATE (best returns None):",sum(x[3] for x in lost_nodate),lost_nodate)
print("lost to NO PERSON:",sum(x[2] for x in lost_noperson),lost_noperson)
