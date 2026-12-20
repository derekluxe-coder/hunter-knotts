import json, re, os
REC = r"C:\users\derek\hunter-knotts\record"
events = json.load(open(os.path.join(REC,"events.json"), encoding="utf-8"))
ev={e["event_id"]:e for e in events}
for eid in ("E0070","E0040","E0041","E0101","E0077","E0045"):
    e=ev[eid]
    print("="*100)
    print(eid, "| type:",e.get("type"),"| person_name:",e.get("person_name"),"| person_ahn:",e.get("person_ahn"))
    print("QUOTE:", e.get("quote"))
    print("BASIS:", (e.get("basis") or "")[:300])
print("="*100)
# section B reproduction: window for token 'Bruenner' in E0077
q=ev["E0077"]["quote"]
g="Brünner"
i=q.find(g)
print("E0077 find('Brünner') =", i)
print("WINDOW:", repr(q[max(0,i-70):i+40]))
seg=q[max(0,i-70):i+40]
print("M-word:", re.findall(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", seg, re.I))
print("F-word:", re.findall(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", seg, re.I), " | -in on full quote:", bool(re.search(g+r"in\b", q)))
print("="*100)
# does any Bruenner person actually REACH E0077? order check
print("index of E0070:", [e["event_id"] for e in events].index("E0070"), " index of E0077:", [e["event_id"] for e in events].index("E0077"))
