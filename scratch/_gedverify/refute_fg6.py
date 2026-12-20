"""Adversarial check of family-graph finding #6 (spec lens). Read-only."""
import json, re, collections

GED = 'scratch/_gedverify/audited_59bd9ebf.ged'   # md5 59bd9ebfb89e7b91d13b134158836534
G = open(GED, encoding='utf-8').read().split('\n')
P = json.load(open('record/persons_joined.json', encoding='utf-8'))
PJ = {p['id']: p for p in P}
EV = {e['event_id']: e for e in json.load(open('record/events.json', encoding='utf-8'))}

print('1) SPEC: is an INDI with no FAMS/FAMC legal in GEDCOM 5.5.1?')
spec = open('scratch/_gedverify/ged551.txt', encoding='utf-8').read().split('\n')
i = spec.index('INDIVIDUAL_RECORD:=')
blk = spec[i:i+30]
for j, l in enumerate(blk):
    if 'FAMILY_LINK' in l:
        print('   spec line', i+j+1, '|', l.strip(), '|', blk[j+1].strip())

print('\n2) FIDELITY: what relational fields exist in the source of truth?')
keys = collections.Counter()
for p in P: keys.update(p.keys())
print('   persons_joined keys:', sorted(keys))
print('   spouse-pointer field anywhere?',
      [k for k in keys if any(s in k.lower() for s in ('spous', 'husb', 'wife', 'partner'))] or 'NONE')
print('   marriage field shape:', sorted(PJ['P0128']['marriage']))

print('\n3) Do the .ged and the JSON disagree for the five cited persons?')
for k in ('P0128', 'P0129', 'P0105', 'P0130', 'P0132'):
    p = PJ[k]
    print(f"   {k} json father_id={p['father_id']} mother_id={p['mother_id']} "
          f"-> ged FAMC/FAMS emitted: "
          f"{any(re.match(rf'^0 @{k}@ INDI$', G[n]) and any(G[n+d].startswith(('1 FAMC','1 FAMS')) for d in (1,2,3) if n+d < len(G)) for n in range(len(G)))}")

print('\n4) Is the omission global or specific to these two couples?')
print('   MARR tags in file:', sum(1 for l in G if re.search(r'\bMARR\b', l)),
      '| persons with a marriage record in JSON:', sum(1 for p in P if p.get('marriage')))
print('   NOTE tags in file:', sum(1 for l in G if re.search(r'\bNOTE\b', l)),
      '| persons with a role string in JSON:', sum(1 for p in P if p.get('role')))

print('\n5) Does the record actually assert "Anna Brunner = wife of Nicolaus Kloffel"?')
for k in ('E0044', 'E0101'):
    e = EV[k]
    print(f"   {k} {e['type']} conf={e['confidence']}: {e['quote'][:230]}")
print('\n6) The record on parenthetical role strings (E0066 note):')
print('  ', EV['E0066']['note'][:330])
print('   E0041 date in JSON:', EV['E0041']['date'], '| E0066 CONFIRMED correction:', EV['E0066']['date'])
