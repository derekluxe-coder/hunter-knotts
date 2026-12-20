import json, collections
R="C:/users/derek/hunter-knotts/record/"
pj=json.load(open(R+"persons_joined.json",encoding="utf-8"))
RANK={"CONFIRMED":3,"CONFIRMED (as written on the certificate)":3,"PROBABLE":2,"UNVERIFIED":1}
def best(evs,kind):
    c=[e for e in evs if e["type"]==kind and e.get("date")]
    if not c: return None
    c.sort(key=lambda e:(RANK.get(e.get("confidence"),0),{"day":3,"month":2,"year":1,"range":0}.get(e.get("date_precision"),0)),reverse=True)
    return c[0]
A=B=0
print("=== A. birth/death/burial event HAS sources but NO date -> best()=None, whole fact never emitted ===")
for p in pj:
    evs=p.get("events") or []
    for kind in ("birth","death","burial"):
        w=best(evs,kind)
        for e in evs:
            if e["type"]==kind and not e.get("date") and (e.get("source_ids") or []):
                A+=len(e["source_ids"])
                print(f"  {p['id']:6} {p['name'][:26]:26} {kind:7} {e['event_id']} srcs={len(e['source_ids'])} place={str(e.get('place'))[:34]!r} -> {'rival emitted' if w else 'NO FACT IN GED'}")
print("  instances:",A)
print()
print("=== B. best() rival loser (fact emitted, loser's distinct sources dropped) ===")
for p in pj:
    evs=p.get("events") or []
    for kind in ("birth","death","burial"):
        w=best(evs,kind)
        if not w: continue
        for e in evs:
            if e["type"]==kind and e.get("date") and e["event_id"]!=w["event_id"] and (e.get("source_ids") or []):
                lost=[s for s in e["source_ids"] if s not in (w.get("source_ids") or [])]
                if lost:
                    B+=len(lost)
                    print(f"  {p['id']:6} {p['name'][:26]:26} {kind:7} loser={e['event_id']} winner={w['event_id']} lost={lost}")
print("  instances:",B)
print()
print("TOTAL citation instances lost INSIDE the three emitted fact types:",A+B)
# how many b/d/b instances total, and how many emitted
tot=sum(len(e.get("source_ids") or []) for p in pj for e in (p.get("events") or []) if e["type"] in ("birth","death","burial"))
emit=sum(len(p[k]["sources"]) for p in pj for k in ("birth","death","burial") if p.get(k) and not p.get("living"))
print("b/d/b source instances in db:",tot,"| emitted as 2 SOUR (non-living):",emit)
liv=sum(len(p[k]["sources"]) for p in pj for k in ("birth","death","burial") if p.get(k) and p.get("living"))
print("suppressed by Living privacy:",liv)
