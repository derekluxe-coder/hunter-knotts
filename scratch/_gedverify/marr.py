import json,re,collections
E=json.load(open('record/events.json',encoding='utf-8'))
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
byid={p['id']:p for p in P}
byname={}
for p in P: byname.setdefault(p['name'],[]).append(p['id'])
G=open('record/hunter-knotts.ged',encoding='utf-8').read()
print('events:',len(E))
print(collections.Counter(e.get('type') for e in E))
print('\nMARR tags in .ged:',len(re.findall(r'^\d MARR',G,re.M)))
print('FAM-level subtags used:',collections.Counter(re.findall(r'^1 (\w+)',"\n".join(
   re.findall(r'(?ms)^0 @F\d+@ FAM\n(.*?)(?=^0 )',G)),re.M)))
mar=[e for e in E if e.get('type')=='marriage']
print('\n--- marriage events:',len(mar))
for e in mar:
    print(' ',e.get('event_id'),'|',e.get('person_name'),'| ahn',e.get('person_ahn'),'| date',e.get('date'),'| place',e.get('place'),'| spouse?',e.get('spouse'),'| parents',e.get('parents'))
par=[e for e in E if e.get('type')=='parentage']
print('\n--- parentage events:',len(par))
for e in par[:60]:
    print(' ',e.get('event_id'),'|',e.get('person_name'),'| ahn',e.get('person_ahn'),'| parents',e.get('parents'))
