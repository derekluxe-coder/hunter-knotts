import json
ev=json.load(open('record/events.json',encoding='utf-8'))
pj={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
p=pj['P0026']
print('P0026',p['name'],'ahn',p.get('ahn'))
for k in ('birth','death','burial'):
    print(' ',k,'=',json.dumps(p.get(k),ensure_ascii=False))
print('\nevents naming Brunton/Gilbert:')
for e in ev:
    s=json.dumps(e,ensure_ascii=False)
    if 'Gilbert' in s and 'Brunton' in s:
        print('  --',e.get('event_id'),e.get('type'),e.get('date'),e.get('date_precision'),'|',str(e.get('place'))[:60])
        q=(e.get('quote') or e.get('basis') or '')
        print('     ',q[:300].replace('\n',' '))
