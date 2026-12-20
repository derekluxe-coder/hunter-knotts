import json
m = json.load(open('record/idmap.json', encoding='utf-8'))
bl = m['by_label']; ba = m['by_ahn']
print('max by_label value  =', max(bl.values()))
print('max by_ahn  value   =', max(ba.values()))
print('max overall         =', max(list(bl.values()) + list(ba.values())))
print('next                =', m['next'])
for d in ('deploy/main/record/idmap.json', 'deploy/share/record/idmap.json'):
    x = json.load(open(d, encoding='utf-8'))
    print(d, 'next =', x['next'], 'by_ahn n =', len(x['by_ahn']), 'by_label n =', len(x['by_label']),
          'caspar label?', 'caspar brünner' in x['by_label'])
for d in ('deploy/main/record/persons.json', 'deploy/share/record/persons.json'):
    P = json.load(open(d, encoding='utf-8'))
    rows = [(p.get('id'), p.get('ahn'), p.get('name'), p.get('father_id'), p.get('mother_id'))
            for p in P if p.get('id') in ('P0195', 'P0196') or 165 in (p.get('ahn') or [])]
    print(d, len(P), rows)
