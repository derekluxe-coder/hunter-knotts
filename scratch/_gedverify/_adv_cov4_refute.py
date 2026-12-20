"""Adversarial re-verification of coverage-omission #4 (dateless INDI / life_string).
Read-only. Run from the repo root:  python scratch/_gedverify/_adv_cov4_refute.py
"""
import json, re, collections

GED = 'record/hunter-knotts.ged'
pj = {p['id']: p for p in json.load(open('record/persons_joined.json', encoding='utf-8'))}
srcids = {s['id'] for s in json.load(open('record/sources.json', encoding='utf-8'))}
ged = open(GED, encoding='utf-8-sig').read().splitlines()

recs, cur = {}, None
for i, l in enumerate(ged, 1):
    m = re.match(r'^0 @(\w+)@ (\w+)', l)
    if m:
        cur = m.group(1); recs[cur] = {'t': m.group(2), 'L': [], 'n': i}
    elif l.startswith('0 '):
        cur = None
    elif cur:
        recs[cur]['L'].append(l)
indi = {k: v for k, v in recs.items() if v['t'] == 'INDI'}
living = {k for k, v in pj.items() if v.get('living')}

print('A. COUNTS THE FINDING ASSERTS')
print('   INDI in .ged                    :', len(indi))
print('   living (json) / suppressed(.ged):', len(living),
      len([k for k, v in indi.items() if any('Living' in l for l in v['L'])]))
nonliving = [k for k in indi if k not in living]
nd = [k for k in nonliving
      if not any(re.match(r'^1 (BIRT|DEAT|BURI)', l) for l in indi[k]['L'])]
ls = [k for k in nd if re.search(r'\d{4}', pj[k].get('life_string') or '')]
lp = [k for k in nd if pj[k].get('life_parsed')]
print('   non-living INDI                 :', len(nonliving), '(finding says 163)')
print('   of those, no BIRT/DEAT/BURI     :', len(nd), '(finding says 113)')
print('   of those, life_string w/ a year :', len(ls), '(finding says 75)')
print('   of those, life_parsed non-null  :', len(lp), '(finding says 20)')

print('\nB. IS THE .GED ACTUALLY OUT OF STEP WITH THE JSON? (the "fidelity" test)')
mis = []
for k in nonliving:
    tags = {re.match(r'^1 (\w+)', l).group(1) for l in indi[k]['L'] if re.match(r'^1 \w+', l)}
    for key, tag in (('birth', 'BIRT'), ('death', 'DEAT'), ('burial', 'BURI')):
        if pj[k].get(key) and tag not in tags:
            mis.append((k, 'MISSING ' + tag))
        if not pj[k].get(key) and tag in tags:
            mis.append((k, 'EXTRA ' + tag))
print('   joined fact present but tag absent, or tag present w/o fact:', mis or 'NONE — exact match')

print('\nC. WHAT IS BEHIND THE life_string OF THE 75?')
print('   have ANY birth/death/burial EVENT in record/events.json:',
      sum(1 for k in ls if any(e.get('type') in ('birth', 'death', 'burial')
                               for e in pj[k].get('events', []))))
print('   page.src provenance says "Member trees only":',
      [(k, pj[k]['name'], pj[k]['life_string']) for k in ls
       if 'ember tree' in ((pj[k].get('page') or {}).get('src') or '')])
print('   page.src strings naming a registered sources.json id:',
      sum(1 for k in ls if any(i in ((pj[k].get('page') or {}).get('src') or '') for i in srcids)))
for k in ('P0006', 'P0012', 'P0020'):
    p = pj[k]
    print('   %s %-22s life_string=%r' % (k, p['name'], p['life_string']))
    print('        page.src = %r  -> in sources.json? %s'
          % ((p.get('page') or {}).get('src'),
             any(i in ((p.get('page') or {}).get('src') or '') for i in srcids)))
    print('        events   =', [(e['event_id'], e['type'], e.get('date')) for e in p.get('events', [])])
    print('        birth/death/burial facts =',
          p.get('birth'), p.get('death'), p.get('burial'))

print('\nD. IS life_string A DATE FIELD? (would the proposed fallback be safe?)')
nonnum = [(k, pj[k]['life_string']) for k in nd
          if (pj[k].get('life_string') or '').strip() and not re.search(r'\d{4}', pj[k]['life_string'])]
print('   dateless INDI whose life_string carries NO year at all (pure prose):', len(nonnum))
for k, s in nonnum[:8]:
    print('      ', k, repr(s))
conflict = []
for k, p in pj.items():
    lsx = p.get('life_string') or ''
    for key in ('birth', 'death'):
        f = p.get(key)
        if f and lsx and re.findall(r'\d{4}', lsx) and (f['date'] or '')[:4] not in re.findall(r'\d{4}', lsx):
            conflict.append((k, p['name'], lsx, key, f['date'], f['precision'], f.get('confidence')))
print('   people where life_string CONTRADICTS the document-backed event:', len(conflict))
for c in conflict:
    print('      ', c)
