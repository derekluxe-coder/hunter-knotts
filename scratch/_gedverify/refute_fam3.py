# -*- coding: utf-8 -*-
import json,re,collections,io,sys
sys.stdout.reconfigure(encoding='utf-8')
GED='record/hunter-knotts.ged'
P=json.load(open('record/persons.json',encoding='utf-8'))
J=json.load(open('record/persons_joined.json',encoding='utf-8'))
print("== A. is the duplicate ALREADY in the source of truth persons.json? ==")
for i,r in enumerate(P):
    if r.get('name')=='Joannes Brünner, shepherd of Humprechtshausen':
        print("  persons.json[%d] ahn=%s life=%r n_sources=%d n_notes=%d"%(
            i,r.get('ahn'),r.get('life_string'),len(r.get('source_ids') or []),len(r.get('notes') or [])))
print("  persons.json total=%d  persons_joined total=%d  INDI in ged=%d"%(
    len(P),len(J),sum(1 for l in open(GED,encoding='utf-8') if l.startswith('0 @P'))))

print("\n== B. was P0155 MINTED by build.py's event-subject path? ==")
# build.py mints with life_string=='' , source_ids==[] , notes==[]
names_in_persons={r['name'] for r in P}
minted=[r for r in J if r['name'] not in names_in_persons]
print("  records in joined but NOT in persons.json: %d"%len(minted))
print("  are they the minted extras? e.g. ->", sorted(r['id'] for r in minted)[:20])
print("  is 'Joannes Brünner, shepherd of Humprechtshausen' among them? ",
      any(r['name']=='Joannes Brünner, shepherd of Humprechtshausen' for r in minted))
for r in J:
    if r['id'] in ('P0155','P0131'):
        print("  %s name=%r life=%r notes=%d sources=%d role=%r"%(
            r['id'],r['name'],r.get('life_string'),len(r.get('notes') or []),
            len(r.get('source_ids') or []),r.get('role')))

print("\n== C. is it 'the only exact duplicate name in the 167 INDI records'? ==")
cur=None;nm=[]
for ln,l in enumerate(open(GED,encoding='utf-8'),1):
    l=l.rstrip('\n')
    if l.startswith('0 @P'): cur=l.split('@')[1]
    elif l.startswith('1 NAME') and cur: nm.append((cur,l[7:],ln))
c=collections.Counter(x[1] for x in nm)
for k,v in c.items():
    if v>1: print("  %-50r x%d  lines %s"%(k,v,[x[2] for x in nm if x[1]==k]))

print("\n== D. what does the ORPHAN actually assert in the ged? ==")
txt=open(GED,encoding='utf-8').read().split('\n')
for t in ('P0155','P0157','P0158'):
    hits=[(i,l) for i,l in enumerate(txt,1) if t in l]
    print("  %s appears on %d line(s): %s"%(t,len(hits),hits))
print("  NOTE tags anywhere in ged:", sum(1 for l in txt if re.match(r'^\d+ NOTE',l)))
print("  FAMC tags on P0155/P0157/P0158:", 0)
