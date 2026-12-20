import json, os

OUT = 'scratch/_s22/_adv_nb1888_v2'
d = json.load(open(os.path.join(OUT, 'stephens_enum.json'), encoding='utf-8'))
for r in d['rows']:
    if r['id'] in (1370787, 1340959, 1350160):
        print(r['id'], r['date'], r['paper'], r['title'], '| PEOPLE:', r['people'], '| SUMMARY:', repr(r['summary']))

print()
src = json.load(open('scratch/_s22/nb1888/nafc_index_stephens_1888.json', encoding='utf-8'))
rec = src['results'][0]
summ = rec['metadata']['description'][0]['value']
print('SUMMARY repr :', repr(summ))
claim = 'Personals column.  Harry, son of Williams H. Stephens went to Colorado'
print('CLAIM repr   :', repr(claim))
print('EXACT MATCH  :', summ == claim)
print('double space present:', '.  Harry' in summ)

fields = {}
for grp, lst in rec['metadata'].items():
    for e in lst:
        v = e['value']
        if isinstance(v, dict):
            v = v.get('name')
        fields[e['fieldName']] = v
for k, v in fields.items():
    print('  %-18s %s' % (k, repr(v)))
print('  item id           ', rec['id'])
print('  parent/ancestors  ', rec['ancestors'])
print('  created/modified  ', rec['created'], rec['modified'])
print('  importId          ', rec['importId'])
