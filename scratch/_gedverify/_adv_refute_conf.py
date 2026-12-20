import json,re,collections
P=json.load(open('record/persons.json',encoding='utf-8'))
PJ=json.load(open('record/persons_joined.json',encoding='utf-8'))
E=json.load(open('record/events.json',encoding='utf-8'))
G=open('record/hunter-knotts.ged',encoding='utf-8').read(); L=G.split('\n')
print("[1] TAGS  QUAY=%d  NOTE=%d  INDI=%d"%(
 sum(1 for l in L if re.match(r'^\d+ QUAY\b',l)),
 sum(1 for l in L if re.match(r'^\d+ NOTE\b',l)),
 sum(1 for l in L if re.match(r'^0 @\w+@ INDI$',l))))
fc=collections.Counter()
for p in PJ:
    if p.get('living'): continue
    for k in ('birth','death','burial'):
        if p.get(k): fc[p[k].get('confidence')]+=1
print("[2] FACT-LEVEL (strand a) emitted=%d %s"%(sum(fc.values()),dict(fc)))
a={p['id'] for p in PJ if not p.get('living') for k in ('birth','death','burial')
   if p.get(k) and not str(p[k].get('confidence')).startswith('CONFIRMED')}
print("    strictly non-CONFIRMED facts=32 -> individuals=%d"%len(a))
c=collections.Counter(p.get('confidence') for p in P)
print("[3] PERSON-LEVEL (strand b) persons.json tally=%s"%dict(c))
print("    GRADED = %d  (finding's prose says 117 -> FALSE)"%sum(v for k,v in c.items() if k))
ahn2={}
for p in PJ:
    for x in (p.get('ahn') or []): ahn2.setdefault(x,p['id'])
b=set()
for p in P:
    if p.get('confidence') in (None,'CONFIRMED'): continue
    for x in (p.get('ahn') or []):
        if x in ahn2: b.add(ahn2[x]); break
print("    non-CONFIRMED persons -> INDI = %d ; UNION a|b = %d of 167"%(len(b),len(a|b)))
print("[4] IS STRAND b A REAL SIGNAL?")
print("    ahn 1 Derek Michael Hunter (the compiler himself) graded:",
      [p.get('confidence') for p in P if (p.get('ahn') or [])==[1]][0])
for t in (164,165):
    q=[p for p in P if (p.get('ahn') or [])==[t]][0]
    print("    ahn %d %-22s grade=%-10s notes=%d chars"%(t,q['name'],q.get('confidence'),len(" ".join(q.get('notes') or []))))
print("[5] THE 'WORST CASE' F0050 IN events.json:")
for e in E:
    if e.get('event_id') in ('E0012','E0063','E0064','E0067','E0069'):
        print("    %s %-12s ahn %-4s %s  src=%s"%(e['event_id'],e['type'],e.get('person_ahn'),e.get('confidence'),(e.get('source_ids') or [''])[0][:52]))
        print("        \"%s\""%(e.get('quote') or '')[:96].replace('\n',' '))
print("[6] DOES SOUR STAND IN FOR CONFIDENCE? per (grade, has-SOUR):")
t=collections.Counter()
for p in PJ:
    if p.get('living'): continue
    for k in ('birth','death','burial'):
        if p.get(k): t[(str(p[k].get('confidence')).split(' ')[0],bool(p[k].get('sources')))]+=1
for k,v in sorted(t.items()): print("      ",k,v)
