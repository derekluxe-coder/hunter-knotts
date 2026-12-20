import json, re
ged = open('record/hunter-knotts.ged', encoding='utf-8').read()
L = ged.split('\n')
print('A. suffix-as-surname NAME lines + owning xref')
cur = None
for i, l in enumerate(L, 1):
    m = re.match(r'^0 @(\w+)@ INDI$', l)
    if m: cur = m.group(1)
    if re.match(r'^1 NAME .*/(Jr\.?|Sr\.?|II|III|IV)/$', l): print('  ', i, cur, repr(l))
print('B. NSFX tags:', len(re.findall(r'^\d NSFX\b', ged, re.M)))
print('C. production-5 lines (<TEXT> /<TEXT>/ <TEXT>):',
      len(re.findall(r'^1 NAME [^/]+/[^/]+/ .+$', ged, re.M)))
print('D. fidelity: NAME value minus slashes vs persons_joined["name"]')
byid = {p['id']: p for p in json.load(open('record/persons_joined.json', encoding='utf-8'))}
cur = None; ok = bad = 0
for i, l in enumerate(L, 1):
    m = re.match(r'^0 @(\w+)@ INDI$', l)
    if m: cur = m.group(1); continue
    m = re.match(r'^1 NAME (.*)$', l)
    if m and cur and m.group(1) != 'Living /Living/':
        s = m.group(1).replace('/', '')
        if s == byid[cur]['name']: ok += 1
        else: bad += 1; print('   MISMATCH', i, cur, repr(m.group(1)), 'JSON', repr(byid[cur]['name']))
print('   exact round-trip:', ok, ' mismatch:', bad)
print('E. surname field in record/persons.json?',
      sorted(json.load(open('record/persons.json', encoding='utf-8'))[0].keys()))
print('F. lineage pointers for the affected men')
for i, l in enumerate(L, 1):
    if re.match(r'^1 (HUSB|WIFE|CHIL) @(P0010|P0020|P0040|P0035|P0060|P0077)@$', l):
        j = i
        while not L[j-1].startswith('0 @'): j -= 1
        print('  ', i, L[j-1].split()[1], l)
