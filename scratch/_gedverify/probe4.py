import json
pj = json.load(open('record/persons_joined.json', encoding='utf-8'))
for k in ('P0127', 'P0096', 'P0170', 'P0166', 'P0167', 'P0168', 'P0115'):
    p = [x for x in pj if x['id'] == k][0]
    print('---', k, repr(p['name']), 'ahn=', p['ahn'], 'living=', p.get('living'))
    print('   life_string:', repr(p.get('life_string')))
    pg = p.get('page') or {}
    print('   page.t=', pg.get('t'), 'page.yr=', repr(pg.get('yr')))
    for n in (p.get('notes') or [])[:1]:
        print('   note[0]:', n[:320].replace('\n', ' '))
