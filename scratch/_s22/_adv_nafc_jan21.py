import json, glob, re

def flat(r):
    md = r.get('metadata') or {}
    out = {}
    for g, items in md.items():
        for it in items:
            v = it.get('value')
            if isinstance(v, dict):
                v = v.get('name')
            if isinstance(v, list):
                v = '; '.join([x.get('name') if isinstance(x, dict) else str(x) for x in v])
            out.setdefault(it.get('fieldName'), []).append(v)
    return out

allres = []
seen = set()
for f in sorted(glob.glob('scratch/_s22/_adv_nafc_all_pg*.json')):
    d = json.loads(open(f, encoding='utf-8', errors='replace').read())
    for r in d['results']:
        if r['id'] in seen:
            continue
        seen.add(r['id'])
        allres.append(r)

print('=== every entry in the 2238 dated in 1878 ===')
for r in allres:
    if str(r.get('date', '')).endswith('/1878'):
        m = flat(r)
        print('  %s id=%s | %s | %s | p%s c%s | %s | SUMMARY=%r' % (
            r.get('date'), r.get('id'),
            (m.get('Newspaper') or [''])[0], (m.get('Article Title') or [''])[0],
            (m.get('Page') or [''])[0], (m.get('Column') or [''])[0],
            (m.get('Persons Mentioned') or [''])[0], (m.get('Summary') or [None])[0]))

print()
print('=== any entry whose Summary mentions "Barnett" or "Barnet" ===')
for r in allres:
    m = flat(r)
    s = (m.get('Summary') or [''])[0] or ''
    if re.search(r'barnett?', s, re.I):
        print('  %s id=%s | %s | p%s c%s | %s | SUMMARY=%r' % (
            r.get('date'), r.get('id'), (m.get('Article Title') or [''])[0],
            (m.get('Page') or [''])[0], (m.get('Column') or [''])[0],
            '; '.join(m.get('Persons Mentioned') or []), s))

print()
print('=== any entry whose Summary mentions 1905 ===')
for r in allres:
    m = flat(r)
    s = (m.get('Summary') or [''])[0] or ''
    if '1905' in s:
        print('  %s id=%s SUMMARY=%r' % (r.get('date'), r.get('id'), s))

print()
print('=== how many of the 2238 entries carry a Summary at all ===')
n = sum(1 for r in allres if (flat(r).get('Summary')))
print('  %d of %d (%.1f%%)' % (n, len(allres), 100.0*n/len(allres)))

print()
print('=== entries dated Jan 1888 (any person) ===')
for r in allres:
    if re.match(r'01/\d\d/1888', str(r.get('date', ''))):
        m = flat(r)
        print('  %s id=%s | %s | %s | p%s c%s | %s | SUMMARY=%r' % (
            r.get('date'), r.get('id'), (m.get('Newspaper') or [''])[0],
            (m.get('Article Title') or [''])[0], (m.get('Page') or [''])[0],
            (m.get('Column') or [''])[0], '; '.join(m.get('Persons Mentioned') or []),
            (m.get('Summary') or [None])[0]))
