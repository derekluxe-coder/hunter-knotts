import json, hashlib, urllib.request, os
man = json.load(open(r'scratch/_s22/garner_enoch_1812/_manifest.json', encoding='utf-8'))
os.makedirs(r'scratch/_s22/_adv_refetch', exist_ok=True)
for p in man['pages']:
    if p['page'] not in (2, 5, 13):
        continue
    url = p['url']
    out = r'scratch/_s22/_adv_refetch/re_p%03d.jpg' % p['page']
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
            code = r.status
    except Exception as e:
        print('page', p['page'], 'FETCH FAIL', e)
        continue
    open(out, 'wb').write(data)
    local = open(p['path'], 'rb').read()
    print('page', p['page'], 'HTTP', code, 'remote_bytes', len(data),
          'local_bytes', len(local),
          'md5_remote', hashlib.md5(data).hexdigest()[:12],
          'md5_local', hashlib.md5(local).hexdigest()[:12],
          'IDENTICAL' if data == local else 'DIFFERENT')
