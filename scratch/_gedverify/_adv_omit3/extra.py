import json
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
for p in pj:
    if 'Ada' in p['name'] or 'Clara' in p['name'] or 'Agnes Heinlein' in p['name']:
        print(p['id'],repr(p['name']),'ahn=',p.get('ahn'),'living=',p.get('living'),
              'death=',p.get('death'))
