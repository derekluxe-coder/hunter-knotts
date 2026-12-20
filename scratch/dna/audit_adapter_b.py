"""Auditor part B - the disputed numbers, alternate rules, remaining claims."""
import json, re, collections, os
R = lambda p: json.load(open(p, encoding='utf-8'))
G = R('dna/gedmatch/onetomany_20260919.json')['data']
F19 = R('dna/ftdna/matches_20260919.json')['records']
F04 = R('dna/ftdna/matches_20260904.json')['matches']

print('=== X rows: which rule gives 3? ===')
print('xTotalCentimorgans>0  04/19:', sum(1 for r in F04 if float(r.get('xTotalCentimorgans') or 0) > 0),
      sum(1 for r in F19 if float(r.get('xTotalCentimorgans') or 0) > 0))
print('isXMatch truthy       04/19:', sum(1 for r in F04 if r.get('isXMatch')),
      sum(1 for r in F19 if r.get('isXMatch')))
print('isXMatch AND xcm>0    04/19:', sum(1 for r in F04 if r.get('isXMatch') and float(r.get('xTotalCentimorgans') or 0) > 0),
      sum(1 for r in F19 if r.get('isXMatch') and float(r.get('xTotalCentimorgans') or 0) > 0))
print('xcm>=20               04/19:', sum(1 for r in F04 if float(r.get('xTotalCentimorgans') or 0) >= 20),
      sum(1 for r in F19 if float(r.get('xTotalCentimorgans') or 0) >= 20))

print('\n=== name-token rules: which gives 728 / 130? ===')
rules = {
 "[A-Za-z][A-Za-z'-]*        (mine)": lambda s: re.findall(r"[A-Za-z][A-Za-z'\-]*", s),
 "[A-Za-z]{2,}               (2+)  ": lambda s: re.findall(r"[A-Za-z]{2,}", s),
 "whitespace split           (raw) ": lambda s: s.split(),
 "alnum runs len>=2 lowercased    ": lambda s: [t for t in re.findall(r"[A-Za-z'\-]+", s) if len(t) >= 2],
}
for nm, f in rules.items():
    n = [len(f(str(r.get('name') or ''))) for r in G]
    print(f'{nm} lt2={sum(1 for x in n if x<2)} zero={sum(1 for x in n if x==0)}')
blank = sum(1 for r in G if not str(r.get('name') or '').strip())
print('rows with literally blank name field:', blank)
# how many names contain no alpha at all
noalpha = sum(1 for r in G if not re.search(r'[A-Za-z]', str(r.get('name') or '')))
print('rows whose name has NO alpha char:', noalpha)

print('\n=== duplicate groups sharing a name token: 57 vs 63 ===')
bysig = collections.defaultdict(list)
for r in G:
    bysig[(float(r['shared_cm']), float(r['largest']), float(r['gen']))].append(r)
groups = {k: v for k, v in bysig.items() if len(v) > 1}
print('groups:', len(groups), 'excess:', sum(len(v)-1 for v in groups.values()))
def tk(s, minlen=1):
    return set(t.lower() for t in re.findall(r"[A-Za-z][A-Za-z'\-]*", str(s or '')) if len(t) >= minlen)
inter_all = sum(1 for v in groups.values() if set.intersection(*[tk(r.get('name')) for r in v]))
anypair = 0
for v in groups.values():
    ts = [tk(r.get('name')) for r in v]
    if any(ts[i] & ts[j] for i in range(len(ts)) for j in range(i+1, len(ts))):
        anypair += 1
print('intersection-across-ALL rows in group:', inter_all)
print('ANY PAIR in group shares a token     :', anypair)
inter_all2 = sum(1 for v in groups.values() if set.intersection(*[tk(r.get('name'), 2) for r in v]))
print('intersection-all, tokens len>=2      :', inter_all2)

print('\n=== >=100 cM: NEW split membership ===')
NEW = R('dna/gedmatch/NEW_vs_FTDNA_20260919.json')
print('NEW type:', type(NEW).__name__, 'len', len(NEW))
if isinstance(NEW, list) and NEW:
    print('NEW[0] keys:', sorted(NEW[0].keys()) if isinstance(NEW[0], dict) else type(NEW[0]))
newkits = set()
for e in NEW:
    if isinstance(e, dict):
        for k in ('kit_num', 'kit', 'kit_number'):
            if e.get(k):
                newkits.add(str(e[k]))
print('distinct kits in NEW file:', len(newkits))
ge100 = sorted([r for r in G if float(r['shared_cm']) >= 100], key=lambda r: -float(r['shared_cm']))
print('ge100 cms:', [float(r['shared_cm']) for r in ge100])
print('ge100 in NEW:', [str(r['kit_num']) in newkits for r in ge100])
print('count ge100 in NEW:', sum(1 for r in ge100 if str(r['kit_num']) in newkits))
print('NEW rows total (claim 1771):', len(NEW))
print('excluded = 1900 - len(NEW) =', 1900 - len(NEW))

print('\n=== NEW split re-derivability bake-off ===')
gkits = set(str(r['kit_num']) for r in G)
kept = newkits
excluded_rows = [r for r in G if str(r['kit_num']) not in kept]
print('rows excluded from NEW:', len(excluded_rows), '(claim 129)')
def ftnames():
    full, fl, last = set(), set(), set()
    for r in F19:
        nm = ' '.join(str(r.get(k) or '') for k in ('firstName', 'middleName', 'lastName')).strip()
        t = [x.lower() for x in re.findall(r"[A-Za-z][A-Za-z'\-]*", nm)]
        if t:
            full.add(frozenset(t)); fl.add((t[0], t[-1])); last.add(t[-1])
    return full, fl, last
FULL, FL, LAST = ftnames()
def gname(r):
    return [x.lower() for x in re.findall(r"[A-Za-z][A-Za-z'\-]*", str(r.get('name') or ''))]
for label, pred in [
    ('full token-set equality', lambda t: frozenset(t) in FULL),
    ('first+last token       ', lambda t: (t[0], t[-1]) in FL),
    ('final token            ', lambda t: t[-1] in LAST),
]:
    hit_excl = sum(1 for r in excluded_rows if gname(r) and pred(gname(r)))
    false_pos = sum(1 for r in G if str(r['kit_num']) in kept and gname(r) and pred(gname(r)))
    print(f'{label}: catches {hit_excl}/{len(excluded_rows)} excluded, would ALSO exclude {false_pos} kept')

print('\n=== cluster side-tags ===')
C = R('dna/gedmatch/CLUSTERS_SIDETAGGED.json')
print('type', type(C).__name__)
cl = C if isinstance(C, list) else (C.get('clusters') or list(C.values())[0])
print('n clusters', len(cl))
if cl: print('keys', sorted(cl[0].keys()))
tags = collections.Counter(str(c.get('side') or c.get('tag') or c.get('side_tag')) for c in cl)
print('tags', dict(tags))
mo = [c for c in cl if 'MOTHER' in str(c.get('side') or c.get('tag') or c.get('side_tag') or '').upper()]
spans = sorted(round((float(c['end']) - float(c['start'])) / 1e6, 1) for c in mo)
print('MOTHER-side n', len(mo), 'spans Mb', spans)
import statistics
if spans: print('median span Mb', statistics.median(spans), 'min', min(spans), 'max', max(spans))
sizes = sorted(int(c.get('n_people') or c.get('people') or c.get('size') or (len(c.get('members') or []))) for c in mo)
print('MOTHER-side people counts', sizes)

print('\n=== email-shaped strings in derived dna/gedmatch files ===')
EM = re.compile(r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}')
tot = 0; per = {}
for f in sorted(os.listdir('dna/gedmatch')):
    p = os.path.join('dna/gedmatch', f)
    if not os.path.isfile(p) or f.endswith('.png'):
        continue
    try:
        n = len(EM.findall(open(p, encoding='utf-8', errors='replace').read()))
    except Exception as e:
        n = -1
    if n:
        per[f] = n; tot += n
print('files with hits:', len(per), 'total hits:', tot)
for k, v in sorted(per.items(), key=lambda x: -x[1]):
    print(f'  {k}: {v}')
