import json, re, os
REC = r"C:\users\derek\hunter-knotts\record"
persons = json.load(open(os.path.join(REC,"persons_joined.json"), encoding="utf-8"))
events  = json.load(open(os.path.join(REC,"events.json"), encoding="utf-8"))

# rebuild person_id on events exactly as build.py does (already stored?)
print("events have person_id key:", sum(1 for e in events if "person_id" in e), "/", len(events))

rows=[]
givens=[]
for p in persons:
    if p.get("living"): continue
    _sex=None; tier=None
    if p["ahn"] and p["ahn"][0] > 1:
        _sex = "M" if p["ahn"][0] % 2 == 0 else "F"; tier=1
    elif p["ahn"] == [1]:
        _sex="M"; tier=1
    if _sex is None:
        for _e in events:
            if _e.get("type")!="parentage": continue
            _pr=_e.get("parents") or []
            if len(_pr)==2:
                if _pr[0]==p["name"]: _sex="M"; tier=2; break
                if _pr[1]==p["name"]: _sex="F"; tier=2; break
    if _sex is None and ("née" in p["name"] or "nee " in p["name"]):
        _sex="F"; tier=3
    if _sex is None:
        _given = p["name"].split(",")[0].split()[-1] if p["name"] else ""
        givens.append((p["id"],p["name"],_given))
        for _e in events:
            _q=_e.get("quote") or ""
            if _given and _given not in _q: continue
            i=_q.find(_given)
            _seg=_q[max(0,i-70): i+40]
            if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", _seg, re.I):
                _sex="M"; tier=4; rows.append((p["id"],p["name"],_given,_e.get("event_id"),_e.get("person_name"),_e.get("person_id"),_seg,"M")); break
            if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", _seg, re.I) \
               or re.search(_given+r"in\b", _q):
                _sex="F"; tier=4; rows.append((p["id"],p["name"],_given,_e.get("event_id"),_e.get("person_name"),_e.get("person_id"),_seg,"F")); break
    if tier==4 or (_sex is None and any(g[0]==p["id"] for g in givens)):
        pass
print("individuals that REACHED tier 4 (fired or abstained):", len(givens))
print("tier-4 SEX lines emitted:", len(rows))
print()
for r in rows:
    pid,nm,gv,eid,epn,epid,seg,sx = r
    own = (epid==pid)
    print(f"{pid} {nm!r} given={gv!r} -> SEX {sx} via {eid} person_name={epn!r} person_id={epid} OWNED={'YES' if own else 'NO'}")
    print(f"    WINDOW: {seg!r}")
own_ev = {}
for e in events: own_ev.setdefault(e.get("person_id"),[]).append(e.get("event_id"))
print()
for r in rows:
    pid=r[0]
    print(pid, "own events:", own_ev.get(pid) or "NONE")
