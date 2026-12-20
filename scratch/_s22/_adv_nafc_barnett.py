import json, re

d = json.loads(open('scratch/_s22/_adv_nafc_barnett.json', encoding='utf-8', errors='replace').read())
print('totalResults:', d.get('totalResults'), 'in this page:', len(d['results']))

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

dts = [r.get('date') for r in d['results']]
print('date span on this page:', dts[0], '->', dts[-1])

print()
print('=== 1878 entries in the Barnett result set ===')
for r in d['results']:
    if str(r.get('date', '')).endswith('/1878'):
        m = flat(r)
        print('  %s id=%s | %s | %s | p%s c%s | %s | SUMMARY=%r' % (
            r.get('date'), r.get('id'), (m.get('Newspaper') or [''])[0],
            (m.get('Article Title') or [''])[0], (m.get('Page') or [''])[0],
            (m.get('Column') or [''])[0], '; '.join(m.get('Persons Mentioned') or []),
            (m.get('Summary') or [None])[0]))

print()
print('=== any Barnett-set entry mentioning Stephens in persons ===')
for r in d['results']:
    m = flat(r)
    pm = '; '.join(m.get('Persons Mentioned') or [])
    if 'stephens' in pm.lower():
        print('  %s id=%s | %s | p%s c%s | %s | SUMMARY=%r' % (
            r.get('date'), r.get('id'), (m.get('Article Title') or [''])[0],
            (m.get('Page') or [''])[0], (m.get('Column') or [''])[0], pm,
            (m.get('Summary') or [None])[0]))
