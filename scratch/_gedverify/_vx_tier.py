#!/usr/bin/env python3
# Independent replication of build.py lines 296-338 (the SEX tier ladder),
# applied to record/persons_joined.json + record/events.json, then matched
# against the SEX lines actually present in record/hunter-knotts.ged.
import json, re, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
R = r"C:\users\derek\hunter-knotts"
persons = json.load(open(R+r"\record\persons_joined.json", encoding="utf-8"))
events  = json.load(open(R+r"\record\events.json", encoding="utf-8"))

tier, sexof = {}, {}
for p in persons:
    if p.get("living"):
        tier[p["id"]] = "0-living"; sexof[p["id"]] = "U"; continue
    _sex=None; t=None
    if p["ahn"] and p["ahn"][0] > 1: _sex = "M" if p["ahn"][0]%2==0 else "F"; t="1-ahn"
    elif p["ahn"] == [1]: _sex="M"; t="1-ahn"
    if _sex is None:
        for _e in events:
            if _e.get("type") != "parentage": continue
            _pr = _e.get("parents") or []
            if len(_pr)==2:
                if _pr[0]==p["name"]: _sex="M"; t="2-parentage:"+_e["event_id"]; break
                if _pr[1]==p["name"]: _sex="F"; t="2-parentage:"+_e["event_id"]; break
    if _sex is None and ("née" in p["name"] or "nee " in p["name"]):
        _sex="F"; t="3-nee"
    if _sex is None:
        _given = p["name"].split(",")[0].split()[-1] if p["name"] else ""
        for _e in events:
            _q = _e.get("quote") or ""
            if _given and _given not in _q: continue
            _seg = _q[max(0,_q.find(_given)-70): _q.find(_given)+40]
            if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", _seg, re.I):
                _sex="M"; t="4-quote:"+_e["event_id"]; break
            if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", _seg, re.I) \
               or re.search(_given+r"in\b", _q):
                _sex="F"; t="4-quote:"+_e["event_id"]; break
    tier[p["id"]] = t or "none"; sexof[p["id"]] = _sex

# --- what the .ged actually contains
L = open(R+r"\record\hunter-knotts.ged", encoding="utf-8").read().split("\n")
ged, cur = {}, None
for i,l in enumerate(L,1):
    m = re.fullmatch(r"0 @(P\d{4})@ INDI", l)
    if m: cur=m.group(1)
    elif l.startswith("0 "): cur=None
    elif cur and l.startswith("1 SEX "): ged[cur]=(i,l[6:])

print("GED SEX lines:", len(ged), " replicated non-None:", sum(1 for v in sexof.values() if v))
mism=[(k,sexof.get(k),v) for k,v in ged.items() if sexof.get(k)!=v[1]]
print("replication mismatches vs .ged:", mism or "NONE -> replication is exact")

c=collections.Counter(tier[k].split(":")[0] for k in ged)
print("tier tally over the 150 emitted SEX lines:", dict(sorted(c.items())))
print()
by={}
for k in ged: by.setdefault(tier[k].split(":")[0],[]).append(k)
P={p["id"]:p for p in persons}
for t in ("2-parentage","3-nee","4-quote"):
    print("=== %s : %d ===" % (t, len(by.get(t,[]))))
    for pid in sorted(by.get(t,[])):
        nev=len(P[pid].get("events") or [])
        print("   %s line %-5d SEX %s  %-48r joined-events=%d  rule=%s"
              % (pid, ged[pid][0], ged[pid][1], P[pid]["name"], nev, tier[pid]))
    print()
