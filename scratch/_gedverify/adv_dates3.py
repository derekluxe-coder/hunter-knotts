import json,sys,re
sys.stdout.reconfigure(encoding='utf-8')
R="C:/users/derek/hunter-knotts/"
ged=open(R+'record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
pj={p['id']:p for p in json.load(open(R+'record/persons_joined.json',encoding='utf-8'))}
htm=open(R+'out/index.html',encoding='utf-8').read()
print("1) every ABT line in the .ged")
for i,l in enumerate(ged,1):
    if ' ABT ' in l or l.endswith(' ABT'): print("   %d: %s"%(i,l))
print("\n2) every year-precision fact the emitter actually reaches (birth/death/burial), with")
print("   the machine-readable fields and the built HTML fact line for the same fact")
for pid,p in pj.items():
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('precision')=='year':
            i=htm.find(pid+'</div>')
            h=re.sub(r'<[^>]+>',' ',htm[i:i+260]) if i>=0 else '(no card)'
            h=re.sub(r'\s+',' ',h)[:110]
            print("   %s %-22s %-6s date=%r precision=%r confidence=%r"%(pid,p['name'][:22],k,f['date'],f['precision'],f['confidence']))
            print("        life_string=%r"%p.get('life_string'))
            print("        HTML:%s"%h)
print("\n3) fields for the 5: date_precision IDENTICAL ('year'); confidence differs (E0144 CONFIRMED vs 4x PROBABLE):")
ev=json.load(open(R+'record/events.json',encoding='utf-8'))
for eid in ('E0144','E0036','E0037','E0284','E0343'):
    e=[x for x in ev if x['event_id']==eid][0]
    print("   %s date=%r date_precision=%r confidence=%r"%(eid,e['date'],e['date_precision'],e['confidence']))
print("\n4) P0039's GEDCOM record in full (note what is ABSENT):")
s=[i for i,l in enumerate(ged) if l=='0 @P0039@ INDI'][0]; e=s+1
while not ged[e].startswith('0 '): e+=1
for i in range(s,e): print("   %d: %s"%(i+1,ged[i]))
print("   life_parsed=%r  birth fact=%r"%(pj['P0039']['life_parsed'],pj['P0039']['birth']))
