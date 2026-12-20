import json, sys, subprocess
sys.stdout.reconfigure(encoding='utf-8')
ged = open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
print('1. ALL ABT lines in record/hunter-knotts.ged:')
for i, l in enumerate(ged, 1):
    if 'ABT' in l: print(f'   line {i}: {l}')
print('\n2. build.py:258 (g_date):')
print('   ' + open('build.py', encoding='utf-8').read().split('\n')[257])
print('\n3. Every year-precision birth/death/burial fact the emitter consumes:')
ps = json.load(open('record/persons_joined.json', encoding='utf-8'))
for p in ps:
    for k in ('birth', 'death', 'burial'):
        f = p.get(k)
        if f and f.get('precision') == 'year':
            print(f"   {p['id']:6s} {k:6s} {f['date']} conf={f['confidence']:9s} "
                  f"life={p.get('life_string')!r}  page.yr={p.get('page',{}).get('yr')!r}")
print('\n4. E0144 as stored:')
for e in json.load(open('record/events.json', encoding='utf-8')):
    if e['event_id'] == 'E0144':
        for k in ('date','date_precision','confidence','quote'): print(f'   {k}: {e[k]!r}')
print('\n5. bare-year "2 DATE YYYY" lines in the .ged:',
      sum(1 for l in ged if l.startswith('2 DATE ') and l[7:].isdigit() and len(l[7:]) == 4))
