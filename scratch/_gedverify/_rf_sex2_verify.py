import json,re,sys
sys.stdout.reconfigure(encoding='utf-8')
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
E=json.load(open('record/events.json',encoding='utf-8'))
byid={p["id"]:p for p in P}; evid={e["event_id"]:e for e in E}
L=open('record/hunter-knotts.ged',encoding='utf-8').read().split("\n")
M=r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b"; F=r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b"
res=[]
for p in P:
    if p.get("living"): continue
    s=None;t=None;ev=None
    if p["ahn"] and p["ahn"][0]>1: s="M" if p["ahn"][0]%2==0 else "F"; t=1
    elif p["ahn"]==[1]: s="M"; t=1
    if s is None:
        for e in E:
            if e.get("type")!="parentage": continue
            pr=e.get("parents") or []
            if len(pr)==2:
                if pr[0]==p["name"]: s="M";t=2;break
                if pr[1]==p["name"]: s="F";t=2;break
    if s is None and ("née" in p["name"] or "nee " in p["name"]): s="F";t=3
    r4 = s is None
    if r4:
        g=p["name"].split(",")[0].split()[-1]
        for e in E:
            q=e.get("quote") or ""
            if g and g not in q: continue
            seg=q[max(0,q.find(g)-70):q.find(g)+40]
            if re.search(M,seg,re.I): s="M";t=4;ev=e["event_id"];break
            if re.search(F,seg,re.I) or re.search(g+r"in\b",q): s="F";t=4;ev=e["event_id"];break
    res.append((p,s,t,ev,r4))
print("A) _given = name.split(',')[0].split()[-1]  (build.py:333)")
print("   persons:",len(P),"| yielding a TRUE GIVEN NAME:",sum(1 for p in P if len(p['name'].split(','
 )[0].split())<2))
print("   reached tier 4:",sum(1 for r in res if r[4]),"| tier-4 SEX lines emitted:",sum(1 for r in res if r[2]==4))
print()
print("B) ownership: build.py:328 iterates the GLOBAL events list (%d events); p['events'] (built line 233) is unused"%len(E))
nf=0;bad=0;foreign_word=0
for p,s,t,ev,_ in res:
    if t!=4: continue
    own=[x["event_id"] for x in (p.get("events") or [])]
    ok = ev in own
    ln=[i+1 for i,l in enumerate(L) if l=="0 @%s@ INDI"%p["id"]][0]
    g=p["name"].split(",")[0].split()[-1]
    q=evid[ev]["quote"]; seg=q[max(0,q.find(g)-70):q.find(g)+40]
    hit=([m.group(0) for m in re.finditer(M,seg,re.I)]+[m.group(0) for m in re.finditer(F,seg,re.I)])[:1]
    print("  %s ged-line %d  '1 SEX %s'  %-28s <- %s (filed: %r)  OWN? %s"%(
        p["id"], ln+2, s, p["name"][:28], ev, evid[ev].get("person_name"), "YES" if ok else ">>> NO <<<"))
    print("        own events: %s | trigger %s in window %r"%(own or "NONE", hit, seg[:95]))
    if not ok: nf+=1
print("  -> deciding event NOT the person's own:",nf,"of 10")
print()
print("C) the one that is wrong")
i=[k for k,l in enumerate(L) if l=="0 @P0130@ INDI"][0]
for k in range(i,i+3): print("   ged line %d: %s"%(k+1,L[k]))
print("   record/events.json E0045 person_name:",repr(evid["E0045"]["person_name"]))
print()
print("D) spec check (scratch/_gedverify/ged551_text.txt:2918) SEX_VALUE := M | F | U  -- 'M' is GRAMMATICALLY VALID")
print("   GEDCOM 5.5.1 imposes no evidentiary requirement and no NAME/FAMS agreement rule -> NOT a spec defect; kind='semantic' is correct")
