"""INDEPENDENT X-inheritance walk, built from record/hunter-knotts.ged only.

Does NOT use ahnentafel parity. Sex comes from each person's ROLE in the family
they are a spouse of (HUSB => male, WIFE => female), which is how the GEDCOM
actually encodes it for the living people whose SEX tag is masked to U.
Start at the root, walk X-inheritance by the real rule, print the reachable set.
"""
import re, sys, json

GED = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"

indi = {}      # id -> {'name':, 'sex':, 'famc':, 'fams':[]}
fam = {}       # id -> {'husb':, 'wife':, 'chil':[]}
cur = None; curtype = None
for raw in open(GED, encoding='utf-8-sig'):
    line = raw.rstrip('\n').rstrip('\r')
    m = re.match(r'^0 @(\w+)@ (INDI|FAM)\s*$', line)
    if m:
        cur, curtype = m.group(1), m.group(2)
        if curtype == 'INDI':
            indi[cur] = {'name': None, 'sex': None, 'famc': None, 'fams': []}
        else:
            fam[cur] = {'husb': None, 'wife': None, 'chil': []}
        continue
    if line.startswith('0 '):
        cur, curtype = None, None
        continue
    if cur is None:
        continue
    if curtype == 'INDI':
        if line.startswith('1 NAME '): indi[cur]['name'] = line[7:].replace('/', '')
        elif line.startswith('1 SEX '): indi[cur]['sex'] = line[6:].strip()
        elif line.startswith('1 FAMC '): indi[cur]['famc'] = line[7:].strip('@ ')
        elif line.startswith('1 FAMS '): indi[cur]['fams'].append(line[7:].strip('@ '))
    else:
        if line.startswith('1 HUSB '): fam[cur]['husb'] = line[7:].strip('@ ')
        elif line.startswith('1 WIFE '): fam[cur]['wife'] = line[7:].strip('@ ')
        elif line.startswith('1 CHIL '): fam[cur]['chil'].append(line[7:].strip('@ '))

# role-derived sex: independent of the SEX tag and of ahnentafel parity
role = {}
for f in fam.values():
    if f['husb']: role[f['husb']] = 'M'
    if f['wife']: role[f['wife']] = 'F'

def sex_of(pid):
    s = indi[pid]['sex']
    if s in ('M', 'F'): return s
    return role.get(pid)          # None if unknown

def parents(pid):
    fc = indi[pid]['famc']
    if not fc or fc not in fam: return (None, None)
    return (fam[fc]['husb'], fam[fc]['wife'])

# root = the person whose ahn is 1 in record/persons.json, mapped through idmap
P = json.load(open(r"C:\Users\derek\hunter-knotts\record\persons.json", encoding='utf-8'))
root_rec = [x for x in P if 1 in (x.get('ahn') or [])][0]
print("record ahn 1 =", root_rec['name'], root_rec['id'])

# map record person id -> ged id via idmap.json if present, else by ahn walk
try:
    IDMAP = json.load(open(r"C:\Users\derek\hunter-knotts\record\idmap.json", encoding='utf-8'))
except Exception:
    IDMAP = {}
print("idmap type:", type(IDMAP).__name__, "n=", len(IDMAP))

# Find the ged root: the INDI that is a child in a family and is NOT a spouse
# anywhere, and whose descent chain matches. P0001 by construction of the file.
root = 'P0001'
print("ged root", root, indi[root])

# --- the X walk -------------------------------------------------------------
ROOT_SEX = sys.argv[1] if len(sys.argv) > 1 else 'M'
reach = set()
if ROOT_SEX == 'M':
    fa, mo = parents(root)
    front = [mo]
else:
    fa, mo = parents(root)
    front = [p for p in (fa, mo) if p]
seen = set()
while front:
    nxt = []
    for p in front:
        if not p or p in seen: continue
        seen.add(p); reach.add(p)
        s = sex_of(p)
        pf, pm = parents(p)
        if s == 'F':
            nxt += [pf, pm]
        elif s == 'M':
            nxt += [pm]
        else:
            print("  !! UNKNOWN SEX, walk stops here:", p, indi[p]['name'])
    front = nxt

print("\nX-reachable ancestors of ged root (%s), n=%d:" % (ROOT_SEX, len(reach)))
for p in sorted(reach):
    print("   ", p, indi[p]['name'])

# now locate Joseph / Susanna Knott(s) in the ged and test membership
targets = [p for p in indi if indi[p]['name'] and 'Knott' in indi[p]['name']
           and (indi[p]['name'].startswith('Joseph') or indi[p]['name'].startswith('Susanna'))]
print("\nKnott(s) targets found in ged:", [(p, indi[p]['name']) for p in targets])
for p in targets:
    print("   ", p, indi[p]['name'], "on X path?", p in reach)

# and: is the whole Knotts ladder 3->6->12->24->48 the real parent chain?
print("\nreal parent chain up from root:")
cur_p = root
chain = []
while cur_p:
    fa, mo = parents(cur_p)
    chain.append((cur_p, indi[cur_p]['name'], sex_of(cur_p), fa, mo))
    cur_p = fa if False else None
# walk explicitly: root -> mother -> her father -> his father -> his father -> his father
p = root
labels = ['root']
seq = []
fa, mo = parents(p); p = mo; labels.append('mother')
for i in range(5):
    seq.append((p, indi[p]['name'] if p else None, sex_of(p)))
    fa, mo = parents(p) if p else (None, None)
    p = fa
for s in seq: print("   ", s)
