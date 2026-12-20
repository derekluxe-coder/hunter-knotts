# -*- coding: utf-8 -*-
import json,re,collections,io,sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
E=json.load(open('record/events.json',encoding='utf-8'))
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
ev={e['event_id']:e for e in E}

print("=== A. E0101: whose parents does the `parents` field name? ===")
e=ev['E0101']
print("type            :",e['type'])
print("person_name     :",e['person_name'])
print("spouse_name     :",e['spouse_name'])
print("parents field   :",e['parents'])
q=e['quote']
print("quote           :",q)
# split the Latin at the conjunction 'et pudica Virgo' -> groom clause | bride clause
i=q.find('et pudica Virgo')
print("\n  GROOM clause :",q[:i].strip())
print("  BRIDE clause :",q[i:].strip())
print("\n  -> groom Joannes Adamus Kloeffel's parents per the document: 'Nicolai Kloeffel ... et Margarethae'")
print("  -> the Bruenner couple in `parents` are the BRIDE Anna Bruenner's parents.")
print("  'Nicolai Klöffel' in quote ?", 'Nicolai Klöffel' in q)
print("  Bruenner names appear only after the bride clause ?", q.find('Joannis Brünner') > i)

print("\n=== B. does build.py trust `parents` on non-parentage events? ===")
src=open('build.py',encoding='utf-8').read().splitlines()
for n in (312,313,314,315):
    print("  build.py:%d: %s"%(n,src[n-1]))

print("\n=== C. the 7 event-derived cases, split by event type ===")
for eid in ('E0042','E0043','E0079','E0099','E0101','E0102','E0221'):
    print("  %s  type=%-10s subject=%-28s parents=%s"%(eid,ev[eid]['type'],ev[eid]['person_name'][:28],ev[eid]['parents']))
