import json, io, sys, urllib.parse, subprocess, os

BASE = 'https://nafclibrary.historyit.com/search-interfaces/results/newspapers/0/2'
OUT = 'scratch/_s22/_adv_nb1888/'


def fetch(params, tag):
    qs = urllib.parse.urlencode(params, doseq=True)
    url = BASE + '?' + qs
    dest = OUT + tag + '.json'
    r = subprocess.run(['curl', '-s', '-o', dest, '-w', '%{http_code}', url],
                       capture_output=True, text=True)
    code = r.stdout.strip()
    try:
        d = json.load(io.open(dest, encoding='utf-8'))
    except Exception as e:
        print(tag, 'HTTP', code, 'PARSE FAIL', e, 'size', os.path.getsize(dest))
        return None, url
    return d, url


def show(tag, params, limit=200, verbose=True):
    d, url = fetch(params, tag)
    if d is None:
        return
    tot = d.get('totalResults')
    res = d.get('results', [])
    print('### %s  totalResults=%s  returned=%d' % (tag, tot, len(res)))
    print('    URL:', url)
    if verbose:
        for r in res[:limit]:
            md = r.get('metadata', {}) or {}
            def g(k):
                o = []
                for e in md.get(k, []) or []:
                    v = e.get('value')
                    if isinstance(v, dict):
                        o.append(v.get('name'))
                    elif isinstance(v, list):
                        o.extend([i.get('name') if isinstance(i, dict) else i for i in v])
                    else:
                        o.append(v)
                return o
            notes = {e.get('fieldName'): e.get('value') for e in md.get('notes', []) or []}
            summ = ''
            for e in md.get('description', []) or []:
                summ = e.get('value') or ''
            print('   %s | %s | %-28s | %-34s | p%s c%s | %s' % (
                r.get('id'), r.get('date'), (g('publisher') or [''])[0],
                '; '.join([str(x) for x in g('people_mentioned')])[:34],
                notes.get('Page'), notes.get('Column'), r.get('name')))
            if summ:
                print('        SUMMARY: %r' % summ)
    print()
    return d


base = {'ps': '200', 'pg': '0', 'ip': '1', 'op[q]': 'and'}

# 1. sf6 = Stephens, ALL years
p = dict(base); p['q[sf6]'] = 'Stephens'
show('all_stephens', p, limit=300)
