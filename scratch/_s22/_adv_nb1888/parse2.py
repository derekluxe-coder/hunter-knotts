import json, io

d = json.load(io.open('scratch/_s22/_adv_nb1888/claimurl.html', encoding='utf-8'))
for r in d['results']:
    print('### id=%s  %s  %s' % (r['id'], r.get('date'), r.get('name')))
    md = r.get('metadata', {})
    print(json.dumps(md.get('description'), indent=1, ensure_ascii=False))
    print()
