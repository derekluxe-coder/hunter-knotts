# -*- coding: utf-8 -*-
import sys, io, json, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
G = 'scratch/_gedverify/_audited_59bd9eb.ged'
g = open(G, encoding='utf-8').read()
L = g.split('\n')
ids = ['P0021','P0035','P0050','P0057','P0079','P0082','P0083','P0148','P0181','P0182','P0191']
pj = {p['id']: p for p in json.load(open('record/persons_joined.json', encoding='utf-8'))}

print("A) FIDELITY TEST: does the .ged text differ from the JSON `name` string?")
cur = None; ged = {}
for i, l in enumerate(L, 1):
    m = re.match(r'^0 @([^@]+)@ INDI$', l)
    if m: cur = m.group(1)
    elif l.startswith('1 NAME ') and cur: ged.setdefault(cur, (i, l[7:]))
bad = 0
for x in ids:
    i, v = ged[x]; j = pj[x]['name']
    same = v.replace('/', '') == j
    bad += (not same)
    print(f"  L{i} {x}  ged={v!r}  json={j!r}  identical_after_removing_slashes={same}")
print(f"  >>> disagreements between .ged and record/persons_joined.json: {bad}")

print("\nB) Does the DB even have a nickname / maiden-name field to lose?")
print("  persons_joined.json person keys:", sorted(pj['P0021'].keys()))

print("\nC) Sub-claim: 'Graves and Casey each have their own INDI records at L928/L936'")
print("  L928 =", repr(L[927]))
print("  L936 =", repr(L[935]))
print("  lines containing 'Casey':", [(i, L[i-1]) for i in range(1, len(L)+1) if 'Casey' in L[i-1]])
print("  INDI whose SURNAME is Casey:", re.findall(r'^1 NAME [^\n]*/[^/]*Casey[^/]*/', g, re.M))

print("\nD) Names with quotes/parens the finding's regex MISSED (slash inside the parens):")
for i, l in enumerate(L, 1):
    if l.startswith('1 NAME ') and re.search(r'["“”‘’()—]', l) and l not in [ged[x][1] and '1 NAME '+ged[x][1] for x in ids]:
        print(f"  L{i} {l!r}")
