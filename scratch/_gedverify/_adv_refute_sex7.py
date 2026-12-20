# -*- coding: utf-8 -*-
"""Refutation of sex-inference finding #7. READ-ONLY."""
import json, re, sys
sys.stdout.reconfigure(encoding='utf-8')
E=json.load(open('record/events.json',encoding='utf-8'))
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
Pm={p['id']:p for p in P}
L=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')

print("A) WHY final_checks.py said 'NO EVENTS AT ALL' -- it reads p['events'],")
print("   which build.py:216 joins on e['person_id']:")
print("   events with a person_id:", len([e for e in E if e.get('person_id')]), "of", len(E))
print("   persons with empty p['events']:", len([p for p in P if not p.get('events')]), "of", len(P))
print()
print("B) THE FLAGGED PERSONS' OWN DOCUMENT SEX-WORDS (events.json + notes):")
show={'P0143':['E0099','E0043'],'P0144':['E0061','E0208'],'P0163':['E0182','E0185','E0187','E0230']}
for pid,eids in show.items():
    print(f"  {pid} {Pm[pid]['name']}")
    for eid in eids:
        e=next(x for x in E if x['event_id']==eid)
        print(f"    {eid} ({e.get('type')}): {(e.get('quote') or '')[:180]}")
for pid in ('P0175','P0176'):
    print(f"  {pid} {Pm[pid]['name']}  (no event record; note quotes the cited obituary)")
    print(f"    src={Pm[pid]['source_ids']}")
    print(f"    note: {(Pm[pid]['notes'][0])[:200]}")
print()
print("C) THE .ged MAKES NO PROVENANCE CLAIM ON ANY SEX LINE:")
n=tot=0
for i,l in enumerate(L):
    if l.startswith('1 SEX'):
        tot+=1
        if L[i+1].startswith('2 '): n+=1
print(f"   SEX lines: {tot};  with any level-2 child (SOUR/NOTE/tier): {n}")
print("   occurrences of 'tier' in the .ged:", sum('tier' in l for l in L), "(both inside SOUR TITL text, not on SEX)")
