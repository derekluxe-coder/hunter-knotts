import json, urllib.request, os, time

OUT = 'scratch/_s22/_adv_nb1888_v2'
HDRS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) research-verify'}

d = json.load(open(os.path.join(OUT, 'stephens_enum.json'), encoding='utf-8'))
rows = d['rows']

sel = [r for r in rows if any('Harry' in p for p in r['people'])]
print('rows with a Harry Stephens tag:', len(sel))
for r in sel:
    print(json.dumps(r, indent=1))

print('\n--- fetching full item records ---')
for r in sel:
    iid = r['id']
    url = 'https://nafclibrary.historyit.com/item/%d' % iid
    req = urllib.request.Request(url, headers=HDRS)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read()
            code = resp.getcode()
    except Exception as e:
        print(iid, 'ERR', e)
        continue
    open(os.path.join(OUT, 'item_%d.html' % iid), 'wb').write(body)
    print(iid, 'HTTP', code, 'bytes', len(body))
    time.sleep(1.0)
