import json
F='media/382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg'
src={s['id']:s for s in json.load(open('record/sources.json',encoding='utf-8'))}
s=src[F]
print('sources.json entry for media/382:')
for k,v in s.items():
    if k=='caption': print('   caption: <%d chars>'%len(v)); continue
    print('   %-22s %s'%(k,str(v)[:220]))
print()
pj={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
p=pj['P0045']
print('P0045',p['name'],'ahn',p.get('ahn'))
for k in ('birth','death','burial'):
    print('   %-8s %s'%(k,json.dumps(p.get(k),ensure_ascii=False)[:300]))
print('   source_ids contains media/382?', F in (p.get('source_ids') or []))
print()
ev=json.load(open('record/events.json',encoding='utf-8'))
print('events citing media/382:')
for e in ev:
    if F in (e.get('source_ids') or []):
        print('   %s %-12s person=%s date=%s conf=%s'%(e.get('event_id'),e.get('type'),e.get('person_name'),e.get('date'),e.get('confidence')))
        print('      basis:',str(e.get('basis'))[:200].replace('\n',' '))
        print('      quote:',str(e.get('quote'))[:200].replace('\n',' '))
