import json, re, collections
R="C:/users/derek/hunter-knotts/record/"
ev=json.load(open(R+"events.json",encoding="utf-8"))
pj=json.load(open(R+"persons_joined.json",encoding="utf-8"))
byp=collections.defaultdict(list)
for e in ev: byp[e.get("person_id")].append(e)
RANK={"CONFIRMED":3,"CONFIRMED (as written on the certificate)":3,"PROBABLE":2,"UNVERIFIED":1}
def best(evs,kind):
    c=[e for e in evs if e["type"]==kind and e.get("date")]
    if not c: return None
    c.sort(key=lambda e:(RANK.get(e.get("confidence"),0),{"day":3,"month":2,"year":1,"range":0}.get(e.get("date_precision"),0)),reverse=True)
    return c[0]
print("=== A. emitted-type events with sources but NO DATE -> whole fact dropped ===")
n=0
for p in pj:
    evs=byp.get(p["id"],[])
    for kind in ("birth","death","burial"):
        w=best(evs,kind)
        for e in evs:
            if e["type"]==kind and not e.get("date") and (e.get("source_ids") or []):
                n+=len(e["source_ids"])
                print(f"  {p['id']:6} {kind:7} {e['event_id']} srcs={len(e['source_ids'])} place={str(e.get('place'))[:40]!r} winner={'YES' if w else 'NONE->fact absent from ged'}")
print("  instances lost this way:",n)
print()
print("=== B. best() rival losers: fact IS emitted, loser's sources dropped ===")
m=0
for p in pj:
    evs=byp.get(p["id"],[])
    for kind in ("birth","death","burial"):
        w=best(evs,kind)
        if not w: continue
        for e in evs:
            if e["type"]==kind and e.get("date") and e["event_id"]!=w["event_id"] and (e.get("source_ids") or []):
                lost=[s for s in e["source_ids"] if s not in (w.get("source_ids") or [])]
                m+=len(lost)
                print(f"  {p['id']:6} {kind:7} loser={e['event_id']} winner={w['event_id']} lost={lost}")
print("  instances lost this way:",m)
print()
print("=== C. events with no resolvable person ===")
pids={p["id"] for p in pj}
for e in ev:
    if e.get("person_id") not in pids and (e.get("source_ids") or []):
        print("  ",e["event_id"],e["type"],e.get("person_id"),len(e["source_ids"]))
print()
print("TOTAL lost INSIDE emitted fact types (A+B):",n+m)
