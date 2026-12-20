import json, urllib.parse, urllib.request, time, os, collections

OUT = 'scratch/_s22/_adv_nb1888_v2'
BASE = 'https://nafclibrary.historyit.com/search-interfaces/results/newspapers/0/2'
HDRS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) research-verify'}

tags = collections.Counter()
tagid = {}
rows = []
total = None
for pg in range(0, 12):
    params = {'ps': 200, 'pg': pg, 'ip': 1, 'op[q]': 'and', 'q[sf6]': 'Stephens'}
    url = BASE + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HDRS)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            body = r.read()
            code = r.getcode()
    except Exception as e:
        print('pg', pg, 'ERROR', e)
        break
    d = json.loads(body)
    total = d.get('totalResults')
    res = d.get('results', [])
    print('pg', pg, 'HTTP', code, 'n', len(res), 'of', total)
    if not res:
        break
    for rec in res:
        md = rec.get('metadata', {})
        pm = md.get('people_mentioned', []) or []
        names = []
        for e in pm:
            v = e['value']
            vs = v if isinstance(v, list) else [v]
            for x in vs:
                if isinstance(x, dict):
                    names.append((x.get('name') or '', x.get('id')))
        hit = [n for n, i in names if n.startswith('Stephens')]
        for n, i in names:
            if n.startswith('Stephens'):
                tags[n] += 1
                tagid[n] = i
        if hit:
            desc = ''
            for e in md.get('description', []) or []:
                desc = str(e['value'])
            pub = ''
            for e in md.get('publisher', []) or []:
                v = e['value']
                pub = v.get('name') if isinstance(v, dict) else str(v)
            rows.append({'id': rec['id'], 'date': rec['date'], 'paper': pub, 'title': rec['name'],
                         'people': hit, 'summary': desc})
    time.sleep(1.5)

json.dump({'total_token_hits': total, 'stephens_person_tags': tags.most_common(),
           'tagids': tagid, 'rows': rows}, open(os.path.join(OUT, 'stephens_enum.json'), 'w', encoding='utf-8'), indent=1)
print('DISTINCT Stephens-surname person tags:', len(tags))
print('Articles with a Stephens-surname person tag:', len(rows))
for n, c in tags.most_common(60):
    print('  %4d  %s   (tagid %s)' % (c, n, tagid[n]))
