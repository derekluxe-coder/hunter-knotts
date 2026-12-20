import json, re
ged = open('record/hunter-knotts.ged', encoding='utf-8-sig').read().split('\n')
p  = json.load(open('record/persons.json', encoding='utf-8'))
pj = json.load(open('record/persons_joined.json', encoding='utf-8'))

print("C1  finding: 'the only exact duplicate name in the 167 INDI records'")
import collections
cur=None; byname=collections.defaultdict(list)
for i,l in enumerate(ged,1):
    m=re.match(r'^0 @(\w+)@ INDI$', l)
    if m: cur=m.group(1)
    elif re.match(r'^0 @', l): cur=None
    elif cur and l.startswith('1 NAME '): byname[l].append((cur,i))
for n,ks in byname.items():
    if len(ks)>1: print("     DUP:", repr(n), ks)

print()
print("C2  finding kind=fidelity: does the .ged disagree with record/persons.json?")
hits=[(i,r.get('ahn'),r.get('life_string')) for i,r in enumerate(p)
      if r.get('name')=='Joannes Brünner, shepherd of Humprechtshausen']
print("     persons.json entries with that EXACT name:", len(hits), hits)

print()
print("C3  finding: P0155 'minted by the event-subject path (build.py:186-191)'")
for r in pj:
    if r['id'] in ('P0155','P0160'):
        print("    ", r['id'], "ahn", r['ahn'], "life", repr(r['life_string']),
              "| src", len(r['source_ids']), "| notes", len(r['notes']),
              "| matches a persons.json entry:",
              any(q.get('name')==r['name'] and q.get('life_string')==r['life_string'] for q in p))

print()
print("C4  finding: 'P0157, P0158 whose parentage resolves to the wrong copy'")
for x in ('P0157','P0158'):
    s=[i for i,l in enumerate(ged,1) if l==f'0 @{x}@ INDI'][0]
    body=[]
    for j in range(s, len(ged)):
        if j>s-1 and ged[j].startswith('0 @') and j!=s-1: break
        body.append((j+1,ged[j]))
    print("    ", x, body[:6])
print("     FAMC lines mentioning P0155 or P0160 as a parent:",
      [l for l in ged if l in ('1 HUSB @P0155@','1 WIFE @P0155@')] or "NONE for P0155")
