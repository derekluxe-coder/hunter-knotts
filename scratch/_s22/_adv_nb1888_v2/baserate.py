import json, urllib.parse, urllib.request, time, os

OUT = 'scratch/_s22/_adv_nb1888_v2'
BASE = 'https://nafclibrary.historyit.com/search-interfaces/results/newspapers/0/2'

HDRS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) research-verify'}


def fetch(params, tag):
    url = BASE + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HDRS)
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            body = r.read()
            code = r.getcode()
    except Exception as e:
        print(tag, 'ERROR', e)
        return None, url
    p = os.path.join(OUT, tag + '.json')
    open(p, 'wb').write(body)
    try:
        d = json.loads(body)
    except Exception as e:
        print(tag, 'HTTP', code, 'NOT JSON', len(body))
        return None, url
    print(tag, 'HTTP', code, 'bytes', len(body), 'totalResults', d.get('totalResults'))
    return d, url


def show(d, limit=200):
    if not d:
        return
    for r in d.get('results', [])[:limit]:
        md = r.get('metadata', {})
        def val(key):
            out = []
            for e in md.get(key, []) or []:
                v = e['value']
                if isinstance(v, dict):
                    v = v.get('name')
                if isinstance(v, list):
                    v = '; '.join(x.get('name', '') for x in v)
                out.append(str(v))
            return ' | '.join(out)
        print('  ', r['date'], '|', val('publisher'), '|', r['name'], '|P:', val('people_mentioned'), '|S:', val('description')[:170])


# 1. every Stephens in Persons Mentioned, all years
d, u = fetch({'ps': 200, 'pg': 0, 'ip': 1, 'op[q]': 'and', 'q[sf6]': 'Stephens'}, 'A_all_stephens_persons')
print('URL', u)
if d:
    names = {}
    for r in d.get('results', []):
        for e in r.get('metadata', {}).get('people_mentioned', []) or []:
            v = e['value']
            vs = v if isinstance(v, list) else [v]
            for x in vs:
                if isinstance(x, dict) and 'tephen' in (x.get('name') or ''):
                    names[x['name']] = names.get(x['name'], 0) + 1
    print('DISTINCT STEPHENS PERSON-TAGS in this result page:')
    for k in sorted(names):
        print('   ', repr(k), names[k])
