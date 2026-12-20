import json, io, urllib.parse, subprocess, os, re, collections

BASE = 'https://nafclibrary.historyit.com/search-interfaces/results/newspapers/0/2'
OUT = 'scratch/_s22/_adv_nb1888/'


def fetch(params, tag):
    qs = urllib.parse.urlencode(params, doseq=True)
    url = BASE + '?' + qs
    dest = OUT + tag + '.json'
    subprocess.run(['curl', '-s', '-o', dest, url], capture_output=True, text=True)
    try:
        return json.load(io.open(dest, encoding='utf-8')), url
    except Exception as e:
        print('PARSE FAIL', tag, e)
        return None, url


def people(r):
    md = r.get('metadata', {}) or {}
    o = []
    for e in md.get('people_mentioned', []) or []:
        v = e.get('value')
        if isinstance(v, dict):
            o.append((v.get('id'), v.get('name')))
        elif isinstance(v, list):
            for i in v:
                if isinstance(i, dict):
                    o.append((i.get('id'), i.get('name')))
    return o


def summ(r):
    for e in (r.get('metadata', {}) or {}).get('description', []) or []:
        return e.get('value') or ''
    return ''


def notes(r):
    return {e.get('fieldName'): e.get('value')
            for e in (r.get('metadata', {}) or {}).get('notes', []) or []}


# Pull ALL Stephens entries, paging.
allres = {}
pg = 0
while True:
    p = {'ps': '200', 'pg': str(pg), 'ip': '1', 'op[q]': 'and', 'q[sf6]': 'Stephens'}
    d, u = fetch(p, '_page%d' % pg)
    if not d:
        break
    rs = d.get('results', [])
    tot = d.get('totalResults')
    for r in rs:
        allres[r['id']] = r
    print('page %d: got %d (have %d of %s)' % (pg, len(rs), len(allres), tot))
    if not rs or len(allres) >= (tot or 0) or pg > 15:
        break
    pg += 1

print('TOTAL UNIQUE PULLED:', len(allres))
json.dump(list(allres.values()), io.open(OUT + 'all_stephens_full.json', 'w', encoding='utf-8'))

# Distinct person tags containing W. H. / W H / Wm H / William H with Stephens
tagcount = collections.Counter()
tagid = {}
for r in allres.values():
    for pid, nm in people(r):
        if nm:
            tagcount[nm] += 1
            tagid[nm] = pid

print()
print('=== PERSON TAGS matching Stephens + a W/William/Wm token ===')
pat = re.compile(r'stephen', re.I)
wpat = re.compile(r'\b(w|wm|will|willi?a?ms?|william)\b\.?\s*h', re.I)
for nm, c in sorted(tagcount.items()):
    if pat.search(nm) and wpat.search(nm):
        print('  %-40s id=%-9s count=%d' % (nm, tagid[nm], c))

print()
print('=== ALL "Mrs" Stephens person tags ===')
for nm, c in sorted(tagcount.items()):
    if pat.search(nm) and re.search(r'\bmrs\b', nm, re.I):
        print('  %-40s id=%-9s count=%d' % (nm, tagid[nm], c))
