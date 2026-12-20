import json, io, urllib.parse, subprocess, re

BASE = 'https://nafclibrary.historyit.com/search-interfaces/results/newspapers/0/2'
OUT = 'scratch/_s22/_adv_nb1888/'


def fetch(params, tag):
    qs = urllib.parse.urlencode(params, doseq=True)
    url = BASE + '?' + qs
    dest = OUT + tag + '.json'
    subprocess.run(['curl', '-s', '-o', dest, url], capture_output=True)
    try:
        return json.load(io.open(dest, encoding='utf-8')), url
    except Exception as e:
        print('FAIL', tag, e)
        return None, url


def people(r):
    o = []
    for e in (r.get('metadata', {}) or {}).get('people_mentioned', []) or []:
        v = e.get('value')
        if isinstance(v, dict):
            o.append(v.get('name'))
        elif isinstance(v, list):
            o.extend([i.get('name') for i in v if isinstance(i, dict)])
    return o


def summ(r):
    for e in (r.get('metadata', {}) or {}).get('description', []) or []:
        return e.get('value') or ''
    return ''


def notes(r):
    return {e.get('fieldName'): e.get('value')
            for e in (r.get('metadata', {}) or {}).get('notes', []) or []}


def pub(r):
    for e in (r.get('metadata', {}) or {}).get('publisher', []) or []:
        v = e.get('value')
        return re.sub('<[^>]+>', '', v.get('name') if isinstance(v, dict) else str(v))
    return ''


def pull(params, tag, cap=12):
    got = {}
    pg = 0
    while pg <= cap:
        p = dict(params); p['pg'] = str(pg); p['ps'] = '200'
        d, u = fetch(p, tag + '_p%d' % pg)
        if not d:
            break
        rs = d.get('results', [])
        tot = d.get('totalResults')
        for r in rs:
            got[r['id']] = r
        if not rs or len(got) >= (tot or 0):
            print('%s: totalResults=%s pulled=%d' % (tag, tot, len(got)))
            break
        pg += 1
    return list(got.values())


base = {'ip': '1', 'op[q]': 'and',
        'q[sf3][operator]': 'within',
        'q[sf3][start]': '1888-01-01',
        'q[sf3][end]': '1888-01-31'}

rows = pull(base, 'jan1888')
rows.sort(key=lambda r: (r.get('date') or ''))
print()
print('=== ALL INDEX ENTRIES, JANUARY 1888 (any paper, any name) ===')
for r in rows:
    n = notes(r)
    print('%s | %s | %-26s | p%s c%s | %s' % (r['id'], r.get('date'), pub(r)[:26],
                                              n.get('Page'), n.get('Column'), r.get('name')))
    print('      people: %s' % people(r))
    s = summ(r)
    if s:
        print('      SUMMARY: %r' % s)

print()
print('=== JUST 01/16/1888 ===')
for r in rows:
    if r.get('date') == '01/16/1888':
        print(json.dumps(r.get('metadata'), indent=1, ensure_ascii=False)[:1500])
        print('assets:', r.get('assets'), 'ancestors:', r.get('ancestors'))
        print('---')
