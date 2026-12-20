import json
pj={p["id"]:p for p in json.load(open("scratch/_gedverify/adv_spec/audited_persons_joined.json",encoding="utf-8"))}
for pid in ("P0087","P0085","P0044","P0035"):
    p=pj[pid]; evs=p.get("events") or []
    evsrc=sorted({s for e in evs for s in (e.get("source_ids") or [])})
    joined=set(p["source_ids"])
    print(f"{pid} {p['name'][:42]}")
    print(f"   joined source_ids={len(joined)}  events={len(evs)}  union-of-event-src={len(evsrc)}")
    print(f"   src NOT from any event (person-level only): {len(joined-set(evsrc))}")
    print(f"   birth={bool(p.get('birth'))} death={bool(p.get('death'))} burial={bool(p.get('burial'))}")
    print(f"   event types={sorted({e.get('type') for e in evs})}")
print()
# global: of the 185 dropped links, how many are person-level vs event-level
tot=pl=0
import re
raw=[l for l in open("scratch/_gedverify/adv_spec/audited.ged",encoding="utf-8").read().split("\n") if l]
recs=[];cur=None
for l in raw:
    if l.startswith("0 "): cur=[l,[]];recs.append(cur)
    elif cur: cur[1].append(l)
indi={m.group(1):b for h,b in recs if (m:=re.match(r"^0 @(P\d+)@ INDI$",h))}
cited={p for p,b in indi.items() if any(l.startswith("2 SOUR ") for l in b)}
zero=[p for p in pj if pj[p].get("source_ids") and p in indi and p not in cited]
nev=sum(1 for p in zero if not (pj[p].get("events") or []))
print(f"of the {len(zero)} uncited-but-sourced persons, {nev} have NO attached events at all")
print(f"  -> their evidence can only ever be person-level; the emitter has no place to put it")
