import json, collections, subprocess

pr = json.load(open('record/persons.json'))
pj = json.load(open('out/persons_joined.json'))

withahn = [p for p in pr if p.get('ahn')]
print('record/persons.json entries with non-empty ahn:', len(withahn))
firsts = [p['ahn'][0] for p in withahn]
print('distinct first-ahn values:', len(set(firsts)))
dup = [a for a, n in collections.Counter(firsts).items() if n > 1]
print('duplicate first-ahn values:', dup)
multi = [(p['ahn'], p['name']) for p in pr if len(p.get('ahn') or []) > 1]
print('entries with >1 ahn in the list:', multi)

# duplicate ids in the joined file
ids = collections.Counter(p['id'] for p in pj)
print('duplicate ids in persons_joined:', {k: v for k, v in ids.items() if v > 1})

# who is P0195 / P0196 / P0117 / P0135 in the joined file
for pid in ('P0195', 'P0196', 'P0117', 'P0135'):
    hits = [(p['id'], p['ahn'], p['name']) for p in pj if p['id'] == pid]
    print(pid, '->', hits)

# is there a no-ahn person named Anna Brunner / Caspar Brunner in record/persons.json?
for p in pr:
    n = p.get('name', '')
    if 'rünner' in n or 'runner' in n.lower():
        print('  record persons.json:', repr(n), 'ahn=', p.get('ahn'), 'id=', p.get('id'))

# git: count ahn-bearing entries before and after 5d738831
for ref in ('5d738831^', '5d738831', 'HEAD'):
    try:
        b = subprocess.check_output(['git', 'show', ref + ':record/persons.json'])
        d = json.loads(b.decode('utf-8'))
        wa = [p for p in d if p.get('ahn')]
        print('%-12s entries=%d with_ahn=%d distinct_first_ahn=%d' %
              (ref, len(d), len(wa), len(set(p['ahn'][0] for p in wa))))
    except Exception as e:
        print(ref, 'ERR', e)
