# -*- coding: utf-8 -*-
import json, re, io, sys
sys.stdout.reconfigure(encoding='utf-8')
G='record/hunter-knotts.ged'
L=open(G,encoding='utf-8').read().split('\n')
pj={r['id']:r for r in json.load(open('record/persons_joined.json',encoding='utf-8'))}
targets=['P0096','P0127','P0166','P0167','P0168','P0170']
print("=== A. emitted GEDCOM for the six, with full record body ===")
for i,l in enumerate(L):
    for t in targets:
        if l==f'0 @{t}@ INDI':
            j=i
            while j<len(L) and (j==i or not L[j].startswith('0 ')):
                print(f"L{j+1:<5} {L[j]}"); j+=1
print()
print("=== B. surname token the spec extracts from each NAME (5.5.1 p.54: text between slashes IS the surname) ===")
for t in targets:
    for i,l in enumerate(L,1):
        if l==f'0 @{t}@ INDI':
            nm=L[i][7:]
            m=re.search(r'/([^/]*)/',nm)
            print(f"  {t} L{i+1}: GIVN={nm.split('/')[0].strip()!r}  SURN={m.group(1)!r}")
            break
print()
print("=== C. the JSON 'name' these were slashed from ===")
for t in targets:
    r=pj[t]
    print(f"  {t}: name={r['name']!r}")
    print(f"        ahn={r.get('ahn')} life_string={r.get('life_string')!r} page={'YES' if r.get('page') else 'none'} "
          f"ev_types={[e.get('type') for e in r.get('events',[])]}")
print()
print("=== D. is the record 'bare INDI + NAME'? ===")
for t in targets:
    for i,l in enumerate(L):
        if l==f'0 @{t}@ INDI':
            j=i+1; body=[]
            while j<len(L) and not L[j].startswith('0 '):
                body.append(L[j]); j+=1
            print(f"  {t}: {len(body)} subordinate line(s): {body}")
            break
print()
print("=== E. F0056, the family P0096 is FAMS'd into ===")
for i,l in enumerate(L):
    if l=='0 @F0056@ FAM':
        j=i
        while j<len(L) and (j==i or not L[j].startswith('0 ')):
            print(f"  L{j+1} {L[j]}"); j+=1
        break
print("  child P0083 real name in JSON:", repr(pj['P0083']['name']), "ahn", pj['P0083'].get('ahn'))
print("  NOTE: F0056 has NO '1 WIFE' line -> 'married into' is loose; 'husband of / father of' is exact.")
print()
print("=== F. counts ===")
indi=[l for l in L if re.match(r'^0 @P\d+@ INDI$',l)]
liv=[l for l in L if l=='1 NAME Living /Living/']
print(f"  INDI={len(indi)}  living-suppressed={len(liv)}  non-living={len(indi)-len(liv)}  affected=6")
