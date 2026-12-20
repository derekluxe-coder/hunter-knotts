import json

pj = json.load(open('record/persons_joined.json', encoding='utf-8'))
ev = json.load(open('record/events.json', encoding='utf-8'))
byid = {p['id']: p for p in pj}
evid = {e['event_id']: e for e in ev}

for pid in ('P0049', 'P0083', 'P0148', 'P0151', 'P0068', 'P0040'):
    p = byid[pid]
    m = p['marriage']
    e = evid[m['event_id']]
    print('=' * 70)
    print(pid, p['name'], '| ahn', p.get('ahn'), '| father', p.get('father_id'), 'mother', p.get('mother_id'))
    print('  marriage event', e['event_id'], e.get('date'), '|', e.get('place'))
    print('  person_name:', e.get('person_name'), '| spouse_name:', e.get('spouse_name'),
          '| spouse_ahn:', e.get('spouse_ahn'))
    print('  quote:', (e.get('quote') or '')[:220].replace('\n', ' '))
    print('  note :', (e.get('note') or '')[:220].replace('\n', ' '))
    # who are this person's co-parents (the FAM partners)?
    partners = set()
    for c in pj:
        if c.get('father_id') == pid and c.get('mother_id'):
            partners.add(c['mother_id'])
        if c.get('mother_id') == pid and c.get('father_id'):
            partners.add(c['father_id'])
    for q in sorted(partners):
        print('  FAM partner ->', q, byid[q]['name'] if q in byid else '?')
