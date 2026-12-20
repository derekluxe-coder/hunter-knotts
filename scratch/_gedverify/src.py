import json
E = json.load(open('record/events.json', encoding='utf-8'))
E = E if isinstance(E, list) else E.get('events', [])
for e in E:
    if e.get('event_id') in ('E0105', 'E0106'):
        print(e['event_id'], '|', e.get('person_name'), '|', e.get('type'),
              '| date =', repr(e.get('date')), '| precision =', repr(e.get('date_precision')))
        print('   quote :', (e.get('quote') or '')[:220])
        print('   basis :', (e.get('basis') or '')[:320])
