import json, glob, re
from collections import Counter, defaultdict

def meta(r):
    out = defaultdict(list)
    md = r.get('metadata') or {}
    for group, items in md.items():
        for it in items:
            fn = it.get('fieldName')
            v = it.get('value')
            if isinstance(v, dict):
                v = v.get('name')
            if isinstance(v, list):
                v = '; '.join([x.get('name') if isinstance(x, dict) else str(x) for x in v])
            out[fn].append(v)
    return out

def one(m, k):
    v = m.get(k)
    return v[0] if v else ''

def persons(r):
    md = r.get('metadata') or {}
    out = []
    for group, items in md.items():
        for it in items:
            if it.get('fieldName') == 'Persons Mentioned':
                v = it.get('value')
                if isinstance(v, dict):
                    out.append(v.get('name'))
                elif isinstance(v, list):
                    out += [x.get('name') if isinstance(x, dict) else str(x) for x in v]
                elif v:
                    out.append(str(v))
    return [x for x in out if x]

allres = []
seen = set()
for f in sorted(glob.glob('scratch/_s22/_adv_nafc_all_pg*.json')):
    d = json.loads(open(f, encoding='utf-8', errors='replace').read())
    for r in d['results']:
        if r.get('id') in seen:
            continue
        seen.add(r.get('id'))
        allres.append(r)
print('TOTAL UNIQUE RECORDS PULLED:', len(allres), '(reported totalResults 2238)')

# --- base rate: how many index entries name a Stephens person at all
stephens_entries = []
name_counter = Counter()
for r in allres:
    pl = persons(r)
    hit = [p for p in pl if re.search(r'\bSte[pv]h?[ei]n?s\b|\bStephens\b|\bStevens\b', p, re.I)]
    if hit:
        stephens_entries.append((r, hit))
        for h in hit:
            name_counter[h] += 1
print('ENTRIES NAMING A Stephens/Stevens PERSON:', len(stephens_entries))
print('DISTINCT Stephens/Stevens PERSON-NAME STRINGS:', len(name_counter))

print()
print('=== every distinct person-name string containing "Stephens" and "William"/"Wm" ===')
for n, c in sorted(name_counter.items()):
    if 'stephens' in n.lower() and re.search(r'will?i?a?m|wm|w\. ?h|\bw h\b', n, re.I):
        print('  %-45s x%d' % (n, c))

print()
print('=== every distinct "Mrs." Stephens person-name string ===')
for n, c in sorted(name_counter.items()):
    if 'stephens' in n.lower() and 'mrs' in n.lower():
        print('  %-45s x%d' % (n, c))

print()
print('=== ALL entries whose persons include a William/Wm H. Stephens (any form) ===')
rows = []
for r, hit in stephens_entries:
    m = meta(r)
    for h in hit:
        if 'stephens' in h.lower() and re.search(r'(will?iam|wm)\.? ?h|w\.? ?h\.?$', h, re.I):
            rows.append((one(m, 'Date'), r.get('id'), one(m, 'Newspaper'), one(m, 'Article Title'),
                         one(m, 'Page'), one(m, 'Column'), '; '.join(persons(r))))
            break

def sortkey(t):
    ds = t[0]
    mm = re.search(r'(\d{4})', ds)
    y = int(mm.group(1)) if mm else 0
    mo = {'Jan':1,'Feb':2,'Mar':3,'Apr':4,'May':5,'Jun':6,'Jul':7,'Aug':8,'Sep':9,'Oct':10,'Nov':11,'Dec':12}
    m2 = re.match(r'([A-Za-z]{3})', ds)
    dd = re.search(r'(\d{1,2})(st|nd|rd|th)', ds)
    return (y, mo.get(m2.group(1), 0) if m2 else 0, int(dd.group(1)) if dd else 0)

for t in sorted(rows, key=sortkey):
    print('  %-16s id=%-9s %-32s | %-28s p%s c%s | %s' % t)

print()
print('=== ALL Stephens entries dated 1887-1889 (the Felinda death window) ===')
for r, hit in sorted(stephens_entries, key=lambda x: sortkey((one(meta(x[0]), 'Date'),))):
    m = meta(r)
    dt = one(m, 'Date')
    if re.search(r'188[789]', dt):
        print('  %-16s id=%-9s %-32s | %-28s p%s c%s | %s' % (
            dt, r.get('id'), one(m, 'Newspaper'), one(m, 'Article Title'),
            one(m, 'Page'), one(m, 'Column'), '; '.join(persons(r))))

print()
print('=== ANY entry (whole 2238) mentioning Felinda/Filinda/Phelinda ===')
n = 0
for r in allres:
    s = json.dumps(r, ensure_ascii=False)
    if re.search(r'[FP]h?[ei]linda', s, re.I):
        m = meta(r)
        print('  ', one(m, 'Date'), r.get('id'), one(m, 'Newspaper'), one(m, 'Article Title'), '|', '; '.join(persons(r)))
        n += 1
print('  count:', n)

print()
print('=== the target entry, raw JSON ===')
for r in allres:
    if r.get('id') == 1355673:
        print(json.dumps(r, indent=1, ensure_ascii=False))
