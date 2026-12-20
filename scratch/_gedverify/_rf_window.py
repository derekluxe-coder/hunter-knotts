import json,re,sys
sys.stdout.reconfigure(encoding='utf-8')
persons={p["id"]:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
events ={e["event_id"]:e for e in json.load(open('record/events.json',encoding='utf-8'))}
rows=[("P0164","M","E0070"),("P0128","M","E0040"),("P0129","F","E0041"),("P0105","M","E0101"),
      ("P0130","M","E0070"),("P0131","M","E0070"),("P0132","M","E0040"),
      ("P0134","M","E0070"),("P0137","M","E0077"),("P0158","M","E0101")]
M=r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b"
F=r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b"
INR=r"in\b"
for pid,sex,eid in rows:
    p=persons[pid]; q=events[eid].get("quote") or ""
    g=p["name"].split(",")[0].split()[-1]
    seg=q[max(0,q.find(g)-70): q.find(g)+40]
    mh=[m.group(0) for m in re.finditer(M,seg,re.I)]
    fh=[m.group(0) for m in re.finditer(F,seg,re.I)]
    inr=bool(re.search(g+INR,q))
    print("--- %s %r  _given=%r -> SEX %s via %s" % (pid,p['name'],g,sex,eid))
    print("    WINDOW: %r" % seg)
    print("    M-hit=%s  F-hit=%s  surname+in rule=%s" % (mh,fh,inr))
print()
print("=== the E0077 straddle the finding quotes ===")
q=events["E0077"]["quote"]; g="Brünner"
seg=q[max(0,q.find(g)-70): q.find(g)+40]
print("WINDOW: %r" % seg)
print("M-word: %s   F-word: %s" % ([m.group(0) for m in re.finditer(M,seg,re.I)],
                                   [m.group(0) for m in re.finditer(F,seg,re.I)]))
