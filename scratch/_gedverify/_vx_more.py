#!/usr/bin/env python3
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
R = r"C:\users\derek\hunter-knotts"
pj = json.load(open(R+r"\record\persons_joined.json", encoding="utf-8"))
praw = json.load(open(R+r"\record\persons.json", encoding="utf-8"))
events = json.load(open(R+r"\record\events.json", encoding="utf-8"))
P={p["id"]:p for p in pj}

print("=== raw persons.json entries for the 5 'no event' women ===")
for nm in ("Anna Bäumlein, née Seel","Agnes Brünner, née Heinlein","Mildred Bybee, née Wright",
           "Josephine Waits (née Walker)","Anna Eades (née Walker)"):
    hit=[p for p in praw if p.get("name")==nm] or [p for p in pj if p.get("name")==nm]
    for p in hit:
        print("---", p.get("id"), repr(p["name"]), "ahn=",p.get("ahn"))
        print("    kin_raw:", repr(p.get("kin_raw")))
        print("    life_string:", repr(p.get("life_string")))
        print("    notes:", json.dumps(p.get("notes"), ensure_ascii=False)[:600])
        print("    source_ids:", p.get("source_ids"))

print()
print("=== is there a SECOND INDI for Mildred / for these women? ===")
for p in pj:
    if re.search(r"Mildred|Waits|Eades|Seel|Heinlein", p["name"]):
        print("   ", p["id"], repr(p["name"]), "events=",len(p.get("events") or []))

print()
print("=== tier-4: is the matched event one of the person's OWN joined events? ===")
def tier4(p):
    _given = p["name"].split(",")[0].split()[-1] if p["name"] else ""
    for _e in events:
        _q = _e.get("quote") or ""
        if _given and _given not in _q: continue
        _seg = _q[max(0,_q.find(_given)-70): _q.find(_given)+40]
        if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", _seg, re.I): return "M",_e["event_id"]
        if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", _seg, re.I) or re.search(_given+r"in\b", _q): return "F",_e["event_id"]
    return None,None
for pid in ("P0105","P0128","P0129","P0130","P0131","P0132","P0134","P0137","P0158","P0164"):
    p=P[pid]; s,eid = tier4(p)
    own = [e["event_id"] for e in (p.get("events") or [])]
    print("   %s %-42r matched=%s own_events=%s OWN? %s" % (pid, p["name"], eid, own, eid in own))
