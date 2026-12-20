import json, io, re, collections

OUT = 'scratch/_s22/_adv_nb1888/'
allres = json.load(io.open(OUT + 'all_stephens_full.json', encoding='utf-8'))
print('loaded', len(allres))


def people(r):
    o = []
    for e in (r.get('metadata', {}) or {}).get('people_mentioned', []) or []:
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


def pub(r):
    for e in (r.get('metadata', {}) or {}).get('publisher', []) or []:
        v = e.get('value')
        return v.get('name') if isinstance(v, dict) else v
    return ''


def line(r, indent='  '):
    n = notes(r)
    print('%s%s | %s | %-30s | p%s c%s | %s' % (indent, r['id'], r.get('date'), pub(r),
                                                n.get('Page'), n.get('Column'), r.get('name')))
    print('%s   people: %s' % (indent, [nm for _, nm in people(r)]))
    s = summ(r)
    if s:
        print('%s   SUMMARY: %r' % (indent, s))


print('=' * 78)
print('A) EVERY entry whose people include a Stephens with a W/Wm/William + H form')
wpat = re.compile(r'stephens?,\s*(mr\.?\s*&?\s*)?(mrs\.?\s*)?(w|wm|william)\b\.?\s*h', re.I)
hits = [r for r in allres if any(nm and wpat.search(nm) for _, nm in people(r))]
hits.sort(key=lambda r: (r.get('date') or '')[-4:] + (r.get('date') or ''))
for r in hits:
    line(r)
    print()

print('=' * 78)
print('B) EVERY entry 1880-1900 whose people include ANY Stephens (the real era base rate)')
era = []
for r in allres:
    d = r.get('date') or ''
    m = re.search(r'(\d{4})$', d)
    if m and 1880 <= int(m.group(1)) <= 1900:
        if any(nm and re.search(r'stephens', nm, re.I) for _, nm in people(r)):
            era.append(r)
era.sort(key=lambda r: (r.get('date') or '')[-4:] + (r.get('date') or ''))
print('count:', len(era))
for r in era:
    line(r)
print()

print('=' * 78)
print('C) Convention probe: suffix markers seen on person tags across the Stephens pull')
sfx = collections.Counter()
for r in allres:
    for _, nm in people(r):
        if nm:
            for m in re.findall(r'\(([^)]*)\)', nm):
                sfx[m] += 1
for k, v in sfx.most_common(30):
    print('   (%s) x%d' % (k, v))
